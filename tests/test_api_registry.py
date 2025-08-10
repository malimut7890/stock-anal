# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_api_registry.py

from src.api import registry


class _P1:
    name = "p1"
    def fetch_company_overview(self, ticker):
        return {
            "name": None,
            "ticker": ticker.upper(),
            "sector": None,
            "industry": None,
            "revenue": None,
            "margin": None,
            "development_phase": None,
            "metrics": {"PE Ratio": 10.0, "Price": None},
            "raw_provider": "p1",
            "raw_payload": {},
        }


class _P2:
    name = "p2"
    def fetch_company_overview(self, ticker):
        return {
            "name": "Acme",
            "ticker": ticker.upper(),
            "sector": "Tech",
            "industry": "SaaS",
            "revenue": 100.0,
            "margin": 20.0,
            "development_phase": "Growth",
            "metrics": {"Price": 123.0},
            "raw_provider": "p2",
            "raw_payload": {},
        }


def test_merge_missing(monkeypatch):
    monkeypatch.setattr(registry, "_build_providers_priority_merge", lambda: [_P1(), _P2()])
    out = registry.fetch_overview_merge_missing("ACME")
    assert out is not None
    assert out["name"] == "Acme"  # z P2
    assert out["sector"] == "Tech"
    # metryki: PE Ratio z P1, Price z P2
    assert out["metrics"]["PE Ratio"] == 10.0
    assert out["metrics"]["Price"] == 123.0
    assert out["raw_sources"] == ["p1", "p2"]
