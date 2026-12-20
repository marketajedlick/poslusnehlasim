"""Odstavce v newsletteru: e-mail nezná white-space: pre-line, každý odstavec musí být vlastní blok."""
from svejk.build.html import _email_paragraphs, _jinja_env


def test_prazdny_radek_dela_samostatne_odstavce():
    html = str(_email_paragraphs("První odstavec.\n\nDruhý odstavec.", "margin:18px 0 0;"))
    assert html.count('<p class="p"') == 2
    assert "\n\n" not in html.replace("</p>\n<p", "</p><p")
    assert 'style="margin:18px 0 0;"' in html


def test_jednoduchy_zlom_je_br():
    html = str(_email_paragraphs("Řádek jedna\nŘádek dva"))
    assert html == '<p class="p">Řádek jedna<br>Řádek dva</p>'


def test_blokove_html_jde_do_div():
    html = str(_email_paragraphs("Úvod.\n\n<ul><li>bod</li></ul>"))
    assert '<p class="p">Úvod.</p>' in html
    assert '<div class="p"><ul><li>bod</li></ul></div>' in html


def test_prazdny_text():
    assert str(_email_paragraphs("")) == ""


def test_filtr_je_v_sablone():
    assert "email_paras" in _jinja_env().filters
