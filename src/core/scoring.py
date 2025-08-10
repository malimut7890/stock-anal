# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\scoring.py

from __future__ import annotations

from typing import Dict, Any, Optional, Tuple, List

from .metrics import normalize_indicator_key


def _cmp(cond: str, x: float, thr: float) -> bool:
    if cond == ">":
        return x > thr
    if cond == ">=":
        return x >= thr
    if cond == "<":
        return x < thr
    if cond == "<=":
        return x <= thr
    if cond == "==":
        return x == thr
    return False


def _indicator_points(value: Optional[float], thresholds: List[Dict[str, Any]]) -> float:
    """
    Zwraca punkty dla wartości wg listy progów (pierwsze pasujące).
    Jeśli value jest None lub brak progów → 0.
    """
    if value is None or not thresholds:
        return 0.0
    for rule in thresholds:
        thr = float(rule.get("threshold"))
        pts = float(rule.get("points"))
        cond = str(rule.get("condition", ">"))
        if _cmp(cond, value, thr):
            return pts
    return 0.0


def classify_phase(metrics: Dict[str, Optional[float]], cfg: Dict[str, Any]) -> Optional[str]:
    """
    Klasyfikacja fazy wg sekcji 'phase_classification'.
    Zwraca nazwę fazy o najwyższej punktacji lub None gdy brak danych.
    """
    rules = cfg.get("phase_classification") or {}
    if not rules:
        return None

    best_phase = None
    best_score = float("-inf")
    for phase, checks in rules.items():
        s = 0.0
        for ch in checks:
            ind = normalize_indicator_key(ch["indicator"])
            val = metrics.get(ind)
            cond = ch.get("condition")
            ref = ch.get("value")
            points = float(ch.get("points", 0))
            if cond in ("3_quarterly_increases", "2_quarterly_decreases"):
                # TODO: trendy kwartalne – implementacja w kolejnej iteracji (wymaga historii)
                continue
            if val is None:
                continue
            if _cmp(cond, float(val), float(ref)):
                s += points
        if s > best_score:
            best_score = s
            best_phase = phase
    return best_phase


def score_company(
    metrics: Dict[str, Optional[float]],
    sector_name: str,
    sector_cfg: Dict[str, Any],
    phase_hint: Optional[str] = None,
) -> Tuple[Optional[str], float]:
    """
    Zwraca (phase, score_0_80) dla fundamentów (0..80), na podstawie konfiguracji sektora.
    - Wybiera fazę: phase_hint -> klasyfikacja -> None
    - Wylicza wagami 'main' wskaźniki z 'scoring_thresholds' (z fallbackami jeśli brak danych)
    Uwaga: modyfikatory trendów i 'modifiers' zostaną dołożone w kolejnej iteracji.
    """
    phase = phase_hint or classify_phase(metrics, sector_cfg) or "Wzrost"
    indicators_cfg = sector_cfg.get("indicators", {}).get(phase, {})
    weights: Dict[str, float] = indicators_cfg.get("weights", {})
    mains: List[str] = indicators_cfg.get("main", [])

    thresholds_all = sector_cfg.get("scoring_thresholds", {}).get(phase, {})

    total = 0.0
    total_w = 0.0

    for raw_key in mains:
        key = normalize_indicator_key(raw_key)
        w = float(weights.get(raw_key, 0.0))
        if w <= 0:
            continue
        total_w += w

        value = metrics.get(key)
        points = _indicator_points(value, thresholds_all.get(raw_key, []))

        # fallback jeśli brak wartości lub punkty==0, a są fallbacki
        if (value is None or points == 0.0) and "fallback" in indicators_cfg:
            for fb in indicators_cfg["fallback"].get(raw_key, []):
                fb_key_raw = fb.get("indicator")
                fb_key = normalize_indicator_key(fb_key_raw)
                fb_val = metrics.get(fb_key)
                fb_thr = thresholds_all.get(fb_key_raw, [])
                if fb_val is None or not fb_thr:
                    continue
                points = _indicator_points(fb_val, fb_thr)
                if points > 0:
                    break

        total += w * points

    if total_w > 0:
        # normalizacja do 0..80 (w progu konfiguracja zwykle 0..80 już),
        # ale utrzymujemy skalowanie wagowe
        score = total / total_w
    else:
        score = 0.0

    return phase, float(score)
