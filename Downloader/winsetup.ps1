# Kontrollime, kas venv kaust juba olemas
if (-not (Test-Path -Path ".\venv" -PathType Container)) {
    Write-Host "Virtuaalset keskkonda ei leitud. Loome selle..."
    python -m venv venv
} else {
    Write-Host "Virtuaalne keskkond on juba olemas."
}

# Aktiveerime virtuaalse keskkonna
Write-Host "Aktiveerin virtuaalse keskkonna..."
.\venv\Scripts\Activate.ps1

# Paigaldame sõltuvused (kui on olemas)
Write-Host "Paigaldan vajalikud teegid..."
pip install -r requirements.txt

Write-Host "Virtuaalne keskkond on aktiivne."
Write-Host "Nüüd saad käivitada oma Python skripti: python sinu_skript.py"