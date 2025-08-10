# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\app.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.core.error_handler import setup_logging
from .main_tab import MainTab
from .api_tab import ApiTab
from .sectors_tab import SectorsTab


def run_gui() -> None:
    setup_logging()
    root = tk.Tk()
    root.title("stock anal — analiza spółek")

    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)

    main_tab = MainTab(nb)
    api_tab = ApiTab(nb)
    sectors_tab = SectorsTab(nb)

    nb.add(main_tab, text="Główna")
    nb.add(api_tab, text="API")
    nb.add(sectors_tab, text="Sektory")

    root.geometry("960x640")
    root.minsize(880, 560)
    root.mainloop()
