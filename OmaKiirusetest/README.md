# OmaKiirusetest

Interneti kiiruse automaatne testija ja logija CSV-faili.

## Kirjeldus
Programm mõõdab alla- ja üleslaadimiskiirust ning pingi, kasutades süsteemset `speedtest` utiliiti. Tulemused logitakse koos kuupäeva ja kellaajaga faili `speedtest_log.csv`. Test käivitatakse automaatselt iga 10 minuti järel.

## Nõuded (Requirements)
- Python 3
- Süsteemi peab olema paigaldatud ametlik Speedtest.net CLI või `speedtest-cli` utiliit, mis on kättesaadav käsuga `speedtest`.

Sõltuvuse paigaldamine Arch/CachyOS süsteemis:
```bash
sudo pacman -S speedtest-cli
```

## Käivitamine
Käivita logija terminalis:
```bash
python omakiirusetest.py
```
