@echo off
rem ExifRename 起動用（Windows）
cd /d "%~dp0.."
python entry_gui.py
if errorlevel 1 pause
