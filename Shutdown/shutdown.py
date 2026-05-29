import time
import subprocess
import os

def start_timer(minutes):
    end_time = time.time() + (60 * minutes)
    while time.time() < end_time:
        remaining_time = int(end_time - time.time()) // 60
        os.system('clear')
        print(f"Time remaining: {remaining_time} minutes")
        time.sleep(60)
    subprocess.run(["shutdown", "-h", "now"])

minutes = int(input("Enter the time in minutes: "))
start_timer(minutes)
