# BeautifulSoupDemo

Lihtne näidisskript veebilehe sisu kraapimiseks (web scraping) kasutades **BeautifulSoup4** ja **requests** teeke.

## Kirjeldus
Programm laeb alla veebilehe `https://www.example.com` lähtekoodi, otsib sealt üles kõik lingid (`<a>` elemendid) ning kuvab nende aadressid (href atribuudid) terminalis.

## Sõltuvused
- Python 3
- `requests`, `beautifulsoup4` (vt `requirements.txt`)

## Seadistamine ja käivitamine
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python BeautifulSoupDemo.py
```
