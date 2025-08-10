# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\dialogs.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, Optional

from core.models import CompanySnapshot
from core.storage import save_snapshot
from datetime import date


class EditCompanyDialog(tk.Toplevel):
    """
    Okienko edycji danych spółki.
    Uzupełnione danymi z API/JSON; można edytować i zapisać do migawki z dnia dzisiejszego.
    """

    def __init__(self, master: tk.Misc, initial: Dict[str, Any]) -> None:
        super().__init__(master)
        self.title(f"Edycja: {initial.get('ticker','')}")
        self.resizable(False, False)
        self.result: Optional[Dict[str, Any]] = None

        # Pola
        self.vars = {
            "name": tk.StringVar(value=initial.get("name") or ""),
            "ticker": tk.StringVar(value=(initial.get("ticker") or "").upper()),
            "sector": tk.StringVar(value=initial.get("sector") or ""),
            "industry": tk.StringVar(value=initial.get("industry") or ""),
            "development_phase": tk.StringVar(value=initial.get("development_phase") or ""),
            "revenue": tk.StringVar(value=str(initial.get("revenue") or "")),
            "margin": tk.StringVar(value=str(initial.get("margin") or "")),
            "points": tk.StringVar(value=str(initial.get("points") or "")),
        }

        frm = ttk.Frame(self, padding=12)
        frm.grid(sticky="nsew")

        row = 0
        for label, key in [
            ("Nazwa spółki", "name"),
            ("Ticker", "ticker"),
            ("Sektor", "sector"),
            ("Branża", "industry"),
            ("Faza rozwoju", "development_phase"),
            ("Przychody", "revenue"),
            ("Marża %", "margin"),
            ("Punkty", "points"),
        ]:
            ttk.Label(frm, text=label + ":").grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(frm, textvariable=self.vars[key], width=40).grid(row=row, column=1, sticky="ew", pady=4)
            row += 1

        btns = ttk.Frame(frm)
        btns.grid(row=row, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btns, text="Zapisz", command=self.on_save).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Anuluj", command=self.destroy).grid(row=0, column=1, padx=6)

        self.bind("<Return>", lambda e: self.on_save())
        self.bind("<Escape>", lambda e: self.destroy())

        self.grab_set()
        self.transient(master)
        self.wait_visibility()
        self.focus()

    def on_save(self) -> None:
        try:
            snapshot = CompanySnapshot(
                date=date.today().isoformat(),
                name=self.vars["name"].get().strip() or None,
                ticker=self.vars["ticker"].get().strip().upper() or None,
                sector=self.vars["sector"].get().strip() or None,
                industry=self.vars["industry"].get().strip() or None,
                development_phase=self.vars["development_phase"].get().strip() or None,
                revenue=float(self.vars["revenue"].get()) if self.vars["revenue"].get().strip() else None,
                margin=float(self.vars["margin"].get()) if self.vars["margin"].get().strip() else None,
                points=float(self.vars["points"].get()) if self.vars["points"].get().strip() else None,
            )
            save_snapshot(snapshot)
            self.result = snapshot.to_dict()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Błąd zapisu", str(e))
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się zapisać: {e}")
