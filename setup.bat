@echo off
REM One-time setup on Windows: double-click this file.
cd /d "%~dp0"

REM Find Python: normal install, py launcher, or Anaconda
set "PY="
python --version >nul 2>&1 && set "PY=python"
if not defined PY py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY (
  echo Python not found. Install Python 3.11+ from python.org and tick "Add python.exe to PATH".
  pause & exit /b 1
)
echo Using Python: %PY%
"%PY%" --version 2>nul || %PY% --version

if exist "%PY%" ("%PY%" -m venv .venv) else (%PY% -m venv .venv)
if not exist .venv\Scripts\activate.bat (
  echo Could not create the virtual environment. Send Claude a screenshot of this window.
  pause & exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt || (echo Install failed. Send Claude a screenshot. & pause & exit /b 1)
if not exist .env copy .env.example .env >nul
echo.
echo Setup done. Notepad will open: paste your API key after ANTHROPIC_API_KEY= , save, and close.
notepad .env
pause
