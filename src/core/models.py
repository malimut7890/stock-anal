# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\models.py

from __future__ import annotations

"""
Modele danych aplikacji.
"""

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any


@dataclass
class CompanySnapshot:
    """
    Migawka danych spółki dla konkretnego dnia.
    Przechowywana w plikach JSON per ticker.

    Pola są proste (str/float/int) aby ułatwić edycję ręczną.
    """

    date: str  # YYYY-MM-DD
    name: Optional[str] = None
    ticker: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None  # branża
    development_phase: Optional[str] = None  # faza rozwoju
    revenue: Optional[float] = None  # przychody
    margin: Optional[float] = None  # marża w %
    points: Optional[float] = None  # punkty (logika później)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
