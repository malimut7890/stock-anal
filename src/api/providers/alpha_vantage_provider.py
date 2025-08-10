# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\alpha_vantage_provider.py

from __future__ import annotations

"""
Provider Alpha Vantage – wymaga klucza API.
Pobiera podstawowe informacje o spółce (OVERVIEW) i mapuje wskaźniki.
"""

import logging
from typing import Optional, Dict, Any

import requests

from core.metrics import normalize

logger = logging.getLogger(__name__)


class AlphaVantageProvider:
    name = "alpha_vantage"

    def __init__(self) -> None:
        self.api_key: Optional[str] = None

    def configure(self, **kwargs) -> None:
        self.api_key = kwargs.get("api_key")

    def fetch_company_overview(self, ticker: str) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            logger.error("Brak klucza API dla Alpha Vantage.")
            return None
        try:
            url = "https://www.alphavantage.co/query"
            params = {"function": "OVERVIEW", "symbol": ticker.upper(), "apikey": self.api_key}
            resp = requests.get(url, params=params, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            if not data or "Symbol" not in data:
                logger.error("Pusty/niepoprawny wynik z Alpha Vantage dla %s: %s", ticker, data)
                return None

            metrics = normalize("alpha_vantage", data)

            return {
                "name": data.get("Name") or ticker.upper(),
                "ticker": data.get("Symbol", ticker.upper()),
                "sector": data.get("Sector"),
                "industry": data.get("Industry"),
                "revenue": _safe_float(data.get("RevenueTTM")),
                "margin": _safe_float(data.get("ProfitMargin")) * 100 if data.get("ProfitMargin") else None,
                "development_phase": None,
                "metrics": metrics,
                "raw_provider": self.name,
                "raw_payload": data,
            }
        except Exception as e:
            logger.error("Błąd pobierania z Alpha Vantage dla %s: %s", ticker, e)
            return None


def _safe_float(x: Any) -> Optional[float]:
    try:
        return float(x)
    except Exception:
        return None
