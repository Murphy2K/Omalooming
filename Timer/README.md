# Timer

Interaktiivne terminalipõhine taimerite ja sündmuste haldur.

## Kirjeldus

- Lisa sündmusi kuupäeva ja kellaajaga
- Vaata reaalajas loendust sündmuseni (või sellest möödunud aega) aastate, kuude, nädalate, päevade ja tundide täpsusega
- Sündmused salvestatakse püsivalt faili `timers.json`
- Taimerite vaatest väljumine: vajuta `Escape`

## Sõltuvused

- Python 3
- `pynput` (klaviatuuri kuulamiseks)

## Seadistamine ja käivitamine

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python Timer.py
```
