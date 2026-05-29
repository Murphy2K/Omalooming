# Kiirusetest

Interneti kiiruse perioodiline mõõtja ja Excelisse logija.

## Kirjeldus
See skript teostab perioodiliselt (iga 15 minuti järel) internetikiiruse testi kasutades Pythoni `speedtest` teeki. Tulemused (alla- ja üleslaadimiskiirus, ping ja kellaaeg) salvestatakse Exceli faili `internet_speed_log.xlsx` kasutades Pandas ja openpyxl teeke.

## Sõltuvused
- Python 3
- `speedtest-cli`, `pandas`, `schedule`, `openpyxl` (vt `requirements.txt`)

## Seadistamine ja käivitamine
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python test.py
```
