# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_metrics.py

from src.core.metrics import normalize_from_alpha_vantage, normalize_from_yfinance


def test_normalize_alpha_vantage_basic():
    av = {
        "Name": "ACME Corp",
        "Symbol": "ACME",
        "PERatio": "15.2",
        "ForwardPE": "12.1",
        "PEGRatio": "1.5",
        "PriceToSalesRatioTTM": "3.2",
        "PriceToBookRatio": "2.0",
        "MarketCapitalization": "1000000000",
        "RevenueTTM": "500000000",
        "OperatingMarginTTM": "0.20",
        "ProfitMargin": "0.15",
        "ReturnOnEquityTTM": "0.10",
        "EPS": "2.45",
        "QuarterlyRevenueGrowthYOY": "0.25",
        "QuarterlyEarningsGrowthYOY": "0.30",
    }
    m = normalize_from_alpha_vantage(av)
    assert m["PE Ratio"] == 15.2
    assert m["Forward PE"] == 12.1
    assert m["PEG Ratio"] == 1.5
    assert m["PS Ratio"] == 3.2
    assert m["PB Ratio"] == 2.0
    assert m["Market Cap"] == 1_000_000_000.0
    assert m["Revenue"] == 500_000_000.0
    assert round(m["Operating Margin"] or 0, 1) == 20.0
    assert round(m["Profit Margin"] or 0, 1) == 15.0
    assert round(m["ROE"] or 0, 1) == 10.0
    assert m["EPS TTM"] == 2.45
    assert round(m["Revenue Growth"] or 0, 1) == 25.0
    assert round(m["Earnings Growth"] or 0, 1) == 30.0


def test_normalize_yfinance_basic():
    yf_info = {
        "currentPrice": 123.45,
        "targetMeanPrice": 150.0,
        "trailingPE": 18.0,
        "forwardPE": 16.5,
        "pegRatio": 1.2,
        "priceToBook": 5.0,
        "priceToSalesTrailing12Months": 8.0,
        "marketCap": 2_000_000_000,
        "revenueGrowth": 0.12,
        "grossMargins": 0.55,
        "operatingMargins": 0.22,
        "profitMargins": 0.11,
        "ebitdaMargins": 0.18,
        "earningsGrowth": 0.07,
        "currentRatio": 1.6,
        "quickRatio": 1.2,
        "cashRatio": 0.5,
        "debtToEquity": 80.0,
        "returnOnEquity": 0.09,
        "trailingEps": 5.5,
        "operatingCashflow": 100_000_000,
        "freeCashflow": 60_000_000,
    }
    m = normalize_from_yfinance(yf_info)
    assert m["Price"] == 123.45
    assert m["Price Target"] == 150.0
    assert m["PE Ratio"] == 18.0
    assert m["Forward PE"] == 16.5
    assert m["PEG Ratio"] == 1.2
    assert m["PB Ratio"] == 5.0
    assert m["PS Ratio"] == 8.0
    assert m["Market Cap"] == 2_000_000_000
    assert round(m["Revenue Growth"] or 0, 1) == 12.0
    assert round(m["Gross Margin"] or 0, 1) == 55.0
    assert round(m["Operating Margin"] or 0, 1) == 22.0
    assert round(m["Profit Margin"] or 0, 1) == 11.0
    assert round(m["EBITDA Margin"] or 0, 1) == 18.0
    assert round(m["Earnings Growth"] or 0, 1) == 7.0
    assert m["Current Ratio"] == 1.6
    assert m["Quick Ratio"] == 1.2
    assert m["Cash Ratio"] == 0.5
    assert m["Debt / Equity Ratio"] == 80.0
    assert round(m["ROE"] or 0, 1) == 9.0
    assert m["Operating Cash Flow"] == 100_000_000
    assert m["Free Cash Flow"] == 60_000_000
