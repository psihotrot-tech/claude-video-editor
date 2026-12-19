@echo off
chcp 65001 >nul
cd /d "%~dp0"
where claude >nul 2>nul || (echo Claude Code nije instaliran. Pokreni instaliraj.cmd & pause & exit /b 1)
claude
