@echo off
cd /d "%~dp0"
start "" pythonw train_app.py
if errorlevel 1 python train_app.py
pause
