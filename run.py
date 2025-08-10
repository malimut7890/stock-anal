import os, sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE_DIR, "src")
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if SRC not in sys.path:
    sys.path.insert(0, SRC)

# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\run.py

from __future__ import annotations

from src.gui.app import run_gui

if __name__ == "__main__":
    run_gui()
