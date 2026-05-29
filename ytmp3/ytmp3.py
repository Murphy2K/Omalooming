import subprocess

def download_youtube_playlist():
    playlist_url = input("Sisesta YouTube'i playlisti link: ")
    output_folder = input("Määrake kausta nimi, kuhu soovite laulud salvestada: ")

    # Kontrollime, kas kasutaja sisestas kaldkriipsu kausta nime lõppu ja lisame selle vajadusel
    if not output_folder.endswith('/'):
        output_folder += '/'

    # Koostame yt-dlp käsu
    command = f"yt-dlp -x --audio-format mp3 --yes-playlist --output '{output_folder}%(playlist)s/%(title)s.%(ext)s' {playlist_url}"

    # Käivitame käsu
    subprocess.run(command, shell=True)

if __name__ == "__main__":
    download_youtube_playlist()
