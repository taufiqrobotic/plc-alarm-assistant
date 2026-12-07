@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python eval\run_eval.py
pause
