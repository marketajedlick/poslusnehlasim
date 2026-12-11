"""SEO: robots.txt, sitemap.xml, llms.txt, meta popisky."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from xml.etree.ElementTree import Element, SubElement, tostring

from svejk.build.nav import (
    Edition,
    archiv_pages_href,
    edition_pages_href,
    o_webu_pages_href,
    pivo_pages_href,
    podminky_pages_href,
    podpora_pages_href,
    recnici_pages_href,
    slovnicek_pages_href,
    zakony_pages_href,
    jak_vznika_zakon_pages_href,
    slovnicek_term_pages_href,
    soukromi_pages_href,
    smlouvy_pages_href,
    steno_sources_pages_href,
    vyznamenani_pages_href,
)
from svejk.build.urls import datum_unl_to_iso
from svejk.build.mezin_smlouvy import has_smlouvy
from svejk.build.recnici import has_recnici
from svejk.build.steno_sources import has_steno_sources
from svejk.strings import load_strings
from svejk.build.vyznamenani_neprosli import (
    VyznamenaniKind,
    load_vyznamenani,
    page_meta,
    vyznamenani_datum_label,
)
from svejk.paths import SchuzePaths
from svejk.glossary import slovnicek_pages, slovnicek_term_slug

_VYZNAMENANI_KINDS: tuple[VyznamenaniKind, ...] = ("neprosli", "prosli", "zvoleni")

_STATIC_PAGES: tuple[tuple[str, str], ...] = (
    ("O webu", "o-webu"),
    ("Archiv vydání", "archiv"),
    ("Švejkův slovníček", "slovnicek"),
    ("Zákony", "zakony"),
    ("Kup Švejkovi pivo", "pivo"),
    ("Podmínky odběru", "podminky"),
    ("Podpořte projekt", "podpora"),
    ("Ochrana údajů", "soukromi"),
)

_STATIC_HREF_FN = {
    "o-webu": o_webu_pages_href,
    "archiv": archiv_pages_href,
    "slovnicek": slovnicek_pages_href,
    "zakony": zakony_pages_href,
    "pivo": pivo_pages_href,
    "podminky": podminky_pages_href,
    "podpora": podpora_pages_href,
    "soukromi": soukromi_pages_href,
}

_AI_BOTS = (
    "GPTBot",
    "ChatGPT-User",
    "OAI-SearchBot",
    "ClaudeBot",
    "anthropic-ai",
    "Google-Extended",
    "PerplexityBot",
    "Applebot-Extended",
    "cohere-ai",
)


SITE_NAME = "Poslušně hlásím"
SITE_DOMAIN = "poslusnehlasim.cz"
SITE_TAGLINE = "Deník sněmovny"
SITE_TITLE_TAGLINE = "denní zpravodaj z Poslanecké sněmovny"
# Bing Site Scan: <title> nad 70 znaků hlásí jako „Title too long“.
TITLE_MAX_LEN = 70
# Bing Site Scan: meta description pod 150 znaků je „too short“, nad 160 se ořízne.
META_DESCRIPTION_MIN_LEN = 150
META_DESCRIPTION_MAX_LEN = 160
SITE_META_DESCRIPTION = (
    "Satirický deník z Poslanecké sněmovny. Každý jednací den srozumitelně: "
    "o čem poslanci hlasovali, co zaznělo v rozpravě a co to znamená. "
    "Bez stenoprotokolové mlhy."
)
ORGANIZATION_DESCRIPTION = (
    "Satirický denní zpravodaj z jednání Poslanecké sněmovny Parlamentu ČR. "
    "Srozumitelné shrnutí rozprav a hlasování za každý jednací den."
)
WEBSITE_SCHEMA_NAME = f"{SITE_NAME}, deník Poslanecké sněmovny"
# IndexNow (Bing, Seznam, Yandex…): klíč je veřejný, leží na webu jako /{klíč}.txt.
# Odesílá scripts/indexnow.py po deployi (pages.yml).
INDEXNOW_KEY = "0a540c2f0b8a2f2dfbb179773b2f25c4"


def site_meta_description() -> str:
    return SITE_META_DESCRIPTION


def site_brand_line() -> str:
    return f"{SITE_NAME} · {SITE_DOMAIN} · {SITE_TAGLINE}"


def meta_description(text: str, *, max_len: int = 155) -> str:
    one = " ".join(text.split())
    if len(one) <= max_len:
        return one
    cut = one[: max_len - 1].rsplit(" ", 1)[0]
    return cut + "…"


def steno_meta_description(datum_short: str, topic_titles: list[str], *, max_len: int = 155) -> str:
    """Meta description steno stránky: datum + témata, aby se stránky navzájem lišily."""
    titles = [t.strip() for t in topic_titles if t and t.strip()]
    base = f"Doslovné citace ze Sněmovny k vydání {datum_short}"
    if not titles:
        return meta_description(base + ".", max_len=max_len)
    return meta_description(f"{base}: {'; '.join(titles)}.", max_len=max_len)


def publisher_logo_url(site_url: str, base_path: str = "") -> str:
    base = site_url.rstrip("/")
    prefix = f"{base_path.rstrip('/')}/static" if base_path else "/static"
    if not prefix.startswith("/"):
        prefix = "/" + prefix
    return f"{base}{prefix}/apple-touch-icon.png"


PRAGUE_TZ = ZoneInfo("Europe/Prague")


def edition_published_iso(date_unl: str) -> str:
    """Půlnoc jednacího dne v Praze se správným posunem (+01:00 v zimě, +02:00 v létě)."""
    day = datetime.strptime(date_unl, "%d.%m.%Y")
    return day.replace(tzinfo=PRAGUE_TZ).isoformat()


def _utc_iso(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    try:
        when = datetime.fromisoformat(raw)
    except ValueError:
        return None  # např. "backfill"
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def edition_modified_iso(paths: SchuzePaths, date_unl: str) -> str | None:
    """Čas vydání z edition.json, jinak `frozen_at` snapshotu — nezávisí na mtime po checkoutu."""
    from svejk.build.io import read_json
    from svejk.edition.state import edition_json_path, published_snapshot_dir

    doc_path = edition_json_path(paths, datum_unl_to_iso(date_unl))
    if doc_path.is_file():
        when = _utc_iso(read_json(doc_path).get("published_at"))
        if when:
            return when
    meta_path = (
        published_snapshot_dir(f"{paths.obdobi}/{paths.schuze}/{date_unl}") / "meta.json"
    )
    if meta_path.is_file():
        return _utc_iso(read_json(meta_path).get("frozen_at"))
    return None


def _edition_date_label(datum_unl: str, den: str = "") -> str:
    if datum_unl and "." in datum_unl:
        d, m, y = datum_unl.split(".", 2)
        core = f"{int(d)}. {int(m)}. {y}"
    else:
        core = datum_unl
    if den:
        return f"{den.capitalize()} {core}"
    return core


def _edition_date_label_short(datum_unl: str) -> str:
    """Datum do <title> bez dne v týdnu (úspora znaků pro klíčová slova)."""
    if datum_unl and "." in datum_unl:
        d, m, y = datum_unl.split(".", 2)
        return f"{int(d)}. {int(m)}. {y}"
    return datum_unl


def _dnesni_ucet_headline(dnesni_ucet: str) -> str:
    """První věta z dnešního účtu, záloha, když chybí nadpis článku."""
    raw = " ".join((dnesni_ucet or "").split())
    if not raw:
        return ""
    first = raw.split(". ", 1)[0].strip()
    return first if first.endswith(".") else f"{first.rstrip('.')}"


def article_headline(
    *,
    dnesni_ucet: str,
    meta_description: str = "",
    nadpis_vydani: str = "",
    first_item_nadpis: str = "",
    edition_title: str = "",
    max_len: int = 110,
) -> str:
    """Téma dne pro <title> a schema.org, nadpis článku, ne meta description."""
    _ = meta_description
    if nadpis_vydani.strip():
        return _truncate_text(nadpis_vydani.strip(), max_len=max_len)
    if first_item_nadpis.strip():
        return _truncate_text(first_item_nadpis.strip(), max_len=max_len)
    from_account = _dnesni_ucet_headline(dnesni_ucet)
    if from_account:
        return _truncate_text(from_account, max_len=max_len)
    return _truncate_text(edition_title, max_len=max_len)


def edition_meta_description(
    *,
    dnesni_ucet: str,
    nadpis_vydani: str = "",
    first_item_nadpis: str = "",
    datum_unl: str = "",
    proslo: int = 0,
    zamitnuto: int = 0,
    max_len: int = META_DESCRIPTION_MAX_LEN,
) -> str:
    """Unikátní meta popis pro Google: perex dne + kontext sněmovny a datum."""
    import re

    from svejk.build.glossary_markup import strip_glossary_markup

    def _strip_html(text: str) -> str:
        return re.sub(r"<[^>]+>", "", strip_glossary_markup(text)).strip()

    perex = article_headline(
        dnesni_ucet=_strip_html(dnesni_ucet),
        nadpis_vydani=_strip_html(nadpis_vydani),
        first_item_nadpis=_strip_html(first_item_nadpis),
        max_len=120,
    )
    if not perex:
        return SITE_META_DESCRIPTION
    perex_clean = perex.rstrip(".")
    date_label = _edition_date_label_short(datum_unl) if datum_unl else ""
    if date_label:
        tail = f"Denní přehled z Poslanecké sněmovny, {date_label}."
    else:
        tail = "Denní přehled z Poslanecké sněmovny."
    raw = f"{perex_clean}. {tail}"
    # Krátký nadpis dne (Bing: popis pod ~70 znaků je „too short“) → doplnit
    # větami z hlášení dne, dokud se vejdou celé.
    ucet = " ".join(_strip_html(dnesni_ucet).split())
    perex_z_nadpisu = bool(nadpis_vydani.strip() or first_item_nadpis.strip())
    if len(raw) < 110 and ucet and perex_z_nadpisu:
        body = f"{perex_clean}."
        for veta in re.split(r"(?<=[.!?])\s+", ucet):
            veta = veta.strip()
            if not veta or veta.rstrip(".") == perex_clean:
                continue
            if len(f"{body} {veta} {tail}") > max_len:
                break
            body = f"{body} {veta}"
        if body == f"{perex_clean}.":
            # ani jedna celá věta se s datem nevešla → hlášení bez data, zkrátí se
            raw = f"{perex_clean}. {ucet}"
        else:
            raw = f"{body} {tail}"
    if len(raw) < META_DESCRIPTION_MIN_LEN:
        raw = _pad_edition_description(raw, hlasovalo=bool(proslo or zamitnuto), max_len=max_len)
    return meta_description(raw, max_len=max_len)


def _pad_edition_description(text: str, *, hlasovalo: bool, max_len: int) -> str:
    """Doplní krátký popis obecnými větami o vydání, aby se blížil `max_len`.

    Vybere tu kombinaci (v pevném pořadí), která je nejdelší a pořád se vejde.
    """
    from itertools import combinations

    extras = (
        "O čem se hlasovalo a co zaznělo v rozpravě."
        if hlasovalo
        else "Co zaznělo v rozpravě a co to znamená.",
        "Bez stenoprotokolové mlhy.",
        "Se Švejkovým komentářem.",
        "Srozumitelně.",
        "Lidsky.",
    )
    best = text
    for k in range(1, len(extras) + 1):
        for combo in combinations(extras, k):
            cand = " ".join((text, *combo))
            if len(best) < len(cand) <= max_len:
                best = cand
    return best


def homepage_page_title(**_kwargs: object) -> str:
    """Stabilní <title> pro úvodní stránku, bez denního tématu ani data."""
    return f"{SITE_NAME}, {SITE_TITLE_TAGLINE}"


def homepage_og_title() -> str:
    """Fallback og:title bez kontextu vydání (statické stránky)."""
    return f"{SITE_NAME}, {SITE_TITLE_TAGLINE}"


def homepage_share_og_title(
    *,
    dnesni_ucet: str,
    nadpis_vydani: str = "",
    first_item_nadpis: str = "",
    datum_unl: str,
    den: str = "",
    max_len: int = 120,
) -> str:
    """og:title pro homepage — sdílení ukazuje aktuální vydání, ne brand <title>."""
    return edition_page_title(
        dnesni_ucet=dnesni_ucet,
        nadpis_vydani=nadpis_vydani,
        first_item_nadpis=first_item_nadpis,
        datum_unl=datum_unl,
        den=den,
        max_len=max_len,
    )


def edition_page_title(
    *,
    dnesni_ucet: str,
    meta_description: str = "",
    nadpis_vydani: str = "",
    first_item_nadpis: str = "",
    datum_unl: str,
    den: str = "",
    datum_design: str = "",
    max_len: int = 90,
) -> str:
    """<title> pro vydání: téma · Sněmovna datum | značka.

    Téma jde dopředu: lidé hledají podle obsahu (zákon, kauza), ne podle data.
    Když se téma se značkou nevejde do `max_len`, značka odpadne dřív než
    zkracování tématu (vyhledávač název webu ukazuje stejně zvlášť).
    """
    _ = meta_description, den, datum_design
    date_label = _edition_date_label_short(datum_unl) if datum_unl else ""
    suffix = f" | {SITE_NAME}"
    date_part = f" · Sněmovna {date_label}" if date_label else ""

    def _headline(budget: int) -> str:
        return article_headline(
            dnesni_ucet=dnesni_ucet,
            nadpis_vydani=nadpis_vydani,
            first_item_nadpis=first_item_nadpis,
            edition_title=datum_design,
            max_len=max(12, budget),
        )

    headline = _headline(10_000)  # bez zkracování
    if not headline.strip():
        core = f"Sněmovna {date_label}{suffix}" if date_label else f"Sněmovna{suffix}"
        return _truncate_text(core, max_len=max_len)
    title = f"{headline}{date_part}{suffix}"
    if len(title) <= max_len:
        return title
    title = f"{_headline(max_len - len(date_part))}{date_part}"
    return title if len(title) <= max_len else _truncate_text(title, max_len=max_len)


def page_title_with_brand(core: str, *, sep: str = " | ", max_len: int = TITLE_MAX_LEN) -> str:
    """`core{sep}značka`; když je to přes `max_len`, značka odpadne a core se zkrátí."""
    core = " ".join(core.split())
    title = f"{core}{sep}{SITE_NAME}"
    if len(title) <= max_len:
        return title
    return _truncate_text(core, max_len=max_len)


def _truncate_text(text: str, *, max_len: int) -> str:
    one = " ".join(text.split())
    if len(one) <= max_len:
        return one
    cut = one[: max_len - 1].rsplit(" ", 1)[0]
    return cut + "…"


def _publisher_block(
    *,
    site_url: str,
    site_name: str = SITE_NAME,
    logo_url: str,
    org_id: str | None = None,
) -> dict:
    block: dict = {
        "@type": ["Organization", "NewsMediaOrganization"],
        "name": site_name,
        "alternateName": SITE_DOMAIN,
        "url": site_url.rstrip("/") + "/",
        "logo": {
            "@type": "ImageObject",
            "url": logo_url,
            "width": 200,
            "height": 280,
        },
    }
    if org_id:
        block["@id"] = org_id
    return block


def _org_id(site_url: str) -> str:
    return site_url.rstrip("/") + "/#org"


def article_json_ld(
    *,
    headline: str,
    description: str,
    url: str,
    date_unl: str,
    site_url: str,
    site_name: str = "Poslušně hlásím",
    image_url: str | None = None,
    logo_url: str | None = None,
    date_modified: str | None = None,
    edition_title: str = "",
    article_body: str = "",
    parts: list[dict[str, str | int]] | None = None,
    base_path: str = "",
) -> dict:
    published = edition_published_iso(date_unl)
    modified = date_modified or published
    org_id = _org_id(site_url)
    logo = logo_url or publisher_logo_url(site_url, base_path)
    article_image = image_url or logo
    data: dict = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "@id": url,
        "mainEntityOfPage": url,
        "headline": headline,
        "description": description,
        "url": url,
        "datePublished": published,
        "dateModified": modified,
        "inLanguage": "cs",
        "isAccessibleForFree": True,
        "articleSection": "Poslanecká sněmovna",
        "author": {"@type": "Organization", "@id": org_id},
        "publisher": {"@id": org_id},
        "image": [article_image],
        "about": [
            {
                "@type": "Thing",
                "name": "Poslanecká sněmovna Parlamentu České republiky",
            }
        ],
        "isPartOf": {
            "@type": "WebSite",
            "name": WEBSITE_SCHEMA_NAME,
            "url": site_url.rstrip("/") + "/",
        },
    }
    if edition_title and edition_title != headline:
        data["alternativeHeadline"] = edition_title
    if article_body:
        data["articleBody"] = article_body
    if parts:
        data["hasPart"] = []
        for part in parts:
            entry: dict[str, str | int] = {
                "@type": "NewsArticle",
                "headline": part["headline"],
                "articleBody": part["body"],
                "position": part["position"],
            }
            part_url = part.get("url")
            if part_url:
                entry["@id"] = part_url
                entry["url"] = part_url
            data["hasPart"].append(entry)
    return data


_WEBSITE_DESCRIPTION = SITE_META_DESCRIPTION


def website_json_ld(
    *,
    site_url: str,
    site_name: str = SITE_NAME,
    description: str = _WEBSITE_DESCRIPTION,
    logo_url: str | None = None,
    base_path: str = "",
) -> dict:
    """WebSite + Organization pro homepage."""
    base = site_url.rstrip("/")
    logo = logo_url or publisher_logo_url(site_url, base_path)
    org_id = f"{base}/#org"
    website_id = f"{base}/#website"
    organization = _publisher_block(
        site_url=site_url,
        site_name=site_name,
        logo_url=logo,
        org_id=org_id,
    )
    organization["description"] = ORGANIZATION_DESCRIPTION
    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": f"{base}/",
        "name": WEBSITE_SCHEMA_NAME,
        "alternateName": SITE_DOMAIN,
        "description": description,
        "inLanguage": "cs",
        "publisher": {"@id": org_id},
    }
    return {
        "@context": "https://schema.org",
        "@graph": [organization, website],
    }


def faq_json_ld(
    *,
    url: str,
    entries: list[tuple[str, str]],
) -> dict:
    """FAQPage schema pro slovníček."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "@id": url,
        "url": url,
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": answer,
                },
            }
            for question, answer in entries
        ],
    }


