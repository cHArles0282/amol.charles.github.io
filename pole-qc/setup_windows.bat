@echo off
rem One-time setup on a Windows machine: makes a private Python environment in .venv and installs the two packages.
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% --version >nul 2>nul || (
  echo Python 3 is not installed. Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then run this again.
  pause & exit /b 1
)
if not exist .venv %PY% -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip >nul
.venv\Scripts\python -m pip install -r requirements.txt || (pause & exit /b 1)
if exist bin\pdftotext.exe (echo pdftotext: bin\pdftotext.exe) else (echo WARNING: bin\pdftotext.exe missing - put poppler's pdftotext.exe and its DLLs in bin\)
.venv\Scripts\python -m pytest -q tests
echo.
echo Setup done. Run QC with:  QC.bat help
pause
