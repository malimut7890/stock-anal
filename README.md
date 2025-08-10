# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\README.md

# stock anal — aplikacja do analizy spółek giełdowych

## Funkcje (wersja startowa)
- **Zakładka "Główna"**: dodawanie wielu tickerów (np. `nvda, rklb, nu`), tabela z kolumnami: `nazwa / ticker / sektor / branża / punkty / więcej`.  
  Zaznacz kilka wierszy i kliknij **Pobierz** – dane zostaną pobrane z API (Alpha Vantage jeśli podasz klucz, w przeciwnym razie yfinance) i zapisane do plików `data/<TICKER>.json`.  
  Tego samego dnia wpis się **nadpisuje**, a w kolejne dni **dopisywany** jest nowy rekord.
- **Więcej...**: otwiera okno edycji z danymi spółki (można je ręcznie poprawić i zapisać).
- **Zakładka "API"**: dodawanie kluczy API (na start `alpha_vantage`).
- **Zakładka "Sektory"**: dodawanie sektorów oraz ich wskaźników (prosta lista, logika scoringu później).

## Wymagania
- Windows 10/11, Python 3.11+ (zainstalowany jako `py`/`python`).

## Szybki start (Windows, pełne ścieżki)
1. Otwórz **PowerShell**.
2. Utwórz folder projektu:
   ```powershell
   New-Item -ItemType Directory -Path "C:\Users\Msi\Desktop\stock anal" -Force | Out-Null
