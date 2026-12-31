"""Stahování stenozáznamů přímo z webu PSP (eknih), když Hlídač ještě nemá import."""

from __future__ import annotations

import html
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Iterator

from psp.hlidac import HlidacClient, StenoRecord


def _search_words(text: str) -> list[str]:
    """Slova textu bez interpunkce a uvozovek, malými písmeny."""
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text or "").lower())


_USER_AGENT = "poslusnehlasim/1.0"
_CHARSET = "windows-1250"

_MONTHS = {
    "ledna": 1,
    "února": 2,
    "unora": 2,
    "března": 3,
    "brezna": 3,
    "dubna": 4,
    "května": 5,
    "kvetna": 5,
    "června": 6,
    "cervna": 6,
    "července": 7,
    "cervence": 7,
    "srpna": 8,
    "září": 9,
    "zari": 9,
    "října": 10,
    "rijna": 10,
    "listopadu": 11,
    "prosince": 12,
}

_SPEAKER_PREFIXES = (
    "Předsedající ",
    "Predsedajici ",
    "Předseda PSP ",
    "Predseda PSP ",
    "Předseda vlády ČR ",
    "Místopředseda PSP ",
    "Mistopredseda PSP ",
    "Místopředsedkyně PSP ",
    "Předsedkyně PSP ",
    "Poslanec ",
    "Poslankyně ",
    "Poslankyne ",
    "Ministr ",
    "Ministryně ",
    "Ministryne ",
)

_PAGE_FOOTER_MARKERS = (
    "<!-- sy -->",
    '<div class="document-nav no-print">',
    "Související",
    "<!--/ Body",
    '<div id="footer"',
)

_ANCHOR_START = re.compile(
    r'<p[^>]*>\s*<b>\s*<a[^>]*\bid="(r\d+)"[^>]*>([^<]*)</a>\s*</b>\s*:\s*',
    re.I,
)

_DATE_RE = re.compile(
    r"(\d{1,2})\.\s*(?:&nbsp;|\s)*([A-Za-zÁČĎÉĚÍŇÓŘŠŤÚŮÝŽáčďéěíňóřšťúůýž]+)\s*(?:&nbsp;|\s)*(\d{4})"
)

_INDEX_TOKEN_RE = re.compile(
    r'<b>\s*(\d+\.\s*.*?)\s*</b>|<a\s+href="(s\d+\.htm)#(r\d+)"',
    re.I | re.S,
)


@dataclass
class _ParsedSpeech:
    anchor: str
    speaker_label: str
    text: str
    page_url: str
    datum: str | None


class _NextLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.next_href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        d = {k: v for k, v in attrs if k and v is not None}
        href = d.get("href") or ""
        if d.get("class") == "next" and href.endswith((".htm", ".html")):
            self.next_href = href


