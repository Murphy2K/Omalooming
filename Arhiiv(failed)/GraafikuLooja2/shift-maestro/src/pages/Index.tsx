import { useState, useCallback } from 'react';
import { CalendarDays, Download, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { MonthPicker } from '@/components/MonthPicker';
import { FreeWishGrid } from '@/components/FreeWishGrid';
import { ScheduleView } from '@/components/ScheduleView';
import { EMPLOYEES, FreeWishes, MonthSchedule, HoursBalance } from '@/lib/scheduleTypes';
import { generateSchedule } from '@/lib/scheduleGenerator';
import { exportToExcel } from '@/lib/excelExport';

const now = new Date();

const Index = () => {
  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth());
  const [freeWishes, setFreeWishes] = useState<FreeWishes>(() => {
    const w: FreeWishes = {};
    EMPLOYEES.forEach(e => { w[e.id] = new Set(); });
    return w;
  });
  const [schedule, setSchedule] = useState<MonthSchedule | null>(null);
  const [hours, setHours] = useState<HoursBalance | null>(null);

  const handleMonthChange = (y: number, m: number) => {
    setYear(y);
    setMonth(m);
    setSchedule(null);
    setHours(null);
  };

  const toggleWish = useCallback((employeeId: string, day: number) => {
    setFreeWishes(prev => {
      const next = { ...prev };
      const set = new Set(prev[employeeId]);
      if (set.has(day)) set.delete(day);
      else set.add(day);
      next[employeeId] = set;
      return next;
    });
  }, []);

  const handleGenerate = () => {
    const result = generateSchedule(year, month, freeWishes);
    setSchedule(result.schedule);
    setHours(result.hours);
  };

  const handleExport = () => {
    if (schedule && hours) {
      exportToExcel(year, month, schedule, hours);
    }
  };

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-[1600px] mx-auto space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
              <CalendarDays className="h-6 w-6 text-primary" />
              Töögraafiku Generaator
            </h1>
            <p className="text-sm text-muted-foreground mt-1">
              5 töötajat · 24/7 katvus · 12h vahetused
            </p>
          </div>
          <MonthPicker year={year} month={month} onChange={handleMonthChange} />
        </div>

        {/* Free wishes */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">1. Märgi vabad soovid</CardTitle>
          </CardHeader>
          <CardContent>
            <FreeWishGrid
              year={year}
              month={month}
              freeWishes={freeWishes}
              onToggle={toggleWish}
            />
          </CardContent>
        </Card>

        {/* Generate button */}
        <div className="flex gap-3">
          <Button onClick={handleGenerate} size="lg" className="gap-2">
            <Sparkles className="h-4 w-4" />
            Genereeri graafik
          </Button>
          {schedule && hours && (
            <Button onClick={handleExport} variant="outline" size="lg" className="gap-2">
              <Download className="h-4 w-4" />
              Ekspordi Excelisse
            </Button>
          )}
        </div>

        {/* Generated schedule */}
        {schedule && hours && (
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">2. Genereeritud graafik</CardTitle>
            </CardHeader>
            <CardContent>
              <ScheduleView year={year} month={month} schedule={schedule} hours={hours} />
            </CardContent>
          </Card>
        )}

        {/* Legend */}
        <div className="flex flex-wrap gap-4 text-xs text-muted-foreground">
          <div className="flex items-center gap-1">
            <span className="inline-block w-4 h-4 rounded bg-shift-day/20 border border-border" /> P = Päev (12h)
          </div>
          <div className="flex items-center gap-1">
            <span className="inline-block w-4 h-4 rounded bg-shift-night/20 border border-border" /> Ö = Öö (12h)
          </div>
          <div className="flex items-center gap-1">
            <span className="inline-block w-4 h-4 rounded bg-shift-wish border border-border" /> Vaba soov
          </div>
          <div className="flex items-center gap-1">
            <span className="w-2 h-2 rounded-full bg-shift-day inline-block" /> Grupp A (päevad)
          </div>
          <div className="flex items-center gap-1">
            <span className="w-2 h-2 rounded-full bg-shift-night inline-block" /> Grupp B (ööd)
          </div>
        </div>
      </div>
    </div>
  );
};

export default Index;
