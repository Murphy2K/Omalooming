"""
Vabade päevade soovide teksti lugemine (komaga eraldatud kuupäevad).

Näide: "5,6,7,8,9,25,30" → kehtivad päevad antud kuu jaoks.
Vale kuu päev (nt 45 aprillis) või mittearvuline token jäetakse vahele.
"""
from __future__ import annotations

import calendar


def parse_free_day_wishes(text: str | None, year: int, month: int) -> frozenset[int]:
    """
    Loeb komaga eraldatud päevanumbrid; iga token läbib strip().

    - Tühi või puuduv tekst → tühi hulk.
    - Token, mis pole täisarv (nt "abc") → ignoreeritakse.
    - Päev väljaspool 1..kuu_pikkus (nt 45 aprillis) → ignoreeritakse.
    - Tagastab unikaalsed päevad (järjekord pole garanteeritud; kasuta sorted() kui vaja).
    """
    if text is None:
        return frozenset()
    s = str(text).strip()
    if not s:
        return frozenset()

    _, last_day = calendar.monthrange(year, month)
    out: set[int] = set()

    for raw in s.split(","):
        part = raw.strip()
        if not part or not part.isdigit():
            continue
        day = int(part)
        if 1 <= day <= last_day:
            out.add(day)

    return frozenset(out)
