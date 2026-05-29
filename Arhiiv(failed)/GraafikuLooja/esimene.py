from __future__ import annotations

"""
esimene.py - Kalendri loomine ja haldamine.

- Kui graafik.xlsx puudub: loob faili koos jooksva kvartali tühja kalendriga.
- Kui fail on olemas: kontrollib kas jooksev kvartal on olemas (kuu nimi A tulbas).
  Kui jooksev kvartal on olemas, lisab järgmise kvartali tühja kalendri (kui seda veel pole).
"""

from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook

from create_kvartal_sheet import SHEET_TEMPLATE, WORKBOOK_NAME, MONTH_NAMES_ET
from graafiku_mall import build_quarter_worksheet, ensure_style_template, init_style_template_sheet
from kvartalid import (
    QUARTER_MONTHS,
    next_quarter,
    quarter_and_year_for_date,
    quarter_sheet_title,
)


def _workbook_path() -> Path:
    return Path(__file__).resolve().parent / WORKBOOK_NAME


def _calendar_exists(ws, year: int, quarter: int) -> bool:
    """
    Kontrollib, kas kvartali kalender on olemas, otsides kuu nimesid A tulbast.
    """
    months = QUARTER_MONTHS[quarter]
    for row in ws.iter_rows(min_col=1, max_col=1, values_only=True):
        cell_value = row[0]
        if cell_value in [MONTH_NAMES_ET[m] for m in months]:
            return True
    return False


def run() -> None:
    path = _workbook_path()
    today = date.today()
    quarter, year = quarter_and_year_for_date(today)
    ny, nq = next_quarter(year, quarter)

    name_c = quarter_sheet_title(year, quarter)
    name_n = quarter_sheet_title(ny, nq)

    if not path.is_file():
        # Loo uus fail
        print(f"Faili '{WORKBOOK_NAME}' ei leitud. Loon uue faili...")
        wb = Workbook()
        ws = wb.active
        ws.title = SHEET_TEMPLATE
        init_style_template_sheet(ws)
        wb.save(path)

        wb = load_workbook(path)
        ensure_style_template(wb)
        template = wb[SHEET_TEMPLATE]

        # Lisa jooksev kvartal
        ws_c = wb.create_sheet(name_c)
        build_quarter_worksheet(ws_c, template, year, quarter)
        print(f"Loodud: jooksev kvartal '{name_c}'")

        # Järjesta lehed
        wb.move_sheet(wb[name_c], offset=-wb.index(wb[name_c]))
        wb.save(path)
        print(f"Valmis: {path}")
        return

    # Fail on olemas
    print(f"Fail '{WORKBOOK_NAME}' leitud.")
    wb = load_workbook(path)
    ensure_style_template(wb)
    template = wb[SHEET_TEMPLATE]

    # Kontrolli jooksev kvartal
    if name_c not in wb.sheetnames:
        print(f"Jooksev kvartal '{name_c}' puudub. Loon...")
        ws_c = wb.create_sheet(name_c)
        build_quarter_worksheet(ws_c, template, year, quarter)
        wb.move_sheet(wb[name_c], offset=-wb.index(wb[name_c]))
        wb.save(path)
        print(f"Loodud: '{name_c}'")
    else:
        ws_c = wb[name_c]
        print(f"Jooksev kvartal '{name_c}' on olemas.")

        # Kontrolli kas jooksev kvartal on täidetud (kuu nimed A tulbas)
        if _calendar_exists(ws_c, year, quarter):
            print(f"Kalender on täidetud.")

            # Lisa järgmine kvartal kui puudub
            if name_n not in wb.sheetnames:
                print(f"Lisan järgmise kvartali '{name_n}'...")
                ws_n = wb.create_sheet(name_n)
                build_quarter_worksheet(ws_n, template, ny, nq)

                # Järjesta: jooksev esimene, järgmine teine
                wb.move_sheet(wb[name_c], offset=-wb.index(wb[name_c]))
                target = 1
                idx = wb.index(wb[name_n])
                if idx != target:
                    wb.move_sheet(wb[name_n], offset=target - idx)

                wb.save(path)
                print(f"Loodud: järgmine kvartal '{name_n}'")
            else:
                print(f"Järgmine kvartal '{name_n}' on juba olemas.")
        else:
            print(f"Kalender on tühi. Järgmist kvartalit ei lisata veel.")

    print(f"\nValmis: {path}")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
