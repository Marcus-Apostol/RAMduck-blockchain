@echo off
cd /d "%~dp0"
start "" pythonw admin_app.py
if errorlevel 1 python admin_app.py
pause
