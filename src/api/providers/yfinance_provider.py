# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\yfinance_provider.py

from __future__ import annotations

import logging
from typing import Optional, Dict, Any

try:
    import yfinance as yf  # type: ignore
except Exception:  # pragma: no cover
    yf = None  # jeżeli brak pakietu, provider zadziała jako niedostępny

logger = logging.getLogger(__name__)


class YFinanceProvider:
    """Provider bez klucza API – dane podstawowe z Yahoo Finance."""

    name = "yfinance"

    def __init__(self) -> None:
        self.configured = yf is not None

    def configure(self, **kwargs) -> None:  # brak klucza
        pass

    def fetch_company_overview(self, ticker: str) -> Optional[Dict[str, Any]]:
        if not self.configured:
            logger.error("yfinance nie jest dostępny (brak pakietu).")
            return None
        try:
            t = yf.Ticker(ticker)
            info = t.info or {}
            name = info.get("longName") or info.get("shortName")
            sector = info.get("sector")
            industry = info.get("industry")
            # revenue i margin mogą nie być dostępne – ustawiamy None
            revenue = None
            margin = None
            return {
                "name": name or ticker.upper(),
                "ticker": ticker.upper(),
                "sector": sector,
                "industry": industry,
                "revenue": revenue,
                "margin": margin,
                "development_phase": None,
            }
        except Exception as e:  # pragma: no cover - zależne od sieci
            logger.error("Błąd pobierania z yfinance dla %s: %s", ticker, e)
            return None
