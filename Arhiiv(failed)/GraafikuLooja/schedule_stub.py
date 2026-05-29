from __future__ import annotations

import calendar
from datetime import date

from openpyxl.styles import PatternFill

from kvartalid import QUARTER_MONTHS
from vabad_paevad import parse_free_day_wishes
from wishes_io import iter_wish_top_left_cells, cell_effective_value
from create_kvartal_sheet import MONTH_NAMES_ET

SHIFT_HOURS = {"P": 12, "O": 12, "V": 0}
HOURS_PER_SHIFT = 12
WISH_FILL = PatternFill(fill_type="solid", fgColor="FF90EE90")
DAY_ONLY_EMPLOYEES = {0, 1}
NIGHT_PREFERRED_EMPLOYEES = {2, 3, 4}
CALENDAR_START_ROW = 9
MONTH_BLOCK_HEIGHT = 13
MONTH_GAP = 1
HOURS_TOLERANCE = 12


def _read_employee_wishes(ws, months, year):
    wishes = {}
    wish_cells = list(iter_wish_top_left_cells(ws, months))
    for emp_idx in range(5):
        wishes[emp_idx] = {}
        for month_idx, month in enumerate(months):
            cell_idx = emp_idx * len(months) + month_idx
            if cell_idx < len(wish_cells):
                row, col = wish_cells[cell_idx]
                wish_text = cell_effective_value(ws, row, col)
                if wish_text:
                    wishes[emp_idx][month] = parse_free_day_wishes(wish_text, year, month)
                else:
                    wishes[emp_idx][month] = frozenset()
            else:
                wishes[emp_idx][month] = frozenset()
    return wishes


def _month_norm(year, month, emp, wishes):
    _, days = calendar.monthrange(year, month)
    free = len(wishes.get(emp, {}).get(month, frozenset()))
    return (days - free) * HOURS_PER_SHIFT


def _quarter_norm(year, months, emp, wishes):
    return sum(_month_norm(year, m, emp, wishes) for m in months)


def _total_hours(schedule):
    h = {e: 0 for e in range(5)}
    for ms in schedule.values():
        for e, es in ms.items():
            for s in es.values():
                h[e] += SHIFT_HOURS.get(s, 0)
    return h


def _month_hours(schedule, month):
    h = {e: 0 for e in range(5)}
    for e, es in schedule.get(month, {}).items():
        for s in es.values():
            h[e] += SHIFT_HOURS.get(s, 0)
    return h


def _streak(emp, month, day, schedule):
    count = 0
    d = day - 1
    while d >= 1:
        if schedule[month][emp].get(d, "V") in ("P", "O"):
            count += 1
            d -= 1
        else:
            break
    return count


def _streak_type(emp, month, day, schedule):
    d = day - 1
    while d >= 1:
        s = schedule[month][emp].get(d, "V")
        if s in ("P", "O"):
            return s
        elif s == "V":
            break
        d -= 1
    return None


def _min_rest_ok(emp, month, day, schedule):
    """
    Kontrollib kas minimaalne puhkeaeg on täidetud.
    Reegel: pärast 2-3 päevast blokki peab olema vähemalt 1 vaba päev.
    Ehk: kui eile oli tööl JA eel-eile oli tööl JA kolm päeva tagasi oli tööl
    siis täna EI SAA tööle (streak on 3+).
    Kui eile oli tööl aga eel-eile oli vaba - siis võib täna tööle (streak on 1, jätkab).
    """
    s = _streak(emp, month, day, schedule)
    # Kui streak on 3 või rohkem - blokk täis, peab puhkama
    if s >= 3:
        return False
    return True


def _can_assign(emp, month, day, shift, schedule, wishes, year):
    # Vabade päevade soovid
    if day in wishes.get(emp, {}).get(month, frozenset()):
        return False
    # Roll: töötajad 1-2 mitte kunagi öösel
    if shift == "O" and emp in DAY_ONLY_EMPLOYEES:
        return False
    # Sama päev ei saa kahte vahetust
    if shift == "O" and schedule[month][emp][day] == "P":
        return False
    if shift == "P" and schedule[month][emp][day] == "O":
        return False
    # Streaki kontroll: max 3 päeva järjest
    if not _min_rest_ok(emp, month, day, schedule):
        return False
    # Nädalavahetuse reegel töötajatele 1-2: max 1 terve nädalavahetus kuus
    d = date(year, month, day)
    if d.weekday() >= 5 and shift == "P" and emp in DAY_ONLY_EMPLOYEES:
        count = 0
        for cd in range(1, day):
            cdate = date(year, month, cd)
            if cdate.weekday() == 5:
                sun = cd + 1
                if sun <= calendar.monthrange(year, month)[1]:
                    if (schedule[month][emp].get(cd, "V") in ("P", "O")
                            and schedule[month][emp].get(sun, "V") in ("P", "O")):
                        count += 1
        if count >= 1:
            return False
    return True


def _month_row(idx):
    return CALENDAR_START_ROW + idx * (MONTH_BLOCK_HEIGHT + MONTH_GAP)


