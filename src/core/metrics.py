# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\metrics.py

"""
Kanoniczne wskaźniki i normalizacja danych z różnych API
do ujednoliconego formatu wykorzystywanego w UI (okno edycji).

UWAGA: JSON nie musi przechowywać dokładnie tak nazwanych pól.
W pliku JSON trzymamy "metrics" jako dict {kanoniczna_nazwa: float}.
"""

from __future__ import annotations

from typing import Dict, Any, Optional

# Zestawy pól z wymagań
NUMERIC_FIELDS = [
    "Price",
    "Price Target",
    "PE Ratio",
    "Forward PE",
    "PEG Ratio",
    "Revenue Growth",
    "Gross Margin",
    "Debt / Equity Ratio",
    "Current Ratio",
    "ROE",
    "Free Cash Flow Margin",
    "EPS TTM",
    "PB Ratio",
    "PS Ratio",
    "Operating Margin",
    "Profit Margin",
    "Quick Ratio",
    "Cash Ratio",
    "Debt / FCF Ratio",
    "Earnings Growth",
    "EBITDA Margin",
    "ROIC",
    "User Growth",
    "Interest Coverage",
    "Net Debt / EBITDA",
    "Inventory Turnover",
    "Asset Turnover",
    "Operating Cash Flow",
    "Free Cash Flow",
    "FFO",
    "LTV",
    "R&D Sales",
    "CAC LTV",
]

LARGE_NUMERIC_FIELDS = [
    "Market Cap",
    "Revenue",
    "Operating Cash Flow",
    "Free Cash Flow",
    "FFO",
    "LTV",
]

CANONICAL_FIELDS = NUMERIC_FIELDS  # pełna lista w UI
CANONICAL_SET = set(CANONICAL_FIELDS + LARGE_NUMERIC_FIELDS)


def _sf(x: Any) -> Optional[float]:
    try:
        if x is None or x == "":
            return None
        return float(x)
    except Exception:
        return None


def _pct(x: Any) -> Optional[float]:
    """
    Konwertuje ułamek (0.12) -> procent (12.0). Jeżeli wejście już wygląda
    jak procent (np. 12.0), nie mamy sposobu by rozpoznać – przyjmujemy, że <1 oznacza ułamek.
    """
    v = _sf(x)
    if v is None:
        return None
    if -1.0 <= v <= 1.0:
        return v * 100.0
    return v


