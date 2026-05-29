from datetime import datetime
from calendar import monthrange


def build_month_calendar(year, month):
    month_names = ['Jaanuar', 'Veebruar', 'Märts', 'Aprill', 'Mai', 'Juuni',
                   'Juuli', 'August', 'September', 'Oktoober', 'November', 'Detsember']
    weekday_abbr = ['E', 'T', 'K', 'N', 'R', 'L', 'P']

    days_in_month = monthrange(year, month)[1]
    calendar = {
        'month_name': month_names[month - 1],
        'year': year,
        'days_in_month': days_in_month,
        'days': {}
    }

    for day in range(1, days_in_month + 1):
        weekday = datetime(year, month, day).weekday()
        calendar['days'][day] = {
            'weekday': weekday_abbr[weekday],
            'month': month
        }

    return calendar