def _emp_rows(month_row, emp_idx):
    first = month_row + 3
    sr = first + emp_idx * 2
    return sr, sr + 1


def _assign_block(emp, month, start_day, shift, block_len, schedule, wishes, year):
    """Proovib määrata töötajale järjestikuse bloki (sama vahetus)."""
    _, days = calendar.monthrange(year, month)
    assigned = 0
    for d in range(start_day, min(start_day + block_len, days + 1)):
        if _can_assign(emp, month, d, shift, schedule, wishes, year):
            schedule[month][emp][d] = shift
            assigned += 1
        else:
            break
    return assigned


def _best_block_candidate(cands, shift, month, start_day, schedule, wishes, year, qnorms, mnorms):
    """Valib parima kandidaadi 3-päevaseks blokiks."""
    cur_h = _total_hours(schedule)
    cur_mh = _month_hours(schedule, month)
    _, days = calendar.monthrange(year, month)

    def score(e):
        block = 0
        for d in range(start_day, min(start_day + 3, days + 1)):
            if _can_assign(e, month, d, shift, schedule, wishes, year):
                block += 1
            else:
                break
        p = (3 - block) * 10
        p -= (qnorms[e] - cur_h[e]) * 0.3
        p -= (mnorms[e] - cur_mh[e]) * 0.1
        return p

    return min(cands, key=score)



def _generate(year, months, wishes):
    # Initsialiseerime graafiku
    schedule = {}
    for month in months:
        schedule[month] = {}
        for emp in range(5):
            schedule[month][emp] = {}
            _, days = calendar.monthrange(year, month)
            for day in range(1, days + 1):
                schedule[month][emp][day] = "V"

    qnorms = {e: _quarter_norm(year, months, e, wishes) for e in range(5)}
    print(f"Kvartali normid: { {e+1: v for e,v in qnorms.items()} }")

    # Rotatsioon algab: päeval 1-2 vahelduvad, öösel 3-5 vahelduvad
    # day_rotation: 0 = töötaja 1 kord, 1 = töötaja 2 kord
    # night_rotation: 0=töötaja3, 1=töötaja4, 2=töötaja5
    day_rot = 0   # kumba töötajat 1-2 on praegu kord
    night_rot = 0  # kumba töötajat 3-5 on praegu kord

    # Hoiame meeles mitu nädalavahetuse päeva on igal töötajal 1-2 kasutatud
    we_used = {0: 0, 1: 0}  # {emp: count}

    for month in months:
        print(f"\n=== {MONTH_NAMES_ET[month]} {year} ===")
        _, days = calendar.monthrange(year, month)
        mnorms = {e: _month_norm(year, month, e, wishes) for e in range(5)}

        # Lähtestame nädalavahetuste kasutuse iga kuu alguses
        we_used = {0: 0, 1: 0}

        # Planeerime päev-päeva häaval
        day = 1
        day_block_left = 0   # mitu päeva veel praegusel päevarotatsiooni töötajal jääb
        night_block_left = 0  # mitu ööd veel praegusel öörotatsiooni töötajal jääb

        while day <= days:
            d = date(year, month, day)
            is_we = d.weekday() >= 5  # laupäev või pühapäev
            cur_h = _total_hours(schedule)

            # --- PÄEVAVAHETUS ---
            p_emp = list(DAY_ONLY_EMPLOYEES)[day_rot]  # praegune rotatsioonitöötaja

            if is_we:
                # Nädalavahetuse päev
                # Kas praegusel rotatsiooni töötajal on nädalavahetuse päevi varuks?
                can_we = (
                    we_used[day_rot] < 2  # kuni 2 nädalavahetuse päeva kuus (L+P)
                    and _can_assign(p_emp, month, day, "P", schedule, wishes, year)
                )
                if can_we:
                    schedule[month][p_emp][day] = "P"
                    we_used[day_rot] += 1
                    day_block_left -= 1
                    if day_block_left <= 0:
                        # Blokk lõppes, vaheta rotatsiooni
                        day_rot = 1 - day_rot
                        day_block_left = 3
                else:
                    # Töötaja 1-2 ei saa → töötaja 3-5 katab MÕLEMAD nädalavahetuse päevad
                    we_cands = [e for e in NIGHT_PREFERRED_EMPLOYEES
                                if _can_assign(e, month, day, "P", schedule, wishes, year)
                                and schedule[month][e][day] != "O"]
                    if we_cands:
                        best = min(we_cands, key=lambda e: cur_h[e])
                        schedule[month][best][day] = "P"
                        # Kui laupäev, määra sama töötaja ka pühapäevale
                        if d.weekday() == 5:  # laupäev
                            sun = day + 1
                            _, mdays = calendar.monthrange(year, month)
                            if sun <= mdays and _can_assign(best, month, sun, "P", schedule, wishes, year):
                                schedule[month][best][sun] = "P"
                    else:
                        print(f"  VIGA: Nädalavahetuse päev {day} katmata!")
            else:
                # Tööpäev - rotatsioon
                if day_block_left <= 0:
                    day_block_left = 3  # alusta uus blokk

                if _can_assign(p_emp, month, day, "P", schedule, wishes, year):
                    schedule[month][p_emp][day] = "P"
                    day_block_left -= 1
                    if day_block_left <= 0:
                        day_rot = 1 - day_rot
                        day_block_left = 3
                else:
                    # See töötaja ei saa (vaba päev soov vms) - proovi teist
                    other = 1 - day_rot
                    other_emp = list(DAY_ONLY_EMPLOYEES)[other]
                    if _can_assign(other_emp, month, day, "P", schedule, wishes, year):
                        schedule[month][other_emp][day] = "P"
                        day_block_left -= 1
                        if day_block_left <= 0:
                            day_rot = 1 - day_rot
                            day_block_left = 3
                    else:
                        # Kumbki ei saa - töötaja 3-5 päevalepaneb
                        fb_cands = [e for e in NIGHT_PREFERRED_EMPLOYEES
                                    if _can_assign(e, month, day, "P", schedule, wishes, year)
                                    and schedule[month][e][day] != "O"]
                        if fb_cands:
                            best = min(fb_cands, key=lambda e: cur_h[e])
                            schedule[month][best][day] = "P"
                        else:
                            print(f"  VIGA: Päev {day} tööpäev katmata!")

            # --- ÖÖVAHETUS ---
            if night_block_left <= 0:
                night_block_left = 3

            n_emp = list(NIGHT_PREFERRED_EMPLOYEES)[night_rot % 3]
            if _can_assign(n_emp, month, day, "O", schedule, wishes, year) and schedule[month][n_emp][day] != "P":
                schedule[month][n_emp][day] = "O"
                night_block_left -= 1
                if night_block_left <= 0:
                    night_rot += 1
                    night_block_left = 3
            else:
                # See ei saa - vali järgmine saadaolev
                o_cands = [e for e in NIGHT_PREFERRED_EMPLOYEES
                           if _can_assign(e, month, day, "O", schedule, wishes, year)
                           and schedule[month][e][day] != "P"]
                if o_cands:
                    best = min(o_cands, key=lambda e: cur_h[e])
                    schedule[month][best][day] = "O"
                    night_block_left -= 1
                    if night_block_left <= 0:
                        night_rot += 1
                        night_block_left = 3
                else:
                    print(f"  VIGA: Päev {day} öövahetus katmata!")

            day += 1

        # Kuu statistika
        mh = _month_hours(schedule, month)
        print(f"{MONTH_NAMES_ET[month]} lõpus:")
        for e in range(5):
            diff = mh[e] - mnorms[e]
            ok = "✓" if abs(diff) <= HOURS_TOLERANCE else "⚠"
            print(f"  Töötaja {e+1}: {mh[e]}h (norm: {mnorms[e]}h, {diff:+d}h) {ok}")

    # Kvartali statistika
    th = _total_hours(schedule)
    print(f"\nKVARTALI KOKKUVÕTE:")
    for e in range(5):
        diff = th[e] - qnorms[e]
        ok = "✓" if abs(diff) <= HOURS_TOLERANCE else "⚠"
        print(f"  Töötaja {e+1}: {th[e]}h (norm: {qnorms[e]}h, {diff:+d}h) {ok}")

    return schedule


