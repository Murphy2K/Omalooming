from calendar_builder import build_month_calendar
from shift_planner import plan_shifts
from excel_writer import write_to_excel
from excel_utils import load_or_create_workbook, read_vacation_requests


def main():
    # Laadi töövihik
    wb, created = load_or_create_workbook("graafik.xlsx")

    # Loe vabad päevad
    vacation_requests = read_vacation_requests(wb)

    # Genereeri 3 kuud (Jaanuar, Veebruar, Märts 2026)
    calendars = []
    all_shifts = []

    for month in range(1, 4):  # 1=Jaanuar, 2=Veebruar, 3=Märts
        calendar = build_month_calendar(2026, month)
        shifts = plan_shifts(calendar, vacation_requests)

        calendars.append(calendar)
        all_shifts.append(shifts)

    # Kirjuta kõik kolm kuud Excelisse
    write_to_excel(calendars, all_shifts, "graafik.xlsx")
    print("Graafik edukalt loodud! Kolm kuud ühel lehel.")


if __name__ == "__main__":
    main()
