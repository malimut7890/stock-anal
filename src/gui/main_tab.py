# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\main_tab.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, List, Optional

from api.registry import fetch_overview_best_effort
from core.models import CompanySnapshot
from core.storage import save_snapshot, latest_snapshot
from datetime import date
from .dialogs import EditCompanyDialog


class MainTab(ttk.Frame):
    """
    Zakładka główna:
    - dodanie wielu tickerów naraz (np. nvda, rklb, nu)
    - tabelka z kolumnami: nazwa/ticker/sektor/branża/punkty/więcej
    - wybór wielu pozycji i przycisk "Pobierz" (pobranie danych z API i zapis do JSON)
    - przycisk "Więcej..." otwiera okno edycji wybranej spółki
    """

    COLUMNS = ("nazwa", "ticker", "sektor", "branża", "punkty", "więcej")

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        # Dodawanie tickerów
        add_frame = ttk.Frame(self)
        add_frame.grid(row=0, column=0, sticky="ew")
        ttk.Label(add_frame, text="Dodaj tickery (po przecinku):").grid(row=0, column=0, sticky="w")
        self.tickers_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.tickers_var, width=50).grid(row=0, column=1, padx=6, sticky="ew")
        ttk.Button(add_frame, text="Dodaj", command=self.add_tickers).grid(row=0, column=2)

        # Tabela
        self.tree = ttk.Treeview(self, columns=self.COLUMNS, show="headings", selectmode="extended", height=14)
        for col in self.COLUMNS:
            self.tree.heading(col, text=col.capitalize())
            width = 140 if col in ("nazwa", "sektor", "branża") else 90
            self.tree.column(col, width=width, anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew", pady=8)

        # Scrollbar pionowy
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.grid(row=1, column=1, sticky="ns")

        # Przyciski akcji
        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, sticky="w")
        ttk.Button(btns, text="Pobierz", command=self.fetch_selected).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Więcej...", command=self.open_more).grid(row=0, column=1, padx=4)
        ttk.Button(btns, text="Usuń zaznaczone", command=self.remove_selected).grid(row=0, column=2, padx=4)

        # Rozciąganie
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Podwójny klik – skrót do edycji
        self.tree.bind("<Double-1>", lambda e: self.open_more())

    def add_tickers(self) -> None:
        raw = self.tickers_var.get()
        parts = [p.strip().upper() for p in raw.replace(";", ",").split(",") if p.strip()]
        if not parts:
            messagebox.showinfo("Informacja", "Wpisz przynajmniej jeden ticker.")
            return

        for t in parts:
            # Dodaj wiersz pusty jeżeli nie istnieje
            if not self._find_row_by_ticker(t):
                self.tree.insert("", "end", values=("", t, "", "", "", "Edytuj"))
        self.tickers_var.set("")

    def _find_row_by_ticker(self, ticker: str) -> Optional[str]:
        for iid in self.tree.get_children(""):
            vals = self.tree.item(iid, "values")
            if (vals[1] or "").upper() == ticker.upper():
                return iid
        return None

    def remove_selected(self) -> None:
        for iid in self.tree.selection():
            self.tree.delete(iid)

    def fetch_selected(self) -> None:
        iids = self.tree.selection()
        if not iids:
            messagebox.showinfo("Informacja", "Zaznacz przynajmniej jedną spółkę w tabeli.")
            return

        updated = 0
        for iid in iids:
            vals = list(self.tree.item(iid, "values"))
            ticker = (vals[1] or "").upper()
            if not ticker:
                continue

            data = fetch_overview_best_effort(ticker)
            if not data:
                messagebox.showwarning("Uwaga", f"Nie udało się pobrać danych dla {ticker}.")
                continue

            snap = CompanySnapshot(
                date=date.today().isoformat(),
                name=data.get("name") or ticker,
                ticker=ticker,
                sector=data.get("sector"),
                industry=data.get("industry"),
                development_phase=data.get("development_phase"),
                revenue=data.get("revenue"),
                margin=data.get("margin"),
                points=None,
                metrics=data.get("metrics") or {},
                raw_provider=data.get("raw_provider"),
                raw_payload=data.get("raw_payload"),
            )
            save_snapshot(snap)

            # aktualizacja widoku
            vals[0] = snap.name or ""
            vals[2] = snap.sector or ""
            vals[3] = snap.industry or ""
            vals[4] = "" if snap.points is None else str(snap.points)
            vals[5] = "Edytuj"
            self.tree.item(iid, values=vals)
            updated += 1

        if updated:
            messagebox.showinfo("Sukces", f"Zaktualizowano dane dla {updated} spółek.")

    def open_more(self) -> None:
        """Otwórz edycję dla jednego (pierwszego zaznaczonego) wiersza."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Informacja", "Zaznacz wiersz do edycji.")
            return
        iid = selection[0]
        vals = list(self.tree.item(iid, "values"))
        ticker = (vals[1] or "").upper()
        if not ticker:
            messagebox.showwarning("Uwaga", "Brak tickera w wybranym wierszu.")
            return

        # Pobierz ostatnią migawkę – jeśli brak, użyj danych z widoku
        snap = latest_snapshot(ticker) or {
            "name": vals[0] or ticker,
            "ticker": ticker,
            "sector": vals[2] or "",
            "industry": vals[3] or "",
            "development_phase": None,
            "revenue": None,
            "margin": None,
            "points": None,
            "metrics": {},
        }
        dlg = EditCompanyDialog(self, snap)
        self.wait_window(dlg)
        if dlg.result:
            # zaktualizuj wiersz
            res = dlg.result
            vals[0] = res.get("name") or ""
            vals[2] = res.get("sector") or ""
            vals[3] = res.get("industry") or ""
            vals[4] = "" if res.get("points") is None else str(res.get("points"))
            self.tree.item(iid, values=vals)
