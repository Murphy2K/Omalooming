from __future__ import annotations

"""
extract_context.py - Eelmise kuu konteksti ekstraktimine.

Loeb täidetud kuust andmed ja salvestab AI-le arusaadavas formaadis.

Kasutamine:
  python extract_context.py
  
Väljund:
  prev_month_context.txt - Eelmise kuu andmed
"""

from pathlib import Path
from openpyxl import load_workbook
from datetime import date
import calendar

from create_kvartal_sheet import WORKBOOK_NAME, MONTH_NAMES_ET
from kvartalid import QUARTER_MONTHS, quarter_and_year_for_date


EMPLOYEES = ("Tööline 2", "Tööline 1", "Tööline 3", "Tööline 5", "Tööline 4")
SHIFT_HOURS = {"P": 12, "Ö": 12, "V": 0}


def _workbook_path() -> Path:
    return Path(__file__).resolve().parent / WORKBOOK_NAME


def _get_month_start_row(month_index: int) -> int:
    """Kuu ploki algusrida."""
    CALENDAR_START_ROW = 9
    MONTH_BLOCK_HEIGHT = 13
    MONTH_GAP = 1
    return CALENDAR_START_ROW + month_index * (MONTH_BLOCK_HEIGHT + MONTH_GAP)


def _get_employee_rows(month_start_row: int, employee_index: int) -> tuple[int, int]:
    """Töötaja vahetuse ja tunnirea."""
    first = month_start_row + 3
    sr = first + employee_index * 2
    return sr, sr + 1


def _parse_wishes_from_text(wish_text: str, year: int, month: int) -> set[int]:
    """Parseib vabade päevade soovid tekstist (toetab komad ja vahemikke).

    Näited:
    - "5,10,15" → {5, 10, 15}
    - "5-8" → {5, 6, 7, 8}
    - "5-8,10,15-17" → {5, 6, 7, 8, 10, 15, 16, 17}
    """
    if not wish_text:
        return set()

    free_days = set()
    parts = str(wish_text).split(",")

    for part in parts:
        part = part.strip()
        if "-" in part:
            # Vahemik: "5-8" → [5, 6, 7, 8]
            try:
                start, end = part.split("-")
                start_day = int(start.strip())
                end_day = int(end.strip())
                for day in range(start_day, end_day + 1):
                    free_days.add(day)
            except (ValueError, AttributeError):
                pass
        else:
            # Üksik päev: "5"
            try:
                free_days.add(int(part))
            except (ValueError, AttributeError):
                pass
    
    return free_days


def _read_wishes_block(ws, month: int, year: int) -> dict[str, set[int]]:
    """Loeb vabade päevade soovid eraldi vahendiblokist (A3:S7).

    Struktuuri:
    A3: Tööline 2,    B3:G3 - Aprilli soovid,    H3:M3 - Mai soovid,    N3:S3 - Juuni soovid
    A4: Tööline 1,     B4:G4 - Aprilli soovid,    H4:M4 - Mai soovid,    N4:S4 - Juuni soovid
    ...
    """
    wishes = {emp: set() for emp in EMPLOYEES}

    wishes_start_row = 3

    # Kuude veergude vahemikud
    month_cols = {
        4: (2, 7),    # Aprill: B3:G3 (veerud 2-7)
        5: (8, 13),   # Mai: H3:M3 (veerud 8-13)
        6: (14, 19)   # Juuni: N3:S3 (veerud 14-19)
    }

    if month not in month_cols:
        return wishes

    start_col, end_col = month_cols[month]

    for emp_idx, emp_name in enumerate(EMPLOYEES):
        row = wishes_start_row + emp_idx

        # Loe kõik veerud selle kuu jaoks ja koonda tekst
        wish_text = ""
        for col in range(start_col, end_col + 1):
            cell_value = ws.cell(row, col).value
            if cell_value:
                wish_text += "," + str(cell_value)

        if wish_text:
            # Eemalda esialgne koma
            wish_text = wish_text.lstrip(",")
            wishes[emp_name] = _parse_wishes_from_text(wish_text, year, month)

    return wishes


def extract_month_data(ws, year: int, month: int) -> dict:
    """Ekstraktib ühe kuu andmed."""
    _, days_in_month = calendar.monthrange(year, month)
    
    # Leia kuu ploki algus
    quarter = (month - 1) // 3 + 1
    months_in_quarter = QUARTER_MONTHS[quarter]
    month_index = months_in_quarter.index(month)
    month_start_row = _get_month_start_row(month_index)
    
    data = {
        "month": MONTH_NAMES_ET[month],
        "year": year,
        "schedule": {},
        "hours": {},
        "wishes": {}
    }

    wishes_from_block = _read_wishes_block(ws, month, year)

    for emp_idx, emp_name in enumerate(EMPLOYEES):
        shift_row, hours_row = _get_employee_rows(month_start_row, emp_idx)
        
        emp_schedule = {}
        emp_hours = {}
        emp_wishes = wishes_from_block.get(emp_name, set())
        for day in range(1, days_in_month + 1):
            col = 2 + day
            
            # Loe vahetus
            shift_cell = ws.cell(shift_row, col)
            shift = shift_cell.value or "V"
            emp_schedule[day] = shift
            
            # Loe tunnid
            hours_cell = ws.cell(hours_row, col)
            hours = hours_cell.value or 0
            emp_hours[day] = hours
            
        data["schedule"][emp_name] = emp_schedule
        data["hours"][emp_name] = emp_hours
        data["wishes"][emp_name] = emp_wishes
    
    return data


