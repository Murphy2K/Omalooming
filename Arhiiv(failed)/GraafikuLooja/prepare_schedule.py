from __future__ import annotations

"""
prepare_schedule.py - Järgmise kvartali graafiku ettevalmistamine.

Loob tühja kalendri järgmisele kvartalijaoks, kuhu saab märkida vabade päevade soovid.

Kasutamine:
  python prepare_schedule.py
"""

from pathlib import Path

from openpyxl import Workbook, load_workbook

from create_kvartal_sheet import SHEET_TEMPLATE, WORKBOOK_NAME
from graafiku_mall import build_quarter_worksheet, ensure_style_template, init_style_template_sheet
from kvartalid import next_quarter, quarter_sheet_title


def _workbook_path() -> Path:
    return Path(__file__).resolve().parent / WORKBOOK_NAME


def _find_latest_quarter(wb) -> tuple[int, int] | None:
    """Leiab viimase kvartali failist. Tagastab (year, quarter) või None."""
    latest = None
    
    for sheet_name in wb.sheetnames:
        if sheet_name == SHEET_TEMPLATE:
            continue
        
        try:
            # Parsi "KV2025-Q1" → (2025, 1)
            parts = sheet_name.split("-")
            year = int(parts[0][2:])  # "KV2025" → 2025
            quarter = int(parts[1][1])  # "Q1" → 1
            
            if latest is None:
                latest = (year, quarter)
            else:
                # Võrdle: kõigepealt aasta, siis kvartal
                if (year, quarter) > latest:
                    latest = (year, quarter)
        except (ValueError, IndexError):
            continue
    
    return latest


def run() -> None:
    """Loob järgmise kvartali."""
    from datetime import date
    
    path = _workbook_path()

    # Kui faili pole, loo uus
    if not path.is_file():
        print(f"Faili '{WORKBOOK_NAME}' ei leitud. Loon uue faili...")
        wb = Workbook()
        ws = wb.active
        ws.title = SHEET_TEMPLATE
        init_style_template_sheet(ws)
        wb.save(path)
        print(f"✓ Fail loodud: {path}\n")

    # Laadi fail
    wb = load_workbook(path)
    ensure_style_template(wb)
    template = wb[SHEET_TEMPLATE]

    # Leia viimane kvartal
    latest = _find_latest_quarter(wb)
    
    if latest is None:
        # Faili pole kvartaleid - loon käivas oleva kvartali
        today = date.today()
        from kvartalid import quarter_and_year_for_date
        quarter, year = quarter_and_year_for_date(today)
        print(f"Failis pole kvartaleid. Loon käivat kvartalit: Q{quarter} {year}")
    else:
        year, quarter = latest
        year_next, quarter_next = next_quarter(year, quarter)
        year, quarter = year_next, quarter_next

    name = quarter_sheet_title(year, quarter)

    if name in wb.sheetnames:
        print(f"Kvartal {name} on juba olemas!")
    else:
        print(f"Loon kvartalit: {name}")
        ws_new = wb.create_sheet(name)
        build_quarter_worksheet(ws_new, template, year, quarter)
        
        # Sorteeri lehed õiges järjekorras (viimane ees)
        _move_sheet_to_end(wb, name)
        
        wb.save(path)
        print(f"✓ Loodud: {name}")
        print(f"  Nüüd saad märkida vabade päevade soovid ja käivitada teine.py")

    wb.close()


def _move_sheet_to_end(wb, sheet_name: str) -> None:
    """Liigutab leht lõppu (enne Sheet1 malli)."""
    ws = wb[sheet_name]
    template_idx = wb.index(wb[SHEET_TEMPLATE])
    current_idx = wb.index(ws)
    
    if current_idx != template_idx - 1:
        wb.move_sheet(ws, offset=template_idx - 1 - current_idx)


def main() -> None:
    run()


if __name__ == "__main__":
    main()
