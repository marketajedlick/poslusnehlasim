"""Stránky zákonů: data se načtou, citace sedí na steno, HTML se vyrenderuje."""

import warnings

from svejk.build.zakony import list_zakony, zakon_for_topic
from svejk.build.zakony_html import render_zakon_html, render_zakony_index_html
from svejk.text_norm import ma_dlouhou_pomlcku


def test_zakony_citace_sedi_na_steno():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        zakony = list_zakony()
    assert zakony, "processed/zakony/ je prázdné"
    for z in zakony:
        for side in ("vlada", "opozice"):
            for c in z[side].get("citace", []):
                assert c.get("href", "").startswith("https://www.psp.cz/"), c


def test_zakon_render_a_odkaz_z_clanku():
    for z in list_zakony():
        html = render_zakon_html(2025, z)
        assert "zakon-flow" in html and "zakon-side--opozice" in html
        assert not ma_dlouhou_pomlcku(html)
        for tema in z.get("temata", []):
            schuze, _, slug = tema.rpartition(":")
            hit = zakon_for_topic(slug, schuze=int(schuze[1:]) if schuze else None)
            assert hit == (z["href"], z.get("nazev_kratky") or z["nazev"]), tema
    assert "zakony-card" in render_zakony_index_html(2025)


def test_tema_nepatri_dvema_zakonum():
    """Stejný slug tématu nesmí vést na dva zákony (jinak `s{N}:slug`)."""
    seen: dict[str, str] = {}
    for z in list_zakony():
        for tema in z.get("temata", []):
            assert tema not in seen, f"{tema}: {seen.get(tema)} i {z['slug']}"
            seen[tema] = z["slug"]
    plain = {t for t in seen if ":" not in t}
    for t in seen:
        if ":" in t:
            assert t.split(":", 1)[1] not in plain, f"{t} koliduje s nekvalifikovaným slugem"


def test_skupiny_na_rozcestniku():
    from svejk.build.zakony import zakon_skupina

    def z(*stavy):
        return {"faze": [{"stav": s} for s in stavy]}

    assert zakon_skupina(z("hotovo", "hotovo", "ceka")) == "schvaleno"  # čeká na účinnost
    assert zakon_skupina(z("hotovo", "neprobehlo", "hotovo", "probiha")) == "schvaleno"
    assert zakon_skupina(z("hotovo", "probiha", "ceka")) == "projednava"
    assert zakon_skupina(z("hotovo", "hotovo", "ceka", "ceka")) == "projednava"
    assert zakon_skupina(z("hotovo", "neprobehlo", "neprobehlo")) == "skoncilo"
    assert zakon_skupina({**z("hotovo", "ceka"), "skupina": "skoncilo"}) == "skoncilo"