def _iso_from_unl(datum: str) -> str | None:
    try:
        return datetime.strptime(datum, "%d.%m.%Y").strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        return None


def zakon_json_ld(
    zakon: dict,
    *,
    url: str,
    site_url: str,
    base_path: str = "",
    description: str = "",
) -> dict:
    """Article o zákonu + Legislation (návrh zákona) + mluvčí citací."""
    base = site_url.rstrip("/")
    org_id = _org_id(site_url)
    logo = publisher_logo_url(site_url, base_path)
    modified = _iso_from_unl(zakon.get("aktualizovano", ""))
    published = _iso_from_unl(zakon.get("publikovano", "")) or modified
    legislation_id = f"{url}#zakon"
    legislation: dict = {
        "@type": "Legislation",
        "@id": legislation_id,
        "name": zakon.get("nazev_oficialni") or zakon.get("nazev", ""),
        "alternateName": [
            n for n in (zakon.get("nazev"), zakon.get("nazev_kratky")) if n
        ],
        "legislationJurisdiction": {"@type": "Country", "name": "Česká republika"},
        "legislationType": zakon.get("typ_predpisu", "návrh zákona"),
        "inLanguage": "cs",
    }
    if zakon.get("tisk"):
        legislation["legislationIdentifier"] = f"sněmovní tisk {zakon['tisk']}"
    if zakon.get("psp_href"):
        legislation["sameAs"] = zakon["psp_href"]
        legislation["url"] = zakon["psp_href"]
    if zakon.get("meni_predpisy"):
        legislation["legislationChanges"] = [
            {"@type": "Legislation", "name": n} for n in zakon["meni_predpisy"]
        ]
    if zakon.get("stav"):
        legislation["description"] = zakon["stav"]

    speakers: dict[str, dict] = {}
    for side in ("vlada", "opozice"):
        for c in (zakon.get(side) or {}).get("citace") or []:
            name = c.get("jmeno")
            if not name or name in speakers:
                continue
            person: dict = {"@type": "Person", "name": name}
            if c.get("strana"):
                person["affiliation"] = {"@type": "PoliticalParty", "name": c["strana"]}
            if c.get("funkce"):
                person["jobTitle"] = c["funkce"]
            speakers[name] = person

    article: dict = {
        "@type": "Article",
        "@id": f"{url}#clanek",
        "mainEntityOfPage": url,
        "url": url,
        "headline": zakon.get("nazev", ""),
        "description": description or zakon.get("perex", ""),
        "inLanguage": "cs",
        "isAccessibleForFree": True,
        "articleSection": "Zákony",
        "author": {"@type": "Organization", "@id": org_id},
        "publisher": _publisher_block(site_url=site_url, logo_url=logo, org_id=org_id),
        "image": [logo],
        "about": [
            {"@id": legislation_id},
            *({"@type": "Organization", "name": n} for n in zakon.get("about_org") or []),
            {"@type": "GovernmentOrganization", "name": "Poslanecká sněmovna Parlamentu České republiky"},
        ],
        "mentions": list(speakers.values()),
        "isPartOf": {"@type": "WebSite", "name": WEBSITE_SCHEMA_NAME, "url": f"{base}/"},
    }
    if zakon.get("klicova_slova"):
        article["keywords"] = ", ".join(zakon["klicova_slova"])
    if published:
        article["datePublished"] = published
    if modified:
        article["dateModified"] = modified
    graph: list[dict] = [article, legislation]
    if zakon.get("faq"):
        graph.append(
            {
                "@type": "FAQPage",
                "@id": f"{url}#otazky",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q["otazka"],
                        "acceptedAnswer": {"@type": "Answer", "text": q["odpoved"]},
                    }
                    for q in zakon["faq"]
                ],
            }
        )
    return {"@context": "https://schema.org", "@graph": graph}


