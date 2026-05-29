from __future__ import annotations

"""
generate_ai_prompt.py - Prompti genereerimine AI-le järgmise kuu graafiku loomiseks.

Loeb:
- prev_month_context.txt (eelmise kuu lõpu kontekst)
- reeglid.txt (töögraafiku reeglid)

Genereerib prompti AI-le, et teeks järgmise kuu graafiku.

Kasutamine:
  python generate_ai_prompt.py

Väljund:
  ai_prompt.txt - Valmis prompt AI-le
"""

from pathlib import Path
import calendar
from datetime import date

from kvartalid import quarter_and_year_for_date, QUARTER_MONTHS, next_quarter
from create_kvartal_sheet import MONTH_NAMES_ET


EMPLOYEES = ("Tööline 2", "Tööline 1", "Tööline 3", "Tööline 5", "Tööline 4")


def _read_file(filename: str) -> str:
    """Loeb faili sisu."""
    path = Path(__file__).resolve().parent / filename
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _get_next_month() -> tuple[int, int, int]:
    """Leiab järgmise kuu (year, month, quarter)."""
    today = date.today()
    quarter, year = quarter_and_year_for_date(today)
    
    # Arvuta järgmine kuu
    months = QUARTER_MONTHS[quarter]
    
    if today.month == months[-1]:
        # Järgmine kvartal
        next_y, next_q = next_quarter(year, quarter)
        next_months = QUARTER_MONTHS[next_q]
        next_month = next_months[0]
        return next_y, next_month, next_q
    else:
        # Järgmine kuu samas kvartalis
        current_month_idx = months.index(today.month)
        next_month = months[current_month_idx + 1]
        return year, next_month, quarter


def run() -> None:
    """Genereerib AI prompti."""
    
    # Loe kontekst ja reeglid
    context = _read_file("prev_month_context.txt")
    rules = _read_file("reeglid.txt")
    
    # Leia järgmine kuu
    year, month, quarter = _get_next_month()
    _, days_in_month = calendar.monthrange(year, month)
    month_name = MONTH_NAMES_ET[month]
    
    # Loo prompt
    prompt = f"""# GRAAFIKU GENEREERIMINE: {month_name} {year}

## EELMISE KUU KONTEKST
Kasuta seda konteksti et mõista, kes millal tööl oli ja milliseid reegleid järgida:

{context}

---

## REEGLID JÄRGMISELE KUULE ({month_name} {year})
{rules}

---

## ÜLESANNE
Genereeri täielik töögraafik {month_name} {year} jaoks ({days_in_month} päeva).

### PIIRANGUD:
1. **Töötajate nimed**: {', '.join(EMPLOYEES)}
2. **Vahetused**: P (päev, 7-19), Ö (öö, 19-7), V (vaba)
3. **Päevade arv**: {days_in_month} päeva

### VÄLJUND FORMAT
Palun genereeri graafik selles CSV formaadis:

```
Päev,Tööline 2,Tööline 1,Tööline 3,Tööline 5,Tööline 4
1,P,V,Ö,V,V
2,V,P,V,Ö,V
3,P,V,V,V,Ö
...
{days_in_month},V,P,Ö,V,V
```

OLULINE: Igal päeval PEAB olema:
- TÄPSELT 1 inimene päevavahetuses (P)
- TÄPSELT 1 inimene öövahetuses (Ö)
- Ülejäänud on vabad (V)

### TÄIENDAV INFO
- Kämas olev kuupäev: {date.today()}
- Järgmine kuu: {month_name} {year}
- Päevade arv: {days_in_month}

Alusta graafiku genereerimisest. Näita oma mõttekäiku ja seejärel väljund CSV formaadis.
"""
    
    # Salvesta prompt
    output_path = Path(__file__).resolve().parent / "ai_prompt.txt"
    output_path.write_text(prompt, encoding="utf-8")
    
    print(f"✓ Prompt salvestatud: {output_path}\n")
    print("=" * 70)
    print(prompt)
    print("=" * 70)
    print(f"\nNüüd:")
    print(f"1. Ava {output_path}")
    print(f"2. Kopeeri sisu")
    print(f"3. Kleebi Claude-i (või muu AI mudelisse)")
    print(f"4. Kopeerid väljundi CSV-d")
    print(f"5. Salvesta faili: next_month_schedule.csv")
    print(f"6. Käivita: python write_schedule_from_csv.py")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
