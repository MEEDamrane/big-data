@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0START_SMARTCRM.ps1"
if errorlevel 1 pause
endlocal
