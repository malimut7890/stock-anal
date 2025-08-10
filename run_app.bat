@echo off
setlocal
set "ROOT=%~dp0"
set "VENV=%ROOT%.venv"
set "PY=%VENV%\Scripts\python.exe"

if not exist "%PY%" (
  echo [run_app] Tworzę venv...
  py -3 -m venv "%VENV%"
)

rem (opcjonalnie) ciche doinstalowanie zależności projektu
"%PY%" -m pip install -r "%ROOT%requirements.txt" >nul 2>&1

echo [run_app] Start GUI...
"%PY%" "%ROOT%run.py"
endlocal
