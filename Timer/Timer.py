from datetime import datetime  # Impordib datetime mooduli, mis võimaldab kuupäevade ja kellaaegadega töötada.
import threading  # Impordib threading mooduli, mis võimaldab kasutada mitut lõime (thread).
import time  # Impordib time mooduli, mis võimaldab ajaga seotud toiminguid, nagu viivitused.
from pynput import keyboard  # Impordib pynput mooduli, mis võimaldab klaviatuuri sisendit jälgida.
import os  # Impordib os mooduli, mis võimaldab failisüsteemiga töötamist ja süsteemikäskude täitmist.
import json  # Impordib json mooduli, mis võimaldab JSON-formaadis andmete töötlemist.

class Timer:
    def __init__(self):
        self.timers = self.load_timers()  # Laadib olemasolevad taimerid, kui need on olemas.
        self.running = True  # Muutuja, mis määrab, kas taimerite vaatamine töötab.
        self.listener = None  # Klaviatuuri kuulaja objekt, mida hiljem kasutatakse.

    def load_timers(self):
        file_path = os.path.join(os.path.dirname(__file__), 'timers.json')  # Määrab faili tee, kust taimerid laaditakse.
        try:
            with open(file_path, 'r') as file:
                return json.load(file)  # Laadib JSON-failist taimerid.
        except FileNotFoundError:
            return []  # Kui fail puudub, tagastatakse tühi taimerite nimekiri.

    def save_timers(self):
        file_path = os.path.join(os.path.dirname(__file__), 'timers.json')  # Määrab faili tee, kuhu taimerid salvestatakse.
        with open(file_path, 'w') as file:
            json.dump(self.timers, file, indent=4)  # Salvestab taimerid JSON-faili.

    def add_timer(self):
        event = input("Enter the event name: ")  # Küsib kasutajalt sündmuse nime.
        date_input = input("Enter the date (in YYYY-MM-DD format): ")  # Küsib kasutajalt kuupäeva.
        time_input = input("Enter the time (in HH:MM:SS format): ")  # Küsib kasutajalt kellaaega.
        date_time = datetime.strptime(f"{date_input} {time_input}", "%Y-%m-%d %H:%M:%S")  # Muudab kasutaja sisendi datetime objektiks.
        self.timers.append({"event": event, "date_time": date_time.strftime("%Y-%m-%d %H:%M:%S")})  # Lisab uue taimeri nimekirja.
        self.save_timers()  # Salvestab uuendatud taimerite nimekirja.

    def calculate_time_difference(self, date_time):
        current_datetime = datetime.now()  # Saab praeguse kuupäeva ja kellaaja.
        if date_time > current_datetime:
            time_difference = date_time - current_datetime  # Arvutab ajaerinevuse tulevase sündmuse ja praeguse aja vahel.
            return self.format_time_difference(time_difference, "-")  # Tagastab negatiivse ajaerinevuse vormindatud kujul.
        elif date_time < current_datetime:
            time_difference = current_datetime - date_time  # Arvutab ajaerinevuse mineviku sündmuse ja praeguse aja vahel.
            return self.format_time_difference(time_difference, "+")  # Tagastab positiivse ajaerinevuse vormindatud kujul.
        else:
            return "The input time is the same as the current time."  # Kui sisendatud aeg on sama mis praegune, tagastab vastava sõnumi.

    def format_time_difference(self, time_difference, prefix):
        years = time_difference.days // 365  # Arvutab aastate arvu ajaerinevuses.
        months = (time_difference.days % 365) // 30  # Arvutab kuude arvu ajaerinevuses.
        weeks = ((time_difference.days % 365) % 30) // 7  # Arvutab nädalate arvu ajaerinevuses.
        days = ((time_difference.days % 365) % 30) % 7  # Arvutab päevade arvu ajaerinevuses.
        hours = time_difference.seconds // 3600  # Arvutab tundide arvu ajaerinevuses.
        minutes = (time_difference.seconds // 60) % 60  # Arvutab minutite arvu ajaerinevuses.
        seconds = time_difference.seconds % 60  # Arvutab sekundite arvu ajaerinevuses.

        time_string = ""
        if years > 0:
            time_string += f"{years}y, "  # Lisab aastad stringi, kui aastaid on rohkem kui 0.
        if months > 0 or (years > 0 and (weeks > 0 or days > 0 or hours > 0 or minutes > 0 or seconds > 0)):
            time_string += f"{months}m, "  # Lisab kuud stringi, kui kuid on rohkem kui 0 või kui on vaja lisada kuud täienduseks aastatele.
        if weeks > 0 or (months > 0 and (days > 0 or hours > 0 or minutes > 0 or seconds > 0)):
            time_string += f"{weeks}w, "  # Lisab nädalad stringi, kui nädalaid on rohkem kui 0 või kui on vaja lisada nädalaid täienduseks kuudele.
        if days > 0 or (weeks > 0 and (hours > 0 or minutes > 0 or seconds > 0)):
            time_string += f"{days}d, "  # Lisab päevad stringi, kui päevi on rohkem kui 0 või kui on vaja lisada päevi täienduseks nädalatele.
        time_string += f"{hours:02d}:{minutes:02d}:{seconds:02d}"  # Lisab tundide, minutite ja sekundite erinevuse stringi, täpselt vormindatud kujul.

        return f"{prefix}{time_string}"  # Tagastab vormindatud ajaerinevuse koos etteantud prefiksiga (kas "-" või "+").

    def print_timers(self):
        while self.running:
            os.system('cls' if os.name == 'nt' else 'clear')  # Tühjendab terminali akna, sõltuvalt kasutatavast operatsioonisüsteemist.
            for i, timer in enumerate(self.timers):
                print(f"Timer {i+1}: {timer['event']} - {self.calculate_time_difference(datetime.strptime(timer['date_time'], '%Y-%m-%d %H:%M:%S'))}")  # Kuvab iga taimeri nime ja ajaerinevuse.
            time.sleep(1)  # Ootab 1 sekundi enne uuesti kuvamist.

    def on_press(self, key):
        if key == keyboard.Key.esc:  # Kontrollib, kas vajutatakse Escape-klahvi.
            self.running = False  # Peatab taimerite kuvamise tsükli.
            self.listener.stop()  # Peatab klaviatuuri kuulaja.

    def run(self):
        while True:
            print("1. View timers")
            print("2. Add timer")
            print("3. Exit")
            choice = input("Enter your choice: ")  # Küsib kasutajalt, mida nad soovivad teha.
            if choice == "1":
                if not self.timers:
                    print("No timers added.")  # Kuvab sõnumi, kui taimerite nimekiri on tühi.
                else:
                    print_thread = threading.Thread(target=self.print_timers)  # Loob uue lõime, et kuvada taimerid.
                    print_thread.start()  # Käivitab taimerite kuvamise lõime.
                    self.listener = keyboard.Listener(on_press=self.on_press)  # Loob klaviatuuri kuulaja, mis lõpetab programmi Escape-klahviga.
                    self.listener.start()  # Käivitab klaviatuuri kuulaja.
                    print_thread.join()  # Ootab, kuni taimerite kuvamise lõim lõpeb.
            elif choice == "2":
                self.add_timer()  # Lisab uue taimeri.
            elif choice == "3":
                break  # Lõpetab programmi.
            else:
                print("Invalid choice. Please try again.")  # Kuvab sõnumi, kui sisend ei vasta valikutele.

if __name__ == "__main__":
    timer = Timer()  # Loob Timer klassi objekti.
    timer.run()  # Käivitab programmi.
