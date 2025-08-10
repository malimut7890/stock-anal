#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\run.py

"""
Punkt wejścia aplikacji "stock anal".
Uruchamia GUI oraz przygotowuje środowisko logowania błędów.
"""

import os
import sys

# Dodanie ścieżki src/ do importów
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from core.error_handler import setup_logging  # noqa: E402
from gui.app import run_app  # noqa: E402


def main() -> None:
    """Główna funkcja uruchamiająca aplikację."""
    setup_logging(error_only=True)  # logujemy wyłącznie błędy do logs/error.log
    run_app()


if __name__ == "__main__":
    main()