def zakony_index_json_ld(zakony: list[dict], *, url: str, site_url: str, name: str, description: str) -> dict:
    base = site_url.rstrip("/")
    return {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": url,
        "url": url,
        "name": name,
        "description": description,
        "inLanguage": "cs",
        "isPartOf": {"@type": "WebSite", "name": WEBSITE_SCHEMA_NAME, "url": f"{base}/"},
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i,
                    "url": f"{base}{z['href']}",
                    "name": z.get("nazev", ""),
                }
                for i, z in enumerate(zakony, 1)
            ],
        },
    }


def _ucfirst(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def slovnicek_term_page_title(term: str, *, custom: str = "") -> str:
    """<title> stránky pojmu podle toho, jak lidé hledají („X význam“, „co to je X“)."""
    core = custom.strip() or f"{_ucfirst(term)}: co to je a co znamená"
    return page_title_with_brand(core)


def slovnicek_term_meta_description(
    *,
    term: str,
    answer: str,
    custom: str = "",
    max_len: int = 160,
) -> str:
    """Meta description pojmu: vlastní text (SLOVNICEK_META), jinak definice + háček."""
    if custom.strip():
        return _truncate_text(custom, max_len=max_len)
    hook = " A kdy to naposledy řešila Sněmovna."
    base = _truncate_text(answer, max_len=max_len - len(hook))
    if base.endswith("…"):
        return base
    return base + hook


def defined_term_json_ld(
    *,
    url: str,
    term: str,
    description: str,
    glossary_url: str,
) -> dict:
    return {
        "@type": "DefinedTerm",
        "@id": url,
        "name": term,
        "description": description,
        "inDefinedTermSet": {
            "@type": "DefinedTermSet",
            "name": "Švejkův slovníček",
            "url": glossary_url,
        },
    }


def slovnicek_term_json_ld(
    *,
    url: str,
    term: str,
    answer: str,
    glossary_url: str,
    sections: tuple[tuple[str, str], ...] = (),
) -> dict:
    """DefinedTerm + FAQ (definice a případné rozšiřující otázky) pro stránku pojmu."""
    question = f"Co je {term}?"
    extra = [
        {
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a},
        }
        for q, a in sections
    ]
    return {
        "@context": "https://schema.org",
        "@graph": [
            defined_term_json_ld(
                url=url,
                term=term,
                description=answer,
                glossary_url=glossary_url,
            ),
            {
                "@type": "FAQPage",
                "@id": f"{url}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": answer,
                        },
                    }
                ]
                + extra,
            },
        ],
    }


