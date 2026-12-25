@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python check_key.py
start "" http://127.0.0.1:5000
python app.py
pause
