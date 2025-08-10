# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\registry.py

"""
Rejestr i wybór providera danych.
Priorytet:
1) Alpha Vantage (jeżeli ustawiony klucz)
2) yfinance (jeżeli pakiet dostępny)
"""

from __future__ import annotations

from typing import Optional, Dict, Any, List

from core import config
from .providers.alpha_vantage_provider import AlphaVantageProvider
from .providers.yfinance_provider import YFinanceProvider


def _build_providers() -> List:
    providers = []

    # Alpha Vantage jeśli dostępny klucz
    keys = config.get_api_keys()
    av_key = keys.get("alpha_vantage")
    av = AlphaVantageProvider()
    av.configure(api_key=av_key)
    providers.append(av)

    # yfinance jako fallback
    providers.append(YFinanceProvider())

    return providers


def fetch_overview_best_effort(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Przechodzi po providerach i zwraca pierwszy sensowny wynik.
    """
    for provider in _build_providers():
        data = provider.fetch_company_overview(ticker)
        if data and data.get("ticker"):
            return data
    return None
