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
    - WKLEJKA: masowe wklejenie linii KEY=VALUE i zapisanie wielu kluczy naraz
    """

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        self.keys = config.get_api_keys()

        # Pojedynczy zapis
        box = ttk.LabelFrame(self, text="Pojedynczy klucz")
        box.grid(row=0, column=0, sticky="ew")
        box.columnconfigure(1, weight=1)

        ttk.Label(box, text="Dostawca (np. alpha_vantage):").grid(row=0, column=0, sticky="w", pady=4)
        self.provider_var = tk.StringVar(value="alpha_vantage")
        ttk.Entry(box, textvariable=self.provider_var, width=30).grid(row=0, column=1, sticky="ew", pady=4, padx=6)

        ttk.Label(box, text="Klucz API:").grid(row=1, column=0, sticky="w", pady=4)
        self.key_var = tk.StringVar()
        ttk.Entry(box, textvariable=self.key_var, width=40, show="*").grid(row=1, column=1, sticky="ew", pady=4, padx=6)

        ttk.Button(box, text="Zapisz klucz", command=self.save_key).grid(row=2, column=0, columnspan=2, pady=6)

        # Masowa wklejka
        bulk = ttk.LabelFrame(self, text="Masowe wklejenie (KEY=VALUE w każdej linii)")
        bulk.grid(row=1, column=0, sticky="nsew", pady=(12, 6))
        bulk.columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.bulk_text = tk.Text(bulk, width=80, height=10)
        self.bulk_text.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        ttk.Button(bulk, text="Zapisz wszystkie", command=self.save_bulk).grid(row=1, column=0, sticky="w", padx=6, pady=6)

        # Lista kluczy
        ttk.Label(self, text="Skonfigurowane API:").grid(row=2, column=0, sticky="w", pady=(12, 4))
        self.tree = ttk.Treeview(self, columns=("provider", "key"), show="headings", height=10)
        self.tree.heading("provider", text="Dostawca")
        self.tree.heading("key", text="Klucz / Klucze (maskowane)")
        self.tree.column("provider", width=220, anchor="w")
        self.tree.column("key", width=520, anchor="w")
        self.tree.grid(row=3, column=0, sticky="nsew")
        self.grid_rowconfigure(3, weight=1)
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

    def save_bulk(self) -> None:
        text = self.bulk_text.get("1.0", "end")
        cnt = config.bulk_set_api_keys_from_env_blob(text)
        self.keys = config.get_api_keys()
        self.refresh_keys()
        messagebox.showinfo("OK", f"Zapisano {cnt} pozycji (rozpoznanych linii).")

    def refresh_keys(self) -> None:
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        for name, key in sorted(self.keys.items(), key=lambda kv: kv[0].lower()):
            masked = self._mask_key(str(key))
            self.tree.insert("", "end", values=(name, masked))

    @staticmethod
    def _mask_key(s: str) -> str:
        """Maskujemy klucze: zostawiamy 4 pierwsze i 2 ostatnie znaki każdego klucza."""
        parts = [p.strip() for p in s.split(",")]
        masked_parts = []
        for p in parts:
            if len(p) <= 6:
                masked_parts.append("***")
            else:
                masked_parts.append(p[:4] + "..." + p[-2:])
        return ", ".join(masked_parts)
