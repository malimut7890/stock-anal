# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_scoring_tech.py

from src.core.scoring import score_company
from src.core.metrics import normalize_indicator_key


TECH_CFG_MIN = {
    "sector": "Technology",
    "indicators": {
        "Wzrost": {
            "main": ["revenue_growth", "roe", "free_cash_flow_margin"],
            "weights": {"revenue_growth": 0.4, "roe": 0.3, "free_cash_flow_margin": 0.3},
            "fallback": {},
        }
    },
    "scoring_thresholds": {
        "Wzrost": {
            "revenue_growth": [
                {"threshold": 30, "points": 70, "condition": ">"},
                {"threshold": 20, "points": 50, "condition": ">"},
                {"threshold": 10, "points": 30, "condition": ">"},
                {"threshold": -1000, "points": 0, "condition": ">="},
            ],
            "roe": [
                {"threshold": 20, "points": 60, "condition": ">"},
                {"threshold": 10, "points": 40, "condition": ">"},
                {"threshold": 0, "points": 10, "condition": ">="},
                {"threshold": -1000, "points": 0, "condition": ">="},
            ],
            "free_cash_flow_margin": [
                {"threshold": 15, "points": 40, "condition": ">"},
                {"threshold": 10, "points": 30, "condition": ">"},
                {"threshold": 0, "points": 10, "condition": ">="},
                {"threshold": -1000, "points": 0, "condition": ">="},
            ],
        }
    },
    "phase_classification": {},
}


def test_score_growth_simple():
    # Metryki w kanonicznych kluczach GUI
    metrics = {
        normalize_indicator_key("revenue_growth"): 35.0,
        normalize_indicator_key("roe"): 20.0,
        normalize_indicator_key("free_cash_flow_margin"): 15.0,
    }

    phase, score = score_company(metrics, "Technology", TECH_CFG_MIN, phase_hint="Wzrost")
    # Punkty: rev=70, roe=60, fcf=40 => 0.4*70 + 0.3*60 + 0.3*40 = 28+18+12=58
    assert phase == "Wzrost"
    assert abs(score - 58.0) < 1e-6
