# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\dialogs.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, Optional

from core.models import CompanySnapshot
from core.storage import save_snapshot
from core.metrics import NUMERIC_FIELDS, LARGE_NUMERIC_FIELDS
from datetime import date


class EditCompanyDialog(tk.Toplevel):
    """
    Okienko edycji danych spółki.
    Uzupełnione danymi z API/JSON; można edytować i zapisać do migawki z dnia dzisiejszego.

    Rozszerzone o sekcję kanonicznych wskaźników (NUMERIC_FIELDS, LARGE_NUMERIC_FIELDS).
    """

    def __init__(self, master: tk.Misc, initial: Dict[str, Any]) -> None:
        super().__init__(master)
        self.title(f"Edycja: {initial.get('ticker','')}")
        self.resizable(True, True)
        self.result: Optional[Dict[str, Any]] = None

        init_metrics: Dict[str, Any] = initial.get("metrics") or {}

        # Pola bazowe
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

        # Pola wskaźników
        self.metric_vars: Dict[str, tk.StringVar] = {}
        for k in (NUMERIC_FIELDS + LARGE_NUMERIC_FIELDS):
            val = init_metrics.get(k)
            self.metric_vars[k] = tk.StringVar(value="" if val is None else str(val))

        # Layout
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=12)
        header.grid(row=0, column=0, sticky="ew")

        ttk.Label(header, text="Dane podstawowe", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w")

        base = ttk.Frame(self, padding=12)
        base.grid(row=1, column=0, sticky="nsew")
        base.columnconfigure(1, weight=1)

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
            ttk.Label(base, text=label + ":").grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(base, textvariable=self.vars[key], width=50).grid(row=row, column=1, sticky="ew", pady=4)
            row += 1

        # Sekcja wskaźników (scroll)
        sep = ttk.Separator(self)
        sep.grid(row=2, column=0, sticky="ew", pady=(4, 4))

        ttk.Label(self, text="Wskaźniki (kanoniczne)", font=("Segoe UI", 10, "bold")).grid(
            row=3, column=0, sticky="w", padx=12
        )

        metrics_frame = ttk.Frame(self)
        metrics_frame.grid(row=4, column=0, sticky="nsew")
        self.rowconfigure(4, weight=1)
        metrics_frame.columnconfigure(0, weight=1)

        canvas = tk.Canvas(metrics_frame, borderwidth=0, highlightthickness=0)
        scroll = ttk.Scrollbar(metrics_frame, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)

        inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        metrics_frame.rowconfigure(0, weight=1)
        metrics_frame.columnconfigure(0, weight=1)

        # Rysujemy pola w siatce 2 kolumny
        def add_group(title: str, keys: list[str], start_row: int) -> int:
            lab = ttk.Label(inner, text=title, font=("Segoe UI", 9, "bold"))
            lab.grid(row=start_row, column=0, sticky="w", pady=(8, 4))
            r = start_row + 1
            for k in keys:
                ttk.Label(inner, text=k + ":").grid(row=r, column=0, sticky="w", padx=(0, 8), pady=2)
                ttk.Entry(inner, textvariable=self.metric_vars[k], width=30).grid(row=r, column=1, sticky="w", pady=2)
                r += 1
            return r

        r = 0
        r = add_group("Liczbowe", NUMERIC_FIELDS, r)
        r = add_group("Duże wartości", LARGE_NUMERIC_FIELDS, r)

        # Przyciski
        btns = ttk.Frame(self, padding=12)
        btns.grid(row=5, column=0, sticky="ew")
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
            # metryki: parsujemy do float lub None
            metrics_out: Dict[str, Optional[float]] = {}
            for k, var in self.metric_vars.items():
                txt = var.get().strip()
                if txt == "":
                    metrics_out[k] = None
                else:
                    try:
                        metrics_out[k] = float(txt)
                    except Exception:
                        raise ValueError(f"Wskaźnik '{k}' musi być liczbą.")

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
                metrics=metrics_out,
                raw_provider=None,
                raw_payload=None,
            )
            save_snapshot(snapshot)
            self.result = snapshot.to_dict()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Błąd zapisu", str(e))
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się zapisać: {e}")
