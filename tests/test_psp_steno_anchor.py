from psp.steno_web import PspStenoFetcher


def test_anchor_for_citace_in_page_finds_later_speech_block():
    html = """
    <p><b><a id="r4">Filip Turek</a></b>: Začátek projevu o parodii.</p>
    <p>Pokračování o větru.</p>
    <p><b><a id="r9">Marian Jurečka</a></b>: Jiný řečník.</p>
    <p><b><a id="r12">Filip Turek</a></b>: Fouká u nás totiž 20 procent času.</p>
    """
    fetcher = PspStenoFetcher(rate_limit_s=0)
    anchor = fetcher._anchor_for_citace_in_page(
        html,
        "Fouká u nás totiž 20 procent času a ještě tak drze.",
        default="r4",
    )
    assert anchor == "r12"


def test_anchor_for_citace_before_first_anchor_is_page_top():
    html = """
    <!-- Body --><div class="document-nav"><a class="prev">Minulý</a></div>
    <!-- ex -->
    <p>Králíček to není. Pokračování dlouhého projevu.</p>
    <p><b><a id="r1">Jiný řečník</a></b>: Něco jiného.</p>
    """
    fetcher = PspStenoFetcher(rate_limit_s=0)
    assert "králíček to není" in fetcher._norm_search(fetcher._page_plain_text(html))
    anchor = fetcher._anchor_for_citace_in_page(
        html,
        "Králíček to není.",
        default="r3",
    )
    assert anchor == ""


def test_page_without_anchors_still_searchable():
    html = "<!-- ex --><p>Ve výsledku tak bude snazší zbavit se nejen úředníka.</p>"
    fetcher = PspStenoFetcher(rate_limit_s=0)
    assert "snazší zbavit se" in fetcher._norm_search(fetcher._page_plain_text(html))
    anchor = fetcher._anchor_for_citace_in_page(
        html,
        "snazší zbavit se nejen úředníka",
        default="r3",
    )
    assert anchor == ""


def test_anchor_for_citace_in_page_keeps_default_when_missing():
    html = """
    <p><b><a id="r4">Filip Turek</a></b>: Jen úvod.</p>
    """
    fetcher = PspStenoFetcher(rate_limit_s=0)
    anchor = fetcher._anchor_for_citace_in_page(
        html,
        "Tahle citace na stránce není.",
        default="r4",
    )
    assert anchor == "r4"


def test_citace_matches_despite_punctuation():
    # Hlídač: „neudělím.“, PSP: „neudělím, ale…“; čárka × pomlčka.
    n = PspStenoFetcher._norm_search
    page = n("Tu výjimku jim neudělím, ale zároveň považuji za důležité říct. "
             "Já jsem se snažil – respektive moji kolegové – obejít všechny.")
    assert PspStenoFetcher._citace_in_text(page, n("Tu výjimku jim neudělím."))
    assert PspStenoFetcher._citace_in_text(
        page, n("Já jsem se snažil, respektive moji kolegové, obejít všechny.")
    )


def test_citace_short_common_prefix_is_not_enough():
    # Dřív stačilo prvních 24 znaků → odkaz na jinou stránku se stejným oslovením.
    n = PspStenoFetcher._norm_search
    page = n("Vážené kolegyně, vážení kolegové, dovolte mi krátkou poznámku k pořadu.")
    assert not PspStenoFetcher._citace_in_text(
        page, n("Vážené kolegyně, vážení kolegové, zkuste se probudit. Dejte si třeba facku.")
    )


def test_anchor_prefers_speech_with_citace_over_speaker_default():
    html = """
    <p><b><a id="r2">Poslanec Marian Jurečka</a></b>: Uklidním vás, nemám ambice.</p>
    <p><b><a id="r8">Poslanec Marian Jurečka</a></b>: Tam máte novou funkci „pauza“,
    kterou jste nám dneska představil jako převratnou novinku.</p>
    """
    fetcher = PspStenoFetcher(rate_limit_s=0)
    anchor = fetcher._anchor_for_citace_in_page(
        html,
        "A máte novou funkci PAUZA, kterou jste nám dneska představil jako převratnou novinku?",
        default="r2",
    )
    assert anchor == "r8"


def test_text_fragment_uses_exact_psp_wording():
    page = "Poslanec X: Já jsem se snažil – respektive moji kolegové, kteří to připravovali."
    url = PspStenoFetcher._url_with_text_fragment(
        "https://www.psp.cz/s.htm",
        "Já jsem se snažil, respektive moji kolegové, kteří to připravovali",
        page_text=page,
    )
    assert url.endswith(
        "#:~:text=J%C3%A1%20jsem%20se%20sna%C5%BEil%20%E2%80%93%20respektive%20moji%20"
        "kolegov%C3%A9%2C%20kte%C5%99%C3%AD%20to%20p%C5%99ipravovali"
    )
