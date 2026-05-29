from __future__ import annotations

"""
teine.py - Graafiku täitmine.

- Kui graafik.xlsx puudub: ütleb käivitada esimene.py.
- Kui kalender puudub: ütleb käivitada esimene.py.
- Kui kvartal lõpeb ≤10 päeva pärast: täidab järgmise kvartali graafiku.
- Muidu: täidab jooksva kvartali graafiku.
- Vabade päevade soovide puudumisel eeldab et keegi ei soovi vabasid päevi.
"""

from datetime import date
from pathlib import Path

from openpyxl import load_workbook

from create_kvartal_sheet import SHEET_TEMPLATE, WORKBOOK_NAME, MONTH_NAMES_ET
from graafiku_mall import ensure_style_template
from kvartalid import (
    QUARTER_MONTHS,
    next_quarter,
    quarter_and_year_for_date,
    quarter_sheet_title,
)


from schedule_stub import try_generate_schedule

DAYS_BEFORE_NEXT_QUARTER = 10


def _workbook_path() -> Path:
    return Path(__file__).resolve().parent / WORKBOOK_NAME


def _calendar_exists(ws, year: int, quarter: int) -> bool:
    """Kontrollib kuu nimede olemasolu A tulbas."""
    months = QUARTER_MONTHS[quarter]
    for row in ws.iter_rows(min_col=1, max_col=1, values_only=True):
        cell_value = row[0]
        if cell_value in [MONTH_NAMES_ET[m] for m in months]:
            return True
    return False


def _days_until_quarter_end(year: int, quarter: int) -> int:
    """Arvutab päevi kvartali lõpuni."""
    import calendar
    last_month = QUARTER_MONTHS[quarter][-1]
    _, last_day = calendar.monthrange(year, last_month)
    quarter_end = date(year, last_month, last_day)
    return (quarter_end - date.today()).days


def run() -> None:
    path = _workbook_path()

    # Kontrolli faili olemasolu
    if not path.is_file():
        print(f"Viga: '{WORKBOOK_NAME}' ei leitud!")
        print(f"Käivita esmalt 'esimene.py', et luua kalender.")
        return

    wb = load_workbook(path)
    ensure_style_template(wb)

    today = date.today()
    quarter, year = quarter_and_year_for_date(today)
    ny, nq = next_quarter(year, quarter)

    name_c = quarter_sheet_title(year, quarter)
    name_n = quarter_sheet_title(ny, nq)

    # Otsusta, millist kvartalit täita
    days_left = _days_until_quarter_end(year, quarter)
    print(f"Jooksev kvartal: {name_c} ({days_left} päeva lõpuni)")

    if days_left <= DAYS_BEFORE_NEXT_QUARTER:
        # Täida järgmine kvartal
        print(f"Kvartal lõpeb {days_left} päeva pärast → täidan järgmise kvartali '{name_n}'")
        target_year, target_quarter = ny, nq
        target_name = name_n
    else:
        # Täida jooksev kvartal
        print(f"Täidan jooksva kvartali '{name_c}'")
        target_year, target_quarter = year, quarter
        target_name = name_c

    # Kontrolli, kas sihtkvartal on olemas
    if target_name not in wb.sheetnames:
        print(f"Viga: kvartal '{target_name}' puudub!")
        print(f"Käivita esmalt 'esimene.py', et luua kalender.")
        return

    ws = wb[target_name]

    # Kontrolli, kas kalender on olemas
    if not _calendar_exists(ws, target_year, target_quarter):
        print(f"Viga: kvartal '{target_name}' on tühi kalender!")
        print(f"Käivita esmalt 'esimene.py', et luua kalender.")
        return

    # Täida graafik
    print(f"\nAlustan graafiku täitmist: {target_name}")
    try_generate_schedule(wb, ws, target_year, target_quarter)
    wb.save(path)
    print(f"\nValmis: {path}")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