@dataclass(frozen=True)
class BreadcrumbCrumb:
    label: str
    href: str = ""


def _home_href(base_path: str) -> str:
    base = base_path.rstrip("/")
    return f"{base}/" if base else "/"


def _breadcrumb_abs_url(site_url: str, href: str) -> str:
    if href.startswith("http"):
        return href
    site = site_url.rstrip("/")
    path = href if href.startswith("/") else f"/{href}"
    return f"{site}{path}"


def breadcrumb_json_ld(
    *,
    site_url: str,
    crumbs: tuple[BreadcrumbCrumb, ...],
) -> dict:
    """BreadcrumbList schema.org — poslední položka bez `item` = aktuální stránka."""
    elements: list[dict[str, str | int]] = []
    for i, crumb in enumerate(crumbs, 1):
        item: dict[str, str | int] = {
            "@type": "ListItem",
            "position": i,
            "name": crumb.label,
        }
        if crumb.href:
            item["item"] = _breadcrumb_abs_url(site_url, crumb.href)
        elements.append(item)
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }


def breadcrumb_page_ctx(
    *,
    site_url: str,
    items: tuple[tuple[str, str | None], ...],
) -> dict:
    """Kontext pro šablonu: `breadcrumbs`, `breadcrumb_json_ld`. href None = aktuální stránka."""
    crumbs = tuple(
        BreadcrumbCrumb(label=label, href=href or "")
        for label, href in items
    )
    if len(crumbs) < 2:
        return {"breadcrumbs": (), "breadcrumb_json_ld": None}
    return {
        "breadcrumbs": crumbs,
        "breadcrumb_json_ld": breadcrumb_json_ld(site_url=site_url, crumbs=crumbs),
    }


