import subprocess
import time
import re

def parse_sensors_output(output):
    parsed_data = {}
    for line in output.splitlines():
        # Kontrolli ja eralda iga rida andmeosade järgi
        if line.strip() and ":" in line:
            key, value = line.split(":", 1)
            parsed_data[key.strip()] = value.strip()
    return parsed_data

def main():
    try:
        while True:
            # Käivita 'sensors' käsk ja loe väljund
            result = subprocess.run(['sensors'], stdout=subprocess.PIPE, text=True)
            parsed_data = parse_sensors_output(result.stdout)
            
            # Kuva andmed mugavamas formaadis
            print("Sensori info:")
            for key, value in parsed_data.items():
                print(f"{key}: {value}")
            
            time.sleep(1)  # Uuenda iga sekund
            print("\n" + "-"*20 + "\n")  # Eraldaja uuenduste vahel
    except KeyboardInterrupt:
        print("Kasutaja katkestas")

if __name__ == "__main__":
    main()