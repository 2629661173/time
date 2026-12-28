@echo off
chcp 65001 >nul
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --windowed --name TimeFlow main.py
pause
