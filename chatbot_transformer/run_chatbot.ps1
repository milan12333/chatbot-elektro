# run_chatbot.ps1
# ----------------------------
# Nastav cestu k projektu
$projectPath = "C:\Moje dokumenty\EV BETRIMAX\AI\chatbot_transformer"

if (-Not (Test-Path $projectPath)) {
    Write-Host "Cesta k projektu neexistuje: $projectPath" -ForegroundColor Red
    exit
}

# Choď do projektu
Set-Location $projectPath

# Aktivuj virtuálne prostredie
$venvActivate = Join-Path $projectPath "venv\Scripts\Activate.ps1"
if (-Not (Test-Path $venvActivate)) {
    Write-Host "Virtuálne prostredie neexistuje, vytváram..."
    py -m venv venv
}

# Povolenie spúšťania skriptov
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force

# Aktivácia venv
& $venvActivate

# Aktualizuj pip a nainštaluj potrebné balíky
Write-Host "Inštalujem potrebné moduly..."
pip install --upgrade pip
pip install flask
pip install transformers
pip install torch
pip install flask-cors

# Spusti Flask server
Write-Host "Spúšťam Flask server..."
py app.py
