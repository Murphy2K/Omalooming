"""
Töövihiku mall: Sheet1 stiilankrud, soovide sektsioon, terve kvartali leht.
"""
from __future__ import annotations

from copy import copy

from openpyxl.styles import Alignment, Font, PatternFill, Side, Border
from create_kvartal_sheet import (
    EMPLOYEES,
    GAP_ROWS_BETWEEN_MONTHS,
    MONTH_BLOCK_ROWS,
    MONTH_NAMES_ET,
    SHEET_TEMPLATE,
    _apply_column_widths,
    _copy_cell_style,
    _uniform_columns_c_to_ag,
    build_month_block,
)
from kvartalid import QUARTER_MONTHS

# Soovid read 1–7, rida 8 tühi, kalender algab real 9
WISH_SECTION_ROWS = 7
GAP_AFTER_WISHES = 1
FIRST_CALENDAR_ROW = WISH_SECTION_ROWS + GAP_AFTER_WISHES + 1

WISH_TITLE = "Vabade päevade soovid"
WISH_KUU_LABEL = "Kuu"

WISH_BLOCK_WIDTH = 6


def init_style_template_sheet(ws) -> None:
    """
    Täidab Sheet1 lahtrid 5–9 (ja vajadusel 34. veerg), mida build_month_block mallina loeb.
    Kasutatakse uue tühja töövihiku korral.
    """
    grid = Side(style="thin")
    b = Border(left=grid, right=grid, top=grid, bottom=grid)
    font = Font(name="Aptos Narrow", size=11)
    font_bold = Font(name="Aptos Narrow", size=11, bold=True)
    font_small = Font(name="Aptos Narrow", size=8)
    sat = PatternFill(fill_type="solid", fgColor="FF00B0F0")
    sun = PatternFill(fill_type="solid", fgColor="FFFF0000")

    def put(r: int, c: int, value=None, *, f=None, fill=None, al=None):
        cell = ws.cell(r, c, value)
        if f:
            cell.font = f
        if fill:
            cell.fill = fill
        cell.border = b
        if al:
            cell.alignment = al
        else:
            cell.alignment = Alignment(horizontal="center", vertical="center")

    put(5, 1, "MALL", f=font_bold, al=Alignment(horizontal="left", vertical="center"))
    put(6, 1, None, f=font)
    put(6, 3, "K", f=font)
    put(6, 4, "N", f=font)
    put(6, 5, "R", f=font)
    put(6, 6, "L", f=font, fill=sat)
    put(6, 7, "P", f=font, fill=sun)
    put(7, 1, "Töötaja nimi", f=font_bold)
    put(7, 3, 1, f=font)
    put(7, 34, "KOKKU", f=font_bold)
    put(6, 34, "TUNDE", f=font_bold)
    put(8, 1, "Töötaja 1", f=font)
    put(8, 3, None, f=font_small)
    put(9, 3, 12, f=font)


def build_wishes_section(ws, template, months: tuple[int, ...], _year: int) -> None:
    """Ülemine soovide plokk: rida 1 pealkiri, rida 2 kuud, read 3–7 töötajad × kuu tühjad kastid."""
    t = template
    ref_title = t.cell(5, 1)
    ref_kuu = t.cell(7, 1)
    ref_month_hdr = t.cell(6, 3)
    ref_emp = t.cell(8, 1)

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=3)
    c = ws.cell(1, 1, WISH_TITLE)
    _copy_cell_style(ref_title, c)
    c.font = copy(ref_title.font)
    c.alignment = Alignment(horizontal="left", vertical="center")

    ws.cell(2, 1, WISH_KUU_LABEL)
    _copy_cell_style(ref_kuu, ws.cell(2, 1))
    ws.cell(2, 1).alignment = Alignment(horizontal="left", vertical="center")

    n = len(months)
    for j, m in enumerate(months):
        c1 = 2 + j * WISH_BLOCK_WIDTH
        c2 = c1 + WISH_BLOCK_WIDTH - 1
        ws.merge_cells(start_row=2, start_column=c1, end_row=2, end_column=c2)
        cell = ws.cell(2, c1, MONTH_NAMES_ET[m])
        _copy_cell_style(ref_month_hdr, cell)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.font = copy(ref_month_hdr.font)

    for ei, name in enumerate(EMPLOYEES):
        r = 3 + ei
        ws.cell(r, 1, name)
        _copy_cell_style(ref_emp, ws.cell(r, 1))
        ws.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for j in range(n):
            c1 = 2 + j * WISH_BLOCK_WIDTH
            c2 = c1 + WISH_BLOCK_WIDTH - 1
            ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
            top = ws.cell(r, c1)
            _copy_cell_style(ref_month_hdr, top)
            top.value = None
            top.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def build_quarter_worksheet(ws, template, year: int, quarter: int) -> None:
    """Täidab töölehe: soovid + kõik kvartali kuud kalendrina."""
    months = QUARTER_MONTHS[quarter]
    _apply_column_widths(template, ws)
    _uniform_columns_c_to_ag(ws, template)
    ws.sheet_format.defaultRowHeight = template.sheet_format.defaultRowHeight
    ws.sheet_view.showGridLines = template.sheet_view.showGridLines

    build_wishes_section(ws, template, months, year)

    row = FIRST_CALENDAR_ROW
    for m in months:
        build_month_block(ws, template, year, m, row)
        row += MONTH_BLOCK_ROWS + GAP_ROWS_BETWEEN_MONTHS


def ensure_style_template(wb) -> None:
    """Tagab, et mallileht Sheet1 on olemas ja stiilankrud on olemas."""
    if SHEET_TEMPLATE not in wb.sheetnames:
        ws = wb.create_sheet(SHEET_TEMPLATE)
    else:
        ws = wb[SHEET_TEMPLATE]
    c = ws.cell(6, 6)
    ok = False
    if c.fill and c.fill.patternType == "solid" and c.fill.start_color:
        rgb = c.fill.start_color.rgb
        if rgb == "FF00B0F0":
            ok = True
    if not ok:
        init_style_template_sheet(ws)
