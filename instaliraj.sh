#!/usr/bin/env bash
# Instalacija za Mac i Linux (na Windowsu koristi instaliraj.cmd).
set -e
cd "$(dirname "$0")"
need() { command -v "$1" >/dev/null 2>&1; }
if [ "$(uname)" = "Darwin" ]; then
  need brew || { echo "Instaliraj Homebrew sa https://brew.sh pa pokreni ponovo."; exit 1; }
  need ffmpeg || brew install ffmpeg
  need node || brew install node
  need python3 || brew install python@3.12
else
  need ffmpeg || sudo apt-get install -y ffmpeg
  need node || { echo "Instaliraj Node.js 20+ (https://nodejs.org) pa pokreni ponovo."; exit 1; }
  python3 -m venv --help >/dev/null 2>&1 || sudo apt-get install -y python3-venv
fi
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip -q
.venv/bin/python -m pip install -r requirements.txt
(cd remotion && npm install --no-audit --no-fund)
need claude || curl -fsSL https://claude.ai/install.sh | bash
mkdir -p ulaz rad izlaz
chmod +x ve
echo "Gotovo. Ubaci snimke u 'ulaz', pa pokreni: claude"
