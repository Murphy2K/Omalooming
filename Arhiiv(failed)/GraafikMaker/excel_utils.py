from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font


def load_or_create_workbook(filename):
    """Laeb olemasoleva või loob uue töövihiku, tagastab (wb, created)"""
    try:
        wb = load_workbook(filename)
        print(f"Fail '{filename}' leitud ja laaditud.")
        return wb, False
    except FileNotFoundError:
        print(f"Faili '{filename}' ei leitud, luuakse uus.")
        wb = Workbook()
        # Lisa vaikimisi lehed
        _create_default_sheets(wb)
        wb.save(filename)
        return wb, True


def _create_default_sheets(wb):
    """Loob vaikimisi lehed töövihikusse"""
    # Eemalda vaikimisi 'Sheet' leht
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    # Lisa 'Vabad päevad' leht
    ws_vac = wb.create_sheet("Vabad päevad")
    ws_vac.append(["Töötaja", "Vabad päevad (nt: 1,5,12)"])
    for name in ["Tööline 1", "Tööline 2", "Tööline 3", "Tööline 4", "Tööline 5"]:
        ws_vac.append([name, ""])
    ws_vac.column_dimensions['A'].width = 15
    ws_vac.column_dimensions['B'].width = 20


def read_vacation_requests(wb):
    """Loeb vabade päevade andmeid, kui lehte pole - loob selle"""
    if "Vabad päevad" not in wb.sheetnames:
        print("Lehte 'Vabad päevad' ei leitud, luuakse uus.")
        _create_default_sheets(wb)

    ws = wb["Vabad päevad"]
    requests = {}

    for row in range(2, ws.max_row + 1):
        name = ws.cell(row=row, column=1).value
        days_str = ws.cell(row=row, column=2).value or ""

        if name:
            days = {int(d.strip()) for d in days_str.split(",") if d.strip().isdigit()}
            requests[name] = days

    return requests
