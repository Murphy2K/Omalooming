import { EMPLOYEES, Employee, MonthSchedule, FreeWishes, ShiftType, HoursBalance } from './scheduleTypes';

function getDaysInMonth(year: number, month: number): number {
  return new Date(year, month + 1, 0).getDate();
}

function isWeekend(year: number, month: number, day: number): boolean {
  const dow = new Date(year, month, day).getDay();
  return dow === 0 || dow === 6;
}

function isWeekday(year: number, month: number, day: number): boolean {
  return !isWeekend(year, month, day);
}

function calculateHours(schedule: MonthSchedule, employeeId: string, totalDays: number): number {
  let hours = 0;
  for (let d = 1; d <= totalDays; d++) {
    const shift = schedule[d]?.[employeeId];
    if (shift === 'P' || shift === 'Ö') hours += 12;
  }
  return hours;
}

/**
 * Get the current work block info for an employee ending at (or including) `day-1`.
 * Returns: { length, type } of the current consecutive block of same-type shifts,
 * or { length: 0, type: null } if the previous day was rest.
 */
function getCurrentBlock(schedule: MonthSchedule, empId: string, day: number): { length: number; type: ShiftType | null } {
  let length = 0;
  let type: ShiftType | null = null;
  for (let d = day - 1; d >= 1; d--) {
    const s = schedule[d]?.[empId];
    if (s === 'V' || !s) break;
    if (type === null) type = s;
    if (s !== type) break;
    length++;
  }
  return { length, type };
}

/**
 * Check how many rest days the employee has had before this day.
 */
function getRestDaysBefore(schedule: MonthSchedule, empId: string, day: number): number {
  let count = 0;
  for (let d = day - 1; d >= 1; d--) {
    if (schedule[d]?.[empId] === 'V') count++;
    else break;
  }
  return count;
}

/**
 * Can this employee take shift `type` on `day`?
 */
function canAssign(
  emp: Employee, day: number, type: ShiftType,
  schedule: MonthSchedule, freeWishes: FreeWishes,
  year: number, month: number, ignoreWishes: boolean
): boolean {
  // Already assigned
  if (schedule[day][emp.id] !== 'V') return false;

  // Free wish
  if (!ignoreWishes && freeWishes[emp.id]?.has(day)) return false;

  // Role constraint: Group A only does P (day shifts), except Tööline 3 can do both
  if (emp.group === 'A' && type === 'Ö') return false;
  // Group B primarily does Ö, but Tööline 3 can also do P
  if (emp.group === 'B' && type === 'P' && emp.id !== 'tooline3') return false;

  const block = getCurrentBlock(schedule, emp.id, day);

  // Max 4 consecutive shifts
  if (block.length >= 4) return false;

  // If in a block, must be same type (no mixing P and Ö in same block)
  if (block.length > 0 && block.type !== null && block.type !== type) return false;

  // After a work block (>=1 shifts), need at least 1 rest day before starting new block of different type
  // This also prevents Ö → P next day
  if (block.length === 0 && day > 1) {
    // Check what the last work block was
    const restDays = getRestDaysBefore(schedule, emp.id, day);
    if (restDays === 0) {
      // No rest days and no current block means day 1 scenario, ok
    } else if (restDays < 1) {
      // Need at least 1 rest day - but restDays is already >=1 if we got here via V
      // This is actually fine since we broke on V
    }
    // Check: if last shift before rest was Ö and rest is only 0 days, block P
    // Actually this is handled by the block type check above
  }

  // Explicit Ö → P check: if yesterday was Ö (for this employee), cannot do P today
  if (type === 'P' && day > 1 && schedule[day - 1]?.[emp.id] === 'Ö') return false;

  return true;
}

