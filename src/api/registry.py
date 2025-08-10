# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\registry.py

"""
Rejestr i wybór providera danych.
Priorytet (pierwszy działający zwraca dane):
1) Alpha Vantage (jeżeli ustawiony klucz)
2) FMP (jeżeli klucz)
3) Finnhub (jeżeli klucz)
4) yfinance (jeżeli pakiet dostępny)
"""

from __future__ import annotations

from typing import Optional, Dict, Any, List

from core import config
from .providers.alpha_vantage_provider import AlphaVantageProvider
from .providers.fmp_provider import FMPProvider
from .providers.finnhub_provider import FinnhubProvider
from .providers.yfinance_provider import YFinanceProvider


def _build_providers() -> List:
    providers = []

    # Wyciągamy wszystkie klucze
    keys = config.get_api_keys()

    # Alpha Vantage
    av = AlphaVantageProvider()
    av.configure(api_key=keys.get("alpha_vantage"))
    providers.append(av)

    # FMP
    fmp = FMPProvider()
    fmp.configure(api_key=keys.get("fmp"))
    providers.append(fmp)

    # Finnhub (możliwe wiele kluczy sklejone przecinkami)
    fh = FinnhubProvider()
    fh.configure(api_key=keys.get("finnhub"))
    providers.append(fh)

    # yfinance jako ostateczny fallback
    providers.append(YFinanceProvider())

    return providers


def fetch_overview_best_effort(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Przechodzi po providerach i zwraca pierwszy sensowny wynik (dict).
    Wynik zawiera pola:
      name, ticker, sector, industry, revenue, margin, development_phase, metrics, raw_provider, raw_payload
    """
    for provider in _build_providers():
        data = provider.fetch_company_overview(ticker)
        if data and data.get("ticker"):
            return data
    return None
