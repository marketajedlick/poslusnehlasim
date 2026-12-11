"""Hlídání zastaralých stránek zákonů proti historii tisku na psp.cz."""

import importlib.util
from datetime import date
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "check_zakony_stale", Path(__file__).resolve().parents[1] / "scripts" / "check_zakony_stale.py"
)
stale = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stale)

PAGE = """<html><body><h1>Sněmovní tisk 324</h1>
<p>Stav projednávání ke dni: 9. prosince 2026</p>
<p>3. Čtení proběhlo 2. 12. 2026 na 37. schůzi. Návrh státního rozpočtu schválen.</p>
<p>Zákon doručen Senátu 3. 12. 2026. Další projednávání možné do 2. 1. 2027 (do 30 dnů od doručení).</p>
<p>Písemné pozměňovací návrhy</p><p>2342 Jan Jakob 18. 11. 2026 v 14:49</p>
</body></html>"""


def test_latest_event_ignores_deadlines_and_amendment_table():
    text = stale.stav_text(PAGE)
    hit = stale.latest_event(text, today=date(2026, 12, 9))
    assert hit is not None
    assert hit[0] == date(2026, 12, 3)
    assert "Senátu" in hit[1]


def test_future_dates_are_not_events():
    hit = stale.latest_event("Prezident podepsal 20. 12. 2026.", today=date(2026, 12, 9))
    assert hit is None


def test_is_open_ignores_effective_date_phase():
    z = {"faze": [{"id": "prezident", "stav": "hotovo"}, {"id": "ucinnost", "stav": "ceka"}]}
    assert not stale.is_open(z)
    z["faze"][0]["stav"] = "probiha"
    assert stale.is_open(z)
