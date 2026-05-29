# ytmp3

YouTube'i esitusloendite (playlistide) MP3 allalaadija.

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

- Laeb alla **YouTube'i playlisti** kaikki lood MP3 helifailidena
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