def breadcrumbs_ctx_archiv(*, site_url: str, base_path: str = "") -> dict:
    arch = load_strings()["archive"]["title"]
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (arch, None),
        ),
    )


def breadcrumbs_ctx_edition(
    *,
    site_url: str,
    base_path: str = "",
    datum_unl: str,
    is_homepage: bool = False,
) -> dict:
    if is_homepage:
        return {"breadcrumbs": (), "breadcrumb_json_ld": None}
    arch = load_strings()["nav"]["archive"]
    date_label = _edition_date_label_short(datum_unl)
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (arch, archiv_pages_href(base_path)),
            (date_label, None),
        ),
    )


def breadcrumbs_ctx_edition_subpage(
    *,
    site_url: str,
    base_path: str = "",
    obdobi: int,
    schuze: int,
    datum_unl: str,
    subpage_label: str,
    edition_href: str | None = None,
) -> dict:
    arch = load_strings()["nav"]["archive"]
    date_label = _edition_date_label_short(datum_unl)
    if edition_href is None:
        edition_href = edition_pages_href(obdobi, schuze, datum_unl, base_path)
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (arch, archiv_pages_href(base_path)),
            (date_label, edition_href),
            (subpage_label, None),
        ),
    )


def breadcrumbs_ctx_static(
    *,
    site_url: str,
    base_path: str = "",
    label: str,
) -> dict:
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (label, None),
        ),
    )


