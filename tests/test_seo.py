from svejk.build.seo import (
    article_json_ld,
    breadcrumb_json_ld,
    breadcrumbs_ctx_archiv,
    breadcrumbs_ctx_edition,
    breadcrumbs_ctx_edition_subpage,
    breadcrumbs_ctx_slovnicek,
    breadcrumbs_ctx_slovnicek_term,
    edition_meta_description,
    edition_modified_iso,
    edition_page_title,
    edition_published_iso,
    faq_json_ld,
    homepage_og_title,
    homepage_page_title,
    slovnicek_term_json_ld,
    slovnicek_term_page_title,
    site_brand_line,
    site_meta_description,
    steno_meta_description,
    website_json_ld,
    write_llms_txt,
    write_robots_txt,
    write_sitemap_xml,
)
from svejk.build.seo import BreadcrumbCrumb, SITE_NAME, TITLE_MAX_LEN
from svejk.build.nav import Edition


def test_site_meta_description() -> None:
    assert site_meta_description() == (
        "Satirický deník z Poslanecké sněmovny. Každý jednací den srozumitelně: "
        "o čem poslanci hlasovali, co zaznělo v rozpravě a co to znamená. "
        "Bez stenoprotokolové mlhy."
    )
    assert (
        edition_meta_description(
            dnesni_ucet="Skóre dne 1:0. <span>ratifikací</span>",
            datum_unl="02.07.2026",
            proslo=1,
        )
        == "Skóre dne 1:0. Denní přehled z Poslanecké sněmovny, 2. 7. 2026. "
        "O čem se hlasovalo a co zaznělo v rozpravě. Bez stenoprotokolové mlhy. "
        "Se Švejkovým komentářem."
    )
    assert edition_meta_description(dnesni_ucet="") == site_meta_description()
    assert (
        edition_meta_description(
            dnesni_ucet=(
                'Hřib <span class="term-tip" role="term" aria-label="x">'
                '(Piráti)<span class="term-tip-bubble" role="tooltip">'
                'Česká pirátská strana.</span></span> dorazil.'
            ),
            datum_unl="08.07.2026",
        ).startswith(
            "Hřib (Piráti) dorazil. Denní přehled z Poslanecké sněmovny, 8. 7. 2026. "
        )
    )
    assert (
        edition_meta_description(
            dnesni_ucet="",
            first_item_nadpis="Titulek na počkání",
            datum_unl="02.07.2026",
        ).startswith(
            "Titulek na počkání. Denní přehled z Poslanecké sněmovny, 2. 7. 2026. "
        )
    )
    assert (
        edition_meta_description(
            dnesni_ucet="",
            nadpis_vydani="Svačina pro prezidenta",
            first_item_nadpis="Jiný první článek",
            datum_unl="30.06.2026",
        ).startswith(
            "Svačina pro prezidenta. Denní přehled z Poslanecké sněmovny, 30. 6. 2026. "
        )
    )
    for kw in (
        {"dnesni_ucet": "Krátce.", "datum_unl": "02.07.2026"},
        {"dnesni_ucet": "", "nadpis_vydani": "Svačina pro prezidenta", "datum_unl": "30.06.2026"},
    ):
        assert 150 <= len(edition_meta_description(**kw)) <= 160, kw
    assert site_brand_line() == (
        "Poslušně hlásím · poslusnehlasim.cz · Deník sněmovny"
    )


def test_homepage_website_json_ld() -> None:
    data = website_json_ld(site_url="https://poslusnehlasim.cz")
    assert data["@context"] == "https://schema.org"
    assert len(data["@graph"]) == 2
    org = data["@graph"][0]
    website = data["@graph"][1]
    assert org["@type"] == ["Organization", "NewsMediaOrganization"]
    assert org["@id"] == "https://poslusnehlasim.cz/#org"
    assert org["alternateName"] == "poslusnehlasim.cz"
    assert "Poslanecké sněmovny Parlamentu ČR" in org["description"]
    assert website["@type"] == "WebSite"
    assert website["name"] == "Poslušně hlásím, deník Poslanecké sněmovny"
    assert website["alternateName"] == "poslusnehlasim.cz"
    assert website["url"] == "https://poslusnehlasim.cz/"
    assert website["publisher"] == {"@id": "https://poslusnehlasim.cz/#org"}


def test_article_json_ld() -> None:
    data = article_json_ld(
        headline="Titulek na počkání",
        description="Perex dne.",
        url="https://poslusnehlasim.cz/vydani/2026-07-02/",
        date_unl="02.07.2026",
        site_url="https://poslusnehlasim.cz",
    )
    assert data["@type"] == "NewsArticle"
    assert data["author"] == {
        "@type": "Organization",
        "@id": "https://poslusnehlasim.cz/#org",
    }
    assert data["publisher"] == {"@id": "https://poslusnehlasim.cz/#org"}
    assert data["datePublished"] == "2026-07-02T00:00:00+02:00"
    assert data["about"][0]["name"] == (
        "Poslanecká sněmovna Parlamentu České republiky"
    )


