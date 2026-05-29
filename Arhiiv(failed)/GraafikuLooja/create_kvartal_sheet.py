"""
Lisab olemasolevasse graafik.xlsx faili uue töölehe (nt kvartal II) kolme kuu tühja malliga.
Kasutab Sheet1 laiuseid ja värve (laupäev / pühapäev) samamoodi kui mallis.
"""
from __future__ import annotations

import calendar
from copy import copy
from datetime import date
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment, Border, PatternFill, Side
from openpyxl.utils import get_column_letter

# Esmaspäev..pühapäev (Python weekday: esmaspäev = 0)
WEEKDAY_LETTERS_ET = ("E", "T", "K", "N", "R", "L", "P")

MONTH_NAMES_ET = {
    1: "JAANUAR",
    2: "VEEBRUAR",
    3: "MÄRTS",
    4: "APRILL",
    5: "MAI",
    6: "JUUNI",
    7: "JUULI",
    8: "AUGUST",
    9: "SEPTEMBER",
    10: "OKTOOBER",
    11: "NOVEMBER",
    12: "DETSEMBER",
}

EMPLOYEES = ("Tööline 2", "Tööline 1", "Tööline 3", "Tööline 5", "Tööline 4")
# Töötaja 2 (Tööline 1) ja 4 (Tööline 5) (indeksid 1 ja 3) — helehall taustridade eristamiseks
EMPLOYEE_ROW_BAND_INDICES = frozenset((1, 3))

ROW_BAND_GRAY = PatternFill(fill_type="solid", fgColor="FFE8E8E8")

SHEET_TEMPLATE = "Sheet1"
NEW_SHEET_TITLE = "kvartal II"
WORKBOOK_NAME = "graafik.xlsx"

# Malli päises on 4 tühja rida enne esimest kuud (nagu Sheet1)
TOP_MARGIN_ROWS = 4
# Kuubloki kõrgus: kuu nimi + päisenimed + 5 töötajat × 2 rida = 3 + 10 = 13 rida
MONTH_BLOCK_ROWS = 13
# Tühja rida kuude vahel
GAP_ROWS_BETWEEN_MONTHS = 1

# Kogu kuuploki ruudustik (A–AH)
MONTH_BLOCK_MIN_COL = 1
MONTH_BLOCK_MAX_COL = 34

_THIN_SIDE = Side(style="thin")
GRID_BORDER_ALL = Border(
    left=_THIN_SIDE,
    right=_THIN_SIDE,
    top=_THIN_SIDE,
    bottom=_THIN_SIDE,
)


def _apply_grid_borders_to_month_block(ws, start_row: int) -> None:
    """Õhukesed äärised kõikidel kuuploki lahtritel (read start_row .. start_row+12, veerud A–AH)."""
    max_row = start_row + MONTH_BLOCK_ROWS - 1
    for r in range(start_row, max_row + 1):
        for c in range(MONTH_BLOCK_MIN_COL, MONTH_BLOCK_MAX_COL + 1):
            cell = ws.cell(r, c)
            if isinstance(cell, MergedCell):
                continue
            cell.border = GRID_BORDER_ALL


def _copy_cell_style(src, dst) -> None:
    if src.font:
        dst.font = copy(src.font)
    if src.border:
        dst.border = copy(src.border)
    if src.fill:
        dst.fill = copy(src.fill)
    if src.number_format:
        dst.number_format = src.number_format
    if src.protection:
        dst.protection = copy(src.protection)
    if src.alignment:
        dst.alignment = copy(src.alignment)


def _apply_column_widths(ws_src, ws_dst) -> None:
    for col_letter, dim in ws_src.column_dimensions.items():
        if dim.width:
            ws_dst.column_dimensions[col_letter].width = dim.width


def _uniform_columns_c_to_ag(ws_dst, ws_src) -> None:
    """Veerud C–AG (päevad 1–31) kõik sama laiusega — malli C veeru laius (D–AG vastavad C-le)."""
    ref = ws_src.column_dimensions.get("C")
    width = ref.width if ref and ref.width else 4.57
    for col_idx in range(3, 34):  # C .. AG
        ws_dst.column_dimensions[get_column_letter(col_idx)].width = width


def _weekday_letter(d: date) -> str:
    return WEEKDAY_LETTERS_ET[d.weekday()]


