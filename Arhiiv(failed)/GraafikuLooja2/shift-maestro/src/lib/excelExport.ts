import * as XLSX from 'xlsx';
import { EMPLOYEES, MonthSchedule, HoursBalance } from './scheduleTypes';

const MONTH_NAMES_ET = [
  'Jaanuar', 'Veebruar', 'Märts', 'Aprill', 'Mai', 'Juuni',
  'Juuli', 'August', 'September', 'Oktoober', 'November', 'Detsember'
];

const DAY_NAMES_ET = ['P', 'E', 'T', 'K', 'N', 'R', 'L'];

export function exportToExcel(
  year: number, month: number, schedule: MonthSchedule, hours: HoursBalance
) {
  const wb = XLSX.utils.book_new();
  const totalDays = new Date(year, month + 1, 0).getDate();

  // Header row
  const header = ['Töötaja'];
  for (let d = 1; d <= totalDays; d++) {
    const dow = new Date(year, month, d).getDay();
    const dayName = DAY_NAMES_ET[dow];
    header.push(`${d} ${dayName}`);
  }
  header.push('Tunnid');

  const rows = [header];

  EMPLOYEES.forEach(emp => {
    const row: string[] = [emp.name];
    for (let d = 1; d <= totalDays; d++) {
      row.push(schedule[d]?.[emp.id] || 'V');
    }
    row.push(String(hours[emp.id] || 0));
    rows.push(row);
  });

  const ws = XLSX.utils.aoa_to_sheet(rows);

  // Set column widths
  ws['!cols'] = [{ wch: 12 }];
  for (let d = 1; d <= totalDays; d++) {
    ws['!cols'].push({ wch: 5 });
  }
  ws['!cols'].push({ wch: 8 });

  XLSX.utils.book_append_sheet(wb, ws, `${MONTH_NAMES_ET[month]} ${year}`);
  XLSX.writeFile(wb, `Graafik_${MONTH_NAMES_ET[month]}_${year}.xlsx`);
}
