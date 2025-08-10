# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\yfinance_provider.py

from __future__ import annotations

import logging
from typing import Optional, Dict, Any

try:
    import yfinance as yf  # type: ignore
except Exception:  # pragma: no cover
    yf = None  # jeżeli brak pakietu, provider zadziała jako niedostępny

from core.metrics import normalize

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

            metrics = normalize("yfinance", info)

            return {
                "name": name or ticker.upper(),
                "ticker": ticker.upper(),
                "sector": sector,
                "industry": industry,
                "revenue": info.get("totalRevenue"),  # może być None
                "margin": (info.get("profitMargins") or 0) * 100 if info.get("profitMargins") is not None else None,
                "development_phase": None,
                "metrics": metrics,
                "raw_provider": self.name,
                "raw_payload": info,
            }
        except Exception as e:  # pragma: no cover - zależne od sieci
            logger.error("Błąd pobierania z yfinance dla %s: %s", ticker, e)
            return None
