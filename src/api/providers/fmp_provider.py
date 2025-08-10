# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\fmp_provider.py

from __future__ import annotations

"""
FinancialModelingPrep provider (FMP).
Korzystamy z endpointów:
- /api/v3/profile/{ticker}
- /api/v3/ratios-ttm/{ticker}
"""

import logging
from typing import Optional, Dict, Any, List

import requests

from core.metrics import normalize

logger = logging.getLogger(__name__)


class FMPProvider:
    name = "fmp"

    def __init__(self) -> None:
        self.api_key: Optional[str] = None

    def configure(self, **kwargs) -> None:
        self.api_key = kwargs.get("api_key")

    def fetch_company_overview(self, ticker: str) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            logger.error("Brak klucza API dla FMP.")
            return None
        try:
            sym = ticker.upper()
            base = "https://financialmodelingprep.com/api/v3"
            p = requests.get(f"{base}/profile/{sym}", params={"apikey": self.api_key}, timeout=20)
            p.raise_for_status()
            prof_list: List[Dict[str, Any]] = p.json() or []
            if not prof_list:
                logger.error("Pusty profil FMP dla %s", sym)
                return None
            profile = prof_list[0]

            r = requests.get(f"{base}/ratios-ttm/{sym}", params={"apikey": self.api_key}, timeout=20)
            ratios_list: List[Dict[str, Any]] = []
            try:
                r.raise_for_status()
                ratios_list = r.json() or []
            except Exception:
                ratios_list = []
            ratios = ratios_list[0] if ratios_list else None

            metrics = normalize("fmp", profile, ratios)

            name = profile.get("companyName") or profile.get("companyName")
            sector = profile.get("sector")
            industry = profile.get("industry")

            return {
                "name": name or sym,
                "ticker": sym,
                "sector": sector,
                "industry": industry,
                "revenue": None,  # w profilu brak; metryki TTM w ratios (użyte w metrics)
                "margin": metrics.get("Profit Margin"),
                "development_phase": None,
                "metrics": metrics,
                "raw_provider": self.name,
                "raw_payload": {"profile": profile, "ratios_ttm": ratios},
            }
        except Exception as e:
            logger.error("Błąd pobierania z FMP dla %s: %s", ticker, e)
            return None
