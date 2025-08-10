# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\storage.py

from __future__ import annotations

import json
import os
import tempfile
from typing import List, Dict, Any, Optional

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.dirname(_BASE_DIR)  # ...\stock anal
DATA_DIR = os.path.join(APP_DIR, "data")


def _ensure_dirs() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def _data_path(ticker: str) -> str:
    _ensure_dirs()
    sym = (ticker or "").upper()
    return os.path.join(DATA_DIR, f"{sym}.json")


def load_snapshots(ticker: str) -> List[Dict[str, Any]]:
    path = _data_path(ticker)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _atomic_write(path: str, payload: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass


def save_snapshot(snapshot_obj) -> None:
    """
    Zapisuje migawkę do data/<TICKER>.json.

    - Jeśli istnieje wpis z tym samym 'date' → zostaje nadpisany (w obrębie jednego dnia).
    - Jeśli nie istnieje → dopisuje nowy rekord (kolejny dzień).
    """
    ticker = getattr(snapshot_obj, "ticker", None) or snapshot_obj.get("ticker")  # dataclass lub dict
    if not ticker:
        raise ValueError("save_snapshot: brak tickera.")
    date_val = getattr(snapshot_obj, "date", None) or snapshot_obj.get("date")
    if not date_val:
        raise ValueError("save_snapshot: brak daty.")

    data = load_snapshots(ticker)
    replaced = False
    for i in range(len(data) - 1, -1, -1):
        if data[i].get("date") == date_val:
            data[i] = snapshot_obj.to_dict() if hasattr(snapshot_obj, "to_dict") else snapshot_obj
            replaced = True
            break
    if not replaced:
        data.append(snapshot_obj.to_dict() if hasattr(snapshot_obj, "to_dict") else snapshot_obj)

    _atomic_write(_data_path(ticker), data)


def latest_snapshot(ticker: str) -> Optional[Dict[str, Any]]:
    data = load_snapshots(ticker)
    return data[-1] if data else None
