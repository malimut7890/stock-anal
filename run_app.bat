:: ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\run_app.bat
@echo off
setlocal

REM Uruchom aplikację zawsze z venv – bez potrzeby aktywacji w PowerShell.
set VENV_PY="%~dp0.venv\Scripts\python.exe"
if not exist %VENV_PY% (
  echo [run_app] Nie znaleziono srodowiska .venv – tworzę...
  py -3 -m venv ".venv"
)

REM Upewnij się, że mamy wymagane pakiety (cicha instalacja jeśli brak)
%VENV_PY% - <<PYCODE
import importlib, sys
mods = ["tkinter"]
missing = []
for m in mods:
    try:
        importlib.import_module(m)
    except Exception:
        missing.append(m)
if missing:
    print("[run_app] Brakuje:", ", ".join(missing))
PYCODE

REM Start GUI
%VENV_PY% "%~dp0run.py"
endlocal