def breadcrumbs_ctx_slovnicek(*, site_url: str, base_path: str = "") -> dict:
    gloss = load_strings()["glossary_page"]["heading"]
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (gloss, None),
        ),
    )


def breadcrumbs_ctx_slovnicek_term(
    *,
    site_url: str,
    base_path: str = "",
    term_label: str,
) -> dict:
    gloss = load_strings()["glossary_page"]["heading"]
    return breadcrumb_page_ctx(
        site_url=site_url,
        items=(
            (SITE_NAME, _home_href(base_path)),
            (gloss, slovnicek_pages_href(base_path)),
            (term_label, None),
        ),
    )


def _static_page_links(
    *,
    site_url: str,
    base_path: str = "",
) -> list[tuple[str, str]]:
    base = site_url.rstrip("/")
    return [
        (label, f"{base}{_STATIC_HREF_FN[key](base_path)}")
        for label, key in _STATIC_PAGES
    ]


def _iter_vyznamenani_editions(
    editions: list[Edition],
) -> list[tuple[Edition, VyznamenaniKind]]:
    found: list[tuple[Edition, VyznamenaniKind]] = []
    for edition in editions:
        paths = SchuzePaths.create(edition.obdobi, edition.schuze)
        for kind in _VYZNAMENANI_KINDS:
            if load_vyznamenani(paths, edition.datum_unl, kind):
                found.append((edition, kind))
    return found


def write_security_txt(
    out_dir: Path,
    *,
    site_url: str,
    contact_email: str = "svejk@poslusnehlasim.cz",
    expires: datetime | None = None,
) -> Path:
    """RFC 9116 security.txt v .well-known/."""
    base = site_url.rstrip("/")
    exp = expires or datetime.now(timezone.utc).replace(
        year=datetime.now(timezone.utc).year + 1
    )
    lines = [
        f"Contact: mailto:{contact_email}",
        "Preferred-Languages: cs",
        f"Canonical: {base}/.well-known/security.txt",
        f"Expires: {exp.strftime('%Y-%m-%dT%H:%M:%SZ')}",
    ]
    path = out_dir / ".well-known" / "security.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_robots_txt(out_dir: Path, *, site_url: str) -> Path:
    """robots.txt pro export. Vyžaduje vypnutý Cloudflare Managed robots.txt (viz infra/cloudflare/README.md)."""
    base = site_url.rstrip("/")
    lines = [
        "# poslusnehlasim.cz — export-pages. Cloudflare Managed robots.txt musí být vypnutý,",
        "# jinak edge předřadí Disallow pro AI boty nad Allow níže (viz infra/cloudflare/README.md §8).",
        "",
    ]
    for bot in _AI_BOTS:
        lines.extend([f"User-agent: {bot}", "Allow: /", ""])
    lines.extend([
        "User-agent: *",
        "Content-Signal: search=yes,ai-train=no",
        "Allow: /",
        "",
        f"Sitemap: {base}/sitemap.xml",
        f"# LLM index: {base}/llms.txt",
    ])
    path = out_dir / "robots.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def edition_subpage_hrefs(
    edition: Edition,
    *,
    base_path: str = "",
) -> list[str]:
    """Indexovatelné podstránky vydání (steno, smlouvy, tabulky)."""
    paths = SchuzePaths.create(edition.obdobi, edition.schuze)
    datum = edition.datum_unl
    ob, sch = edition.obdobi, edition.schuze
    out: list[str] = []
    if has_steno_sources(paths, datum):
        out.append(steno_sources_pages_href(ob, sch, datum, base_path))
    if has_smlouvy(paths, datum):
        out.append(smlouvy_pages_href(ob, sch, datum, base_path))
    if has_recnici(paths, datum):
        out.append(recnici_pages_href(ob, sch, datum, base_path))
    for kind in _VYZNAMENANI_KINDS:
        if load_vyznamenani(paths, datum, kind):
            out.append(vyznamenani_pages_href(ob, sch, datum, kind, base_path))
    return out


