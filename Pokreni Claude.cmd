@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Claude Code se instalira u %USERPROFILE%\.local\bin (ili preko npm-a); dodaj te fascikle i kad Windows jos ne zna za njih
set "PATH=%USERPROFILE%\.local\bin;%APPDATA%\npm;%LOCALAPPDATA%\Programs\claude;%PATH%"
where claude >nul 2>nul
if errorlevel 1 (
  echo Claude Code jos nije instaliran.
  echo Pokreni prvo instaliraj.cmd i sacekaj zelenu poruku "Gotovo!".
  echo Ako si to vec uradio, odjavi se iz Windowsa i prijavi ponovo, pa probaj opet.
  pause
  exit /b 1
)
claude
