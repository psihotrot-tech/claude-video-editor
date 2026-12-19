@echo off
setlocal
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "PYTHONPATH=%~dp0"
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo Nije instalirano. Pokreni instaliraj.cmd
  exit /b 1
)
"%~dp0.venv\Scripts\python.exe" -m alat %*
