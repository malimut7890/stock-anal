# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\storage.py

"""
Warstwa zapisu/odczytu danych spółek do JSON.
Zasada:
- W obrębie jednego dnia (YYYY-MM-DD) migawka ma się nadpisywać.
- Pomiędzy różnymi dniami ma się dopisywać nowy wpis.
"""

from __future__ import annotations

import json
import os
from datetime import date
from typing import Dict, Any, List, Optional

from .models import CompanySnapshot

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.dirname(_BASE_DIR)
DATA_DIR_ENV = "APP_DATA_DIR"  # do testów można przekierować


def _data_dir() -> str:
    custom = os.environ.get(DATA_DIR_ENV)
    return custom if custom else os.path.join(APP_DIR, "data")


def _ticker_path(ticker: str) -> str:
    ddir = _data_dir()
    os.makedirs(ddir, exist_ok=True)
    return os.path.join(ddir, f"{ticker.upper()}.json")


def load_ticker(ticker: str) -> List[Dict[str, Any]]:
    path = _ticker_path(ticker)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []


def latest_snapshot(ticker: str) -> Optional[Dict[str, Any]]:
    entries = load_ticker(ticker)
    if not entries:
        return None
    # zakładamy, że data jest w polu "date"
    # sortujemy malejąco po dacie
    entries_sorted = sorted(entries, key=lambda x: x.get("date", ""), reverse=True)
    return entries_sorted[0]


def save_snapshot(snapshot: CompanySnapshot) -> None:
    """Zapis/aktualizacja migawki zgodnie z zasadami."""
    ticker = (snapshot.ticker or "").upper()
    if not ticker:
        raise ValueError("Snapshot bez tickera.")

    path = _ticker_path(ticker)
    entries = load_ticker(ticker)

    today = date.today().isoformat()
    target_date = snapshot.date or today

    replaced = False
    for idx, item in enumerate(entries):
        if item.get("date") == target_date:
            entries[idx] = snapshot.to_dict()
            replaced = True
            break

    if not replaced:
        entries.append(snapshot.to_dict())

    with open(path, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
