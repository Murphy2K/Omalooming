from datetime import datetime, timedelta
from config import TOOTAJAD


def plan_shifts(calendar, vacation_requests):
    shifts = {name: {} for name in TOOTAJAD['Päev'] + TOOTAJAD['Öö']}
    päev_töötajad = TOOTAJAD['Päev']
    öö_töötajad = TOOTAJAD['Öö']

    # Jälgimise muutujad
    last_shift_type = {name: None for name in päev_töötajad + öö_töötajad}
    last_shift_end = {name: datetime(calendar['year'], 1, 1) - timedelta(days=2)
                      for name in päev_töötajad + öö_töötajad}
    weekend_counts = {name: 0 for name in päev_töötajad}
    consecutive_days = {name: 0 for name in päev_töötajad + öö_töötajad}

    # Algväärtustused
    current_päev_töötaja = päev_töötajad[0]
    current_öö_töötaja = öö_töötajad[0]

    for day in range(1, calendar['days_in_month'] + 1):
        current_date = datetime(calendar['year'], calendar['days'][1]['month'], day)
        day_info = calendar['days'][day]
        is_weekend = day_info['weekday'] in ['L', 'P']

        # 1. PÄEVATÖÖTAJA VALIK
        päev_töötaja = None

        # Nädalavahetuse erireeglid
        if is_weekend:
            # Kui päevatöötaja on juba oma nädalavahetuse teinud
            if any(count >= 1 for count in weekend_counts.values()):
                # Otsi sobivat öötöötajat
                for candidate in öö_töötajad:
                    # Kontrolli, kas pole puhkusel ja on piisav puhkeaeg
                    if day not in vacation_requests.get(candidate, set()):
                        # Kontrolli vahetuste tüüpe
                        if last_shift_type[candidate] != 'day' or \
                                (current_date - last_shift_end[candidate]) >= timedelta(hours=12):
                            päev_töötaja = candidate
                            break
                if päev_töötaja is None:
                    päev_töötaja = current_päev_töötaja
            else:
                # Vahelduvad päevatöötajad
                week_num = current_date.isocalendar()[1]
                päev_töötaja = päev_töötajad[week_num % 2]
                weekend_counts[päev_töötaja] = 1  # Märgi ühe nädalavahetusena
        else:
            # Tööpäevadel kasuta jooksvaid töötajaid
            päev_töötaja = current_päev_töötaja

        # 2. ÖÖTÖÖTAJA VALIK
        öö_töötaja = current_öö_töötaja

        # 3. VAHETUSTE MÄÄRAMINE
        # Päevatöö (ainult sama tüüpi vahetused või piisav puhkeaeg)
        if päev_töötaja and day not in vacation_requests.get(päev_töötaja, set()):
            # Kontrolli puhkeaega erinevate vahetuste tüüpide vahel
            if last_shift_type[päev_töötaja] == 'night' and \
                    (current_date - last_shift_end[päev_töötaja]) < timedelta(hours=12):
                pass  # Ei saa päeva vahetust pärast ööd
            else:
                shifts[päev_töötaja][day] = '07:00'
                last_shift_type[päev_töötaja] = 'day'
                last_shift_end[päev_töötaja] = current_date.replace(hour=19)
                consecutive_days[päev_töötaja] += 1

                # Vaheta päevatöötajat 2-3 päeva järel
                if consecutive_days[päev_töötaja] >= 3:
                    current_päev_töötaja = päev_töötajad[1] if current_päev_töötaja == päev_töötajad[0] else \
                    päev_töötajad[0]
                    consecutive_days[päev_töötaja] = 0

        # Öötöö (sama tüüpi vahetused on alati lubatud)
        if öö_töötaja and öö_töötaja != päev_töötaja and day not in vacation_requests.get(öö_töötaja, set()):
            # Kontrolli puhkeaega erinevate vahetuste tüüpide vahel
            if last_shift_type[öö_töötaja] == 'day' and \
                    (current_date.replace(hour=19) - last_shift_end[öö_töötaja]) < timedelta(hours=12):
                pass  # Ei saa öö vahetust pärast päeva
            else:
                shifts[öö_töötaja][day] = '19:00'
                last_shift_type[öö_töötaja] = 'night'
                last_shift_end[öö_töötaja] = current_date.replace(hour=7) + timedelta(days=1)
                consecutive_days[öö_töötaja] += 1

                # Vaheta öötöötajat 2-3 öö järel
                if consecutive_days[öö_töötaja] >= 3:
                    current_idx = öö_töötajad.index(current_öö_töötaja)
                    current_öö_töötaja = öö_töötajad[(current_idx + 1) % len(öö_töötajad)]
                    consecutive_days[öö_töötaja] = 0

    return shifts
