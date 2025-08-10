# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\api_tab.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from core import config


class ApiTab(ttk.Frame):
    """
    Zakładka API:
    - podgląd skonfigurowanych kluczy
    - możliwość dodania/aktualizacji klucza (np. alpha_vantage)
    """

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        self.keys = config.get_api_keys()

        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="w")

        ttk.Label(form, text="Dostawca (np. alpha_vantage):").grid(row=0, column=0, sticky="w", pady=4)
        self.provider_var = tk.StringVar(value="alpha_vantage")
        ttk.Entry(form, textvariable=self.provider_var, width=30).grid(row=0, column=1, sticky="w", pady=4, padx=6)

        ttk.Label(form, text="Klucz API:").grid(row=1, column=0, sticky="w", pady=4)
        self.key_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.key_var, width=40, show="*").grid(row=1, column=1, sticky="w", pady=4, padx=6)

        ttk.Button(form, text="Zapisz klucz", command=self.save_key).grid(row=2, column=0, columnspan=2, pady=6)

        # Lista kluczy
        ttk.Label(self, text="Skonfigurowane API:").grid(row=1, column=0, sticky="w", pady=(12, 4))
        self.tree = ttk.Treeview(self, columns=("provider", "status"), show="headings", height=6)
        self.tree.heading("provider", text="Dostawca")
        self.tree.heading("status", text="Stan")
        self.tree.column("provider", width=200, anchor="w")
        self.tree.column("status", width=120, anchor="w")
        self.tree.grid(row=2, column=0, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.refresh_keys()

    def save_key(self) -> None:
        provider = self.provider_var.get().strip()
        key = self.key_var.get().strip()
        if not provider or not key:
            messagebox.showwarning("Uwaga", "Podaj nazwę dostawcy i klucz.")
            return
        config.set_api_key(provider, key)
        self.keys = config.get_api_keys()
        self.key_var.set("")
        self.refresh_keys()
        messagebox.showinfo("OK", f"Zapisano klucz dla {provider}.")

    def refresh_keys(self) -> None:
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        for name in sorted(self.keys.keys()):
            self.tree.insert("", "end", values=(name, "skonfigurowany"))