def test_article_json_ld_has_part_urls() -> None:
    data = article_json_ld(
        headline="Titulek",
        description="Perex.",
        url="https://poslusnehlasim.cz/vydani/2026-07-02/",
        date_unl="02.07.2026",
        site_url="https://poslusnehlasim.cz",
        parts=[
            {
                "headline": "Bod A",
                "body": "Text A",
                "position": 1,
                "url": "https://poslusnehlasim.cz/vydani/2026-07-02/#novela-z-o-obalech",
            }
        ],
    )
    part = data["hasPart"][0]
    assert part["@id"] == "https://poslusnehlasim.cz/vydani/2026-07-02/#novela-z-o-obalech"
    assert part["url"] == part["@id"]


def test_homepage_page_title() -> None:
    assert homepage_page_title() == (
        "Poslušně hlásím, denní zpravodaj z Poslanecké sněmovny"
    )
    assert homepage_page_title(datum_unl="23.06.2026") == homepage_page_title()


def test_homepage_og_title() -> None:
    assert homepage_og_title() == (
        "Poslušně hlásím, denní zpravodaj z Poslanecké sněmovny"
    )


def test_edition_page_title() -> None:
    title = edition_page_title(
        dnesni_ucet="Hádka o média.",
        first_item_nadpis="Titulek na počkání",
        datum_unl="02.07.2026",
        den="čtvrtek",
    )
    assert title == "Titulek na počkání · Sněmovna 2. 7. 2026 | Poslušně hlásím"



def test_edition_page_title_drops_brand_before_truncating() -> None:
    title = edition_page_title(
        dnesni_ucet="",
        first_item_nadpis="Seniorům vrátí příspěvky na spoření",
        datum_unl="27.05.2026",
        max_len=TITLE_MAX_LEN,
    )
    assert title == "Seniorům vrátí příspěvky na spoření · Sněmovna 27. 5. 2026"


def test_edition_page_title_truncates_long_headline() -> None:
    title = edition_page_title(
        dnesni_ucet="",
        first_item_nadpis="Sněmovna se sešla ve dvě odpoledne a za osmnáct minut se zase rozešla domů",
        datum_unl="29.05.2026",
        max_len=TITLE_MAX_LEN,
    )
    assert len(title) <= TITLE_MAX_LEN
    assert title.endswith("… · Sněmovna 29. 5. 2026")

def test_homepage_share_og_title() -> None:
    from svejk.build.seo import homepage_share_og_title

    title = homepage_share_og_title(
        dnesni_ucet="Hádka o média.",
        first_item_nadpis="Fiktivní zpravodajství",
        datum_unl="23.06.2026",
        den="úterý",
    )
    assert title.startswith("Fiktivní zpravodajství")
    assert "· Sněmovna 23. 6. 2026" in title
    assert title.endswith("| Poslušně hlásím")


def test_faq_json_ld() -> None:
    data = faq_json_ld(
        url="https://poslusnehlasim.cz/slovnicek/",
        entries=[("Co je obstrukce?", "Zdržování jednání.")],
    )
    assert data["@type"] == "FAQPage"
    assert data["mainEntity"][0]["name"] == "Co je obstrukce?"
    assert data["mainEntity"][0]["acceptedAnswer"]["text"] == "Zdržování jednání."


def test_write_robots_txt(tmp_path) -> None:
    path = write_robots_txt(tmp_path, site_url="https://poslusnehlasim.cz")
    text = path.read_text(encoding="utf-8")
    assert "Sitemap: https://poslusnehlasim.cz/sitemap.xml" in text
    assert "Content-Signal: search=yes,ai-train=no" in text
    assert "User-agent: ClaudeBot\nAllow: /" in text
    assert "Disallow: /" not in text
    assert text.index("User-agent: GPTBot") < text.index("User-agent: *")
    for bot in (
        "GPTBot",
        "ChatGPT-User",
        "PerplexityBot",
        "ClaudeBot",
        "Google-Extended",
    ):
        assert f"User-agent: {bot}\nAllow: /" in text


def test_write_llms_txt(tmp_path) -> None:
    from datetime import datetime, timezone

    editions = [
        Edition(
            obdobi=2025,
            schuze=29,
            datum_unl="25.08.2026",
            when=datetime(2026, 8, 25, tzinfo=timezone.utc),
        )
    ]
    path, _full = write_llms_txt(
        tmp_path,
        editions,
        site_url="https://poslusnehlasim.cz",
    )
    text = path.read_text(encoding="utf-8")
    assert "# Poslušně hlásím" in text
    assert "## Zdroj dat" in text
    assert "psp.cz" in text
    assert "Hlídač státu" in text
    assert "https://poslusnehlasim.cz/vydani/" in text
    assert "https://poslusnehlasim.cz/slovnicek/" in text