def normalize_from_yfinance(info: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Mapowanie pól z yf.Ticker(...).info"""
    m: Dict[str, Optional[float]] = {}
    # Ceny / wyceny
    m["Price"] = _sf(info.get("currentPrice") or info.get("regularMarketPrice"))
    m["Price Target"] = _sf(info.get("targetMeanPrice"))
    m["PE Ratio"] = _sf(info.get("trailingPE"))
    m["Forward PE"] = _sf(info.get("forwardPE"))
    m["PEG Ratio"] = _sf(info.get("pegRatio"))
    m["PB Ratio"] = _sf(info.get("priceToBook"))
    m["PS Ratio"] = _sf(info.get("priceToSalesTrailing12Months"))
    m["Market Cap"] = _sf(info.get("marketCap"))
    # Wzrost / marże
    m["Revenue Growth"] = _pct(info.get("revenueGrowth"))
    m["Gross Margin"] = _pct(info.get("grossMargins"))
    m["Operating Margin"] = _pct(info.get("operatingMargins"))
    m["Profit Margin"] = _pct(info.get("profitMargins"))
    m["EBITDA Margin"] = _pct(info.get("ebitdaMargins"))
    m["Earnings Growth"] = _pct(info.get("earningsGrowth"))
    # Płynność / zadłużenie
    m["Current Ratio"] = _sf(info.get("currentRatio"))
    m["Quick Ratio"] = _sf(info.get("quickRatio"))
    m["Cash Ratio"] = _sf(info.get("cashRatio"))
    m["Debt / Equity Ratio"] = _sf(info.get("debtToEquity"))
    # Rentowności / kapitał
    m["ROE"] = _pct(info.get("returnOnEquity"))
    m["ROIC"] = _pct(info.get("returnOnCapital"))  # może nie istnieć
    # Przepływy / FCF
    m["Operating Cash Flow"] = _sf(info.get("operatingCashflow"))
    m["Free Cash Flow"] = _sf(info.get("freeCashflow"))
    # Inne (często brak w yfinance)
    m["EPS TTM"] = _sf(info.get("trailingEps"))
    # Placeholdery (brak w yfinance, ale trzymamy klucz w UI -> None)
    for k in CANONICAL_SET:
        m.setdefault(k, None)
    return m


def normalize_from_alpha_vantage(overview: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Mapowanie z Alpha Vantage OVERVIEW."""
    m: Dict[str, Optional[float]] = {}
    m["Price Target"] = _sf(overview.get("AnalystTargetPrice"))
    m["PE Ratio"] = _sf(overview.get("PERatio") or overview.get("TrailingPE"))
    m["Forward PE"] = _sf(overview.get("ForwardPE"))
    m["PEG Ratio"] = _sf(overview.get("PEGRatio"))
    m["PS Ratio"] = _sf(overview.get("PriceToSalesRatioTTM"))
    m["PB Ratio"] = _sf(overview.get("PriceToBookRatio"))
    m["Market Cap"] = _sf(overview.get("MarketCapitalization"))
    m["Revenue"] = _sf(overview.get("RevenueTTM"))
    m["Operating Margin"] = _pct(overview.get("OperatingMarginTTM"))
    m["Profit Margin"] = _pct(overview.get("ProfitMargin"))
    m["ROE"] = _pct(overview.get("ReturnOnEquityTTM"))
    m["EPS TTM"] = _sf(overview.get("EPS"))
    # Growth
    m["Revenue Growth"] = _pct(overview.get("QuarterlyRevenueGrowthYOY"))
    m["Earnings Growth"] = _pct(overview.get("QuarterlyEarningsGrowthYOY"))
    # Placeholdery
    for k in CANONICAL_SET:
        m.setdefault(k, None)
    return m


def normalize_from_fmp(profile: Dict[str, Any], ratios_ttm: Optional[Dict[str, Any]]) -> Dict[str, Optional[float]]:
    """
    FinancialModelingPrep: łączy 'profile' i 'ratios-ttm' (pierwszy element listy).
    """
    m: Dict[str, Optional[float]] = {}
    # z profile
    m["Price"] = _sf(profile.get("price"))
    m["Market Cap"] = _sf(profile.get("mktCap"))
    m["PE Ratio"] = _sf(profile.get("pe"))
    m["PB Ratio"] = _sf(profile.get("priceToBook"))
    m["EPS TTM"] = _sf(profile.get("eps"))
    m["PS Ratio"] = _sf(profile.get("priceToSalesTTM") or profile.get("priceToSalesTrailing12Months"))
    # z ratios-ttm
    if ratios_ttm:
        m["Operating Margin"] = _pct(ratios_ttm.get("operatingMarginTTM"))
        m["Profit Margin"] = _pct(ratios_ttm.get("netProfitMarginTTM") or ratios_ttm.get("profitMarginTTM"))
        m["ROE"] = _pct(ratios_ttm.get("returnOnEquityTTM"))
        m["Revenue Growth"] = _pct(ratios_ttm.get("revenueGrowthTTM"))
        m["Earnings Growth"] = _pct(ratios_ttm.get("epsgrowthTTM") or ratios_ttm.get("earningsGrowthTTM"))
        m["EBITDA Margin"] = _pct(ratios_ttm.get("ebitdaMarginTTM"))
        m["Debt / Equity Ratio"] = _sf(ratios_ttm.get("debtEquityRatioTTM"))
        m["Current Ratio"] = _sf(ratios_ttm.get("currentRatioTTM"))
        m["Quick Ratio"] = _sf(ratios_ttm.get("quickRatioTTM"))
        m["Interest Coverage"] = _sf(ratios_ttm.get("interestCoverageTTM"))
        m["Net Debt / EBITDA"] = _sf(ratios_ttm.get("netDebtToEBITDATTM"))
    for k in CANONICAL_SET:
        m.setdefault(k, None)
    return m


def normalize_from_finnhub(metric: Dict[str, Any], quote: Optional[Dict[str, Any]]) -> Dict[str, Optional[float]]:
    """
    Finnhub: 'metric' (metric=all) + 'quote' (cena).
    """
    m: Dict[str, Optional[float]] = {}
    if quote:
        m["Price"] = _sf(quote.get("c"))
    # metric
    m["PE Ratio"] = _sf(metric.get("peBasicExclExtraTTM") or metric.get("peNormalizedAnnual"))
    m["Forward PE"] = _sf(metric.get("peForwardAnnual"))
    m["PEG Ratio"] = _sf(metric.get("pegAnnual"))
    m["PB Ratio"] = _sf(metric.get("pbAnnual"))
    m["PS Ratio"] = _sf(metric.get("psTTM"))
    m["Market Cap"] = _sf(metric.get("marketCapitalization"))
    m["Revenue"] = _sf(metric.get("revenueTTM"))
    m["Operating Margin"] = _pct(metric.get("operatingMarginTTM"))
    m["Profit Margin"] = _pct(metric.get("netProfitMarginTTM"))
    m["ROE"] = _pct(metric.get("roeTTM"))
    m["ROIC"] = _pct(metric.get("roicTTM"))
    m["EPS TTM"] = _sf(metric.get("epsBasicExclExtraItemsTTM") or metric.get("epsInclExtraItemsTTM"))
    m["Revenue Growth"] = _pct(metric.get("revenueGrowthTTMYoy"))
    m["Earnings Growth"] = _pct(metric.get("epsGrowthTTMYoy"))
    m["Current Ratio"] = _sf(metric.get("currentRatioAnnual"))
    m["Quick Ratio"] = _sf(metric.get("quickRatioAnnual"))
    m["Debt / Equity Ratio"] = _sf(metric.get("totalDebtToEquityAnnual"))
    m["Operating Cash Flow"] = _sf(metric.get("operatingCashFlowTTM"))
    m["Free Cash Flow"] = _sf(metric.get("freeCashFlowTTM"))
    m["EBITDA Margin"] = _pct(metric.get("ebitdaMarginTTM"))
    for k in CANONICAL_SET:
        m.setdefault(k, None)
    return m


def normalize(provider: str, payload: Dict[str, Any], aux: Optional[Dict[str, Any]] = None) -> Dict[str, Optional[float]]:
    """
    Główne wejście normalizacji.
    :param provider: nazwa providera (alpha_vantage, yfinance, fmp, finnhub)
    :param payload: surowe dane główne
    :param aux: dane dodatkowe (np. dla finnhub quote)
    """
    p = provider.lower()
    if p == "yfinance":
        return normalize_from_yfinance(payload)
    if p == "alpha_vantage":
        return normalize_from_alpha_vantage(payload)
    if p == "fmp":
        return normalize_from_fmp(payload, aux)
    if p == "finnhub":
        return normalize_from_finnhub(payload, aux)
    # domyślnie puste z kluczami
    m: Dict[str, Optional[float]] = {k: None for k in CANONICAL_SET}
    return m
