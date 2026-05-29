import { EMPLOYEES, MonthSchedule, HoursBalance } from '@/lib/scheduleTypes';

const DAY_ABBR = ['P', 'E', 'T', 'K', 'N', 'R', 'L'];

interface ScheduleViewProps {
  year: number;
  month: number;
  schedule: MonthSchedule;
  hours: HoursBalance;
}

function ShiftCell({ shift }: { shift: string }) {
  const base = 'px-1 py-2 text-center font-semibold text-xs border border-border';
  if (shift === 'P') return <td className={`${base} bg-shift-day/20 text-foreground`}>P</td>;
  if (shift === 'Ö') return <td className={`${base} bg-shift-night/20 text-foreground`}>Ö</td>;
  return <td className={`${base} text-muted-foreground`}>—</td>;
}

export function ScheduleView({ year, month, schedule, hours }: ScheduleViewProps) {
  const totalDays = new Date(year, month + 1, 0).getDate();
  const days = Array.from({ length: totalDays }, (_, i) => i + 1);

  const avgHours = Object.values(hours).reduce((a, b) => a + b, 0) / EMPLOYEES.length;

  return (
    <div className="overflow-x-auto">
      <table className="border-collapse text-sm w-full">
        <thead>
          <tr>
            <th className="sticky left-0 bg-card z-10 px-3 py-2 text-left font-medium text-muted-foreground border border-border">
              Töötaja
            </th>
            {days.map(d => {
              const dow = new Date(year, month, d).getDay();
              const weekend = dow === 0 || dow === 6;
              return (
                <th
                  key={d}
                  className={`px-1 py-1 text-center font-medium border border-border min-w-[36px] ${
                    weekend ? 'bg-muted text-muted-foreground' : 'text-foreground'
                  }`}
                >
                  <div className="text-xs">{DAY_ABBR[dow]}</div>
                  <div>{d}</div>
                </th>
              );
            })}
            <th className="px-3 py-2 text-center font-medium text-muted-foreground border border-border">
              Tunnid
            </th>
          </tr>
        </thead>
        <tbody>
          {EMPLOYEES.map(emp => (
            <tr key={emp.id}>
              <td className="sticky left-0 bg-card z-10 px-3 py-2 font-medium border border-border whitespace-nowrap">
                <span className={`inline-block w-2 h-2 rounded-full mr-2 ${
                  emp.group === 'A' ? 'bg-shift-day' : 'bg-shift-night'
                }`} />
                {emp.name}
              </td>
              {days.map(d => (
                <ShiftCell key={d} shift={schedule[d]?.[emp.id] || 'V'} />
              ))}
              <td className="px-3 py-2 text-center font-bold border border-border">
                <span className={
                  Math.abs(hours[emp.id] - avgHours) > 12
                    ? 'text-destructive'
                    : 'text-foreground'
                }>
                  {hours[emp.id]}h
                </span>
              </td>
            </tr>
          ))}
          {/* Coverage summary row */}
          <tr className="bg-muted/30">
            <td className="sticky left-0 bg-muted/30 z-10 px-3 py-1 text-xs font-medium text-muted-foreground border border-border">
              Päev / Öö
            </td>
            {days.map(d => {
              const dayCount = EMPLOYEES.filter(e => schedule[d]?.[e.id] === 'P').length;
              const nightCount = EMPLOYEES.filter(e => schedule[d]?.[e.id] === 'Ö').length;
              const ok = dayCount >= 1 && nightCount >= 1;
              return (
                <td key={d} className={`px-1 py-1 text-center text-xs border border-border ${ok ? 'text-accent' : 'text-destructive font-bold'}`}>
                  {dayCount}/{nightCount}
                </td>
              );
            })}
            <td className="border border-border" />
          </tr>
        </tbody>
      </table>

      {/* Hours balance summary */}
      <div className="mt-4 flex gap-4 flex-wrap">
        {EMPLOYEES.map(emp => {
          const diff = hours[emp.id] - avgHours;
          return (
            <div key={emp.id} className="bg-card border border-border rounded-md px-3 py-2 text-sm">
              <span className="font-medium">{emp.name}</span>
              <span className="ml-2 text-muted-foreground">{hours[emp.id]}h</span>
              <span className={`ml-1 text-xs ${Math.abs(diff) > 12 ? 'text-destructive' : 'text-accent'}`}>
                ({diff > 0 ? '+' : ''}{diff.toFixed(0)}h)
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
