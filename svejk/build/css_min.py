"""Jednoduchá a bezpečná minifikace CSS bez externích závislostí.

Odstraní komentáře, zbytečné mezery a poslední středník v bloku.
Obsah řetězců ("…", '…') nechává beze změny. Mezery kolem +, -, *, /
(calc) a před ':' / '(' (kombinátory, @media … and (…)) nesahá.
"""

from __future__ import annotations

import re

_AROUND = re.compile(r"\s*([{};,])\s*")
_AFTER_COLON = re.compile(r":\s+")
_WS = re.compile(r"\s+")


def _squash(chunk: str) -> str:
    chunk = _WS.sub(" ", chunk)
    chunk = _AROUND.sub(r"\1", chunk)
    chunk = _AFTER_COLON.sub(":", chunk)
    return chunk.replace(";}", "}")


def minify_css(css: str) -> str:
    """Vrátí minifikované CSS (sémanticky shodné se vstupem)."""
    out: list[str] = []
    buf: list[str] = []
    i, n = 0, len(css)
    while i < n:
        c = css[i]
        if c == "/" and css.startswith("/*", i):
            end = css.find("*/", i + 2)
            i = n if end < 0 else end + 2
            buf.append(" ")
            continue
        if c in "\"'":
            j = i + 1
            while j < n and css[j] != c:
                j += 2 if css[j] == "\\" else 1
            out.append(_squash("".join(buf)))
            buf = []
            out.append(css[i : j + 1])
            i = j + 1
            continue
        buf.append(c)
        i += 1
    out.append(_squash("".join(buf)))
    return "".join(out).strip()
