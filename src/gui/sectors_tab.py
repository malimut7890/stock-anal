# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\sectors_tab.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from core import config


class SectorsTab(ttk.Frame):
    """
    Zakładka Sektory:
    - dodawanie sektorów oraz listy wskaźników (na razie tekstowo)
    """

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="w")

        ttk.Label(form, text="Nazwa sektora:").grid(row=0, column=0, sticky="w", pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=30).grid(row=0, column=1, sticky="w", pady=4, padx=6)

        ttk.Label(form, text="Wskaźniki (po przecinku):").grid(row=1, column=0, sticky="w", pady=4)
        self.ind_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.ind_var, width=40).grid(row=1, column=1, sticky="w", pady=4, padx=6)

        ttk.Button(form, text="Dodaj sektor", command=self.add_sector).grid(row=2, column=0, columnspan=2, pady=6)

        ttk.Label(self, text="Zdefiniowane sektory:").grid(row=3, column=0, sticky="w", pady=(12, 4))
        self.tree = ttk.Treeview(self, columns=("sektor", "wskaźniki"), show="headings", height=10)
        self.tree.heading("sektor", text="Sektor")
        self.tree.heading("wskaźniki", text="Wskaźniki")
        self.tree.column("sektor", width=200, anchor="w")
        self.tree.column("wskaźniki", width=360, anchor="w")
        self.tree.grid(row=4, column=0, sticky="nsew")

        self.grid_rowconfigure(4, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.refresh()

    def add_sector(self) -> None:
        name = self.name_var.get().strip()
        inds = [i.strip() for i in self.ind_var.get().split(",") if i.strip()]
        if not name:
            messagebox.showwarning("Uwaga", "Podaj nazwę sektora.")
            return
        config.add_sector(name, inds)
        self.name_var.set("")
        self.ind_var.set("")
        self.refresh()
        messagebox.showinfo("OK", f"Dodano sektor {name}.")

    def refresh(self) -> None:
        data = config.get_sectors()
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        for name, meta in sorted(data.items(), key=lambda kv: kv[0].lower()):
            inds = ", ".join(meta.get("indicators", []))
            self.tree.insert("", "end", values=(name, inds))
