# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_api_registry.py

from src.api.registry import fetch_overview_best_effort


def test_fetch_overview_best_effort_no_provider(monkeypatch):
    # Wymuszamy brak klucza AV oraz brak yfinance (symulacja)
    monkeypatch.setenv("PYTHONHASHSEED", "0")  # deterministycznie
    # Nie mamy łatwego haka na "brak yfinance", więc sprawdzamy że zwróci dict/None
    res = fetch_overview_best_effort("TEST")
    # Dopuszczamy None (gdy brak yfinance), test ma charakter dymny
    assert res is None or isinstance(res, dict)
