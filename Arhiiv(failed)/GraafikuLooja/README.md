# GraafikuLooja

Nutikas vahetuste planeerimise ja töögraafikute loomise süsteem.

## Kirjeldus
Süsteem aitab koostada töögraafikuid, võttes arvesse vabasid päevi, töötajate soove ja eelnevalt defineeritud reegleid (`reeglid.txt`). Võimaldab genereerida kvartalipõhiseid lehti, teisendada andmeid CSV ja Exceli vahel ning luua tehisintellekti jaoks ettevalmistatud konteksti/juhiseid (`generate_ai_prompt.py`).

## Sõltuvused

- Python 3
- `openpyxl>=3.1.0`

## Seadistamine ja käivitamine

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python esimene.py          # kalendri loomine
python generate_ai_prompt.py  # AI juhiste loomine
python write_schedule_from_csv.py  # graafiku kirjutamine CSV-st Excelisse
```
