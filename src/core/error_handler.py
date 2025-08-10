# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\core\error_handler.py

"""
Centralna konfiguracja logowania błędów.
Tworzy plik logs/error.log i zapisuje wyłącznie poziom ERROR oraz wyżej.
"""

import logging
import logging.handlers
import os
from typing import Optional


def setup_logging(error_only: bool = True, logs_dir: Optional[str] = None) -> None:
    """
    Konfiguruje logowanie.

    :param error_only: jeżeli True – loguje tylko ERROR i CRITICAL.
    :param logs_dir: katalog na logi; jeżeli None – użyj <BASE>/logs
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    logs_dir = logs_dir or os.path.join(base_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)

    log_path = os.path.join(logs_dir, "error.log")

    # Czyścimy poprzednie handlery (ważne przy ponownym imporcie w testach)
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    level = logging.ERROR if error_only else logging.INFO

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.handlers.RotatingFileHandler(
        log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    root.setLevel(level)
    root.addHandler(file_handler)
