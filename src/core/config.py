# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\config.py

"""
Zarządzanie konfiguracją aplikacji: klucze API i definicje sektorów.
Zapis/odczyt do plików JSON w katalogu config/.
"""

import json
import os
from typing import Dict, Any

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
    ensure_dirs()
    data = get_api_keys()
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
