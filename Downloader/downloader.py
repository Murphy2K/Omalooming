import os
import subprocess
import FreeSimpleGUI as sg
import re

def build_gui():
    layout = [
        [sg.Text("Sisesta YouTube või Spotify URL:")],
        [sg.InputText(key='URL')],
        
        [sg.Text("Vali failiformaat:")],
        [sg.Combo(['mp3', 'mp4', 'm4a', 'wav'], default_value='mp3', key='FORMAT')],
        
        [sg.Text("Vali kaust, kuhu salvestada:")],
        [sg.InputText(key='FOLDER'), sg.FolderBrowse("Vali kaust")],

        [sg.Button("Lae alla"), sg.Button("Välju")],
        [sg.Output(size=(80, 15), key='OUTPUT')],
        [sg.ProgressBar(100, orientation='h', size=(30, 20), key='PROGRESS')]
    ]
    return sg.Window("YouTube / Spotify Allalaadija", layout)

def update_progress_bar(line, window):
    # Otsime allalaadimise protsenti
    match = re.search(r"(\d+)%", line)
    if match:
        progress = int(match.group(1))
        window['PROGRESS'].update(progress)

def run_download(values, window):
    url = values['URL'].strip()
    format_choice = values['FORMAT']
    download_folder = values['FOLDER']

    if not url or not os.path.isdir(download_folder):
        print("URL või kaust on puudu või vigane!")
        return

    if 'youtube.com' in url or 'youtu.be' in url:
        source = 'youtube'
    elif 'spotify.com' in url:
        source = 'spotify'
    else:
        print("Tundmatu URL. Palun sisesta kehtiv YouTube või Spotify link.")
        return

    # Koostab käsu
    if source == 'youtube':
        if format_choice in ["mp3", "m4a", "wav"]:
            command = [
                "yt-dlp",
                "-x",
                "--audio-format", format_choice,
                "-o", os.path.join(download_folder, "%(title)s.%(ext)s"),
                "--progress",
                "--newline",
                "--ignore-errors",  # Lisa viga ignoreerimine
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
                "--ignore-errors",  # Lisa viga ignoreerimine
                url
            ]
    elif source == 'spotify':
        if format_choice != "mp3":
            print("Spotify toetab ainult MP3 formaati.")
            return
        command = [
            "spotdl",
            "download",
            url,
            "--output", os.path.join(download_folder, "{artist} - {title}.mp3")
        ]

    print("Laadib alla...\n")
    print(" ".join(command))
    print("-" * 60)

    # Käivitame käsu subprocess'iga ja jälgime stderr ja stdout
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        # Loeme rea kaupa
        for line in process.stdout:
            print(line.strip())
            update_progress_bar(line, window)  # Värskendame progressi vastavalt väljundile

        process.wait()  # Ootame käsu lõpetamist

        print("\n✅ Allalaadimine lõpetatud!")
        window['OUTPUT'].update("✅ Allalaadimine lõpetatud!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Viga allalaadimisel: {e}")
        window['OUTPUT'].update(f"❌ Viga allalaadimisel: {e}")

def main():
    sg.theme('DarkBlue3')
    window = build_gui()

    while True:
        event, values = window.read()
        if event == sg.WINDOW_CLOSED or event == 'Välju':
            break
        if event == 'Lae alla':
            window['OUTPUT'].update('')
            window['PROGRESS'].update(0)  # Alustame progressi 0-st
            run_download(values, window)

    window.close()

if __name__ == "__main__":
    main()
