"""Stenoprotokol: druhá stránka vydání a odkazy z článků na konkrétní pasáže."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any

from psp.hlidac import _clean_speaker
from svejk.build.article_fields import ARTICLE_PROSE_FIELDS, ARTICLE_TEXT_FIELDS
from svejk.build.io import iter_jsonl, read_json, write_json
from svejk.build.nav import steno_sources_pages_href
from svejk.paths import SchuzePaths
from svejk.text_norm import bez_dlouhych_pomlc, expand_szif_for_display

_ANCHOR_SAFE = re.compile(r"[^a-zA-Z0-9_-]+")


@dataclass
class StenoPassage:
    steno_id: str
    anchor: str
    speaker: str
    poradi: int | None
    topic_slug: str
    topic_title: str
    article_num: int
    summary: str
    citace: str
    excerpt: str
    psp_url: str
    source: str
    nav_label: str = ""
    link_phrase: str = ""
    article_phrase: str = ""


@dataclass
class StenoTopicBlock:
    slug: str
    title: str
    num: int
    passages: list[StenoPassage] = field(default_factory=list)


def steno_anchor(steno_id: str) -> str:
    return f"steno-{_ANCHOR_SAFE.sub('-', steno_id).strip('-')}"


def steno_sources_href(
    obdobi: int,
    schuze: int,
    datum_unl: str,
    *,
    link_mode: str,
    base_path: str = "",
) -> str:
    if link_mode == "pages":
        return steno_sources_pages_href(obdobi, schuze, datum_unl, base_path)
    from datetime import datetime

    d = datetime.strptime(datum_unl, "%d.%m.%Y")
    return f"{d.strftime('%Y-%m-%d')}-steno.html"


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text or "")).strip()


def _citace_match_text(text: str) -> str:
    """Citace v článku často končí … — pro párování s pasáží ji odřízneme."""
    return re.sub(r"(…|\.\.\.)+$", "", _norm_ws(text)).strip()


def _steno_refs_path(paths: SchuzePaths):
    return paths.aligned / "steno_refs.json"


def _doplnene_zaznamy(paths: SchuzePaths) -> dict[str, dict[str, Any]]:
    """Projevy, které Hlídač nemá a doplnily se ručně z psp.cz (`"doplneno": true`).

    Mají vlastní id (`2025_37_s618r3` = stránka 618, kotva r3), aby se nepřečíslovaly
    projevy od Hlídače, na které už vedou odkazy z článků.
    """
    src = _steno_refs_path(paths)
    raw = read_json(src) if src.is_file() else {}
    if not isinstance(raw, dict):
        return {}
    return {k: v for k, v in raw.items() if v.get("doplneno")}


def write_steno_refs(paths: SchuzePaths):
    """Z raw/steno.jsonl uloží lehký index pro CI (steno.jsonl není v gitu)."""
    if not paths.steno_jsonl.is_file():
        return None
    refs: dict[str, dict[str, Any]] = {}
    for rec in iter_jsonl(paths.steno_jsonl):
        steno_id = rec.get("id")
        if not steno_id:
            continue
        refs[steno_id] = {
            "url": rec.get("url") or "",
            "cele_jmeno": _clean_speaker(rec.get("cele_jmeno") or ""),
            "poradi": rec.get("poradi"),
            "text": rec.get("text") or "",
        }
    if not refs:
        return None
    refs.update(_doplnene_zaznamy(paths))
    paths.aligned.mkdir(parents=True, exist_ok=True)
    out = _steno_refs_path(paths)
    write_json(out, refs)
    return out


_STENO_INDEX_CACHE: dict[tuple[str, int, int], dict[str, dict[str, Any]]] = {}


def _load_steno_index(paths: SchuzePaths) -> dict[str, dict[str, Any]]:
    """Index stena podle id. Cache podle (soubor, mtime, velikost): export dřív četl
    steno.jsonl ~980× (16–21 s). Záznamy ber jako read-only."""
    src = paths.steno_jsonl if paths.steno_jsonl.is_file() else _steno_refs_path(paths)
    if not src.is_file():
        return {}
    st = src.stat()
    key = (str(src), st.st_mtime_ns, st.st_size)
    cached = _STENO_INDEX_CACHE.get(key)
    if cached is not None:
        return cached
    if src == paths.steno_jsonl:
        data: dict[str, dict[str, Any]] = {
            r["id"]: r for r in iter_jsonl(paths.steno_jsonl) if r.get("id")
        }
        data.update(_doplnene_zaznamy(paths))
    else:
        raw = read_json(src)
        data = raw if isinstance(raw, dict) else {}
    for rec in data.values():
        rec["cele_jmeno"] = _clean_speaker(rec.get("cele_jmeno") or "")
    if len(_STENO_INDEX_CACHE) > 64:
        _STENO_INDEX_CACHE.clear()
    _STENO_INDEX_CACHE[key] = data
    return data


_STENO_SITTING = re.compile(r"^(\d+)_(\d+)_")
_OTHER_SITTING_INDEX: dict[tuple[int, int], dict[str, dict[str, Any]]] = {}


def _sitting_of_steno(steno_id: str) -> tuple[int, int] | None:
    m = _STENO_SITTING.match(steno_id or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def _paths_for_steno(paths: SchuzePaths, steno_id: str) -> SchuzePaths:
    """Citace z jiné schůze téhož dne (mimořádná + řádná) žije v její složce."""
    sitting = _sitting_of_steno(steno_id)
    if not sitting or sitting == (paths.obdobi, paths.schuze):
        return paths
    return SchuzePaths.create(*sitting)


def steno_record(
    paths: SchuzePaths,
    steno_id: str,
    local: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    if not steno_id:
        return {}
    rec = local.get(steno_id)
    if rec:
        return rec
    other = _paths_for_steno(paths, steno_id)
    if other is paths or other.schuze == paths.schuze and other.obdobi == paths.obdobi:
        return {}
    key = (other.obdobi, other.schuze)
    if key not in _OTHER_SITTING_INDEX:
        _OTHER_SITTING_INDEX[key] = _load_steno_index(other)
    return _OTHER_SITTING_INDEX[key].get(steno_id) or {}


def _poradi_from_steno_id(steno_id: str) -> int | None:
    if not steno_id:
        return None
    try:
        return int(steno_id.rsplit("_", 1)[-1])
    except ValueError:
        return None


def _load_poradi_urls(paths: SchuzePaths) -> dict[str, str]:
    cache_path = _psp_index_path(paths)
    if not cache_path.is_file():
        return {}
    data = read_json(cache_path)
    if data.get("obdobi") != paths.obdobi or data.get("schuze") != paths.schuze:
        return {}
    urls = data.get("poradi_urls") or {}
    return {str(k): str(v) for k, v in urls.items() if v}


_PSP_URL_CACHE_VERSION = "v2"


def _psp_cache_key(fallback_url: str, citace: str) -> str:
    base = fallback_url.split("#", 1)[0]
    return f"{_PSP_URL_CACHE_VERSION}|{base}|{citace[:120]}"


def _lookup_cached_psp_url(url_cache: dict[str, str], fallback_url: str, citace: str) -> str:
    if not url_cache:
        return ""
    citace_key = citace[:120]
    if fallback_url and citace_key:
        for key in (
            _psp_cache_key(fallback_url, citace),
            f"{_PSP_URL_CACHE_VERSION}|{fallback_url}|{citace_key}",
        ):
            exact = url_cache.get(key)
            if exact:
                return exact
        base = fallback_url.split("#", 1)[0]
        exact = url_cache.get(f"{_PSP_URL_CACHE_VERSION}|{base}|{citace_key}")
        if exact:
            return exact
    return ""


def _offline_psp_url(
    paths: SchuzePaths,
    steno_id: str,
    citace: str,
    *,
    fallback_url: str = "",
    url_cache: dict[str, str] | None = None,
) -> str:
    """PSP odkaz bez steno.jsonl — cache + poradi_urls v aligned/."""
    cache = url_cache if url_cache is not None else {}
    if fallback_url:
        hit = _lookup_cached_psp_url(cache, fallback_url, citace)
        if hit:
            return hit
    poradi = _poradi_from_steno_id(steno_id)
    poradi_urls = _load_poradi_urls(paths)
    if poradi is not None:
        poradi_url = poradi_urls.get(str(poradi), "")
        if poradi_url:
            hit = _lookup_cached_psp_url(cache, poradi_url, citace)
            return hit or poradi_url
    return fallback_url


def _excerpt_around(full_text: str, citace: str, *, radius: int = 420) -> str:
    text = (full_text or "").strip()
    quote = (citace or "").strip()
    if not text:
        return quote
    if not quote:
        return text[:1200] + ("…" if len(text) > 1200 else "")
    flat = _norm_ws(text)
    flat_quote = _norm_ws(quote)
    pos = flat.lower().find(flat_quote.lower())
    if pos < 0:
        # zkus kratší začátek citace
        for n in (80, 60, 40, 24):
            chunk = flat_quote[:n].strip()
            if len(chunk) >= 16:
                pos = flat.lower().find(chunk.lower())
                if pos >= 0:
                    flat_quote = chunk
                    break
    if pos < 0:
        return text[:1200] + ("…" if len(text) > 1200 else "")
    start = max(0, pos - radius)
    end = min(len(flat), pos + len(flat_quote) + radius)
    out = flat[start:end].strip()
    if start > 0:
        out = "… " + out
    if end < len(flat):
        out = out + " …"
    return out


def _nav_label(speaker: str, citace: str, summary: str) -> str:
    name = (speaker or "Záznam").split()[-1] if speaker else "Záznam"
    src = _norm_ws(citace or summary)
    if len(src) > 52:
        src = src[:49].rstrip() + "…"
    return f"{name}: {src}" if src else name


def _psp_index_path(paths: SchuzePaths):
    return paths.aligned / "psp_steno_index.json"


def _psp_url_cache_path(paths: SchuzePaths):
    return paths.aligned / "psp_url_cache.json"


# Citace, které se na PSP nenašly (nebo nešla síť): drží se jen po dobu běhu procesu.
_UNRESOLVED_THIS_RUN: dict[tuple[int, int, str], str] = {}
# Mezi běhy: nenalezené citace se na PSP zkusí znovu nejdřív po _UNRESOLVED_TTL
# (dřív každý export stahoval desítky stránek PSP kvůli týmž citacím, ~6 s).
_UNRESOLVED_TTL_S = 24 * 3600


def _psp_unresolved_path(paths: SchuzePaths):
    return paths.aligned / "psp_url_unresolved.json"


def _recently_unresolved(paths: SchuzePaths, cache_key: str) -> str | None:
    """Odhad URL z posledního neúspěšného dohledání, pokud je čerstvý."""
    import time

    path = _psp_unresolved_path(paths)
    if not path.is_file():
        return None
    try:
        data = read_json(path)
    except ValueError:
        return None
    entry = data.get(cache_key)
    if not isinstance(entry, dict) or not isinstance(entry.get("at"), (int, float)):
        return None
    if time.time() - entry["at"] >= _UNRESOLVED_TTL_S:
        return None
    return str(entry.get("url") or "") or None


def _mark_unresolved(paths: SchuzePaths, cache_key: str, url: str) -> None:
    import time

    path = _psp_unresolved_path(paths)
    data: dict[str, dict] = {}
    if path.is_file():
        try:
            data = read_json(path)
        except ValueError:
            data = {}
    data[cache_key] = {"at": time.time(), "url": url}
    try:
        write_json(path, data)
    except OSError:
        pass
_OTHER_SITTING_RESOLVERS: dict[tuple[int, int], "PspUrlResolver"] = {}
# Seznam stránek stenoprotokolu stažený z PSP v tomto běhu (obnovuje se nejvýš jednou).
_PAGE_URLS_THIS_RUN: dict[tuple[int, int], list[str]] = {}


def _resolver_for_other_sitting(paths: SchuzePaths) -> "PspUrlResolver":
    key = (paths.obdobi, paths.schuze)
    if key not in _OTHER_SITTING_RESOLVERS:
        _OTHER_SITTING_RESOLVERS[key] = PspUrlResolver(paths)
    return _OTHER_SITTING_RESOLVERS[key]


class PspUrlResolver:
    """Obohacuje URL z Hlídače o kotvy a stránku, kde je citace.

    Resolved URL jsou cachované na disk (psp_url_cache.json), takže opakované
    volání collect_steno_sources() nevyžaduje další síťové požadavky.
    """

    def __init__(self, paths: SchuzePaths):
        self.paths = paths
        self._fetcher = None
        self._page_urls: list[str] | None = None
        self._page_text_cache: dict[str, str] = {}
        self._url_cache: dict[str, str] | None = None

    def _fetcher_lazy(self):
        if self._fetcher is None:
            from psp.steno_web import PspStenoFetcher

            self._fetcher = PspStenoFetcher()
        return self._fetcher

    def _load_url_cache(self) -> dict[str, str]:
        if self._url_cache is None:
            cache_path = _psp_url_cache_path(self.paths)
            if cache_path.is_file():
                data = read_json(cache_path)
                self._url_cache = data.get("resolved") or {}
            else:
                self._url_cache = {}
        return self._url_cache

    def _save_url_cache(self) -> None:
        if self._url_cache is None:
            return
        self.paths.aligned.mkdir(parents=True, exist_ok=True)
        write_json(_psp_url_cache_path(self.paths), {"resolved": self._url_cache})

    def _load_pages(self) -> None:
        if self._page_urls is not None:
            return
        key = (self.paths.obdobi, self.paths.schuze)
        if key in _PAGE_URLS_THIS_RUN:
            self._page_urls = list(_PAGE_URLS_THIS_RUN[key])
            return
        cache_path = _psp_index_path(self.paths)
        if cache_path.is_file():
            data = read_json(cache_path)
            if (
                data.get("obdobi") == self.paths.obdobi
                and data.get("schuze") == self.paths.schuze
                and data.get("page_urls")
            ):
                self._page_urls = list(data["page_urls"])
                return
        self._fetch_pages()

    def _fetch_pages(self, *, full: bool = True) -> bool:
        """Stáhne seznam stránek stenoprotokolu z PSP; True, pokud se změnil.

        full=False jen doplní stránky za poslední známou (levné, běžící schůze).
        """
        key = (self.paths.obdobi, self.paths.schuze)
        old = list(self._page_urls or [])
        fetcher = self._fetcher_lazy()
        if old and not full:
            fetched = fetcher.extend_steno_page_urls(self.paths.obdobi, self.paths.schuze, old)
        else:
            fetched = fetcher.list_steno_page_urls(self.paths.obdobi, self.paths.schuze)
        _PAGE_URLS_THIS_RUN[key] = list(fetched)
        self._page_urls = list(fetched)
        if fetched and fetched != old:
            self.paths.aligned.mkdir(parents=True, exist_ok=True)
            index_path = _psp_index_path(self.paths)
            data = read_json(index_path) if index_path.is_file() else {}
            if data.get("obdobi") != self.paths.obdobi or data.get("schuze") != self.paths.schuze:
                data = {}
            # Ostatní klíče (poradi_urls) zachovat.
            data.update(
                {
                    "obdobi": self.paths.obdobi,
                    "schuze": self.paths.schuze,
                    "page_urls": self._page_urls,
                }
            )
            write_json(index_path, data)
        return fetched != old

    def _refresh_pages(self, fallback_url: str) -> bool:
        """U běžící schůze přibývají stránky: seznam z disku obnovit (jednou za běh).

        Má smysl, jen když projev začíná mimo známý seznam (ten bývá děravý i uprostřed,
        PSP zveřejňuje stránky postupně → stáhnout celý), nebo hledání (12 stránek od
        začátku projevu) narazilo na jeho konec (→ stačí doplnit konec).
        """
        key = (self.paths.obdobi, self.paths.schuze)
        if key in _PAGE_URLS_THIS_RUN:
            return False
        pages = self._page_urls or []
        start_page = fallback_url.split("#", 1)[0]
        if start_page not in pages:
            return self._fetch_pages(full=True)
        if pages.index(start_page) + 12 < len(pages):
            return False
        return self._fetch_pages(full=False)

    def _found_on_page(self, resolved: str, citace: str) -> bool:
        needle = self._fetcher_lazy()._norm_search(citace)
        if not needle:
            return True
        page_text = self._page_text_cache.get(resolved.split("#", 1)[0]) or ""
        return bool(page_text) and self._fetcher_lazy()._citace_in_text(page_text, needle)

    def _resolve_online(self, speaker: str, fallback_url: str, citace: str) -> str:
        return self._fetcher_lazy().resolve_url_for_citace(
            self.paths.obdobi,
            self.paths.schuze,
            speaker,
            citace,
            fallback_url=fallback_url,
            page_urls=self._page_urls,
            page_text_cache=self._page_text_cache,
        )

    def resolve(self, speaker: str, fallback_url: str, citace: str) -> str:
        if not fallback_url.startswith("https://www.psp.cz/"):
            return fallback_url
        if "#" in fallback_url and not citace.strip():
            return fallback_url

        url_cache = self._load_url_cache()
        cached = _lookup_cached_psp_url(url_cache, fallback_url, citace)
        if cached:
            return cached

        offline = _offline_psp_url(
            self.paths,
            "",
            citace,
            fallback_url=fallback_url,
            url_cache=url_cache,
        )
        if offline and offline != fallback_url:
            return offline

        cache_key = _psp_cache_key(fallback_url, citace)
        run_key = (self.paths.obdobi, self.paths.schuze, cache_key)
        if run_key in _UNRESOLVED_THIS_RUN:
            return _UNRESOLVED_THIS_RUN[run_key]
        recent = _recently_unresolved(self.paths, cache_key)
        if recent:
            _UNRESOLVED_THIS_RUN[run_key] = recent
            return recent
        try:
            self._load_pages()
            resolved = self._resolve_online(speaker, fallback_url, citace)
            if not self._found_on_page(resolved, citace) and self._refresh_pages(fallback_url):
                resolved = self._resolve_online(speaker, fallback_url, citace)
        except OSError:
            # ponytail: bez sítě stačí fallback URL ze steno.jsonl
            _UNRESOLVED_THIS_RUN[run_key] = fallback_url
            return fallback_url
        if not self._found_on_page(resolved, citace):
            # citace na žádné známé stránce není (projev pokračuje dál, přepis ještě
            # nebyl, nebo stránka chybí v seznamu). Na disk necachovat, ať se příští
            # build zkusí znovu; v tomhle běhu už ale stránky PSP znovu nestahovat
            # (export volá resolve pro každý výstup dne).
            _UNRESOLVED_THIS_RUN[run_key] = resolved
            _mark_unresolved(self.paths, cache_key, resolved)
            return resolved
        url_cache[cache_key] = resolved
        self._save_url_cache()
        return resolved


def resolve_psp_url_for_steno(
    paths: SchuzePaths,
    steno_id: str,
    citace: str,
) -> str:
    """Odkaz na konkrétní místo ve stenoprotokolu na webu Sněmovny."""
    steno_by_id = _load_steno_index(paths)
    rec = steno_by_id.get(steno_id) or {}
    fallback = (rec.get("url") or "").strip()
    speaker = (rec.get("cele_jmeno") or "").strip()
    citace = (citace or "").strip()
    offline_psp = bool(
        steno_by_id
        or _steno_refs_path(paths).is_file()
        or _psp_url_cache_path(paths).is_file()
        or _load_poradi_urls(paths)
    )
    if offline_psp:
        return PspUrlResolver(paths).resolve(speaker, fallback, citace)
    if fallback and citace:
        cache_path = _psp_url_cache_path(paths)
        cache = read_json(cache_path).get("resolved") or {} if cache_path.is_file() else {}
        hit = _lookup_cached_psp_url(cache, fallback, citace)
        if hit:
            return hit
    resolved = _offline_psp_url(
        paths,
        steno_id,
        citace,
        fallback_url=fallback,
    )
    return resolved or fallback


def _passage_from_fact(
    fact_entry: dict[str, Any],
    *,
    paths: SchuzePaths,
    steno_by_id: dict[str, dict[str, Any]],
    topic_slug: str,
    topic_title: str,
    article_num: int,
    passage_idx: int,
    psp_resolver: PspUrlResolver | None = None,
) -> StenoPassage | None:
    source = (fact_entry.get("source") or "").strip()
    citace = (fact_entry.get("citace") or "").strip()
    summary = (fact_entry.get("text") or "").strip()
    if not citace and not summary:
        return None
    steno_id = (fact_entry.get("steno_id") or "").strip()
    if not source and not steno_id and re.match(r"^Hlasování", summary, re.I):
        source = "votes"
    if not source:
        source = "steno"
    if source == "votes" and not citace:
        citace = summary
    if source == "votes":
        pass
    elif source in ("manual", "notes"):
        return None
    elif not steno_id:
        # ponytail: redakční poznámky bez kotvy ve stenozáznamu nepatří na stránku zdrojů
        return None

    own_paths = _paths_for_steno(paths, steno_id) if steno_id else paths
    rec = steno_record(paths, steno_id, steno_by_id) if steno_id else None
    if psp_resolver is not None and own_paths is not paths:
        psp_resolver = _resolver_for_other_sitting(own_paths)
    speaker = (rec or {}).get("cele_jmeno") or ""
    poradi = (rec or {}).get("poradi")
    if poradi is None and steno_id:
        poradi = _poradi_from_steno_id(steno_id)
    full_text = (rec or {}).get("text") or ""
    psp_url = (rec or {}).get("url") or ""
    anchor = (
        f"{steno_anchor(steno_id)}-p{passage_idx}"
        if steno_id
        else f"vote-{topic_slug}-{passage_idx}"
    )

    if not citace and full_text:
        citace = _excerpt_around(full_text, "", radius=180)
    if source == "steno" and steno_id:
        cache = psp_resolver._load_url_cache() if psp_resolver else None
        if psp_resolver and psp_url:
            psp_url = psp_resolver.resolve(speaker, psp_url, citace)
        elif not psp_url:
            psp_url = _offline_psp_url(
                own_paths,
                steno_id,
                citace,
                url_cache=cache,
            )
        elif psp_resolver:
            psp_url = psp_resolver.resolve(speaker, psp_url, citace)
    excerpt = _excerpt_around(full_text, citace) if full_text else citace
    if full_text:
        flat_full = _norm_ws(full_text)
        flat_ex = _norm_ws(excerpt)
        flat_cit = _norm_ws(citace)
        if flat_ex == flat_cit or len(flat_ex) <= len(flat_cit) + 15:
            if len(flat_full) <= 220:
                excerpt = full_text.strip()
            elif flat_cit:
                excerpt = _excerpt_around(full_text, citace, radius=720)
    citace = expand_szif_for_display(bez_dlouhych_pomlc(citace))
    excerpt = expand_szif_for_display(bez_dlouhych_pomlc(excerpt))
    summary = bez_dlouhych_pomlc(summary)

    return StenoPassage(
        steno_id=steno_id or anchor,
        anchor=anchor,
        speaker=speaker,
        poradi=poradi,
        topic_slug=topic_slug,
        topic_title=topic_title,
        article_num=article_num,
        summary=summary,
        citace=citace,
        excerpt=excerpt,
        psp_url=psp_url,
        source=source,
        nav_label=_nav_label(speaker, citace, summary),
        link_phrase=(fact_entry.get("link_phrase") or "").strip(),
    )


def _article_text_from_fact(fact: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in ARTICLE_TEXT_FIELDS:
        val = (fact.get(key) or "").strip()
        if val:
            parts.append(val)
    return " ".join(parts)


def _resolve_article_phrase(passage: StenoPassage, article_text: str) -> str:
    if passage.link_phrase:
        found = _find_phrase_in_text(article_text, passage.link_phrase)
        if found:
            return found
    found = link_phrase_for_passage(passage, article_text)
    return found or ""


def collect_steno_sources(
    paths: SchuzePaths,
    datum_unl: str,
) -> list[StenoTopicBlock]:
    from svejk.build.mezin_smlouvy import append_smlouvy_steno_block

    from datetime import datetime

    d = datetime.strptime(datum_unl, "%d.%m.%Y")
    day_path = paths.facts_by_day / f"{d.strftime('%Y-%m-%d')}.json"
    if not day_path.is_file():
        return []
    day = read_json(day_path)
    if day.get("steno_zdroje") is False:
        return []
    if not day.get("steno_zdroje"):
        return []

    steno_by_id = _load_steno_index(paths)
    offline_psp = bool(
        steno_by_id
        or _steno_refs_path(paths).is_file()
        or _psp_url_cache_path(paths).is_file()
        or _load_poradi_urls(paths)
    )
    psp_resolver = PspUrlResolver(paths) if offline_psp else None
    blocks: list[StenoTopicBlock] = []
    num = 0
    global_passage_idx = 0
    for slug in day.get("topic_slugs") or []:
        fp = paths.facts_by_topic / f"{slug}.json"
        if not fp.is_file():
            continue
        fact_raw = read_json(fp)
        if not fact_raw.get("publikovat"):
            continue
        fact = fact_raw
        num += 1
        # nadpis jde do <h2> steno stránky; export-pages dlouhé pomlčky odmítne
        title = bez_dlouhych_pomlc((fact.get("nadpis") or "").strip()) or slug
        block = StenoTopicBlock(slug=slug, title=title, num=num)
        article_text = _article_text_from_fact(fact)
        for f in fact.get("fakty") or []:
            if not isinstance(f, dict):
                continue
            merged = dict(f)
            passage = _passage_from_fact(
                merged,
                paths=paths,
                steno_by_id=steno_by_id,
                topic_slug=slug,
                topic_title=title,
                article_num=num,
                passage_idx=global_passage_idx,
                psp_resolver=psp_resolver,
            )
            global_passage_idx += 1
            if passage:
                passage.article_phrase = bez_dlouhych_pomlc(
                    _resolve_article_phrase(passage, article_text)
                )
                block.passages.append(passage)
        for cit_key, sid_key, autor_key in (
            ("citace_text", "steno_id", "citace_autor"),
            ("citace2_text", "citace2_steno_id", "citace2_autor"),
            ("citace3_text", "citace3_steno_id", "citace3_autor"),
            ("citace4_text", "citace4_steno_id", "citace4_autor"),
        ):
            ct = (fact.get(cit_key) or "").strip()
            # ponytail: steno_id2/3/4 aliases still used in some facts
            alias = {"citace2_steno_id": "steno_id2", "citace3_steno_id": "steno_id3", "citace4_steno_id": "steno_id4"}.get(sid_key)
            ct_sid = (fact.get(sid_key) or (fact.get(alias) if alias else None) or "").strip()
            if ct and ct_sid and not find_passage_for_citace(block.passages, citace_text=ct):
                ct_passage = _passage_from_fact(
                    {
                        "source": "steno",
                        "steno_id": ct_sid,
                        "citace": ct,
                        "text": (fact.get(autor_key) or "Citát dne").strip(),
                    },
                    paths=paths,
                    steno_by_id=steno_by_id,
                    topic_slug=slug,
                    topic_title=title,
                    article_num=num,
                    passage_idx=global_passage_idx,
                    psp_resolver=psp_resolver,
                )
                global_passage_idx += 1
                if ct_passage:
                    block.passages.insert(0, ct_passage)
        if block.passages:
            blocks.append(block)
    num, global_passage_idx = append_smlouvy_steno_block(
        blocks,
        paths=paths,
        day=day,
        steno_by_id=steno_by_id,
        psp_resolver=psp_resolver,
        num=num,
        global_passage_idx=global_passage_idx,
    )
    num = append_jazykolam_steno_block(
        blocks,
        paths=paths,
        day=day,
        steno_by_id=steno_by_id,
        psp_resolver=psp_resolver,
        num=num,
    )
    return blocks


def append_jazykolam_steno_block(
    blocks: list[StenoTopicBlock],
    *,
    paths: SchuzePaths,
    day: dict[str, Any],
    steno_by_id: dict[str, dict[str, Any]],
    psp_resolver: PspUrlResolver | None,
    num: int,
) -> int:
    """Kotva steno-{id} musí sedět s jazykolam.steno_anchor na stránce vydání."""
    j = day.get("jazykolam") or {}
    text = (j.get("text") or "").strip()
    if not text:
        return num

    steno_id = (j.get("steno_id") or "").strip()
    if not steno_id:
        poradi = j.get("poradi")
        if poradi is not None:
            for sid, rec in steno_by_id.items():
                if rec.get("poradi") == poradi:
                    steno_id = sid
                    break
    if not steno_id:
        return num

    own_paths = _paths_for_steno(paths, steno_id)
    rec = steno_record(paths, steno_id, steno_by_id)
    if psp_resolver is not None and own_paths is not paths:
        psp_resolver = _resolver_for_other_sitting(own_paths)
    speaker = (j.get("autor") or rec.get("cele_jmeno") or "").strip()
    poradi = rec.get("poradi") if rec.get("poradi") is not None else j.get("poradi")
    full_text = (rec.get("text") or "").strip()
    citace = expand_szif_for_display(bez_dlouhych_pomlc(text))
    excerpt = expand_szif_for_display(
        bez_dlouhych_pomlc(_excerpt_around(full_text, text) if full_text else text)
    )
    psp_url = (rec.get("url") or (j.get("url") or "")).strip()
    if psp_resolver and psp_url:
        psp_url = psp_resolver.resolve(speaker, psp_url, text)
    elif steno_id and not psp_url:
        psp_url = _offline_psp_url(own_paths, steno_id, text)

    num += 1
    block = StenoTopicBlock(slug="jazykolam-dne", title="Citát dne", num=num)
    block.passages.append(
        StenoPassage(
            steno_id=steno_id,
            anchor=steno_anchor(steno_id),
            speaker=speaker,
            poradi=poradi,
            topic_slug="jazykolam-dne",
            topic_title="Citát dne",
            article_num=num,
            summary="",
            citace=citace,
            excerpt=excerpt,
            psp_url=psp_url,
            source="steno",
            nav_label=_nav_label(speaker, citace, text),
            article_phrase=citace,
        )
    )
    blocks.append(block)
    return num


def has_steno_sources(paths: SchuzePaths, datum_unl: str) -> bool:
    """True, pokud existuje exportovatelná stránka se zdroji (shodně s collect_steno_sources)."""
    return bool(collect_steno_sources(paths, datum_unl))


def _speaker_clause(speaker: str, article_text: str) -> str | None:
    """Fráze od příjmení řečníka do čárky před dalším jménem."""
    surname = (speaker or "").split()[-1] if speaker else ""
    if len(surname) < 3:
        return None
    pattern = re.compile(
        rf"\b{re.escape(surname)}\b[^,.<]*?(?=,\s+[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]|\.$|$)",
        re.IGNORECASE,
    )
    matches = [m.group(0).strip() for m in pattern.finditer(article_text)]
    if not matches:
        if article_text.lower().count(surname.lower()) == 1:
            return surname
        return None
    best = max(matches, key=len)
    return best if len(best) >= len(surname) + 3 else None


def link_phrase_for_passage(passage: StenoPassage, article_text: str) -> str | None:
    article = article_text or ""
    clause = _speaker_clause(passage.speaker, article)
    if clause and clause in article:
        return clause
    summary = passage.summary
    citace = passage.citace
    if summary:
        words = summary.split()
        for length in range(min(12, len(words)), 2, -1):
            for start in range(len(words) - length + 1):
                phrase = " ".join(words[start : start + length])
                if len(phrase) >= 10 and phrase in article:
                    return phrase
    if citace:
        flat = _norm_ws(citace)
        for n in (min(60, len(flat)), 45, 30, 20):
            if n < 10:
                continue
            chunk = flat[:n].strip()
            if chunk and chunk in article:
                return chunk
    return None


def passage_href(passage: StenoPassage, page_href: str) -> str:
    """Odkaz z článku na naši stranu se zdroji (kotva u pasáže). PSP až odtud."""
    return f"{page_href}#{passage.anchor}"


def _normalize_psp_url(url: str) -> str:
    return (url or "").split("#", 1)[0].rstrip("/")


def find_passage_for_citace(
    passages: list[StenoPassage],
    *,
    citace_text: str,
    citace_href: str = "",
) -> StenoPassage | None:
    """Najde pasáž odpovídající citaci v bloku (text nebo PSP URL z facts)."""
    if not passages:
        return None
    text = _citace_match_text(citace_text)
    psp_base = _normalize_psp_url(citace_href)
    if text:
        # ponytail: exact citace first — long auto-excerpts match too early in substring pass
        for passage in passages:
            pc = _citace_match_text(passage.citace)
            if pc and text == pc:
                return passage
        for passage in passages:
            pc = _citace_match_text(passage.citace)
            if not pc:
                continue
            if text in pc or pc in text:
                return passage
            for n in (80, 60, 40, 25):
                if len(text) >= n and text[:n] in pc:
                    return passage
    if psp_base:
        for passage in passages:
            if _normalize_psp_url(passage.psp_url) == psp_base:
                return passage
    return None


def resolve_item_citace_href(
    item: Any,
    passages: list[StenoPassage],
    page_href: str,
    *,
    prefix: str = "citace",
) -> None:
    """Citace v článku vede nejdřív na naši stránku se zdroji, ne rovnou na PSP."""
    text = (getattr(item, f"{prefix}_text", None) or "").strip()
    href = (getattr(item, f"{prefix}_href", None) or "").strip()
    href_attr = f"{prefix}_href"
    if not text and not href:
        return
    if not page_href:
        return
    passage = find_passage_for_citace(
        passages,
        citace_text=text,
        citace_href=href,
    )
    if passage:
        setattr(item, href_attr, passage_href(passage, page_href))
    elif href.startswith("https://www.psp.cz/") or text:
        setattr(item, href_attr, page_href)


def _party_label_gap() -> str:
    """Mezery a volitelné stranické značky (ANO) mezi slovy fráze."""
    return r"(?:\s*(?:\([^)]+\))?\s*)*"


_RE_A_BLOCK = re.compile(r"<a\b[^>]*>.*?</a\s*>", re.I | re.S)
_RE_TAG = re.compile(r"<[^>]*>")


def _blocked_spans(text: str) -> list[tuple[int, int]]:
    """Úseky, do kterých odkaz vložit nesmíme: existující <a>…</a> a samotné tagy."""
    spans = [m.span() for m in _RE_A_BLOCK.finditer(text)]
    spans.extend(m.span() for m in _RE_TAG.finditer(text))
    return spans


def _span_ok(
    text: str,
    start: int,
    end: int,
    blocked: list[tuple[int, int]],
    *,
    word_bounds: bool = True,
) -> bool:
    if start >= end:
        return False
    chunk = text[start:end]
    # Shoda nesmí obsahovat ani protínat existující odkaz (jinak vznikne vnořené <a>).
    if re.search(r"</?a\b", chunk, re.I):
        return False
    for b_start, b_end in blocked:
        if start < b_end and b_start < end:
            # Shoda smí obsahovat celé neodkazové tagy (term-tip span), ne do nich zasahovat.
            if not (start <= b_start and b_end <= end and not text.startswith("<a", b_start)):
                return False
    if not word_bounds:
        return True
    # Hranice slov: „zákon“ nesmí chytit uvnitř „Nezákonný“.
    if chunk[:1].isalnum() and start > 0 and text[start - 1].isalnum():
        return False
    if chunk[-1:].isalnum() and end < len(text) and text[end].isalnum():
        return False
    return True


def _first_ok(text: str, pattern: re.Pattern[str]) -> tuple[int, int] | None:
    blocked = _blocked_spans(text) if "<" in text else []
    for m in pattern.finditer(text):
        if _span_ok(text, m.start(), m.end(), blocked):
            return m.span()
    # Fráze useknutá uprostřed slova („Rakušan“ v „Rakušanův“): rozšířit na celé slovo.
    for m in pattern.finditer(text):
        start, end = m.span()
        if not _span_ok(text, start, end, blocked, word_bounds=False):
            continue
        while start > 0 and text[start - 1].isalnum() and text[start].isalnum():
            start -= 1
        while end < len(text) and text[end].isalnum() and text[end - 1].isalnum():
            end += 1
        if _span_ok(text, start, end, blocked):
            return start, end
    return None


def _find_phrase_relaxed_span(text: str, phrase: str) -> tuple[int, int] | None:
    """Fráze ve větě i s (ANO)/(Piráti) mezi slovy link_phrase."""
    words = phrase.split()
    if len(words) < 2:
        return None
    gap = _party_label_gap()

    def _word(w: str) -> str:
        # „Babiš,“ ve frázi vs. „Babiš (ANO),“ v textu: strana i před interpunkcí.
        m = re.match(r"^(.*?\w)([,.;:!?]+)$", w)
        core, punct = (m.group(1), m.group(2)) if m else (w, "")
        base = _word_in_html_pattern(core) if "<" in text else rf"\b{re.escape(core)}"
        return base + (gap + re.escape(punct) if punct else "")

    pat = gap.join(_word(w) for w in words)
    return _first_ok(text, re.compile(pat, re.I | re.S))


def _find_phrase_span(text: str, phrase: str) -> tuple[int, int] | None:
    if not text or not phrase:
        return None
    exact = _first_ok(text, re.compile(re.escape(phrase)))
    if exact:
        return exact
    loose = _first_ok(text, re.compile(re.escape(phrase), re.I))
    if loose:
        return loose
    return _find_phrase_relaxed_span(text, phrase)


def _find_phrase_relaxed(text: str, phrase: str) -> str | None:
    span = _find_phrase_relaxed_span(text, phrase)
    return text[span[0] : span[1]] if span else None


def _phrase_variants(phrase: str) -> list[str]:
    """Text článku má čísla už slovy („sto třicet devět pro“), fráze z facts číslicemi."""
    out = [phrase]
    if re.search(r"\d", phrase):
        from svejk.cislo_slovy import nahrad_cisla_v_textu

        converted = nahrad_cisla_v_textu(phrase)
        if converted != phrase:
            out.append(converted)
    return out


def _locate_phrase(text: str, phrase: str) -> tuple[int, int] | None:
    for variant in _phrase_variants(phrase):
        span = _find_phrase_span(text, variant)
        if span:
            return span
    return None


def _find_phrase_in_text(text: str, phrase: str) -> str | None:
    """Vrátí přesnou podmnožinu textu odpovídající frázi (mimo existující odkazy)."""
    span = _locate_phrase(text, phrase)
    return text[span[0] : span[1]] if span else None


def _word_in_html_pattern(word: str) -> str:
    w = re.escape(word)
    return (
        rf"(?:{w}|"
        rf'<span class="term-tip"[^>]*>{w}'
        rf'(?:<span[^>]*>.*?</span>)*</span>)'
    )


def _find_phrase_in_html(text: str, phrase: str) -> str | None:
    words = phrase.split()
    if len(words) < 2:
        return None
    pat = r"\s*".join(_word_in_html_pattern(w) for w in words)
    m = re.search(pat, text, re.I | re.S)
    return m.group(0) if m else None


def inject_steno_link(text: str, phrase: str, href: str) -> str:
    if not text or not phrase or not href:
        return text
    span = _locate_phrase(text, phrase)
    if not span:
        return text
    start, end = span
    external = href.startswith("http://") or href.startswith("https://")
    attrs = ' class="steno-link" href="{href}"'
    if external:
        attrs += ' target="_blank" rel="noopener"'
    repl = f"<a{attrs.format(href=href)}>{text[start:end]}</a>"
    return text[:start] + repl + text[end:]


def inject_steno_links(text: str, links: list[tuple[str, str]]) -> str:
    out = text
    used: set[str] = set()
    for phrase, href in sorted(links, key=lambda x: -len(x[0])):
        if phrase in used:
            continue
        new_out = inject_steno_link(out, phrase, href)
        if new_out != out:
            out = new_out
            used.add(phrase)
    return out


def build_item_steno_links(
    passages: list[StenoPassage],
    item: Any,
    page_href: str,
) -> None:
    """Vloží odkazy do lead / mean / kuriozita přímo v textu článku."""
    used_phrases: set[str] = set()
    ordered = sorted(
        passages,
        key=lambda p: (-len(p.link_phrase or ""), p.link_phrase is None),
    )
    # citace_text obaluje card-citace — odkaz řeší citace_href, ne inline fráze
    all_fields = tuple(f for f in ARTICLE_PROSE_FIELDS if f != "lead_tail")
    for p in ordered:
        href = passage_href(p, page_href)
        if p.link_phrase:
            fields = [
                f
                for f in all_fields
                if _find_phrase_in_text((getattr(item, f, None) or ""), p.link_phrase)
            ]
            if not fields:
                fields = list(all_fields)
        else:
            fields = list(all_fields)
        placed = False
        for field in fields:
            text = (getattr(item, field, None) or "").strip()
            if not text or placed:
                continue
            if p.link_phrase:
                phrase = _find_phrase_in_text(text, p.link_phrase)
            else:
                phrase = link_phrase_for_passage(p, text)
            if not phrase or phrase in used_phrases:
                continue
            new_text = inject_steno_link(text, phrase, href)
            if new_text != text:
                setattr(item, field, new_text)
                used_phrases.add(phrase)
                placed = True
                break


def _all_passages(blocks: list[StenoTopicBlock]) -> list[StenoPassage]:
    out: list[StenoPassage] = []
    for block in blocks:
        out.extend(block.passages)
    return out


def link_steno_phrases_in_text(
    text: str,
    passages: list[StenoPassage],
    page_href: str,
    *,
    used_phrases: set[str] | None = None,
) -> str:
    """Vloží steno odkazy do libovolného textu vydání (lead, dnesni_ucet…)."""
    if not (text or "").strip() or not passages:
        return text
    used = used_phrases if used_phrases is not None else set()
    out = text
    ordered = sorted(
        passages,
        key=lambda p: (-len(p.link_phrase or ""), p.link_phrase is None),
    )
    for p in ordered:
        if not p.link_phrase:
            continue
        phrase = _find_phrase_in_text(out, p.link_phrase)
        if not phrase or phrase in used:
            continue
        new_out = inject_steno_link(out, phrase, passage_href(p, page_href))
        if new_out != out:
            out = new_out
            used.add(phrase)
    return out


def apply_steno_links_to_content(
    content: Any,
    paths: SchuzePaths,
    *,
    obdobi: int | None = None,
    link_mode: str = "file",
    base_path: str = "",
) -> str | None:
    """Doplní odkazy z článku na stenoprotokol; vrátí href stránky se zdroji."""
    if not has_steno_sources(paths, content.datum):
        return None
    ob = obdobi if obdobi is not None else paths.obdobi
    page_href = steno_sources_href(
        ob,
        paths.schuze,
        content.datum,
        link_mode=link_mode,
        base_path=base_path,
    )
    blocks = collect_steno_sources(paths, content.datum)
    used_phrases: set[str] = set()
    for item in content.items:
        item_passages = passages_for_slug(blocks, item.slug)
        if item_passages:
            resolve_item_citace_href(item, item_passages, page_href)
            resolve_item_citace_href(item, item_passages, page_href, prefix="citace2")
            resolve_item_citace_href(item, item_passages, page_href, prefix="citace3")
            resolve_item_citace_href(item, item_passages, page_href, prefix="citace4")
            build_item_steno_links(item_passages, item, page_href)
            for field in tuple(f for f in ARTICLE_PROSE_FIELDS if f != "lead_tail"):
                raw = getattr(item, field, None) or ""
                for m in re.finditer(r'class="steno-link"[^>]*>(.*?)</a>', raw, re.I | re.S):
                    used_phrases.add(re.sub(r"<[^>]+>", "", m.group(1)))
    all_passages = _all_passages(blocks)
    if all_passages and (getattr(content, "dnesni_ucet", None) or "").strip():
        content.dnesni_ucet = link_steno_phrases_in_text(
            content.dnesni_ucet,
            all_passages,
            page_href,
            used_phrases=used_phrases,
        )
    for field in ("zaver_body",):
        raw = (getattr(content, field, None) or "").strip()
        if raw and all_passages:
            linked = link_steno_phrases_in_text(
                raw,
                all_passages,
                page_href,
                used_phrases=used_phrases,
            )
            setattr(content, field, linked)
            key = (getattr(content, "zaver_key", None) or "").strip()
            if key:
                content.zaver = f"{key} {linked}"
    listy = getattr(content, "snemovni_listy", None)
    if listy and all_passages:
        for section in listy.get("sections") or []:
            section["paragraphs"] = [
                link_steno_phrases_in_text(
                    p,
                    all_passages,
                    page_href,
                    used_phrases=used_phrases,
                )
                for p in (section.get("paragraphs") or [])
            ]
    return page_href


def passages_for_slug(blocks: list[StenoTopicBlock], slug: str) -> list[StenoPassage]:
    for block in blocks:
        if block.slug == slug:
            return block.passages
    return []
