# --------------------------------------------
# Hotový PowerShell skript pre Flask Chatbota
# Aktivuje venv, spustí server, pošle POST request
# --------------------------------------------

# Cesta k projektu (uprav podľa potreby)
$projectPath = "C:\Moje dokumenty\EV BETRIMAX\AI\Vlastný CHATbot\chatbot_transformer"

# Skontroluj, že cesta existuje
if (-Not (Test-Path $projectPath)) {
    Write-Host "Cesta k projektu neexistuje: $projectPath" -ForegroundColor Red
    exit
}

# Prejdi do adresára projektu
Set-Location $projectPath

# Aktivuj virtuálne prostredie
Write-Host "Aktivujem virtuálne prostredie..." -ForegroundColor Cyan
$venvActivate = Join-Path $projectPath "venv\Scripts\Activate.ps1"
if (-Not (Test-Path $venvActivate)) {
    Write-Host "Virtuálne prostredie sa nenašlo: $venvActivate" -ForegroundColor Red
    exit
}
& $venvActivate

# Spusti Flask server na pozadí
Write-Host "Spúšťam Flask server..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "py" -ArgumentList ("`"" + (Join-Path $projectPath "app.py") + "`"")

# Počkaj 5 sekúnd, aby sa server spustil
Start-Sleep -Seconds 5

# Definuj POST dáta
$body = @{
    typ_budovy = "Rodinný dom"
    pocet_miestnosti = "5"
    rozloha_m2 = "120"
    napajanie = "230V"
    specificke_poz = "podlahové kúrenie"
}

# Pošli request a vypíš odpoveď
Write-Host "Posielam testovací request na /formular..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/formular" -Method POST -Body $body
    $response_json = $response.Content | ConvertFrom-Json
    Write-Host "`nOdpoveď chatbota:" -ForegroundColor Green
    Write-Host $response_json.response
} catch {
    Write-Host "`nChyba pri requeste:" -ForegroundColor Red
    Write-Host $_
}

Write-Host "`nHotovo!" -ForegroundColor Yellow
