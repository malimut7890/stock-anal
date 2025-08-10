# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\dialogs.py

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, Optional
from datetime import date

from src.core.models import CompanySnapshot
from src.core.storage import save_snapshot
from src.core.metrics import NUMERIC_FIELDS, LARGE_NUMERIC_FIELDS


class EditCompanyDialog(tk.Toplevel):
    """
    Okienko edycji danych spółki.
    Autozapis: po każdej zmianie (z debouncingiem), zapisuje do JSON bieżącą migawkę dnia.
    """

    def __init__(self, master: tk.Misc, initial: Dict[str, Any]) -> None:
        super().__init__(master)
        self.title(f"Edycja: {initial.get('ticker','')}")
        self.resizable(True, True)
        self.result: Optional[Dict[str, Any]] = None
        self._save_job: Optional[str] = None  # id 'after'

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
            e = ttk.Entry(base, textvariable=self.vars[key], width=50)
            e.grid(row=row, column=1, sticky="ew", pady=4)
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

        # Rysujemy pola
        def add_group(title: str, keys: list[str], start_row: int) -> int:
            lab = ttk.Label(inner, text=title, font=("Segoe UI", 9, "bold"))
            lab.grid(row=start_row, column=0, sticky="w", pady=(8, 4))
            r = start_row + 1
            for k in keys:
                ttk.Label(inner, text=k + ":").grid(row=r, column=0, sticky="w", padx=(0, 8), pady=2)
                e = ttk.Entry(inner, textvariable=self.metric_vars[k], width=30)
                e.grid(row=r, column=1, sticky="w", pady=2)
                r += 1
            return r

        r = 0
        r = add_group("Liczbowe", NUMERIC_FIELDS, r)
        r = add_group("Duże wartości", LARGE_NUMERIC_FIELDS, r)

        # Przyciski
        btns = ttk.Frame(self, padding=12)
        btns.grid(row=5, column=0, sticky="ew")
        ttk.Button(btns, text="Zapisz", command=self.on_save).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Zamknij", command=self.destroy).grid(row=0, column=1, padx=6)

        # Autozapis – rejestrujemy 'trace' na wszystkich polach
        for v in self.vars.values():
            v.trace_add("write", lambda *args: self._schedule_autosave())
        for v in self.metric_vars.values():
            v.trace_add("write", lambda *args: self._schedule_autosave())

        self.bind("<Return>", lambda e: self.on_save())
        self.bind("<Escape>", lambda e: self.destroy())

        self.grab_set()
        self.transient(master)
        self.wait_visibility()
        self.focus()

    def _schedule_autosave(self) -> None:
        if self._save_job:
            try:
                self.after_cancel(self._save_job)
            except Exception:
                pass
        # Debounce 800 ms
        self._save_job = self.after(800, self._auto_save_now)

    def _auto_save_now(self) -> None:
        # Nie zapisujemy bez tickera
        ticker = self.vars["ticker"].get().strip().upper()
        if not ticker:
            return
        try:
            snapshot = self._build_snapshot()
            save_snapshot(snapshot)
        except Exception:
            # Ciche – szczegóły w error.log
            pass
        finally:
            self._save_job = None

    def _build_snapshot(self) -> CompanySnapshot:
        # metryki
        metrics_out: Dict[str, Optional[float]] = {}
        for k, var in self.metric_vars.items():
            txt = var.get().strip()
            if txt == "":
                metrics_out[k] = None
            else:
                metrics_out[k] = float(txt)

        return CompanySnapshot(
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

    def on_save(self) -> None:
        try:
            snapshot = self._build_snapshot()
            save_snapshot(snapshot)
            self.result = snapshot.to_dict()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Błąd zapisu", str(e))
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się zapisać: {e}")
