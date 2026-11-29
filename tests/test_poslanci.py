from psp.poslanci import poslanec_registry


def test_kovarova_disambiguation():
    reg = poslanec_registry()
    assert "Kovářová (Piráti)" in reg.annotate("Kovářová mluvila o bydlení.")
    assert "Veronika Kovářová (Piráti)" in reg.annotate("Veronika Kovářová kritizovala novelu.")
    assert "Věra Kovářová (STAN)" in reg.annotate("Věra Kovářová podpořila návrh.")


def test_zenske_tvary_s_pohlavim_z_psp():
    # osoby.unl má u poslankyň "Ž"/"Z", ne "F".
    from psp.poslanci import _prijmeni_tvary

    for pohlavi in ("Ž", "Z", "F"):
        tvary = _prijmeni_tvary("Pošarová", pohlavi)
        assert {"Pošarové", "Pošarovou"} <= tvary, pohlavi
    assert "Pošarovou" not in _prijmeni_tvary("Pošarová", "M")


def test_pad_poslankyne_dostane_stranu():
    reg = poslanec_registry()
    assert "Pošarovou (" in reg.annotate("Jednal s Pošarovou o rozpočtu.")


def test_klub_k_datu_platnost():
    from datetime import date

    from psp.poslanci import _platne_k

    assert _platne_k("2025-10-04 00", "", None)
    assert not _platne_k("2025-10-04 00", "2026-01-01 00", None)
    assert _platne_k("2025-10-04 00", "2026-01-01 00", date(2025, 12, 1))
    assert not _platne_k("2025-10-04 00", "2026-01-01 00", date(2026, 2, 1))
    assert not _platne_k("2026-06-24 00", "", date(2026, 6, 1))


def test_krestni_jmeno_neni_prijmeni_jineho_poslance():
    # „Vojtěch“ je příjmení Adama Vojtěcha (ANO), ale u „Vojtěch Munzar (ODS)“ je to křestní jméno.
    from datetime import date

    reg = poslanec_registry(date(2026, 11, 24))
    assert reg.annotate("Vojtěch Munzar (ODS) řekl") == "Vojtěch Munzar (ODS) řekl"
    assert reg.annotate("Vojtěch Munzar řekl") == "Vojtěch Munzar (ODS) řekl"
    assert reg.annotate("Adam Vojtěch řekl") == "Adam Vojtěch (ANO) řekl"


def test_sklonovany_tvar_neprebije_jine_prijmeni():
    # 2. pád „Kupec“ (ANO) je „Kupka“, ale Martin Kupka je z ODS.
    from datetime import date

    reg = poslanec_registry(date(2026, 11, 24))
    assert reg.annotate("Martin Kupka řekl") == "Martin Kupka (ODS) řekl"
    assert reg.annotate("Kupka řekl") == "Kupka (ODS) řekl"
    assert reg.annotate("Martin Kupec řekl") == "Martin Kupec (ANO) řekl"
