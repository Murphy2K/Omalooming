import subprocess
import csv
import time
from datetime import datetime

LOG_FILE = "speedtest_log.csv"

def run_speed_test():
    try:
        result = subprocess.run(["speedtest", "--simple"], capture_output=True, text=True)
        output = result.stdout.strip()
        
        if result.returncode != 0 or not output:
            raise Exception("Speedtest command failed or returned empty output")

        lines = output.split("\n")
        ping = float(lines[0].split()[1])  # Ping (ms)
        download_speed = float(lines[1].split()[1])  # Download (Mbps)
        upload_speed = float(lines[2].split()[1])  # Upload (Mbps)

        return download_speed, upload_speed, ping

    except Exception as e:
        print(f"Viga kiirustesti käivitamisel: {e}")
        return None, None, None

def log_results(download, upload, ping):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, download, upload, ping])
    print(f"[{timestamp}] Download: {download:.2f} Mbps | Upload: {upload:.2f} Mbps | Ping: {ping:.2f} ms")

# Loo CSV päis, kui fail puudub
try:
    with open(LOG_FILE, mode="x", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Timestamp", "Download (Mbps)", "Upload (Mbps)", "Ping (ms)"])
except FileExistsError:
    pass

# Käivita test iga 10 minuti järel
INTERVAL = 10 * 60  # 10 minutit sekundites
while True:
    dl, ul, ping = run_speed_test()
    if dl is not None:
        log_results(dl, ul, ping)
    time.sleep(INTERVAL)
