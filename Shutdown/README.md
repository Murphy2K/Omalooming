# Shutdown

Taimeriga arvuti automaatse sulgemise skript.

## Kirjeldus
Kasutaja sisestab aja minutites. Programm kuvab iga minuti järel allesjäänud aega. Kui aeg saab otsa, käivitatakse süsteemne käsk `shutdown -h now`, mis lülitab arvuti koheselt välja.

## Nõuded (Requirements)
- Python 3
- Skripti käivitanud kasutajal peavad olema süsteemi sulgemise (shutdown) õigused (vajadusel võib nõuda `sudo` käivitamist).

## Käivitamine
Käivita taimer terminalis:
```bash
python shutdown.py
```
