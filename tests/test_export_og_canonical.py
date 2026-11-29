"""OG/share pro den s více schůzemi musí brát kanonické vydání."""

from svejk.build.export_pages import homepage_canonical_url, homepage_edition_url
from svejk.build.nav import edition_pages_href, resolve_edition
from svejk.build.publish import list_approved_editions, list_site_editions


def test_duplicate_date_og_uses_canonical_schuze() -> None:
    day = "07.07.2026"
    matches = [e for e in list_site_editions(2025) if e.datum_unl == day]
    assert len(matches) >= 2, "fixture: 7. 7. 2026 má s24 i s25"
    assert matches[0].schuze == 24
    canonical = resolve_edition(2025, day)
    assert canonical is not None
    # s24 má ten den pět článků, s25 jeden: kanonické je vydání s víc články.
    assert canonical.schuze == 24
    assert edition_pages_href(2025, 24, day) == "/vydani/2026-07-07/"
    assert edition_pages_href(2025, 25, day) == "/vydani/2026-07-07/s25/"


def test_homepage_canonical_is_root_edition_url_is_dated() -> None:
    """<link rel=canonical> homepage = / (self); sdílení/JSON-LD = /vydani/DATUM/."""
    editions = list_site_editions(2025)
    assert editions
    approved = list_approved_editions(2025)
    homepage_edition = approved[-1] if approved else editions[-1]
    href = edition_pages_href(
        homepage_edition.obdobi,
        homepage_edition.schuze,
        homepage_edition.datum_unl,
    )
    assert href.startswith("/vydani/")
    assert href.endswith("/")
    site = "https://poslusnehlasim.cz"
    assert homepage_canonical_url(site) == f"{site}/"
    assert homepage_canonical_url(f"{site}/") == f"{site}/"
    assert homepage_canonical_url(site, "/preview") == f"{site}/preview/"
    assert homepage_edition_url(site, homepage_edition) == f"{site}{href}"


def test_homepage_html_self_canonical_keeps_edition_for_sharing() -> None:
    import re

    import pytest

    from svejk.build.day_content import build_den_content
    from svejk.build.html import render_den_html
    from svejk.paths import SchuzePaths, processed_root

    day_path = processed_root() / "2025-s20" / "facts" / "by_day" / "2026-06-05.json"
    if not day_path.is_file():
        pytest.skip("chybí data vydání 5. 6. 2026")
    paths = SchuzePaths.create(2025, 20)
    content = build_den_content(day_path, paths, link_mode="pages")
    site = "https://poslusnehlasim.cz"
    edition_url = f"{site}{edition_pages_href(2025, 20, '05.06.2026')}"
    html = render_den_html(
        content,
        paths,
        day_path,
        link_mode="pages",
        obdobi=2025,
        canonical_url=edition_url,
        link_canonical_url=homepage_canonical_url(site),
        is_homepage=True,
    )
    assert re.findall(r'<link rel="canonical" href="([^"]+)"', html) == [f"{site}/"]
    assert f'<meta property="og:url" content="{edition_url}"' in html
    import json

    ld = [
        json.loads(m)
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    ]
    article = next(d for d in ld if d.get("mainEntityOfPage"))
    assert article["mainEntityOfPage"] == edition_url

    plain = render_den_html(content, paths, day_path, link_mode="pages", obdobi=2025)
    assert re.findall(r'<link rel="canonical" href="([^"]+)"', plain) == [edition_url]
