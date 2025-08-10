# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\config.py

from __future__ import annotations

import json
import os
from typing import Dict, Any, List, Optional

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.dirname(_BASE_DIR)
CONFIG_DIR = os.path.join(APP_DIR, "config")
API_KEYS_PATH = os.path.join(CONFIG_DIR, "api_keys.json")
SECTORS_PATH = os.path.join(CONFIG_DIR, "sectors.json")


def _ensure_dirs() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)


# === API KEYS ===

def get_api_keys() -> Dict[str, str]:
    _ensure_dirs()
    if not os.path.exists(API_KEYS_PATH):
        return {}
    with open(API_KEYS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def set_api_key(name: str, value: str) -> None:
    data = get_api_keys()
    data[name] = value
    _ensure_dirs()
    with open(API_KEYS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def bulk_set_api_keys_from_lines(lines: str) -> Dict[str, str]:
    """
    Wczytuje wiele linii w formacie KEY=VALUE i zapisuje do api_keys.json.
    Zwraca słownik zapisanych wartości (z maskowaniem w UI robimy osobno).
    """
    data = get_api_keys()
    for raw in lines.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip()
    _ensure_dirs()
    with open(API_KEYS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data


# === SECTORS CONFIG ===

def _load_sectors() -> Dict[str, Any]:
    _ensure_dirs()
    if not os.path.exists(SECTORS_PATH):
        return {}
    with open(SECTORS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_sectors(obj: Dict[str, Any]) -> None:
    _ensure_dirs()
    with open(SECTORS_PATH, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def get_sector_names() -> List[str]:
    data = _load_sectors()
    return sorted(list(data.keys()), key=lambda s: s.lower())


def get_sector_config(name: str) -> Optional[Dict[str, Any]]:
    data = _load_sectors()
    return data.get(name)


def save_sector_config(name: str, cfg: Dict[str, Any]) -> None:
    """
    Przechowujemy w pliku sectors.json mapę:
    { "<sector name>": { ..pełny JSON konfigu.. }, ... }
    """
    data = _load_sectors()
    data[name] = cfg
    _save_sectors(data)


def delete_sector(name: str) -> None:
    data = _load_sectors()
    if name in data:
        del data[name]
        _save_sectors(data)