def _zakon_lastmod(zakon: dict, fallback: datetime) -> datetime:
    try:
        return datetime.strptime(zakon.get("aktualizovano", ""), "%d.%m.%Y")
    except ValueError:
        return fallback


def write_sitemap_xml(
    out_dir: Path,
    editions: list[Edition],
    *,
    site_url: str,
    base_path: str = "",
) -> Path:
    base = site_url.rstrip("/")
    urlset = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")

    def add_url(loc: str, lastmod: datetime) -> None:
        url = SubElement(urlset, "url")
        SubElement(url, "loc").text = loc
        # Naivní `when` je kalendářní den vydání — astimezone() by ho vyložil
        # v pásmu stroje (v Praze by vyšel o den dřív než v CI).
        if lastmod.tzinfo is not None:
            lastmod = lastmod.astimezone(PRAGUE_TZ)
        SubElement(url, "lastmod").text = lastmod.strftime("%Y-%m-%d")

    add_url(f"{base}/", editions[-1].when if editions else datetime.now(timezone.utc))
    if editions:
        last = editions[-1].when
        add_url(f"{base}{archiv_pages_href(base_path)}", last)
        add_url(f"{base}{o_webu_pages_href(base_path)}", last)
        add_url(f"{base}{slovnicek_pages_href(base_path)}", last)
        for term, _ in slovnicek_pages():
            slug = slovnicek_term_slug(term)
            add_url(f"{base}{slovnicek_term_pages_href(slug, base_path)}", last)
        add_url(f"{base}{pivo_pages_href(base_path)}", last)
        from svejk.build.zakony import list_zakony

        zakony = list_zakony(base_path)
        if zakony:
            add_url(f"{base}{zakony_pages_href(base_path)}", last)
            add_url(f"{base}{jak_vznika_zakon_pages_href(base_path)}", last)
        for z in zakony:
            add_url(f"{base}{z['href']}", _zakon_lastmod(z, last))
        add_url(f"{base}{podminky_pages_href(base_path)}", last)
        add_url(f"{base}{podpora_pages_href(base_path)}", last)
        add_url(f"{base}{soukromi_pages_href(base_path)}", last)

    # Den se dvěma schůzemi: kanonické vydání je /vydani/DATUM/, druhé /vydani/DATUM/sN/
    # (vlastní canonical), obě i s podstránkami.
    seen_hrefs: set[str] = set()
    for edition in editions:
        href = edition_pages_href(
            edition.obdobi, edition.schuze, edition.datum_unl, base_path
        )
        if href in seen_hrefs:
            continue
        seen_hrefs.add(href)
        add_url(f"{base}{href}", edition.when)
        for sub_href in edition_subpage_hrefs(edition, base_path=base_path):
            add_url(f"{base}{sub_href}", edition.when)

    xml = b'<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(urlset, encoding="utf-8")
    path = out_dir / "sitemap.xml"
    path.write_bytes(xml)
    return path


