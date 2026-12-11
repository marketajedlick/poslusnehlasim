"""Index zmínek slovníčkových pojmů ve vydáních (build-time)."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

from svejk.build.day_content import build_den_content, datum_design
from svejk.build.glossary_markup import strip_glossary_markup
from svejk.build.nav import _den_z_index, _edition_headline, edition_pages_href
from svejk.build.publish import list_site_editions
from svejk.glossary import slovnicek_entries, slovnicek_term_slug
from svejk.paths import SchuzePaths


@dataclass(frozen=True)
class SlovnicekMention:
    href: str
    date_label: str
    headline: str
    excerpt: str


def _edition_plain_text(edition) -> str:
    paths = SchuzePaths.create(edition.obdobi, edition.schuze)
    d = edition.datum_unl
    from datetime import datetime

    day = datetime.strptime(d, "%d.%m.%Y")
    day_path = paths.facts_by_day / f"{day.strftime('%Y-%m-%d')}.json"
    if not day_path.is_file():
        return ""
    content = build_den_content(day_path, paths, link_mode="pages")
    chunks: list[str] = [content.dnesni_ucet, content.zaver]
    for item in content.items:
        chunks.extend([item.nadpis, item.lead, item.mean, item.pointa_sbalit or "", item.pointa or "", item.pointa_tail or ""])
    return _plain(strip_glossary_markup(" ".join(c for c in chunks if c)))


_HTML_TAG = re.compile(r"<[^>]+>")


def _word_stem(word: str, *, max_suffix: int = 4) -> str:
    """Kmen slova pro hledání skloňovaných tvarů (návrh → návrzích, Senát → Senátu).

    Zkratky (EET, NKÚ) a krátká slova se hledají přesně. Jinak se usekne konec
    a povolí krátká koncovka; čeština mění hlavně konce slov.
    """
    if len(word) < 4 or word.isupper() or not word.isalpha():
        return re.escape(word)
    cut = 1 if len(word) <= 5 else 2
    return re.escape(word[:-cut]) + rf"\w{{0,{max_suffix}}}"


def _mention_pattern(term: str) -> re.Pattern[str]:
    """Vzor pro zmínku pojmu ve vydání včetně skloňovaných tvarů."""
    words = term.split()
    # jednoslovné pojmy s kratší koncovkou, ať „schodek“ nenajde „schodiště“
    max_suffix = 3 if len(words) == 1 else 4
    body = r"\s+".join(_word_stem(w, max_suffix=max_suffix) for w in words)
    return re.compile(rf"(?<![\w]){body}(?![\w])", re.IGNORECASE)


def _plain(text: str) -> str:
    """Čistý text bez zbylých HTML odkazů (steno, hlasování) a entit — pro úryvky."""
    return html.unescape(_HTML_TAG.sub("", text))


def _excerpt(text: str, start: int, end: int, *, radius: int = 70) -> str:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    snippet = " ".join(text[left:right].split())
    if left > 0:
        snippet = "… " + snippet
    if right < len(text):
        snippet = snippet + " …"
    return snippet


@dataclass(frozen=True)
class SlovnicekMentionsData:
    """Zmínky pojmů ve vydáních: posledních N na pojem + celkový počet vydání."""

    index: dict[str, tuple[SlovnicekMention, ...]]
    counts: dict[str, int]


def build_slovnicek_mentions_data(
    obdobi: int,
    *,
    base_path: str = "",
    limit_per_term: int = 8,
) -> SlovnicekMentionsData:
    """Pro každou stránku pojmu najde až `limit_per_term` nejnovějších vydání a spočítá všechna.

    Pojmy sdílející stránku (alias → kanonický slug, např. EET) se hledají společně.
    """
    patterns: dict[str, list[re.Pattern[str]]] = {}
    for term, _ in slovnicek_entries():
        patterns.setdefault(slovnicek_term_slug(term), []).append(_mention_pattern(term))
    index: dict[str, list[SlovnicekMention]] = {slug: [] for slug in patterns}
    seen_hrefs: dict[str, set[str]] = {slug: set() for slug in patterns}
    for edition in reversed(list_site_editions(obdobi)):
        text = _edition_plain_text(edition)
        if not text:
            continue
        paths = SchuzePaths.create(edition.obdobi, edition.schuze)
        date_label = datum_design(edition.datum_unl, _den_z_index(paths, edition.datum_unl))
        headline = _edition_headline(edition) or date_label
        href = edition_pages_href(
            edition.obdobi, edition.schuze, edition.datum_unl, base_path
        )
        for slug, pats in patterns.items():
            if href in seen_hrefs[slug]:
                continue
            m = next((hit for pat in pats if (hit := pat.search(text))), None)
            if not m:
                continue
            seen_hrefs[slug].add(href)
            if len(index[slug]) >= limit_per_term:
                continue
            index[slug].append(
                SlovnicekMention(
                    href=href,
                    date_label=date_label,
                    headline=headline,
                    excerpt=_excerpt(text, m.start(), m.end()),
                )
            )
    return SlovnicekMentionsData(
        index={slug: tuple(rows) for slug, rows in index.items()},
        counts={slug: len(hrefs) for slug, hrefs in seen_hrefs.items()},
    )


def build_slovnicek_mentions_index(
    obdobi: int,
    *,
    base_path: str = "",
    limit_per_term: int = 8,
) -> dict[str, tuple[SlovnicekMention, ...]]:
    """Pro každý pojem ze SLOVNIČEK najde až `limit_per_term` nejnovějších vydání."""
    return build_slovnicek_mentions_data(
        obdobi, base_path=base_path, limit_per_term=limit_per_term
    ).index


def term_mentions(
    term: str,
    index: dict[str, tuple[SlovnicekMention, ...]],
) -> tuple[SlovnicekMention, ...]:
    return index.get(slovnicek_term_slug(term), ())
