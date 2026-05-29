"""
Kvartalite kuude ja kuupäeva mappimine.

Märkus: Kõik kvartalid on 3 kuud.
"""
from __future__ import annotations

from datetime import date

# Kvartal → kuude tuple (kuu number 1–12)
QUARTER_MONTHS: dict[int, tuple[int, ...]] = {
    1: (1, 2, 3),
    2: (4, 5, 6),
    3: (7, 8, 9),
    4: (10, 11, 12),
}


def quarter_and_year_for_date(d: date) -> tuple[int, int]:
    """Tagastab (kvartal 1..4, aasta) vastavalt QUARTER_MONTHS loogikale."""
    y = d.year
    m = d.month
    if m in (1, 2, 3):
        return 1, y
    if m in (4, 5, 6):
        return 2, y
    if m in (7, 8, 9):
        return 3, y
    return 4, y


def next_quarter(year: int, quarter: int) -> tuple[int, int]:
    if quarter == 4:
        return year + 1, 1
    return year, quarter + 1


def quarter_sheet_title(year: int, quarter: int) -> str:
    """Töölehe nimi (max 31 märki Excelis)."""
    return f"KV{year}-Q{quarter}"
