"""
Vabade päevade soovide lahtrite lugemine kvartali lehel.
"""
from __future__ import annotations

from openpyxl.cell.cell import MergedCell

from kvartalid import QUARTER_MONTHS

# Soovide maatriks: rida 3–7 (töötajad), veeruplokid algavad igal kuul 6 laiusega
WISH_EMPLOYEE_FIRST_ROW = 3
WISH_EMPLOYEE_COUNT = 5
WISH_BLOCK_WIDTH = 6  # B:G, H:M, jne


def _wish_block_start_cols(month_count: int) -> list[int]:
    """1-põhine veeruindeks iga kuu ploki ülemise vasaku lahtri jaoks."""
    return [2 + j * WISH_BLOCK_WIDTH for j in range(month_count)]


def iter_wish_top_left_cells(ws, months: tuple[int, ...]):
    """Yields (row, col) töötaja×kuu soovilahtrite ülemised vasakud lahtrid."""
    starts = _wish_block_start_cols(len(months))
    for ei in range(WISH_EMPLOYEE_COUNT):
        r = WISH_EMPLOYEE_FIRST_ROW + ei
        for c in starts:
            yield r, c


def cell_effective_value(ws, row: int, col: int) -> str | None:
    """Loeb lahtri väärtuse; ühendatud lahtri puhul on väärtus tavaliselt ülemises vasakus."""
    cell = ws.cell(row, col)
    if isinstance(cell, MergedCell):
        return None
    v = cell.value
    if v is None:
        return None
    s = str(v).strip()
    return s if s else None


def has_nonempty_wish_text(ws, months: tuple[int, ...]) -> bool:
    """True, kui mõnes soovilahtris on mittetühi tekst."""
    for r, c in iter_wish_top_left_cells(ws, months):
        if cell_effective_value(ws, r, c):
            return True
    return False


def months_for_quarter(quarter: int) -> tuple[int, ...]:
    return QUARTER_MONTHS[quarter]