def _write(ws, year, months, schedule, wishes):
    qnorms = {e: _quarter_norm(year, months, e, wishes) for e in range(5)}
    qhours = _total_hours(schedule)

    for mi, month in enumerate(months):
        mr = _month_row(mi)
        _, days = calendar.monthrange(year, month)
        for ei in range(5):
            sr, hr = _emp_rows(mr, ei)
            emp_wishes = wishes.get(ei, {}).get(month, frozenset())
            total = 0
            for day in range(1, days + 1):
                col = 2 + day
                shift = schedule[month][ei].get(day, "V")
                hours = SHIFT_HOURS.get(shift, 0)
                sc = ws.cell(sr, col)
                hc = ws.cell(hr, col)
                if shift != "V":
                    sc.value = shift
                    hc.value = hours
                    total += hours
                else:
                    sc.value = None
                    hc.value = None
                if day in emp_wishes:
                    sc.fill = WISH_FILL
                    hc.fill = WISH_FILL
            ws.cell(hr, 34, total if total > 0 else None)

    last_row = _month_row(len(months) - 1)
    sum_row = last_row + MONTH_BLOCK_HEIGHT + 2
    ws.cell(sum_row, 1, "KVARTALI KOKKU:")
    for ei in range(5):
        r = sum_row + 1 + ei
        ws.cell(r, 1, f"Töötaja {ei + 1}")
        ws.cell(r, 2, qhours.get(ei, 0))
        ws.cell(r, 3, f"(norm: {qnorms[ei]}h)")


def try_generate_schedule(wb, ws, year, quarter):
    print(f"\nGenereerin graafiku {year}. a. {quarter}. kvartali")
    months = QUARTER_MONTHS[quarter]
    wishes = _read_employee_wishes(ws, months, year)
    schedule = _generate(year, months, wishes)
    _write(ws, year, months, schedule, wishes)
    print("Graafik genereeritud!")