def test_write_sitemap_includes_o_webu(tmp_path) -> None:
    from datetime import datetime, timezone

    editions = [
        Edition(
            obdobi=2025,
            schuze=24,
            datum_unl="26.06.2026",
            when=datetime(2026, 6, 26, tzinfo=timezone.utc),
        )
    ]
    path = write_sitemap_xml(
        tmp_path,
        editions,
        site_url="https://poslusnehlasim.cz",
    )
    xml = path.read_text(encoding="utf-8")
    assert "https://poslusnehlasim.cz/o-webu/" in xml
    assert "https://poslusnehlasim.cz/vydani/" in xml
    assert "https://poslusnehlasim.cz/slovnicek/" in xml
    assert "https://poslusnehlasim.cz/slovnicek/obstrukce/" in xml
    assert "https://poslusnehlasim.cz/vydani/2026-06-26/" in xml
    assert "noviny/" not in xml
    assert "feed.xml" not in xml


def test_breadcrumb_json_ld() -> None:
    crumbs = (
        BreadcrumbCrumb(label=SITE_NAME, href="/"),
        BreadcrumbCrumb(label="Archiv vydání", href="/vydani/"),
        BreadcrumbCrumb(label="8. 7. 2026", href=""),
    )
    data = breadcrumb_json_ld(
        site_url="https://poslusnehlasim.cz",
        crumbs=crumbs,
    )
    assert data["@type"] == "BreadcrumbList"
    items = data["itemListElement"]
    assert len(items) == 3
    assert items[0]["name"] == SITE_NAME
    assert items[0]["item"] == "https://poslusnehlasim.cz/"
    assert items[1]["item"] == "https://poslusnehlasim.cz/vydani/"
    assert "item" not in items[2]


def test_breadcrumbs_ctx_edition_skips_homepage() -> None:
    empty = breadcrumbs_ctx_edition(
        site_url="https://poslusnehlasim.cz",
        datum_unl="08.07.2026",
        is_homepage=True,
    )
    assert empty["breadcrumbs"] == ()
    assert empty["breadcrumb_json_ld"] is None

    edition = breadcrumbs_ctx_edition(
        site_url="https://poslusnehlasim.cz",
        datum_unl="08.07.2026",
        is_homepage=False,
    )
    assert len(edition["breadcrumbs"]) == 3
    assert edition["breadcrumbs"][-1].label == "8. 7. 2026"
    assert edition["breadcrumb_json_ld"] is not None


def test_breadcrumbs_ctx_archiv_and_slovnicek() -> None:
    arch = breadcrumbs_ctx_archiv(site_url="https://poslusnehlasim.cz")
    assert arch["breadcrumbs"][-1].href == ""
    assert arch["breadcrumbs"][0].href == "/"

    sub = breadcrumbs_ctx_edition_subpage(
        site_url="https://poslusnehlasim.cz",
        obdobi=2025,
        schuze=45,
        datum_unl="08.07.2026",
        subpage_label="Stenoprotokol",
    )
    assert len(sub["breadcrumbs"]) == 4
    assert sub["breadcrumbs"][-1].label == "Stenoprotokol"
    assert "/vydani/2026-07-08/" in sub["breadcrumbs"][2].href

    local = breadcrumbs_ctx_edition_subpage(
        site_url="https://poslusnehlasim.cz",
        obdobi=2025,
        schuze=30,
        datum_unl="09.09.2026",
        subpage_label="Stenoprotokol",
        edition_href="2026-09-09.html",
    )
    assert local["breadcrumbs"][2].href == "2026-09-09.html"

    gloss = breadcrumbs_ctx_slovnicek(site_url="https://poslusnehlasim.cz")
    assert gloss["breadcrumbs"][-1].label == "Švejkův slovníček"

    term = breadcrumbs_ctx_slovnicek_term(
        site_url="https://poslusnehlasim.cz",
        term_label="Obstrukce",
    )
    assert len(term["breadcrumbs"]) == 3
    assert term["breadcrumbs"][1].href == "/slovnicek/"
    assert term["breadcrumbs"][-1].label == "Obstrukce"


def test_slovnicek_term_json_ld() -> None:
    data = slovnicek_term_json_ld(
        url="https://poslusnehlasim.cz/slovnicek/obstrukce/",
        term="Obstrukce",
        answer="Zdržování jednání.",
        glossary_url="https://poslusnehlasim.cz/slovnicek/",
    )
    graph = data["@graph"]
    assert graph[0]["@type"] == "DefinedTerm"
    assert graph[0]["name"] == "Obstrukce"
    assert graph[1]["@type"] == "FAQPage"
    assert graph[1]["mainEntity"][0]["name"] == "Co je Obstrukce?"


