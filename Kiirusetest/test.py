import speedtest
import pandas as pd
import schedule
import time
from datetime import datetime

FILE_NAME = "internet_speed_log.xlsx"

# Funktsioon, mis teeb kiirusetesti ja salvestab tulemused Excelisse
def run_speed_test():
    st = speedtest.Speedtest()
    st.get_best_server()
    download_speed = st.download() / 1_000_000  # Mbps
    upload_speed = st.upload() / 1_000_000  # Mbps
    ping = st.results.ping
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    new_data = pd.DataFrame({
        "Aeg": [timestamp],
        "Allalaadimiskiirus (Mbps)": [download_speed],
        "Üleslaadimiskiirus (Mbps)": [upload_speed],
        "Ping (ms)": [ping]
    })
    
    try:
        existing_data = pd.read_excel(FILE_NAME)
        updated_data = pd.concat([existing_data, new_data], ignore_index=True)
    except FileNotFoundError:
        updated_data = new_data
    
    updated_data.to_excel(FILE_NAME, index=False)
    print(f"[{timestamp}] Test tehtud: Down: {download_speed:.2f} Mbps, Up: {upload_speed:.2f} Mbps, Ping: {ping} ms")

# Tee esimene test kohe
run_speed_test()

# Seadistame töö iga 15 minuti tagant
schedule.every(15).minutes.do(run_speed_test)

print("Alustan interneti kiiruse logimist... (Vajuta Ctrl+C, et peatada)")
while True:
    schedule.run_pending()
    time.sleep(60)  # Kontrollime ajakava iga minut tagant
