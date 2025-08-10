# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\config.py

"""
Zarządzanie konfiguracją aplikacji: klucze API i definicje sektorów.
Zapis/odczyt do plików JSON w katalogu config/.
"""

import json
import os
import re
from typing import Dict, Any, Tuple

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.dirname(_BASE_DIR)  # ...\stock anal
CONFIG_DIR = os.path.join(APP_DIR, "config")
API_KEYS_PATH = os.path.join(CONFIG_DIR, "api_keys.json")
SECTORS_PATH = os.path.join(CONFIG_DIR, "sectors.json")


def ensure_dirs() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_json(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_api_keys() -> Dict[str, Any]:
    ensure_dirs()
    return load_json(API_KEYS_PATH)


def set_api_key(provider_name: str, key_value: str) -> None:
    """
    Zapisuje klucz. Jeżeli istnieje i ma być wiele kluczy, łączymy przecinkiem.
    """
    ensure_dirs()
    data = get_api_keys()
    cur = data.get(provider_name)
    if cur and cur != key_value:
        # agregujemy wielokrotne klucze
        existing = [p.strip() for p in str(cur).split(",") if p.strip()]
        if key_value not in existing:
            existing.append(key_value)
        data[provider_name] = ", ".join(existing)
    else:
        data[provider_name] = key_value
    save_json(API_KEYS_PATH, data)


def get_sectors() -> Dict[str, Any]:
    ensure_dirs()
    data = load_json(SECTORS_PATH)
    # Struktura: {"Technology": {"indicators": ["X", "Y"]}, ...}
    return data


def add_sector(name: str, indicators: list[str]) -> None:
    data = get_sectors()
    data[name] = {"indicators": indicators}
    save_json(SECTORS_PATH, data)


# --------- BULK IMPORT KLUCZY Z WKLEJONEGO BLOBA (KEY=VALUE) ----------

_ENV_LINE = re.compile(r"^\s*([A-Z0-9_]+)\s*=\s*(.+?)\s*$")


def _map_env_to_provider(env_key: str) -> Tuple[str, bool]:
    """
    Mapuje ENV_KEY na nazwę providera w naszym configu.
    Zwraca (provider_name, is_supported).
    """
    k = env_key.upper()
    mapping = {
        "ALPHA_VANTAGE_API_KEY": "alpha_vantage",
        "FMP_API_KEY": "fmp",
        "FINNHUB_API_KEY": "finnhub",
        "FINNHUB_API_KEY_1": "finnhub",
        "FINNHUB_API_KEY_2": "finnhub",
        "FINNHUB_API_KEY_3": "finnhub",
        "TIINGO_API_KEY": "tiingo",
        "POLYGON_API_KEY": "polygon",
        "EODHD_API_KEY": "eodhd",
        "MARKETSTACK_API_KEY": "marketstack",
        "INTRINIO_API_KEY": "intrinio",
        "INTRINIO_API_KEY_1": "intrinio",
        "INTRINIO_API_KEY_2": "intrinio",
        "FINAGE_API_KEY": "finage",
        "FRED_API_KEY": "fred",
        "IEX_API_KEY": "iex",
        "QUANDL_API_KEY": "quandl",
        "TRADIER_API_KEY": "tradier",
        "MORNINGSTAR_API_KEY": "morningstar",
        "BLOOMBERG_API_KEY": "bloomberg",
    }
    return mapping.get(k, k.lower()), mapping.get(k) is not None


def bulk_set_api_keys_from_env_blob(text: str) -> int:
    """
    Przyjmuje wklejony tekst w formie wielu linii KEY=VALUE i zapisuje
    rozpoznane klucze do config/api_keys.json.

    Zwraca liczbę poprawnie zapisanych pozycji.
    """
    count = 0
    for raw in text.splitlines():
        m = _ENV_LINE.match(raw)
        if not m:
            continue
        env_key, value = m.group(1), m.group(2)
        provider, supported = _map_env_to_provider(env_key)
        if not value.strip():
            continue
        # nawet jeżeli provider nie jest (jeszcze) wspierany w kodzie, zapisujemy, by był widoczny w UI
        set_api_key(provider, value.strip())
        count += 1
    return count