function scoreCandidateForShift(
  emp: Employee, day: number, type: ShiftType,
  schedule: MonthSchedule, totalDays: number,
  year: number, month: number
): number {
  let score = 0;
  const empHours = calculateHours(schedule, emp.id, totalDays);
  const block = getCurrentBlock(schedule, emp.id, day);

  // Strongly prefer employee with fewer hours
  score -= empHours * 3;

  // Prefer continuing a block (1-2 shifts already) over starting new one
  if (block.length >= 1 && block.length <= 2 && block.type === type) {
    score += 100; // Strong preference to continue same-type block
  }

  // Role match bonus
  if (type === 'P' && emp.group === 'A') score += 30;
  if (type === 'Ö' && emp.group === 'B') score += 30;
  if (type === 'P' && emp.id === 'tooline3') score += 10; // Tööline 3 can do P but slight preference for Ö

  // Penalize long blocks
  if (block.length >= 3) score -= 50;

  // After good rest (2+ days), bonus to start working
  const restBefore = getRestDaysBefore(schedule, emp.id, day);
  if (restBefore >= 2 && block.length === 0) score += 40;
  if (restBefore >= 1 && block.length === 0) score += 20;

  return score;
}

export function generateSchedule(year: number, month: number, freeWishes: FreeWishes): { schedule: MonthSchedule; hours: HoursBalance } {
  const totalDays = getDaysInMonth(year, month);
  const schedule: MonthSchedule = {};
  const hours: HoursBalance = {};

  // Initialize all days to V (free)
  for (let d = 1; d <= totalDays; d++) {
    schedule[d] = {};
    EMPLOYEES.forEach(e => { schedule[d][e.id] = 'V'; });
  }

  // Day shift candidates: Group A + Tööline 3
  const dayPool = EMPLOYEES.filter(e => e.group === 'A' || e.id === 'tooline3');
  // Night shift candidates: Group B
  const nightPool = EMPLOYEES.filter(e => e.group === 'B');

  // Assign shifts day by day, alternating P first then Ö
  for (let d = 1; d <= totalDays; d++) {
    // === Assign DAY shift (P) ===
    assignShift(d, 'P', dayPool, schedule, freeWishes, totalDays, year, month, false);
    // === Assign NIGHT shift (Ö) ===
    assignShift(d, 'Ö', nightPool, schedule, freeWishes, totalDays, year, month, false);
  }

  // Verification pass: ensure every day has 1P and 1Ö
  for (let d = 1; d <= totalDays; d++) {
    const hasP = EMPLOYEES.some(e => schedule[d][e.id] === 'P');
    const hasO = EMPLOYEES.some(e => schedule[d][e.id] === 'Ö');

    if (!hasP) {
      // Try all employees, ignore wishes
      assignShift(d, 'P', dayPool, schedule, freeWishes, totalDays, year, month, true);
      if (!EMPLOYEES.some(e => schedule[d][e.id] === 'P')) {
        assignShift(d, 'P', EMPLOYEES, schedule, freeWishes, totalDays, year, month, true);
      }
    }
    if (!hasO) {
      assignShift(d, 'Ö', nightPool, schedule, freeWishes, totalDays, year, month, true);
      if (!EMPLOYEES.some(e => schedule[d][e.id] === 'Ö')) {
        assignShift(d, 'Ö', EMPLOYEES, schedule, freeWishes, totalDays, year, month, true);
      }
    }
  }

  // Calculate final hours
  EMPLOYEES.forEach(e => {
    hours[e.id] = calculateHours(schedule, e.id, totalDays);
  });

  return { schedule, hours };
}

function assignShift(
  day: number, type: ShiftType, pool: Employee[],
  schedule: MonthSchedule, freeWishes: FreeWishes,
  totalDays: number, year: number, month: number,
  ignoreWishes: boolean
) {
  const candidates = pool
    .filter(e => canAssign(e, day, type, schedule, freeWishes, year, month, ignoreWishes))
    .map(e => ({
      employee: e,
      score: scoreCandidateForShift(e, day, type, schedule, totalDays, year, month)
    }))
    .sort((a, b) => b.score - a.score);

  if (candidates.length > 0) {
    schedule[day][candidates[0].employee.id] = type;
  }
}
