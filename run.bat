@echo off
REM Start the app: double-click this file. Your browser opens automatically.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
streamlit run app.py
pause
