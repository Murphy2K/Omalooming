export type ShiftType = 'P' | 'Ö' | 'V'; // Päev, Öö, Vaba

export type EmployeeGroup = 'A' | 'B';

export interface Employee {
  id: string;
  name: string;
  group: EmployeeGroup;
}

export const EMPLOYEES: Employee[] = [
  { id: 'tooline2', name: 'Tööline 2', group: 'A' },
  { id: 'tooline1', name: 'Tööline 1', group: 'A' },
  { id: 'tooline3', name: 'Tööline 3', group: 'B' },
  { id: 'tooline5', name: 'Tööline 5', group: 'B' },
  { id: 'tooline4', name: 'Tööline 4', group: 'B' },
];

export interface DaySchedule {
  [employeeId: string]: ShiftType;
}

export interface MonthSchedule {
  [day: number]: DaySchedule; // day is 1-based
}

export interface FreeWishes {
  [employeeId: string]: Set<number>; // set of day numbers (1-based)
}

export interface HoursBalance {
  [employeeId: string]: number;
}