def format_for_ai(data: dict) -> str:
    """Formaatib andmed AI-le arusaadavaks."""
    output = []
    output.append(f"=== {data['month']} {data['year']} KONTEKST ===\n")
    
    output.append("TÄIDETUD GRAAFIK:")
    for emp in EMPLOYEES:
        schedule = data["schedule"][emp]
        line = f"{emp:8} | "
        for day in sorted(schedule.keys()):
            shift = schedule[day]
            line += shift + " "
        output.append(line)
    
    output.append("\nTÖÖTAJATE TUNDIDE KOKKUVÕTE:")
    for emp in EMPLOYEES:
        total_hours = sum(data["hours"][emp].values())
        output.append(f"{emp:8} | Kokku: {total_hours}h")
    
    output.append("\nVABADE PÄEVADE SOOVID:")
    for emp in EMPLOYEES:
        wishes = sorted(data["wishes"][emp])
        if wishes:
            output.append(f"{emp:8} | Vabad päevad: {', '.join(str(d) for d in wishes)}")
    
    output.append("\nVIIMASED 5 PÄEVA (JÄTK-KONTEKST JÄRGMISELE KUULE):")
    output.append("Viimased päevad aitavad AI-l mõista vahetuste järjekorda")
    output.append("(pärast öövahetus peab olema vähemalt 24h enne päevavahetust):\n")
    
    _, days_in_month = calendar.monthrange(data["year"], data["month"] if isinstance(data["month"], int) else 4)
    # Leia viimased 5 päeva
    start_day = max(1, days_in_month - 4)
    
    for emp in EMPLOYEES:
        schedule = data["schedule"][emp]
        last_days = {day: schedule.get(day, "V") for day in range(start_day, days_in_month + 1) if day in schedule}
        
        line = f"{emp:8} | Viimased: "
        for day in sorted(last_days.keys()):
            line += last_days[day] + " "
        output.append(line)
    
    return "\n".join(output)


def run() -> None:
    """Ekstraktib konteksti ja salvestab faili."""
    path = _workbook_path()
    
    if not path.is_file():
        print(f"Faili '{WORKBOOK_NAME}' ei leitud!")
        return
    
    wb = load_workbook(path)
    
    # Leia kõik olemasolevad kvartalid
    quarters = []
    for sheet_name in wb.sheetnames:
        if sheet_name.startswith("KV"):
            quarters.append(sheet_name)
    
    if not quarters:
        print("Failis pole kvartaleid!")
        return
    
    # Võta viimane kvartal
    quarters.sort()
    latest_quarter = quarters[-1]
    
    print(f"Lugem: {latest_quarter}")
    ws = wb[latest_quarter]
    
    # Parsi kvartali andmed
    try:
        parts = latest_quarter.split("-")
        year = int(parts[0][2:])
        quarter = int(parts[1][1])
    except (ValueError, IndexError):
        print(f"Ei saa parseeri kvartalit: {latest_quarter}")
        return
    
    # Loe kuud ja leia viimane täidetud kuu (mille graafik on tehtud)
    months = QUARTER_MONTHS[quarter]
    completed_month = None
    
    for month_idx, month in enumerate(months):
        data = extract_month_data(ws, year, month)
        
        # Kontrolli kas see kuu on täidetud (on ka vabade päevade soove)
        has_wishes = any(len(wishes) > 0 for wishes in data["wishes"].values())
        
        if has_wishes:
            # See kuu on täidetud - salvestame selle
            completed_month = (month, data)
    
    if completed_month:
        month, data = completed_month
        print(f"\nTäidetud kuu: {data['month']} {data['year']}")
        print(f"Loeme konteksti kuu lõpust (viimased 5 päeva)...\n")
        
        # Näita konteksti
        formatted = format_for_ai(data)
        print(formatted)
        
        # Salvesta faili
        output_path = Path(__file__).resolve().parent / "prev_month_context.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(formatted)
        
        print(f"\n✓ Kontekst salvestatud: {output_path}")
        print(f"\nKasuta seda konteksti uue kuu graafiku loomiseks AI-ga!")
        return
    
    print("Ükski kuu pole täielikult täidetud (pole vabade päevade soove)!")


def main() -> None:
    run()


if __name__ == "__main__":
    main()

