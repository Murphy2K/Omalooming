# GooglePing

Lihtne veebiühenduse monitor ja logija.

## Kirjeldus
Skript pingib pidevalt (iga 60 sekundi järel) aadressi `google.com`. Kui ping ebaõnnestub (võrguühendus puudub), logitakse rikke kellaaeg ja kuupäev automaatselt tekstifaili `ping_fail_log.txt`.

## Nõuded (Requirements)
- Python 3
- Kasutab süsteemi sisseehitatud `ping` käsku. Lisateeke Pythonisse paigaldada pole vaja.

## Käivitamine
Käivita taustaprotsessina või otse terminalis:
```bash
python pinggoogle.py
```
