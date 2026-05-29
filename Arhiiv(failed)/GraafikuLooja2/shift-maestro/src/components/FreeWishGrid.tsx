import { EMPLOYEES, FreeWishes } from '@/lib/scheduleTypes';

const DAY_ABBR = ['P', 'E', 'T', 'K', 'N', 'R', 'L'];

interface FreeWishGridProps {
  year: number;
  month: number;
  freeWishes: FreeWishes;
  onToggle: (employeeId: string, day: number) => void;
}

export function FreeWishGrid({ year, month, freeWishes, onToggle }: FreeWishGridProps) {
  const totalDays = new Date(year, month + 1, 0).getDate();
  const days = Array.from({ length: totalDays }, (_, i) => i + 1);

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
                <span className="text-xs text-muted-foreground ml-1">({emp.group})</span>
              </td>
              {days.map(d => {
                const isWish = freeWishes[emp.id]?.has(d);
                const dow = new Date(year, month, d).getDay();
                const weekend = dow === 0 || dow === 6;
                return (
                  <td
                    key={d}
                    className={`border border-border text-center cursor-pointer transition-colors hover:opacity-80 ${
                      isWish
                        ? 'bg-shift-wish'
                        : weekend
                        ? 'bg-muted/50'
                        : 'bg-card'
                    }`}
                    onClick={() => onToggle(emp.id, d)}
                  >
                    {isWish && <span className="text-xs">🟢</span>}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-xs text-muted-foreground mt-2">
        💡 Kliki lahtril, et märkida vaba soov (roheline = vaba soov)
      </p>
    </div>
  );
}
