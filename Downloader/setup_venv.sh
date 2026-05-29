#!/bin/bash

# Kontrollime, kas venv kaust juba olemas
if [ ! -d "venv" ]; then
    echo "Virtuaalset keskkonda ei leitud. Loome selle..."
    python3 -m venv venv
    source venv/bin/activate

else
    echo "Virtuaalne keskkond on juba olemas."
fi

# Aktiveerime virtuaalse keskkonna
echo "Aktiveerin virtuaalse keskkonna..."
source venv/bin/activate

# Siin saad lisada automaatseid pip install käske, kui soovid
# Näiteks:
pip install -r requirements.txt
# pip install PySimpleGUI

echo "Virtuaalne keskkond on aktiivne."
echo "Nüüd saad käivitada oma Python skripti: python3 sinu_script.py"
