from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment  # Lisatud Alignment
from openpyxl.utils import get_column_letter
from config import FILL_PAEV, FILL_OO, FILL_PUHAPAEV_PAEV, FONT_VALGE


def write_to_excel(calendars, all_shifts, filename):
    wb = Workbook()
    ws = wb.active
    ws.title = "Graafik"

    # Stiilid
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                         top=Side(style='thin'), bottom=Side(style='thin'))
    header_font = Font(bold=True)
    current_row = 1

    for i, calendar in enumerate(calendars):
        # Kuu päis
        ws.cell(row=current_row, column=1,
                value=f"{calendar['month_name']} {calendar['year']}").font = header_font
        current_row += 1

        # Päevade numbrid
        for day in range(1, calendar['days_in_month'] + 1):
            cell = ws.cell(row=current_row, column=day + 1, value=day)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='center')

        # Nädalapäevad
        current_row += 1
        for day in range(1, calendar['days_in_month'] + 1):
            cell = ws.cell(row=current_row, column=day + 1,
                           value=calendar['days'][day]['weekday'])
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='center')
            if calendar['days'][day]['weekday'] in ['L', 'P']:
                cell.fill = FILL_PUHAPAEV_PAEV
                cell.font = FONT_VALGE

        # Töötajate vahetused
        current_row += 1
        for name in all_shifts[i]:
            ws.cell(row=current_row, column=1, value=name).font = header_font

            total_hours = 0
            for day in range(1, calendar['days_in_month'] + 1):
                shift = all_shifts[i][name].get(day)
                cell = ws.cell(row=current_row, column=day + 1, value=shift)
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center')

                if shift == '07:00':
                    cell.fill = FILL_PAEV
                    total_hours += 12
                elif shift == '19:00':
                    cell.fill = FILL_OO
                    total_hours += 12

            # Kokku veerg
            ws.cell(row=current_row, column=calendar['days_in_month'] + 2,
                    value=total_hours).font = header_font
            current_row += 1

        # Tühjad read kuude vahel
        current_row += 2

    # Veeru laiused
    for col in range(1, max(c['days_in_month'] for c in calendars) + 2):
        ws.column_dimensions[get_column_letter(col)].width = 4
    ws.column_dimensions['A'].width = 10

    wb.save(filename)
