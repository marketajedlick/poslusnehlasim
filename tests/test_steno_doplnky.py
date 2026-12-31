"""Jména řečníků od Hlídače a projevy doplněné ručně z psp.cz."""

import json

from psp.hlidac import _clean_speaker
from psp.steno_web import PspStenoFetcher
from svejk.build.steno_sources import _load_steno_index, write_steno_refs
from svejk.paths import SchuzePaths


def test_jmeno_bez_zbytku_funkce():
    assert _clean_speaker("ČR Andrej Babiš") == "Andrej Babiš"
    assert _clean_speaker("Marian Jurečka") == "Marian Jurečka"
    assert _clean_speaker("189") == ""
    assert PspStenoFetcher._cele_jmeno("Místopředsedkyně PSP Barbora Urbanová") == "Barbora Urbanová"


def test_doplnene_projevy_preziji_nove_stazeni(tmp_path):
    paths = SchuzePaths(2025, 99, tmp_path)
    paths.aligned.mkdir(parents=True)
    paths.steno_jsonl.parent.mkdir(parents=True)
    refs = paths.aligned / "steno_refs.json"
    refs.write_text(json.dumps({
        "2025_99_00001": {"cele_jmeno": "X", "text": "staré"},
        "2025_99_s618r3": {"cele_jmeno": "Y", "text": "doplněné", "doplneno": True},
    }), encoding="utf-8")
    paths.steno_jsonl.write_text(
        json.dumps({"id": "2025_99_00001", "poradi": 1, "cele_jmeno": "ČR X", "text": "nové"}) + "\n",
        encoding="utf-8",
    )
    index = _load_steno_index(paths)
    assert index["2025_99_s618r3"]["text"] == "doplněné"
    write_steno_refs(paths)
    out = json.loads(refs.read_text(encoding="utf-8"))
    assert out["2025_99_00001"]["cele_jmeno"] == "X" and out["2025_99_00001"]["text"] == "nové"
    assert out["2025_99_s618r3"]["doplneno"] is True
