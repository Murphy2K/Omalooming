# Autoklikker

Automaatne hiireklikkija Pythonis kasutades PyAutoGUI teeki.

## Kirjeldus
Programm sooritab klikke hiire praeguses asukohas määratud aja jooksul ja määratud kiirusega. Enne klikkimise algust tehakse 5-sekundiline viivitus, et kasutaja jõuaks hiire paika panna.

**NB! Turvameede (Failsafe):** Kui soovid klikkerit koheselt peatada, liiguta hiirekursor kiiresti ekraani nurka (ülemisse vasakusse, ülemisse paremasse, alumisse vasakusse või alumisse paremasse) või vajuta klahvikombinatsiooni `Ctrl + C`.

## Sõltuvused
- Python 3
- `pyautogui` (vt `requirements.txt`)

## Seadistamine ja käivitamine
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python autoklikker.py
```

Mugavamaks kasutamiseks on ka shelliskript `autoklikker.sh`, mis kasutab `ydotool`-i (ei vaja Pythoni ega PyAutoGUI-d).
