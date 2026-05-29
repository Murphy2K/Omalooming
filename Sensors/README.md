# Sensors

Arvuti riistvara temperatuuride ja ventilaatorite kiiruste reaalajas jälgija terminalis.

## Kirjeldus
Skript kutsub iga sekundi tagant välja süsteemset `sensors` käsku, parsib selle väljundi ja kuvab mugavalt loetava info süsteemi sensorite kohta.

## Nõuded (Requirements)
- Python 3
- Süsteemi peab olema paigaldatud `lm-sensors` pakett.

Sõltuvuse paigaldamine Arch/CachyOS süsteemis:
```bash
sudo pacman -S lm_sensors
```

## Käivitamine
Käivita monitor terminalis:
```bash
python sensors.py
```
