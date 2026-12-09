"""Základní CSS (vydání, titulka) vs. stranky.css (nevydáňové stránky)."""

import gzip
from pathlib import Path

from svejk.build.html import site_css_inline, stranky_css_inline

_TEMPLATES = Path(__file__).resolve().parent.parent / "svejk" / "templates"


def test_base_css_stays_small():
    # Lighthouse „Odstraňte nepoužívané styly CSS“ hlásí až od 10 KiB úspory.
    assert len(gzip.compress(site_css_inline().encode("utf-8"), 9)) < 9 * 1024


def test_edition_styles_in_base_page_styles_in_stranky():
    base, stranky = site_css_inline(), stranky_css_inline()
    for sel in (".breadcrumbs{", ".cookie-consent{", ".zakon-article-link{", ".article-more{", ".archiv-text-list{"):
        assert sel in base and sel not in stranky, sel
    for sel in (".zakony-group-title{", ".site-nav--section{", ".cookie-settings-btn{"):
        assert sel in stranky and sel not in base, sel


def test_only_edition_template_skips_stranky_css():
    for tpl in _TEMPLATES.glob("*.html"):
        text = tpl.read_text(encoding="utf-8")
        if "site_css_inline()" not in text:
            continue
        if tpl.name == "noviny-dlouhe.html":
            assert "stranky_css_inline" not in text
        else:
            assert "{{ site_css_inline() }}{{ stranky_css_inline() }}" in text, tpl.name
