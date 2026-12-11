#!/usr/bin/env python3
"""Hlídá, jestli stránky zákonů (`processed/zakony/*.json`) nezaostávají za psp.cz.

U každého rozpracovaného zákona stáhne historii sněmovního tisku na psp.cz
(„Stav projednávání“) a najde nejnovější datum skutečné události (čtení, doručení
Senátu, podpis prezidenta…). Když je novější než `aktualizovano` v JSON, stránka
je zastaralá a skript skončí chybou (v site-health.yml → e-mail watcherům).

Použití:
    python3 scripts/check_zakony_stale.py            # exit 1, když je něco zastaralé
    python3 scripts/check_zakony_stale.py --warn-only
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZAKONY = ROOT / "processed" / "zakony"
PSP_URL = "https://www.psp.cz/sqw/historie.sqw?o={o}&t={t}"
OBDOBI_PSP = {2017: 8, 2021: 9, 2025: 10}

_DATE = re.compile(r"(?<!\d)(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})")
# Lhůty a termíny do budoucna nejsou události („Další projednávání možné do 31. 12. 2026“).
_DEADLINE = re.compile(r"(možné\s+(?:od|do)|lhůt\w*|nejpozději)[^.()]*?\d{1,2}\.\s?\d{1,2}\.\s?\d{4}", re.I)
_SEGMENT_END = (
    "Písemné pozměňovací návrhy",
    "Písemné přihlášky",
    "Navržené změny předpisů",
    "Související",
    "Hlavní menu",
)


def stav_text(page_html: str) -> str:
    """Čistý text sekce „Stav projednávání“ z historie tisku na psp.cz."""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page_html, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text)
    start = text.find("Stav projednávání")
    if start < 0:
        return ""
    end = min((i for m in _SEGMENT_END if (i := text.find(m, start)) > 0), default=len(text))
    segment = text[start:end]
    # „Stav projednávání ke dni: 9. prosince 2026“ je datum stažení, ne událost
    return re.sub(r"^Stav projednávání ke dni:\s*\S+\s+\S+\s+\d{4}", "", segment)


def latest_event(text: str, *, today: date) -> tuple[date, str] | None:
    """(datum, věta) poslední události v textu historie; budoucí lhůty se ignorují."""
    cleaned = _DEADLINE.sub(" ", text)
    best: tuple[date, str] | None = None
    for m in _DATE.finditer(cleaned):
        try:
            d = date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            continue
        if d > today:
            continue
        if best is None or d > best[0]:
            left = cleaned.rfind(".", 0, max(0, m.start() - 12))
            snippet = cleaned[left + 1 : m.end() + 1].strip()
            best = (d, snippet[-180:])
    return best


def is_open(z: dict) -> bool:
    """Rozpracovaný zákon: některá fáze kromě účinnosti ještě neskončila."""
    faze = [f for f in z.get("faze") or [] if f.get("id") != "ucinnost"]
    return any(f.get("stav") in ("probiha", "ceka") for f in faze)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "poslusnehlasim-zakony-check"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        return resp.read().decode("cp1250", "replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--warn-only", action="store_true", help="jen vypsat, nekončit chybou")
    args = ap.parse_args()

    today = date.today()
    stale = 0
    for path in sorted(ZAKONY.glob("*.json")):
        z = json.loads(path.read_text(encoding="utf-8"))
        if not z.get("publikovat", True) or not z.get("tisk") or not is_open(z):
            continue
        o = OBDOBI_PSP.get(int(z.get("obdobi", 2025)), 10)
        url = PSP_URL.format(o=o, t=z["tisk"])
        try:
            text = stav_text(fetch(url))
        except Exception as exc:  # noqa: BLE001 — síť nesmí shodit celý běh
            print(f"?   {z['slug']}: psp.cz nedostupné ({exc})")
            continue
        hit = latest_event(text, today=today)
        updated = datetime.strptime(z.get("aktualizovano", "1.1.2000"), "%d.%m.%Y").date()
        if hit and hit[0] > updated:
            stale += 1
            print(f"::warning::{z['slug']} (tisk {z['tisk']}): na psp.cz je událost z {hit[0]:%-d. %-m. %Y}, stránka aktualizovaná {updated:%-d. %-m. %Y}")
            print(f"    „{hit[1]}“")
            print(f"    {url}")
        else:
            print(f"OK  {z['slug']} (tisk {z['tisk']})")
    if stale:
        print(f"\n{stale} stránek zákonů je zastaralých. Aktualizuj processed/zakony/*.json (stav, fáze, aktualizovano).")
        return 0 if args.warn_only else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
