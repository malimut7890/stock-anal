# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\app.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .main_tab import MainTab
from .api_tab import ApiTab
from .sectors_tab import SectorsTab


def run_app() -> None:
    root = tk.Tk()
    root.title("stock anal — Analiza spółek giełdowych")
    root.geometry("900x600")

    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)

    nb.add(MainTab(nb), text="Główna")
    nb.add(ApiTab(nb), text="API")
    nb.add(SectorsTab(nb), text="Sektory")

    root.mainloop()
