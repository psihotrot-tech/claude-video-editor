# Instalacija alata za automatsku montažu (Windows 10/11).
# Pokreće se duplim klikom na instaliraj.cmd. Može se pokrenuti više puta bez štete.
$ErrorActionPreference = 'Continue'
Set-Location -Path $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Korak($t) { Write-Host "`n==> $t" -ForegroundColor Cyan }
function Ima($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function OsveziPath {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Instaliraj($id) {
  winget install --id $id -e --silent --accept-source-agreements --accept-package-agreements | Out-Host
  OsveziPath
}
function Greska($t) { Write-Host "`nGREŠKA: $t" -ForegroundColor Red; exit 1 }

Write-Host 'Automatska montaža — instalacija' -ForegroundColor Yellow
Write-Host 'Ovo traje 5–15 minuta. Ako Windows pita za dozvolu, klikni Da.'

if (-not (Ima winget)) { Greska 'Nedostaje winget. Instaliraj "App Installer" iz Microsoft Store-a, pa pokreni ponovo.' }

Korak 'FFmpeg (sečenje i izvoz videa)'
if (Ima ffmpeg) { Write-Host 'već instaliran' } else { Instaliraj 'Gyan.FFmpeg' }

Korak 'Git (potreban za Claude Code)'
if (Ima git) { Write-Host 'već instaliran' } else { Instaliraj 'Git.Git' }

Korak 'Node.js (za Remotion animacije)'
if (Ima node) { Write-Host 'već instaliran' } else { Instaliraj 'OpenJS.NodeJS.LTS' }

Korak 'Python (za prepoznavanje govora)'
$verzija = $null
foreach ($v in '3.12', '3.11', '3.13') {
  if (Ima py) { & py "-$v" -c "import sys" 2>$null; if ($LASTEXITCODE -eq 0) { $verzija = $v; break } }
}
if (-not $verzija) {
  Instaliraj 'Python.Python.3.12'
  $verzija = '3.12'
  if (-not (Ima py)) { Greska 'Python je instaliran, ali ga ovaj prozor još ne vidi. Zatvori prozor i ponovo pokreni instaliraj.cmd.' }
}
Write-Host "Python $verzija"

Korak 'Python paketi (faster-whisper, OpenCV)'
if (-not (Test-Path '.venv\Scripts\python.exe')) { & py "-$verzija" -m venv .venv }
if (-not (Test-Path '.venv\Scripts\python.exe')) { Greska 'Nije uspelo pravljenje .venv okruženja.' }
& .\.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Greska 'Instalacija Python paketa nije uspela (vidi poruku iznad).' }

if (Ima nvidia-smi) {
  Korak 'NVIDIA grafička kartica pronađena — dodajem ubrzanje za prepoznavanje govora'
  & .\.venv\Scripts\python.exe -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
}

Korak 'Remotion (animacije)'
if (-not (Ima npm)) { Greska 'npm nije pronađen. Zatvori prozor i ponovo pokreni instaliraj.cmd.' }
Push-Location remotion
npm install --no-audit --no-fund
$npmKod = $LASTEXITCODE
Pop-Location
if ($npmKod -ne 0) { Greska 'Instalacija Remotion-a nije uspela (vidi poruku iznad).' }

Korak 'Claude Code'
$env:Path = "$env:USERPROFILE\.local\bin;$env:APPDATA\npm;" + $env:Path
if (Ima claude) { Write-Host 'već instaliran' } else {
  try { Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression } catch { Write-Host "Zvanični instaler nije uspeo: $_" -ForegroundColor Yellow }
  OsveziPath
  $env:Path = "$env:USERPROFILE\.local\bin;$env:APPDATA\npm;" + $env:Path
  if (-not (Ima claude)) {
    Write-Host 'Pokušavam drugi način (npm)...'
    npm install -g @anthropic-ai/claude-code
    $env:Path = "$env:APPDATA\npm;" + $env:Path
  }
  if (Ima claude) { Write-Host 'Claude Code instaliran' -ForegroundColor Green }
}

Korak 'Preuzimam model za prepoznavanje govora (jednom, ~500 MB)'
& .\.venv\Scripts\python.exe -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8'); print('model spreman')"

Korak 'Preuzimam AI model za zamenu pozadine (15 MB)'
New-Item -ItemType Directory -Force -Path 'modeli' | Out-Null
if (-not (Test-Path 'modeli\rvm_mobilenetv3_fp32.onnx')) {
  try { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx' -OutFile 'modeli\rvm_mobilenetv3_fp32.onnx' }
  catch { Write-Host 'Model će se preuzeti kasnije, pri prvoj upotrebi.' -ForegroundColor Yellow }
} else { Write-Host 'već preuzet' }

foreach ($d in 'ulaz', 'rad', 'izlaz') { New-Item -ItemType Directory -Force -Path $d | Out-Null }

Korak 'Provera'
$ok = $true
foreach ($c in 'ffmpeg', 'node', 'git') {
  if (Ima $c) { Write-Host "  $c — u redu" -ForegroundColor Green } else { Write-Host "  $c — NEDOSTAJE" -ForegroundColor Red; $ok = $false }
}
& .\ve.cmd info --help *> $null
if ($LASTEXITCODE -eq 0) { Write-Host '  alat ve — u redu' -ForegroundColor Green } else { Write-Host '  alat ve — ne radi' -ForegroundColor Red; $ok = $false }
if (Ima claude) { Write-Host '  claude — u redu' -ForegroundColor Green } else { Write-Host '  claude — otvori novi prozor da bi radio' -ForegroundColor Yellow }

if ($ok) {
  Write-Host "`nGotovo!" -ForegroundColor Green
  Write-Host '1. Ubaci snimke u fasciklu "ulaz".'
  Write-Host '2. Dupli klik na "Pokreni Claude.cmd" (prvi put te pita da se prijaviš).'
  Write-Host '3. Napiši šta želiš, npr: "Očisti ulaz/intervju.mp4 od pauza i dodaj titlove".'
} else {
  Write-Host "`nNeki delovi nisu instalirani. Zatvori ovaj prozor i ponovo pokreni instaliraj.cmd." -ForegroundColor Yellow
}