def write_llms_txt(
    out_dir: Path,
    editions: list[Edition],
    *,
    site_url: str,
    base_path: str = "",
    obdobi: int = 2025,
) -> tuple[Path, Path]:
    """llms.txt a llms-full.txt pro AI crawlery (ChatGPT, Claude, …)."""
    base = site_url.rstrip("/")
    latest = editions[-1]
    latest_href = edition_pages_href(
        latest.obdobi, latest.schuze, latest.datum_unl, base_path
    )

    archiv_href = f"{base}{archiv_pages_href(base_path)}"
    slovnicek_href = f"{base}{slovnicek_pages_href(base_path)}"
    other_links = "\n".join(
        f"- [{label}]({href})"
        for label, href in _static_page_links(site_url=site_url, base_path=base_path)
        if href not in (archiv_href, slovnicek_href, f"{base}{zakony_pages_href(base_path)}")
    )
    from svejk.build.zakony import list_zakony

    zakony = list_zakony(base_path)
    zakony_links = "".join(
        f"  - [{z.get('nazev', '')}]({base}{z['href']}): {z.get('stav') or z.get('perex', '')}\n"
        for z in zakony
    )
    llms = f"""# {SITE_NAME}

> {SITE_META_DESCRIPTION}

{SITE_NAME} ({SITE_DOMAIN}) je satirický deník z Poslanecké sněmovny. Po každém jednacím dni vyjde stručné vydání: o čem se hlasovalo, co zaznělo v rozpravě a co to znamená v praxi. Satira stojí na faktech, citace jsou doslovné ze stenoprotokolů.

## Zdroj dat

Stenoprotokoly a výsledky hlasování z veřejných open dat Poslanecké sněmovny ([psp.cz](https://www.psp.cz)), doplněné o strukturovaná data z projektu [Hlídač státu](https://www.hlidacstatu.cz). Každé vydání odpovídá konkrétnímu jednacímu dni konkrétní schůze.

## Hlavní stránky

- [Úvod / nejnovější vydání]({base}/): aktuální deník
- [Nejnovější vydání ({latest.datum_unl})]({base}{latest_href}): poslední schůze
- [Archiv vydání]({archiv_href}): všechna vydání podle data
- [Švejkův slovníček]({slovnicek_href}): parlamentní pojmy lidsky
- [Zákony]({base}{zakony_pages_href(base_path)}): celá cesta vybraných zákonů Sněmovnou, hlasování a co k nim řekla vláda a opozice
- [Jak vzniká zákon]({base}{jak_vznika_zakon_pages_href(base_path)}): cesta zákona od návrhu přes tři čtení, Senát a prezidenta po účinnost
{zakony_links}- [RSS kanál nových vydání]({base}/feed.xml): odběr nových vydání
- [Mapa webu]({base}/sitemap.xml): všechna vydání
- [Podrobný index pro AI]({base}/llms-full.txt): seznam vydání s popisky

## Ostatní stránky

{other_links}

## Odběr

- E-mailový odběr nových vydání je na každé stránce dole (formulář „Poslušně odebírat“).

## Kontext

- Období: {obdobi}. volební období PS PČR
- Formát: statické HTML stránky, jedno vydání = jeden den jednání sněmovny
"""
    (out_dir / "llms.txt").write_text(llms, encoding="utf-8")

    from svejk.build.day_content import datum_design
    from svejk.timeline import den_v_tydnu
    from svejk.newsletter.feed import _edition_description

    full_lines = [
        "# Poslušně hlásím, index vydání",
        "",
        f"> Kompletní seznam vydání období {obdobi}. Zdroj: {base}",
        "",
        "## Ostatní stránky",
        "",
        f"- [Úvod / nejnovější vydání]({base}/)",
    ]
    for label, href in _static_page_links(site_url=site_url, base_path=base_path):
        full_lines.append(f"- [{label}]({href})")
    if zakony:
        full_lines.extend(["", "## Zákony", ""])
        for z in zakony:
            full_lines.append(f"- [{z.get('nazev', '')}]({base}{z['href']}): {z.get('perex', '')}")
            if z.get("stav"):
                full_lines.append(f"  - Stav ({z.get('aktualizovano_label', '')}): {z['stav']}")
            for f in z.get("faze") or []:
                bits = [f.get("nazev", ""), f.get("stav_label", "")]
                if f.get("datum"):
                    bits.append(f["datum"])
                line = f"  - {' · '.join(b for b in bits if b)}"
                if f.get("vysledek"):
                    line += f": {f['vysledek']}"
                full_lines.append(line)
            for side, label in (("vlada", "Vláda"), ("opozice", "Opozice")):
                sh = (z.get(side) or {}).get("shrnuti")
                if sh:
                    full_lines.append(f"  - {label}: {sh}")
    full_lines.extend(["", "## Vydání", ""])
    for edition in editions:
        href = edition_pages_href(
            edition.obdobi, edition.schuze, edition.datum_unl, base_path
        )
        den = den_v_tydnu(edition.datum_unl)
        title = datum_design(edition.datum_unl, den)
        desc = _edition_description(edition)
        line = f"- [{title}]({base}{href})"
        if desc:
            line += f": {desc}"
        full_lines.append(line)

    vyznamenani_entries = _iter_vyznamenani_editions(editions)
    if vyznamenani_entries:
        full_lines.extend(["", "## Tabulky hlasování", ""])
        for edition, kind in vyznamenani_entries:
            paths = SchuzePaths.create(edition.obdobi, edition.schuze)
            data = load_vyznamenani(paths, edition.datum_unl, kind)
            if not data:
                continue
            datum_label = vyznamenani_datum_label(edition.datum_unl)
            pocet = int(data.get("pocet") or len(data.get("radky") or []))
            meta = page_meta(kind, pocet=pocet, datum_label=datum_label)
            href = vyznamenani_pages_href(
                edition.obdobi, edition.schuze, edition.datum_unl, kind, base_path
            )
            title = datum_design(edition.datum_unl, den_v_tydnu(edition.datum_unl))
            line = f"- [{meta['title']} · {title}]({base}{href}): {meta['gloss']}"
            full_lines.append(line)

    steno_editions = [
        e for e in editions
        if has_steno_sources(SchuzePaths.create(e.obdobi, e.schuze), e.datum_unl)
    ]
    recnici_editions = [
        e for e in editions
        if has_recnici(SchuzePaths.create(e.obdobi, e.schuze), e.datum_unl)
    ]

    if steno_editions or recnici_editions:
        full_lines.extend(["", "## Stenozáznamy a řečníci", ""])
        for edition in steno_editions:
            href = steno_sources_pages_href(
                edition.obdobi, edition.schuze, edition.datum_unl, base_path
            )
            den = den_v_tydnu(edition.datum_unl)
            title = datum_design(edition.datum_unl, den)
            full_lines.append(f"- [Stenozáznam · {title}]({base}{href})")
        for edition in recnici_editions:
            href = recnici_pages_href(
                edition.obdobi, edition.schuze, edition.datum_unl, base_path
            )
            den = den_v_tydnu(edition.datum_unl)
            title = datum_design(edition.datum_unl, den)
            full_lines.append(f"- [Řečníci · {title}]({base}{href})")

    full_path = out_dir / "llms-full.txt"
    full_path.write_text("\n".join(full_lines) + "\n", encoding="utf-8")
    return out_dir / "llms.txt", full_path
