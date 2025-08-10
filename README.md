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
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\README.md

# stock anal — aplikacja do analizy spółek giełdowych

## Nowości (08-10-2025)
- **Wklejka kluczy API (zakładka API):** możesz wkleić cały blok `KEY=VALUE` (po jednym w linii) i zapisać wszystkie klucze naraz. Obsługiwane nazwy m.in. `ALPHA_VANTAGE_API_KEY`, `FMP_API_KEY`, `FINNHUB_API_KEY_1`… `_3`, `TIINGO_API_KEY`, `POLYGON_API_KEY`, itd.  
  Klucze Finnhub/Intrinio z sufiksami `_1/_2/_3` są łączone w jedną pozycję (oddzielone przecinkami).
- **Więcej providerów danych:** dodano **FMP** i **Finnhub** (priorytet po Alpha Vantage; yfinance zostaje jako fallback).
- **Kanoniczne wskaźniki w oknie edycji:** w „Więcej…” widzisz i możesz edytować zestandaryzowane pola (np. *PE Ratio, Price Target, Market Cap, Operating Margin, ...*). Dane z API są automatycznie **mapowane** do tych nazw, a zapis trafia do `metrics` w JSON.
- **JSON snapshot** rozszerzony o:
  - `metrics` – słownik `{kanoniczna_nazwa: liczba}`,
  - `raw_provider` i `raw_payload` – metadane z jakiego API przyszły dane (do debug/analizy).

## Funkcje
- **Zakładka "Główna"**: dodawanie wielu tickerów (np. `nvda, rklb, nu`), tabela: `nazwa / ticker / sektor / branża / punkty / więcej`.  
  Zaznacz i kliknij **Pobierz** – dane lecą z: Alpha Vantage → FMP → Finnhub → (fallback) yfinance.  
  Zapis do `data/<TICKER>.json`. Tego samego dnia wpis się **nadpisuje**, w kolejne dni **dopisywany** jest nowy rekord.
- **Więcej...**: okno edycji z danymi spółki oraz **pełną listą wskaźników** (kanoniczne nazwy). Możesz poprawić ręcznie i zapisać.
- **Zakładka "API"**: dodawanie kluczy, **wklejka blokowa KEY=VALUE**, podgląd (maskowany).
- **Zakładka "Sektory"**: dodawanie sektorów oraz wskaźników (lista – logika scoringu później).

## Instalacja (Windows, pełne ścieżki)
```powershell
# 1) Przejdź do folderu
cd "C:\Users\Msi\Desktop\stock anal"

# 2) Wirtualne środowisko + zależności
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt

# 3) Uruchomienie
python "C:\Users\Msi\Desktop\stock anal\run.py"
# lub wygodnie:
"C:\Users\Msi\Desktop\stock anal\run_app.bat"
# ETAPY DO ZROBIENIA (Backlog kalkulatora i aplikacji)

> Ten plik będziemy aktualizować po KAŻDEJ iteracji. Odhaczamy po zakończeniu ✅.

## 0. Stabilność środowiska i uruchamianie
- [x] Shim `core/__init__.py` dla starych importów (`from core import ...`) ✅
- [ ] Komendy dev: używać `.\.venv\Scripts\python.exe -m <narzędzie>` aby uniknąć PATH problemów
- [ ] Skrypt PowerShell `tools/dev-setup.ps1` dodający lokalnie na czas sesji `...\Python311\Scripts` do PATH (opcjonalnie)

## 1. Kalkulator 0–100 (funkcjonalny MVP)
- [ ] Fundamenty 0–80: już liczymy „main + thresholds”; dodać **fallbacki per config** dla braków (częściowo działa)
- [ ] Mediany wskaźników dla ≥3 spółek w tym samym **sektorze + fazie** (dynamiczne progi)
- [ ] Trendy kwartalne/roczne: kary/premie wg specyfikacji
- [ ] Agregacja 0–100: + Rynek 10% + Stopy zwrotu 10%
- [ ] Rekomendacja (Kupno/Trzymaj/Sprzedaj) + kolumna w tabeli + tooltip z uzasadnieniem
- [ ] Przycisk „Policz punkty” w zakładce **Główna** + autozapis wyniku do migawki

## 2. Multi-provider API i rotacja kluczy
- [ ] Merge braków: provider 1 -> uzupełnij, brakujące dociąga provider 2/3…
- [ ] Mapowanie kluczy -> kanoniczne metryki z `core.metrics`
- [ ] Cache HTTP (TTL) + backoff + rotacja `FINNHUB_API_KEY_[1..N]`
- [ ] Log telemetry (ile pól wypełnił który provider)

## 3. UI/UX
- [x] Scroll w oknie edycji (dużo pól) ✅
- [ ] „Sektory”: weryfikacja JSON + podpowiedzi (walidacja schematem)
- [ ] Status bar (ile pobranych, ile braków)
- [ ] Eksport raportu (CSV/Excel) z punktacją i składnikami

## 4. Testy/CI
- [ ] Testy dla median/trendów/rek. (pytest)
- [ ] GitHub Actions: black + flake8 + pytest + coverage + blokada PR

## 5. Dokumentacja
- [ ] README: pełna instrukcja instalacji na Windows + FAQ (PATH, pip user install)
- [ ] Opis formatu `config/sectors.json` i przykład `Technology`

---

## Notatka z poprzedniej iteracji (do pamięci)
> „Uwaga: w tym etapie nie liczę jeszcze trendów kwartalnych, median z ≥3 spółek ani globalnych 0–100. To zrobimy w następnym kroku, po Twojej akceptacji.” – **zapisane** i rozbite powyżej na listę zadań.
