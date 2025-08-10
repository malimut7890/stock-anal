@echo off
setlocal ENABLEDELAYEDEXPANSION
cd /d "%~dp0"
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
) else (
    echo [run_app] Uwaga: nie znaleziono .venv\Scripts\activate.bat - uruchamiam systemowego Pythona.
)
echo [run_app] Start GUI...
python "%~dp0run.py"
endlocal