def _is_weekend(d: date) -> tuple[bool, bool]:
    wd = d.weekday()
    return wd == 5, wd == 6


def _apply_light_gray_employee_band(
    ws,
    r_name: int,
    r_hours: int,
    year: int,
    month: int,
    days_in_month: int,
) -> None:
    """Helehall taust A–AH; nädalavahetuse päevade veerud C–AG jätab malli laup/püh värvidega."""
    for row in (r_name, r_hours):
        for col in range(1, 35):
            if 3 <= col <= 33:
                day = col - 2
                if 1 <= day <= days_in_month:
                    d = date(year, month, day)
                    if d.weekday() >= 5:
                        continue
            ws.cell(row, col).fill = ROW_BAND_GRAY


def build_month_block(
    ws,
    template: object,
    year: int,
    month: int,
    start_row: int,
) -> None:
    """
    Kirjutab ühe kuu tühja malli, alates start_row (kuu pealkiri samal real).
    Malli järjekord: kuu nimi; tühi A:B; nädala päevade rida; Töötaja nimi + päevad + KOKKU/TUNDE; töötajad.
    """
    _, days_in_month = calendar.monthrange(year, month)
    t = template

    # Viited malli lahtritele (Sheet1 OKTOOBER plokk)
    ref_month_title = t.cell(5, 1)
    ref_merge_empty = t.cell(6, 1)
    ref_weekday = t.cell(6, 3)
    ref_weekday_sat = t.cell(6, 6)
    ref_weekday_sun = t.cell(6, 7)
    ref_header_label = t.cell(7, 1)
    ref_day_num = t.cell(7, 3)
    ref_kokku = t.cell(7, 34)
    ref_tunde_header = t.cell(6, 34)
    ref_employee = t.cell(8, 1)
    ref_shift = t.cell(8, 3)
    ref_hours = t.cell(9, 3)

    r_month = start_row
    r_weekdays = start_row + 1
    r_daynums = start_row + 2
    r_first_emp = start_row + 3

    # Kuu nimi (ainult A, mitte ühendatud — nagu mallis)
    c = ws.cell(r_month, 1, MONTH_NAMES_ET[month])
    _copy_cell_style(ref_month_title, c)
    c.alignment = Alignment(horizontal="left", vertical="center")
    # Aasta kuu nime kõrval (B veerg), nagu käsitsi kohendatud Aprilli plokis.
    c = ws.cell(r_month, 2, year)
    _copy_cell_style(ref_month_title, c)

    # A6:B7 ühendatud päiseplokk ("Töötaja nimi")
    ws.merge_cells(start_row=r_weekdays, start_column=1, end_row=r_daynums, end_column=2)
    c = ws.cell(r_weekdays, 1, "Töötaja nimi")
    _copy_cell_style(ref_header_label, c)
    c.alignment = Alignment(horizontal="center", vertical="center")
    # Alumine vasak nurk samas merge-plokis jääb tühjaks, stiil ülevalt lahtrilt.
    _copy_cell_style(ref_merge_empty, ws.cell(r_daynums, 1))
    _copy_cell_style(ref_merge_empty, ws.cell(r_weekdays, 2))
    _copy_cell_style(ref_merge_empty, ws.cell(r_daynums, 2))

    # Päeva tähed + TUNDE
    for day in range(1, 32):
        col = 2 + day
        d = date(year, month, day) if day <= days_in_month else None
        cell = ws.cell(r_weekdays, col)
        if d is None:
            cell.value = None
            _copy_cell_style(ref_weekday, cell)
            continue
        cell.value = _weekday_letter(d)
        sat, sun = _is_weekend(d)
        if sun:
            _copy_cell_style(ref_weekday_sun, cell)
        elif sat:
            _copy_cell_style(ref_weekday_sat, cell)
        else:
            _copy_cell_style(ref_weekday, cell)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.font = copy(ref_weekday.font)

    c = ws.cell(r_weekdays, 34)
    c.value = "TUNDE"
    _copy_cell_style(ref_tunde_header, c)
    c.alignment = Alignment(horizontal="center", vertical="center")

    # Kuupäeva numbrid + KOKKU

    for day in range(1, 32):
        col = 2 + day
        cell = ws.cell(r_daynums, col)
        if day <= days_in_month:
            cell.value = day
            sat, sun = _is_weekend(date(year, month, day))
        else:
            cell.value = None
            sat = sun = False
        _copy_cell_style(ref_day_num, cell)
        if sat:
            cell.fill = copy(ref_weekday_sat.fill)
        elif sun:
            cell.fill = copy(ref_weekday_sun.fill)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    c = ws.cell(r_daynums, 34, "KOKKU")
    _copy_cell_style(ref_kokku, c)
    c.alignment = Alignment(horizontal="center", vertical="center")

    # Töötajad
    for i, name in enumerate(EMPLOYEES):
        r_name = r_first_emp + i * 2
        r_hours = r_name + 1

        ws.merge_cells(start_row=r_name, start_column=1, end_row=r_hours, end_column=2)
        c = ws.cell(r_name, 1, name)
        _copy_cell_style(ref_employee, c)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for day in range(1, 32):
            col = 2 + day
            d = date(year, month, day) if day <= days_in_month else None
            c_shift = ws.cell(r_name, col)
            c_hours = ws.cell(r_hours, col)
            if d is None:
                c_shift.value = None
                c_hours.value = None
                _copy_cell_style(ref_shift, c_shift)
                _copy_cell_style(ref_hours, c_hours)
                continue
            sat, sun = _is_weekend(d)
            c_shift.value = None
            c_hours.value = None
            _copy_cell_style(ref_shift, c_shift)
            _copy_cell_style(ref_hours, c_hours)
            if sun:
                _copy_cell_style(ref_weekday_sun, c_shift)
                _copy_cell_style(ref_weekday_sun, c_hours)
            elif sat:
                _copy_cell_style(ref_weekday_sat, c_shift)
                _copy_cell_style(ref_weekday_sat, c_hours)
            c_shift.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c_hours.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c_shift.font = copy(ref_shift.font)
            c_hours.font = copy(ref_hours.font)

        # KOKKU veerg (tühi)
        c = ws.cell(r_name, 34)
        c.value = None
        _copy_cell_style(ref_shift, c)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c = ws.cell(r_hours, 34)
        c.value = None
        _copy_cell_style(ref_hours, c)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        if i in EMPLOYEE_ROW_BAND_INDICES:
            _apply_light_gray_employee_band(ws, r_name, r_hours, year, month, days_in_month)

    # Rea kõrgused (tunnirida veidi kõrgem nagu mallis)
    for i in range(MONTH_BLOCK_ROWS):
        r = start_row + i
        src_r = 5 + i
        if src_r in template.row_dimensions and template.row_dimensions[src_r].height:
            ws.row_dimensions[r].height = template.row_dimensions[src_r].height
        else:
            ws.row_dimensions[r].height = template.sheet_format.defaultRowHeight or 15.0
    # Töötaja tunnirea kõrgus (9, 11, 13 … mallis 16.4)
    for j in range(5):
        r_h = r_first_emp + 1 + j * 2
        if 9 in template.row_dimensions and template.row_dimensions[9].height:
            ws.row_dimensions[r_h].height = template.row_dimensions[9].height

    _apply_grid_borders_to_month_block(ws, start_row)


def add_kvartal2_sheet(
    path: Path,
    year: int = 2026,
    months: tuple[int, int, int] = (4, 5, 6),
) -> None:
    wb = load_workbook(path)
    if SHEET_TEMPLATE not in wb.sheetnames:
        raise ValueError(f"Mall '{SHEET_TEMPLATE}' puudub failis {path}")

    template = wb[SHEET_TEMPLATE]

    if NEW_SHEET_TITLE in wb.sheetnames:
        del wb[NEW_SHEET_TITLE]

    ws = wb.create_sheet(NEW_SHEET_TITLE)
    _apply_column_widths(template, ws)
    _uniform_columns_c_to_ag(ws, template)
    ws.sheet_format.defaultRowHeight = template.sheet_format.defaultRowHeight
    ws.sheet_view.showGridLines = template.sheet_view.showGridLines

    row = TOP_MARGIN_ROWS + 1
    for m in months:
        build_month_block(ws, template, year, m, row)
        row += MONTH_BLOCK_ROWS + GAP_ROWS_BETWEEN_MONTHS

    wb.save(path)


if __name__ == "__main__":
    print("Käivita esimene.py")
