# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\finnhub_provider.py

from __future__ import annotations

"""
Finnhub provider.
Wykorzystujemy:
- /stock/profile2 (podstawowe informacje)
- /stock/metric?metric=all (wskaźniki)
- /quote (cena)
Można podać wiele kluczy (oddzielonych przecinkami) – użyjemy pierwszego.
"""

import logging
from typing import Optional, Dict, Any

import requests

from core.metrics import normalize

logger = logging.getLogger(__name__)


class FinnhubProvider:
    name = "finnhub"

    def __init__(self) -> None:
        self.api_key: Optional[str] = None

    def configure(self, **kwargs) -> None:
        self.api_key = kwargs.get("api_key")

    def _first_key(self) -> Optional[str]:
        if not self.api_key:
            return None
        return str(self.api_key).split(",")[0].strip()

    def fetch_company_overview(self, ticker: str) -> Optional[Dict[str, Any]]:
        key = self._first_key()
        if not key:
            logger.error("Brak klucza API dla Finnhub.")
            return None
        try:
            sym = ticker.upper()
            base = "https://finnhub.io/api/v1"
            prof = requests.get(f"{base}/stock/profile2", params={"symbol": sym, "token": key}, timeout=20)
            prof.raise_for_status()
            profile = prof.json() or {}
            # metric
            met = requests.get(f"{base}/stock/metric", params={"symbol": sym, "metric": "all", "token": key}, timeout=20)
            met.raise_for_status()
            metric = met.json() or {}
            series = metric.get("metric", {})
            # quote
            qt = requests.get(f"{base}/quote", params={"symbol": sym, "token": key}, timeout=15)
            qt.raise_for_status()
            quote = qt.json() or {}

            metrics = normalize("finnhub", series, quote)

            name = profile.get("name") or profile.get("displaySymbol") or sym
            sector = profile.get("finnhubIndustry")
            industry = None  # Finnhub nie zwraca jednoznacznie "industry" w standardzie

            return {
                "name": name,
                "ticker": sym,
                "sector": sector,
                "industry": industry,
                "revenue": metrics.get("Revenue"),
                "margin": metrics.get("Profit Margin"),
                "development_phase": None,
                "metrics": metrics,
                "raw_provider": self.name,
                "raw_payload": {"profile2": profile, "metric": series, "quote": quote},
            }
        except Exception as e:
            logger.error("Błąd pobierania z Finnhub dla %s: %s", ticker, e)
            return None
