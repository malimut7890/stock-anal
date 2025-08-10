# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\api\providers\base.py

from __future__ import annotations

from typing import Optional, Dict, Any, Protocol


class MarketDataProvider(Protocol):
    """Interfejs dla dostawców danych rynkowych."""

    name: str

    def configure(self, **kwargs) -> None:
        ...

    def fetch_company_overview(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Powinno zwrócić słownik z polami:
        name, ticker, sector, industry, revenue, margin, development_phase
        (development_phase może nie być dostępna w API – ustawiamy None)
        """
        ...