def test_slovnicek_term_page_title() -> None:
    assert slovnicek_term_page_title("obstrukce") == (
        "Obstrukce: co to je a co znamená | Poslušně hlásím"
    )
    assert slovnicek_term_page_title("OZP", custom="OZP: zkratka") == (
        "OZP: zkratka | Poslušně hlásím"
    )
    long_custom = "Superdávka: co to je, které dávky slučuje a jaký je zákon"
    assert slovnicek_term_page_title("superdávka", custom=long_custom) == long_custom


def test_slovnicek_term_meta_description() -> None:
    from svejk.build.seo import slovnicek_term_meta_description

    desc = slovnicek_term_meta_description(term="veto", answer="Senát zákon vrátí.")
    assert desc == "Senát zákon vrátí. A kdy to naposledy řešila Sněmovna."
    assert slovnicek_term_meta_description(
        term="veto", answer="x", custom="Vlastní popis."
    ) == "Vlastní popis."
    long = slovnicek_term_meta_description(term="x", answer="slovo " * 60)
    assert len(long) <= 160


def test_slovnicek_term_json_ld_includes_sections() -> None:
    data = slovnicek_term_json_ld(
        url="https://poslusnehlasim.cz/slovnicek/veto/",
        term="veto",
        answer="Vrácení zákona.",
        glossary_url="https://poslusnehlasim.cz/slovnicek/",
        sections=(("Kolik hlasů je potřeba?", "101."),),
    )
    questions = data["@graph"][1]["mainEntity"]
    assert [q["name"] for q in questions] == ["Co je veto?", "Kolik hlasů je potřeba?"]


def test_edition_published_iso_follows_prague_dst() -> None:
    assert edition_published_iso("02.07.2026") == "2026-07-02T00:00:00+02:00"
    assert edition_published_iso("28.10.2026") == "2026-10-28T00:00:00+01:00"


def test_edition_modified_iso_from_edition_json(tmp_path, monkeypatch) -> None:
    import json

    from svejk.paths import SchuzePaths

    monkeypatch.setenv("SVEJK_PROCESSED_DIR", str(tmp_path))
    paths = SchuzePaths.create(2025, 34)
    doc = paths.root / "editions" / "2026-10-22" / "edition.json"
    doc.parent.mkdir(parents=True)
    doc.write_text(json.dumps({"published_at": "backfill"}), encoding="utf-8")
    assert edition_modified_iso(paths, "22.10.2026") is None

    meta = tmp_path / "published" / "2025" / "34" / "22.10.2026" / "meta.json"
    meta.parent.mkdir(parents=True)
    meta.write_text(json.dumps({"frozen_at": "2026-10-22T19:00:00+00:00"}), encoding="utf-8")
    assert edition_modified_iso(paths, "22.10.2026") == "2026-10-22T19:00:00Z"

    doc.write_text(
        json.dumps({"published_at": "2026-10-23T06:24:35.25+00:00"}), encoding="utf-8"
    )
    assert edition_modified_iso(paths, "22.10.2026") == "2026-10-23T06:24:35Z"


def test_sitemap_lastmod_ignores_machine_timezone(tmp_path, monkeypatch) -> None:
    import time
    from datetime import datetime

    monkeypatch.setenv("TZ", "Pacific/Kiritimati")  # UTC+14
    time.tzset()
    try:
        editions = [
            Edition(
                obdobi=2025,
                schuze=24,
                datum_unl="26.06.2026",
                when=datetime(2026, 6, 26),
            )
        ]
        xml = write_sitemap_xml(
            tmp_path, editions, site_url="https://poslusnehlasim.cz"
        ).read_text(encoding="utf-8")
    finally:
        monkeypatch.delenv("TZ")
        time.tzset()
    assert "<lastmod>2026-06-26</lastmod>" in xml
    assert "2026-06-25" not in xml


def test_steno_meta_description_unique_per_day() -> None:
    a = steno_meta_description("15. 4. 2026", ["Pravidla výdajů prošla"])
    b = steno_meta_description("30. 6. 2026", ["Klimatická krize skončila", "Malá"])
    assert a == "Doslovné citace ze Sněmovny k vydání 15. 4. 2026: Pravidla výdajů prošla."
    assert "30. 6. 2026" in b and "Klimatická krize skončila; Malá" in b
    long = steno_meta_description("1. 1. 2026", ["Velmi dlouhý nadpis tématu"] * 20)
    assert len(long) <= 155 and long.endswith("…")
    assert steno_meta_description("1. 1. 2026", []) == "Doslovné citace ze Sněmovny k vydání 1. 1. 2026."
