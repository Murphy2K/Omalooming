# Downloader

YouTube'i ja Spotify allalaadija käsurealt (`downloadercli.py`) või graafilise liidesega (`downloader.py`).

## Mida see programm teeb?

- **YouTube**: laeb alla videoid või heli (mp3/mp4/m4a/wav)
- **Spotify**: laeb alla lugusid MP3 formaadis (ainult mp3)
- **Ei tööta** muude linkidega (nt Vimeo, SoundCloud)

## Sõltuvused

- Python 3
- `ffmpeg` (süsteemne): `sudo pacman -S ffmpeg`
- Pythoni paketid (vt `requirements.txt`)

## Seadistamine ja käivitamine

### Linux / macOS
```bash
chmod +x setup_venv.sh
./setup_venv.sh            # loob venv/ ja paigaldab sõltuvused
source venv/bin/activate

python downloader.py       # graafiline liides
python downloadercli.py    # käsurea versioon
```

### Windows
```powershell
.\winsetup.ps1             # loob venv/ ja paigaldab sõltuvused
.\venv\Scripts\Activate.ps1

python downloader.py
python downloadercli.py
```

## Failiformaadid

- **YouTube**: mp3, mp4, m4a, wav
- **Spotify**: ainult mp3
