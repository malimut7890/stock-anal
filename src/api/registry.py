# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\registry.py

"""
Rejestr i wybór providera danych.

DWA TRYBY:
1) fetch_overview_best_effort(ticker) – zwraca pierwszy pełniejszy wynik (kompatybilność).
2) fetch_overview_merge_missing(ticker) – **NOWE**: łączy wyniki z wielu API,
   uzupełniając brakujące pola/metryki do skutku (albo do wyczerpania źródeł).
"""

from __future__ import annotations

from typing import Optional, Dict, Any, List

from core import config
from core.metrics import CANONICAL_SET
from .providers.alpha_vantage_provider import AlphaVantageProvider
from .providers.fmp_provider import FMPProvider
from .providers.finnhub_provider import FinnhubProvider
from .providers.yfinance_provider import YFinanceProvider


def _build_providers() -> List:
    """
    Kolejność historyczna (zachowana dla kompatybilności best_effort):
    AV -> FMP -> Finnhub -> yfinance
    """
    providers = []
    keys = config.get_api_keys()

    av = AlphaVantageProvider()
    av.configure(api_key=keys.get("alpha_vantage"))
    providers.append(av)

    fmp = FMPProvider()
    fmp.configure(api_key=keys.get("fmp"))
    providers.append(fmp)

    fh = FinnhubProvider()
    fh.configure(api_key=keys.get("finnhub"))
    providers.append(fh)

    providers.append(YFinanceProvider())
    return providers


def _build_providers_priority_merge() -> List:
    """
    Kolejność zoptymalizowana pod **pokrycie** metryk:
    Finnhub → FMP → Alpha Vantage → yfinance
    """
    providers = []
    keys = config.get_api_keys()

    fh = FinnhubProvider()
    fh.configure(api_key=keys.get("finnhub"))
    providers.append(fh)

    fmp = FMPProvider()
    fmp.configure(api_key=keys.get("fmp"))
    providers.append(fmp)

    av = AlphaVantageProvider()
    av.configure(api_key=keys.get("alpha_vantage"))
    providers.append(av)

    providers.append(YFinanceProvider())
    return providers


def fetch_overview_best_effort(ticker: str) -> Optional[Dict[str, Any]]:
    for provider in _build_providers():
        data = provider.fetch_company_overview(ticker)
        if data and data.get("ticker"):
            return data
    return None


def fetch_overview_merge_missing(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Uzupełnia brakujące informacje przechodząc po providerach w kolejności
    zdefiniowanej w _build_providers_priority_merge().

    Zasady:
    - Pola bazowe (name, sector, industry, revenue, margin) uzupełniane tylko gdy puste.
    - 'metrics': dla każdego klucza z CANONICAL_SET bierzemy pierwszą nie-None wartość.
    - Zwracamy także listę źródeł w 'raw_sources' (nazwa providera).
    """
    merged: Dict[str, Any] = {
        "name": None,
        "ticker": ticker.upper(),
        "sector": None,
        "industry": None,
        "development_phase": None,
        "revenue": None,
        "margin": None,
        "points": None,
        "metrics": {k: None for k in CANONICAL_SET},
        "raw_provider": "merged",
        "raw_payload": None,  # w trybie merge nie trzymamy jednego payloadu
        "raw_sources": [],
    }

    any_hit = False
    for provider in _build_providers_priority_merge():
        d = provider.fetch_company_overview(ticker)
        if not d:
            continue
        any_hit = True
        merged["raw_sources"].append(d.get("raw_provider") or getattr(provider, "name", "unknown"))

        # uzupełnij pola bazowe
        for k in ["name", "sector", "industry", "development_phase", "revenue", "margin"]:
            if merged.get(k) in (None, "", 0) and d.get(k) not in (None, ""):
                merged[k] = d.get(k)

        # metryki – tylko brakujące
        srcm = d.get("metrics") or {}
        for mk, mv in srcm.items():
            if mk in merged["metrics"] and merged["metrics"][mk] is None and mv is not None:
                merged["metrics"][mk] = mv

    return merged if any_hit else None
