#!/usr/bin/env python3
import time

import pyautogui

# Turvameede: liiguta hiir ekraani nurka, et programm koheselt peatada
pyautogui.FAILSAFE = True


def klikki(minutid: int, klikke_sekundis: int):
    """
    Sooritab klikke hiire praeguses asukohas määratud aja jooksul.

    :param minutid: Kui kaua programm töötab.
    :param klikke_sekundis: Kui mütid klikke ühe sekundi jooksul tehakse.
    """
    intervall = 1.0 / klikke_sekundis
    lopp_aeg = time.time() + minutid * 60

    print("--- Autoklikker Käivitatud ---")
    print("Peatamiseks liiguta hiir kiiresti ekraani nurka või vajuta: Ctrl + C")
    print(f"Tööaeg: {minutid} minutit")
    print(f"Kiirus: {klikke_sekundis} klikki sekundis")
    print()

    # Viivitus enne alustamist, et kasutaja saaks hiire paika panna
    print("Klikkimine algab 5 sekundi pärast...")
    for i in range(5, 0, -1):
        print(f"  {i}...", end="\r")
        time.sleep(1)
    print("ALGAS!          ")

    try:
        while time.time() < lopp_aeg:
            # Sooritab kliki seal, kus hiir parasjagu on
            pyautogui.click()
            time.sleep(intervall)
    except KeyboardInterrupt:
        # Lubab kasutajal programmi Ctrl+C abil viisakalt lõpetada
        pass

    print("\nProgramm peatatud!")


if __name__ == "__main__":
    # Seadistused
    tööaeg_minutites = 5
    kiirus_klikki_sekundis = 20

    klikki(tööaeg_minutites, kiirus_klikki_sekundis)
