:: ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\run_app.bat
@echo off
setlocal

REM Tworzenie/aktywacja wirtualnego środowiska i uruchomienie aplikacji
set BASE_DIR=%~dp0
cd /d "%BASE_DIR%"

if not exist ".venv" (
  echo Tworzenie srodowiska .venv...
  py -3 -m venv .venv
)

call ".venv\Scripts\activate.bat"

python -m pip install --upgrade pip
if exist "requirements.txt" (
  pip install -r requirements.txt
)

echo Uruchamianie aplikacji...
python "run.py"

endlocal
