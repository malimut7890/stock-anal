# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\error_handler.py

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.dirname(_BASE_DIR)
LOGS_DIR = os.path.join(APP_DIR, "logs")
LOG_PATH = os.path.join(LOGS_DIR, "error.log")


def setup_logging() -> None:
    """
    Logger tylko błędów (ERROR i wyżej) do pliku logs/error.log.
    """
    os.makedirs(LOGS_DIR, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.ERROR)

    # Usuń istniejące handlery aby nie dublować
    for h in list(logger.handlers):
        logger.removeHandler(h)

    fh = RotatingFileHandler(LOG_PATH, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setLevel(logging.ERROR)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    fh.setFormatter(fmt)

    logger.addHandler(fh)

    # Dodatkowo błąd na stderr (opcjonalnie)
    sh = logging.StreamHandler()
    sh.setLevel(logging.ERROR)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
