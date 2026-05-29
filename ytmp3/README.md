# ytmp3

YouTube'i esitusloendite (playlistide) MP3 allalaadija.

## Mida see programm teeb?

- Laeb alla **YouTube'i playlisti** kõik lood MP3 helifailidena
- **Ei tööta** üksikute videote, Spotify linkide ega muude platvormidega
- **Ei tööta** GUI-ga — ainult käsurealt

## Sõltuvused

- Python 3
- `yt-dlp` ja `ffmpeg` (süsteemsed): `sudo pacman -S yt-dlp ffmpeg`

## Seadistamine ja käivitamine

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python ytmp3.py
```
