import os
import subprocess
import re

def update_progress_bar(line):
    match = re.search(r"(\d+)%", line)
    if match:
        progress = int(match.group(1))
        print(f"Progress: {progress}%")

def run_download(url, format_choice, download_folder):
    if not url:
        print("❌ URL puudub!")
        return

    if 'youtube.com' in url or 'youtu.be' in url:
        source = 'youtube'
    elif 'spotify.com' in url:
        source = 'spotify'
    else:
        print("❌ Tundmatu URL. Palun sisesta kehtiv YouTube või Spotify link.")
        return

    os.makedirs(download_folder, exist_ok=True)

    if source == 'youtube':
        if format_choice in ["mp3", "m4a", "wav"]:
            command = [
                "yt-dlp",
                "-x",
                "--audio-format", format_choice,
                "-o", os.path.join(download_folder, "%(title)s.%(ext)s"),
                "--progress",
                "--newline",
                "--ignore-errors",
                url
            ]
        else:
            command = [
                "yt-dlp",
                "-f", "bestvideo+bestaudio",
                "--merge-output-format", format_choice,
                "-o", os.path.join(download_folder, "%(title)s.%(ext)s"),
                "--progress",
                "--newline",
                "--ignore-errors",
                url
            ]
    elif source == 'spotify':
        if format_choice != "mp3":
            print("❌ Spotify toetab ainult MP3 formaati.")
            return
        command = [
            "spotdl",
            "download",
            url,
            "--output", os.path.join(download_folder, "{artist} - {title}.mp3")
        ]

    print("\n⬇️ Alustan allalaadimist...\n")
    print(" ".join(command))
    print("-" * 60)

    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

        for line in process.stdout:
            print(line.strip())
            update_progress_bar(line)

        process.wait()

        print("\n✅ Allalaadimine lõpetatud!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Viga allalaadimisel: {e}")

def main():
    url = input("Sisesta YouTube või Spotify URL: ").strip()
    format_choice = input("Vali failiformaat (mp3, mp4, m4a, wav): ").strip().lower()
    folder_name = input("Sisesta kausta nimi (luuakse .py faili kõrvale): ").strip()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    download_folder = os.path.join(script_dir, folder_name)

    run_download(url, format_choice, download_folder)

if __name__ == "__main__":
    main()
