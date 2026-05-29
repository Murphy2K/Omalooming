from __future__ import annotations

"""
write_schedule_from_csv.py - Graafiku kirjutamine CSV-st Excelisse.

Loeb aprill_11_30.csv ja kirjutab graafik.xlsx faili.

Kasutamine:
  python write_schedule_from_csv.py
"""

from pathlib import Path
import csv
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

from create_kvartal_sheet import WORKBOOK_NAME

EMPLOYEES = ("Tööline 2", "Tööline 1", "Tööline 3", "Tööline 5", "Tööline 4")
SHIFT_HOURS = {"P": 12, "Ö": 12, "V": 0}
WISH_FILL = PatternFill(fill_type="solid", fgColor="FF90EE90")  # Heleroheline

# Graafiku asukoht Excelis
CALENDAR_START_ROW = 9
MONTH_BLOCK_HEIGHT = 13
MONTH_GAP = 1


def _get_month_start_row(month_index: int) -> int:
    """Kuu ploki algusrida."""
    return CALENDAR_START_ROW + month_index * (MONTH_BLOCK_HEIGHT + MONTH_GAP)


def _get_employee_rows(month_start_row: int, employee_index: int) -> tuple[int, int]:
    """Töötaja vahetuse ja tunnirea."""
    first = month_start_row + 3
    sr = first + employee_index * 2
    return sr, sr + 1


def run() -> None:
    """Kirjutab CSV graafiku Excelisse."""
    
    # Loe CSV
    csv_path = Path(__file__).resolve().parent / "aprill_11_30.csv"
    if not csv_path.exists():
        print(f"CSV faili ei leitud: {csv_path}")
        return
    
    schedule_data = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            day = int(row["Päev"])
            schedule_data[day] = {
                "Tööline 2": row["Tööline 2"],
                "Tööline 1": row["Tööline 1"],
                "Tööline 3": row["Tööline 3"],
                "Tööline 5": row["Tööline 5"],
                "Tööline 4": row["Tööline 4"]
            }
    
    print(f"✓ CSV loetud: {len(schedule_data)} päeva")
    
    # Loe vabade päevade soovid Exceliest
    excel_path = Path(__file__).resolve().parent / WORKBOOK_NAME
    if not excel_path.exists():
        print(f"Excel faili ei leitud: {excel_path}")
        return
    
    wb = load_workbook(excel_path)
    ws = wb["KV2026-Q2"]  # Aprillis on kvartali 2. leht
    
    print(f"✓ Excel faili avatud: {excel_path}")
    
    # Loe vabade päevade soovid (A3:G7 ala - eraldi blokk)
    # A3: Tööline 2, B3:G3 - Aprilli soovid (komadega eraldatud)
    # A4: Tööline 1, B4:G4 - Aprilli soovid, jne
    wishes = {emp: set() for emp in EMPLOYEES}
    wishes_start_row = 3
    wishes_start_col = 2  # B veerg
    wishes_end_col = 7    # G veerg
    
    for emp_idx, emp_name in enumerate(EMPLOYEES):
        row = wishes_start_row + emp_idx
        wish_text = ""
        # Koonda kõik lahrid
        for col in range(wishes_start_col, wishes_end_col + 1):
            cell_value = ws.cell(row, col).value
            if cell_value:
                wish_text += "," + str(cell_value)
        
        # Parse soovid (komadega eraldatud: 1,2,3 või 1-3)
        if wish_text:
            wish_text = wish_text.lstrip(",")
            parts = wish_text.split(",")
            for part in parts:
                part = part.strip()
                if "-" in part:
                    # Vahemik: 1-3
                    try:
                        start, end = part.split("-")
                        for day in range(int(start.strip()), int(end.strip()) + 1):
                            wishes[emp_name].add(day)
                    except (ValueError, AttributeError):
                        pass
                else:
                    # Üksik päev
                    try:
                        wishes[emp_name].add(int(part))
                    except (ValueError, AttributeError):
                        pass
    
    print(f"✓ Vabade päevade soovid loetud:")
    for emp, days in wishes.items():
        if days:
            print(f"  {emp}: {sorted(days)}")
    
    # Aprill on kvartali 1. kuu (indeks 0)
    month_index = 0
    month_start_row = _get_month_start_row(month_index)
    
    print(f"  Kuu algus: rida {month_start_row}")
    
    # Kirjuta graafik
    updated_count = 0
    for day, shifts in schedule_data.items():
        for emp_idx, emp_name in enumerate(EMPLOYEES):
            shift = shifts[emp_name]
            
            shift_row, hours_row = _get_employee_rows(month_start_row, emp_idx)
            col = 2 + day  # C veerg algab
            
            # Kirjuta vahetus
            shift_cell = ws.cell(shift_row, col)
            shift_cell.value = shift if shift != "V" else None
            
            # Kirjuta tunnid
            hours = SHIFT_HOURS.get(shift, 0)
            hours_cell = ws.cell(hours_row, col)
            hours_cell.value = hours if hours > 0 else None
            
            # Märgi vabade päevade soovid helerohelist värvi
            if day in wishes.get(emp_name, set()):
                shift_cell.fill = WISH_FILL
                hours_cell.fill = WISH_FILL
            
            updated_count += 1
    
    # Lisa SUM funktsioon KOKKU veergu (34. veerg) iga töötaja jaoks
    print(f"\n✓ Lisand SUM funktsioonid tundide lõppu...")
    for emp_idx, emp_name in enumerate(EMPLOYEES):
        _, hours_row = _get_employee_rows(month_start_row, emp_idx)
        # KOKKU veerg on 34
        kokku_cell = ws.cell(hours_row, 34)
        # Formula: =SUM(C13:AG13) (päevad 1-31)
        # C veerg on päev 1, AG veerg on päev 31
        kokku_cell.value = f"=SUM(C{hours_row}:AG{hours_row})"
    
    # Salvesta
    wb.save(excel_path)
    print(f"✓ Graafik kirjutatud: {updated_count} lahtrit")
    print(f"✓ SUM funktsioonid lisatud")
    print(f"\n✓ VALMIS! Fail salvestatud: {excel_path}")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