class PspStenoFetcher:
    """Stahuje stenozáznamy z eknih.psp.cz ve formátu kompatibilním s Hlídačem."""

    def __init__(self, rate_limit_s: float = 0.25):
        self.rate_limit_s = rate_limit_s
        self._last_request = 0.0

    @staticmethod
    def schuze_base_url(obdobi: int, schuze: int) -> str:
        return f"https://www.psp.cz/eknih/{obdobi}ps/stenprot/{schuze:03d}schuz/"

    @staticmethod
    def first_steno_page(schuze: int) -> str:
        return f"s{schuze:03d}001.htm"

    @staticmethod
    def first_index_page(schuze: int) -> str:
        return f"{schuze}-1.html"

    def _wait(self) -> None:
        elapsed = time.monotonic() - self._last_request
        if elapsed < self.rate_limit_s:
            time.sleep(self.rate_limit_s - elapsed)
        self._last_request = time.monotonic()

    def fetch_html(self, url: str) -> str:
        last_err: Exception | None = None
        for _attempt in range(3):
            self._wait()
            req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    raw = resp.read()
                return raw.decode(_CHARSET, errors="replace")
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return ""
                raise
            except urllib.error.URLError as e:
                last_err = e
        assert last_err is not None
        raise last_err

    def _resolve_url(self, base: str, href: str) -> str:
        if href.startswith("http"):
            return href
        return base.rstrip("/") + "/" + href.lstrip("/")

    def _walk_pages(
        self,
        base: str,
        first_href: str,
        *,
        next_suffix: str | None = None,
    ) -> Iterator[tuple[str, str]]:
        url = self._resolve_url(base, first_href)
        seen: set[str] = set()
        while url and url not in seen:
            seen.add(url)
            html_text = self.fetch_html(url)
            if not html_text:
                break
            yield url, html_text
            parser = _NextLinkParser()
            parser.feed(html_text)
            if not parser.next_href:
                break
            if next_suffix and not parser.next_href.endswith(next_suffix):
                break
            url = self._resolve_url(base, parser.next_href)

    @staticmethod
    def _html_to_text(fragment: str) -> str:
        cut = len(fragment)
        for marker in (
            "<!-- sy -->",
            "<script",
            "tippy(",
            # Jen odkaz v navigaci, ne slovo v projevu („Minulý týden…“ uřízlo text).
            ">Minulý<",
            "Nahoru Další",
            '<div class="document-nav no-print">',
        ):
            idx = fragment.find(marker)
            if idx != -1:
                cut = min(cut, idx)
        fragment = fragment[:cut]
        s = re.sub(r"<script[^>]*>.*?</script>", "", fragment, flags=re.I | re.S)
        s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
        s = re.sub(r"</p>\s*<p[^>]*>", "\n", s, flags=re.I)
        s = re.sub(r"<[^>]+>", "", s)
        s = html.unescape(s)
        s = s.replace("\xa0", " ").replace("\u2060", "")
        s = re.sub(r"[ \t]+", " ", s)
        s = re.sub(r"\n{3,}", "\n\n", s)
        return s.strip()

    @staticmethod
    def _parse_date(html_text: str) -> str | None:
        for pattern in (
            r'class="date"[^>]*>.*?(\d{1,2}\.\s*\w+\s*\d{4})',
            r"Pondělí[^<]*(\d{1,2}\.\s*\w+\s*\d{4})",
            r"(\d{1,2})\.\s*(?:&nbsp;|\s)*(\w+)\s*(?:&nbsp;|\s)*(\d{4})",
        ):
            m = re.search(pattern, html_text, re.I | re.S)
            if not m:
                continue
            if m.lastindex == 1:
                inner = re.sub(r"<[^>]+>", "", m.group(1))
                inner = html.unescape(inner.replace("&nbsp;", " "))
                dm = _DATE_RE.search(inner)
                if dm:
                    return PspStenoFetcher._iso_date(dm.group(1), dm.group(2), dm.group(3))
            else:
                return PspStenoFetcher._iso_date(m.group(1), m.group(2), m.group(3))
        return None

    @staticmethod
    def _iso_date(day_s: str, month_s: str, year_s: str) -> str | None:
        month = _MONTHS.get(month_s.lower().strip())
        if not month:
            return None
        return f"{int(year_s):04d}-{month:02d}-{int(day_s):02d}T00:00:00+01:00"

    @staticmethod
    def _cele_jmeno(speaker_label: str) -> str:
        label = html.unescape(speaker_label).strip()
        if " ČR " in label:
            return label.split(" ČR ")[-1].strip()
        for prefix in _SPEAKER_PREFIXES:
            if label.startswith(prefix):
                return label[len(prefix) :].strip()
        if "," in label:
            tail = label.split(",")[-1].strip()
            if tail.lower().startswith("ministr "):
                tail = tail[8:].strip()
                if " ČR " in tail:
                    return tail.split(" ČR ")[-1].strip()
                return tail
            return tail
        return label

    @staticmethod
    def _page_content_end(html_text: str, after: int = 0) -> int:
        end = len(html_text)
        for marker in _PAGE_FOOTER_MARKERS:
            idx = html_text.find(marker, after)
            if idx != -1:
                end = min(end, idx)
        first_links = html_text.find('<p class="links', after)
        if first_links != -1:
            second_links = html_text.find('<p class="links', first_links + 1)
            if second_links != -1:
                end = min(end, second_links)
        return end

    @staticmethod
    def _pocet_slov(text: str) -> int:
        return len(re.findall(r"\S+", text))

    def _parse_tema_map(self, obdobi: int, schuze: int) -> dict[tuple[str, str], str]:
        base = self.schuze_base_url(obdobi, schuze)
        tema_map: dict[tuple[str, str], str] = {}
        current_tema = "Zahájení schůze"
        for _, html_text in self._walk_pages(
            base, self.first_index_page(schuze), next_suffix=".html"
        ):
            for m in _INDEX_TOKEN_RE.finditer(html_text):
                if m.group(1):
                    bod = self._html_to_text(m.group(1))
                    bod = re.sub(r"^\d+\.\s*", "", bod).strip()
                    if bod:
                        current_tema = bod
                elif m.group(2):
                    tema_map[(m.group(2).lower(), m.group(3).lower())] = current_tema
        return tema_map

    def _parse_speeches(self, page_url: str, html_text: str, datum: str | None) -> list[_ParsedSpeech]:
        matches = list(_ANCHOR_START.finditer(html_text))
        if not matches:
            return []
        page_end = self._page_content_end(html_text, after=matches[0].start())
        speeches: list[_ParsedSpeech] = []
        for i, m in enumerate(matches):
            start = m.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else page_end
            block = html_text[start:end]
            first_p_end = block.find("</p>")
            if first_p_end == -1:
                body_html = block[m.end() - start :]
            else:
                body_html = block[m.end() - start : first_p_end] + block[first_p_end + 4 :]
            text = self._html_to_text(body_html)
            speeches.append(
                _ParsedSpeech(
                    anchor=m.group(1).lower(),
                    speaker_label=m.group(2),
                    text=text,
                    page_url=page_url,
                    datum=datum,
                )
            )
        return speeches

    def _tema_for(
        self,
        tema_map: dict[tuple[str, str], str],
        page_file: str,
        anchor: str,
        speaker_label: str,
        last_tema: str,
    ) -> str:
        key = (page_file.lower(), anchor.lower())
        if key in tema_map:
            return tema_map[key]
        if speaker_label.startswith(("Předsedající ", "Predsedajici ")):
            return last_tema or "Zahájení schůze"
        return last_tema or "Zahájení schůze"

    def iter_steno(
        self,
        obdobi: int,
        schuze: int,
        *,
        start: int = 1,
        max_records: int | None = None,
    ) -> Iterator[StenoRecord]:
        tema_map = self._parse_tema_map(obdobi, schuze)
        poradi = 0
        emitted = 0
        pending: dict | None = None
        last_tema = "Zahájení schůze"
        current_datum: str | None = None

        base = self.schuze_base_url(obdobi, schuze)
        for page_url, html_text in self._walk_pages(base, self.first_steno_page(schuze)):
            page_datum = self._parse_date(html_text)
            if page_datum:
                current_datum = page_datum
            page_file = page_url.rsplit("/", 1)[-1]

            # Projev přetékající ze předchozí stránky („(pokračuje Jan Jakob) …“) je
            # před první kotvou; dřív se zahodil (1,7k–17k znaků na stránku).
            continuation = self._page_continuation(html_text)
            if continuation and pending is not None:
                pending["text"] = f"{pending['text']}\n{continuation}".strip()
                pending["pocet_slov"] = self._pocet_slov(pending["text"])

            for speech in self._parse_speeches(page_url, html_text, current_datum):
                poradi += 1
                if poradi < start:
                    last_tema = self._tema_for(
                        tema_map, page_file, speech.anchor, speech.speaker_label, last_tema
                    )
                    continue
                tema = self._tema_for(
                    tema_map, page_file, speech.anchor, speech.speaker_label, last_tema
                )
                last_tema = tema
                record_url = f"{speech.page_url}#{speech.anchor}"
                if pending is not None:
                    yield StenoRecord(**pending)
                    emitted += 1
                    if max_records is not None and emitted >= max_records:
                        return
                pending = dict(
                    id=HlidacClient.steno_id(obdobi, schuze, poradi),
                    poradi=poradi,
                    obdobi=obdobi,
                    schuze=schuze,
                    datum=speech.datum,
                    cele_jmeno=self._cele_jmeno(speech.speaker_label),
                    tema=tema,
                    text=speech.text,
                    pocet_slov=self._pocet_slov(speech.text),
                    url=record_url,
                    cislo_hlasovani=None,
                )
        if pending is not None and (max_records is None or emitted < max_records):
            yield StenoRecord(**pending)

    @staticmethod
    def _norm_search(text: str) -> str:
        s = unicodedata.normalize("NFKC", text or "")
        # PSP dává k pomlčkám neviditelné word joinery (U+2060); citace je nemá.
        s = s.replace("\u2060", "")
        s = re.sub(r"\s+", " ", s).strip().lower()
        return s

    def _page_continuation(self, html_text: str) -> str:
        """Text na začátku stránky před první kotvou projevu (pokračování z minulé stránky)."""
        first = _ANCHOR_START.search(html_text)
        if not first:
            # Celá stránka je pokračováním jednoho dlouhého projevu (bez nové kotvy).
            text = self._page_plain_text(html_text)
            return text if "(pokračuje" in text[:300].lower() else ""
        start = self._body_start(html_text)
        if start >= first.start():
            return ""
        text = self._html_to_text(html_text[start : first.start()])
        # Jen skutečné pokračování projevu, ne „(Jednání zahájeno v 9.00 hodin.)“ nového dne.
        if "(pokračuje" not in text[:300].lower():
            return ""
        return text

    def _body_start(self, html_text: str) -> int:
        """Začátek projevu, až za horní navigací (ta obsahuje slovo Minulý a _html_to_text by text uřízl)."""
        for marker in ("<!-- ex -->", "<!-- sttm -->", "<!-- Body"):
            idx = html_text.find(marker)
            if idx != -1:
                return idx
        return 0

    def _page_plain_text(self, html_text: str) -> str:
        start = self._body_start(html_text)
        end = self._page_content_end(html_text, after=start)
        if end <= start:
            return ""
        return self._html_to_text(html_text[start:end])

    @staticmethod
    def _citace_in_text(haystack: str, needle: str) -> bool:
        """Je citace v textu? Porovnává slova, ne interpunkci.

        Citace z Hlídače se od textu PSP liší čárkou, pomlčkou nebo uvozovkami
        („neudělím.“ × „neudělím, ale“). Krátký začátek citace (např. „vážené
        kolegyně, vážení“) ale nestačí: našel by se o pár stránek dřív.
        """
        if not haystack or not needle:
            return False
        if needle in haystack:
            return True
        words = _search_words(needle)
        if not words:
            return False
        text = f" {' '.join(_search_words(haystack))} "
        if f" {' '.join(words)} " in text:
            return True
        # Citace se vynechávkou: každá delší část musí na stránce být.
        parts = [_search_words(p) for p in re.split(r"…|\.\.\.", needle)]
        parts = [p for p in parts if len(p) >= 3]
        if len(parts) > 1 and all(f" {' '.join(p)} " in text for p in parts):
            return True
        # Drobně upravená citace: většina čtveřic slov sedí.
        if len(words) >= 6:
            grams = [f" {' '.join(words[i : i + 4])} " for i in range(len(words) - 3)]
            if sum(g in text for g in grams) / len(grams) >= 0.7:
                return True
        # Citace s jiným koncem: shoda aspoň prvních 10 slov.
        if len(words) >= 10 and f" {' '.join(words[:10])} " in text:
            return True
        # Citace přes konec stránky: text končí jejím začátkem (aspoň 5 slov).
        for k in range(len(words) - 1, 4, -1):
            if text.endswith(f" {' '.join(words[:k])} "):
                return True
        return False

    def _anchor_for_citace_in_page(
        self,
        html_text: str,
        citace: str,
        *,
        default: str = "",
    ) -> str:
        """Vrátí kotvu rN na stránce PSP, v jejíž řeči je citace."""
        matches = list(_ANCHOR_START.finditer(html_text))
        needle = self._norm_search(citace)
        if not needle:
            return default
        if not matches:
            page = self._norm_search(self._page_plain_text(html_text))
            if self._citace_in_text(page, needle):
                return ""
            return default
        preamble = self._norm_search(
            self._html_to_text(html_text[self._body_start(html_text) : matches[0].start()])
        )
        if self._citace_in_text(preamble, needle):
            return ""
        page_end = self._page_content_end(html_text, after=matches[0].start())
        for i, m in enumerate(matches):
            start = m.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else page_end
            section_text = self._norm_search(self._html_to_text(html_text[start:end]))
            if self._citace_in_text(section_text, needle):
                return m.group(1)
        return default

    def list_steno_page_urls(self, obdobi: int, schuze: int) -> list[str]:
        base = self.schuze_base_url(obdobi, schuze)
        return [url for url, _ in self._walk_pages(base, self.first_steno_page(schuze))]

    def extend_steno_page_urls(self, obdobi: int, schuze: int, known: list[str]) -> list[str]:
        """Doplní seznam stránek o nové (běžící schůze): projde jen od poslední známé dál."""
        if not known:
            return self.list_steno_page_urls(obdobi, schuze)
        base = self.schuze_base_url(obdobi, schuze)
        out = list(known)
        for url, _ in self._walk_pages(base, known[-1]):
            if url not in out:
                out.append(url)
        return out

    def find_speech_url(self, page_url: str, speaker: str) -> str:
        """Najde kotvu řečníka na dané stránce PSP."""
        if not page_url or not speaker:
            return page_url
        html_text = self.fetch_html(page_url)
        if not html_text:
            return page_url
        surname = speaker.split()[-1].lower()
        for speech in self._parse_speeches(page_url, html_text, None):
            name = self._cele_jmeno(speech.speaker_label)
            if name == speaker or name.split()[-1].lower() == surname:
                return f"{speech.page_url}#{speech.anchor}"
        return page_url

    def resolve_url_for_citace(
        self,
        obdobi: int,
        schuze: int,
        speaker: str,
        citace: str,
        *,
        fallback_url: str = "",
        page_urls: list[str] | None = None,
        page_text_cache: dict[str, str] | None = None,
    ) -> str:
        """Vrátí URL stránky PSP, kde je citace; na úvodní stránce projevu přidá kotvu."""
        if not fallback_url:
            return fallback_url
        start_page = fallback_url.split("#", 1)[0]
        base = self.find_speech_url(start_page, speaker) if speaker else fallback_url
        if not citace.strip():
            return base

        if "#" in base:
            start_page, anchor = base.split("#", 1)
        else:
            start_page, anchor = base, ""

        pages = page_urls or self.list_steno_page_urls(obdobi, schuze)
        try:
            start_idx = pages.index(start_page)
        except ValueError:
            return base

        cache = page_text_cache if page_text_cache is not None else {}
        html_cache: dict[str, str] = {}
        needle = self._norm_search(citace)
        if not needle:
            return base

        def _page_html(url: str) -> str:
            if url not in html_cache:
                html_cache[url] = self.fetch_html(url)
            return html_cache[url]

        def _page_text(url: str) -> str:
            if url not in cache:
                html_text = _page_html(url)
                cache[url] = self._norm_search(self._page_plain_text(html_text)) if html_text else ""
            return cache[url]

        def _match(page_url: str) -> bool:
            return self._citace_in_text(_page_text(page_url), needle)

        for page_url in pages[start_idx : start_idx + 12]:
            if not _match(page_url):
                continue
            html_text = _page_html(page_url)
            default_anchor = anchor if page_url == start_page else ""
            page_anchor = self._anchor_for_citace_in_page(
                html_text,
                citace,
                default=default_anchor,
            )
            if page_anchor:
                return f"{page_url}#{page_anchor}"
            page_text = self._page_plain_text(html_text) if html_text else ""
            return self._url_with_text_fragment(page_url, citace, page_text=page_text)
        return base

    @staticmethod
    def _page_span_for_citace(page_text: str, citace: str, *, max_words: int = 12) -> str:
        """Úsek textu PSP, který odpovídá začátku citace, v přesném znění stránky.

        Prohlížeč hledá #:~:text= doslova, takže čárka navíc nebo jiná pomlčka
        v citaci by zvýraznění rozbila. Vezme prvních až 12 slov citace, která
        na stránce jdou po sobě (aspoň 4), a vrátí je i s interpunkcí PSP.
        """
        words = _search_words(citace)
        if len(words) < 4 or not page_text:
            return ""
        flat = unicodedata.normalize("NFKC", page_text)
        tokens = list(re.finditer(r"\w+", flat))
        low = [t.group(0).lower() for t in tokens]
        for start in range(0, max(1, len(words) - 3)):
            want = words[start : start + max_words]
            for n in range(len(want), 3, -1):
                seq = want[:n]
                for i in range(len(low) - n + 1):
                    if low[i : i + n] == seq:
                        span = flat[tokens[i].start() : tokens[i + n - 1].end()]
                        return re.sub(r"\s+", " ", span)
        return ""

    @staticmethod
    def _url_with_text_fragment(url: str, citace: str, *, page_text: str = "") -> str:
        """Stránka bez kotvy rN: prohlížeč sjedí na větu. Starší prohlížeč otevře aspoň tu stránku."""
        snippet = PspStenoFetcher._page_span_for_citace(page_text, citace)
        if snippet:
            return f"{url}#:~:text={urllib.parse.quote(snippet)}"
        snippet = re.sub(r"\s+", " ", citace or "").strip().strip("„“\"")
        if len(snippet) > 80:
            snippet = snippet[:80].rsplit(" ", 1)[0]
        if len(snippet) < 8:
            return url
        return f"{url}#:~:text={urllib.parse.quote(snippet)}"
