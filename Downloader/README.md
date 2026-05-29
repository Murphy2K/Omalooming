# Downloader

YouTube'i ja Spotify allalaadija käsurealt (`downloadercli.py`) või graafilise liidesega (`downloader.py`).

## ⚠️ Vastutuse välistamine / Disclaimer

### Eesti keeles
See programm on loodud **ainult hariduslikul ja õppe-eesmärgil** (Educational Purpose Only). 
* Kasutaja kohustub programmi kasutama **ainult oma isiklike või autoriõigustega kaitsmata (vabakasutuses) failide** allalaadimiseks.
* Programmi autor **ei propageeri ega toeta piraatlust** ega autoriõiguste rikkumist. 
* Kogu vastutus tarkvara kasutamise ja sellega allalaaditava sisu eest lasub täielikult lõppkasutajal.

### In English
This program is created **for educational purposes only**.
* The user agrees to use this software **only for downloading personal media or content that is free of copyright (public domain)**.
* The author **does not promote, encourage, or condone piracy** or copyright infringement.
* Any responsibility for the use of this software and the content downloaded with it rests entirely with the end-user.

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
