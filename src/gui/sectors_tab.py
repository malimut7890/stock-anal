# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\src\gui\sectors_tab.py

from __future__ import annotations

import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from src.core import config


TEMPLATE_TECH = {
    "sector": "Technology",
    "indicators": {
        "Start-up": {
            "main": ["revenue_growth", "gross_margin", "price_to_sales_ratio", "roe"],
            "weights": {
                "revenue_growth": 0.4,
                "gross_margin": 0.3,
                "price_to_sales_ratio": 0.2,
                "roe": 0.1,
            },
            "fallback": {
                "revenue_growth": [{"indicator": "earnings_growth", "weight": 0.4}, {"indicator": "peg_ratio", "weight": 0.35}],
                "gross_margin": [{"indicator": "operating_margin", "weight": 0.24}, {"indicator": "profit_margin", "weight": 0.2}],
                "price_to_sales_ratio": [{"indicator": "forward_pe", "weight": 0.16}, {"indicator": "price_to_book_ratio", "weight": 0.14}],
                "roe": [{"indicator": "eps_ttm", "weight": 0.08}, {"indicator": "profit_margin", "weight": 0.07}],
            },
        },
        "Wzrost": {
            "main": ["revenue_growth", "roe", "free_cash_flow_margin"],
            "weights": {"revenue_growth": 0.4, "roe": 0.3, "free_cash_flow_margin": 0.3},
            "fallback": {
                "revenue_growth": [{"indicator": "peg_ratio", "weight": 0.32}, {"indicator": "earnings_growth", "weight": 0.28}],
                "roe": [{"indicator": "eps_ttm", "weight": 0.24}, {"indicator": "profit_margin", "weight": 0.21}],
                "free_cash_flow_margin": [{"indicator": "operating_margin", "weight": 0.24}, {"indicator": "profit_margin", "weight": 0.21}],
            },
        },
        "Dojrzałość": {
            "main": ["roe", "free_cash_flow_margin", "debt_equity"],
            "weights": {"roe": 0.4, "free_cash_flow_margin": 0.3, "debt_equity": 0.3},
            "fallback": {
                "roe": [{"indicator": "profit_margin", "weight": 0.32}, {"indicator": "eps_ttm", "weight": 0.28}],
                "free_cash_flow_margin": [{"indicator": "operating_margin", "weight": 0.24}, {"indicator": "profit_margin", "weight": 0.21}],
                "debt_equity": [{"indicator": "current_ratio", "weight": 0.24}, {"indicator": "cash_flow_to_debt_ratio", "weight": 0.21}],
            },
        },
        "Schyłek": {
            "main": ["revenue_growth", "debt_equity", "cash_ratio"],
            "weights": {"revenue_growth": 0.3, "debt_equity": 0.4, "cash_ratio": 0.3},
            "fallback": {
                "revenue_growth": [{"indicator": "profit_margin", "weight": 0.24}, {"indicator": "earnings_growth", "weight": 0.21}],
                "debt_equity": [{"indicator": "cash_flow_to_debt_ratio", "weight": 0.32}, {"indicator": "current_ratio", "weight": 0.28}],
                "cash_ratio": [{"indicator": "quick_ratio", "weight": 0.24}, {"indicator": "current_ratio", "weight": 0.21}],
            },
        },
    },
    "scoring_thresholds": {},  # zostawiamy puste, możesz wkleić pełne progi — UI to obsłuży
    "phase_classification": {},
    "trend_modifiers": {},
    "modifiers": {},
    "documentation": {"description": "", "fields": {}, "percent_fields": [], "notes": ""},
}


class SectorsTab(ttk.Frame):
    """
    Zakładka 'Sektory' – NOWA: pełna konfiguracja sektorów w formacie JSON.
    - Lista sektorów po lewej
    - Edytor JSON z walidacją i autoformatowaniem
    - Import/Eksport plików *.json
    - Szablon 'Technology' na start
    """

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)
        self._save_job = None

        # Panel lewy: lista sektorów
        left = ttk.Frame(self)
        left.grid(row=0, column=0, sticky="nsw")
        ttk.Label(left, text="Sektory").grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.listbox = tk.Listbox(left, height=20, width=24, exportselection=False)
        self.listbox.grid(row=1, column=0, sticky="nsw")
        self.listbox.bind("<<ListboxSelect>>", self.on_select_sector)

        btns_left = ttk.Frame(left)
        btns_left.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        ttk.Button(btns_left, text="Nowy (szablon)", command=self.new_template).grid(row=0, column=0, sticky="ew", pady=2)
        ttk.Button(btns_left, text="Usuń sektor", command=self.delete_sector).grid(row=1, column=0, sticky="ew", pady=2)
        ttk.Button(btns_left, text="Import JSON...", command=self.import_json).grid(row=2, column=0, sticky="ew", pady=2)
        ttk.Button(btns_left, text="Eksport JSON...", command=self.export_json).grid(row=3, column=0, sticky="ew", pady=2)

        # Panel prawy: edytor JSON
        right = ttk.Frame(self)
        right.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self.sector_name_var = tk.StringVar()
        top = ttk.Frame(right)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="Nazwa sektora:").grid(row=0, column=0, sticky="w")
        self.sector_entry = ttk.Entry(top, textvariable=self.sector_name_var, width=40)
        self.sector_entry.grid(row=0, column=1, sticky="w", padx=6)

        # Edytor z przewijaniem
        editor_frame = ttk.Frame(right)
        editor_frame.grid(row=1, column=0, sticky="nsew", pady=(6, 6))
        editor_frame.rowconfigure(0, weight=1)
        editor_frame.columnconfigure(0, weight=1)

        self.text = tk.Text(editor_frame, wrap="none", undo=True)
        self.text.grid(row=0, column=0, sticky="nsew")

        ysb = ttk.Scrollbar(editor_frame, orient="vertical", command=self.text.yview)
        xsb = ttk.Scrollbar(editor_frame, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")

        # Przyciski akcji
        bottom = ttk.Frame(right)
        bottom.grid(row=2, column=0, sticky="ew")
        ttk.Button(bottom, text="Waliduj i Zapisz", command=self.validate_and_save).grid(row=0, column=0, padx=4)
        ttk.Button(bottom, text="Format JSON", command=self.reformat_json).grid(row=0, column=1, padx=4)

        # Rozciąganie
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Załaduj istniejące sektory
        self.refresh_list()

    # === Operacje na danych ===

    def refresh_list(self) -> None:
        self.listbox.delete(0, tk.END)
        for name in sorted(config.get_sector_names(), key=lambda s: s.lower()):
            self.listbox.insert(tk.END, name)

    def on_select_sector(self, _event=None) -> None:
        sel = self.listbox.curselection()
        if not sel:
            return
        name = self.listbox.get(sel[0])
        cfg = config.get_sector_config(name) or {}
        self.sector_name_var.set(name)
        self.text.delete("1.0", tk.END)
        try:
            self.text.insert("1.0", json.dumps(cfg, ensure_ascii=False, indent=2))
        except Exception:
            self.text.insert("1.0", "{}")

    def new_template(self) -> None:
        self.sector_name_var.set(TEMPLATE_TECH["sector"])
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", json.dumps(TEMPLATE_TECH, ensure_ascii=False, indent=2))

    def delete_sector(self) -> None:
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Informacja", "Wybierz sektor do usunięcia.")
            return
        name = self.listbox.get(sel[0])
        if messagebox.askyesno("Potwierdź", f"Czy usunąć sektor '{name}'?"):
            config.delete_sector(name)
            self.refresh_list()
            self.sector_name_var.set("")
            self.text.delete("1.0", tk.END)

    def import_json(self) -> None:
        path = filedialog.askopenfilename(
            title="Wybierz plik JSON sektora",
            filetypes=[("JSON", "*.json"), ("Wszystkie pliki", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            name = cfg.get("sector") or "Unknown"
            config.save_sector_config(name, cfg)
            self.refresh_list()
            self._select_by_name(name)
            messagebox.showinfo("OK", f"Zaimportowano sektor '{name}'.")
        except Exception as e:
            messagebox.showerror("Błąd importu", str(e))

    def export_json(self) -> None:
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Informacja", "Wybierz sektor do eksportu.")
            return
        name = self.listbox.get(sel[0])
        cfg = config.get_sector_config(name) or {}
        path = filedialog.asksaveasfilename(
            title="Zapisz plik JSON sektora",
            defaultextension=".json",
            initialfile=f"{name.lower()}.json",
            filetypes=[("JSON", "*.json"), ("Wszystkie pliki", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("OK", f"Zapisano do: {path}")
        except Exception as e:
            messagebox.showerror("Błąd zapisu", str(e))

    def reformat_json(self) -> None:
        try:
            obj = json.loads(self.text.get("1.0", tk.END))
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", json.dumps(obj, ensure_ascii=False, indent=2))
        except Exception as e:
            messagebox.showerror("Błąd formatu", f"Niepoprawny JSON: {e}")

    def validate_and_save(self) -> None:
        try:
            obj = json.loads(self.text.get("1.0", tk.END))
        except Exception as e:
            messagebox.showerror("Błąd JSON", f"Niepoprawny JSON: {e}")
            return

        # Minimalna walidacja
        if not isinstance(obj, dict) or "sector" not in obj:
            messagebox.showerror("Błąd walidacji", "JSON musi zawierać pole 'sector'.")
            return
        if "indicators" not in obj or not isinstance(obj["indicators"], dict):
            messagebox.showerror("Błąd walidacji", "Brak sekcji 'indicators' lub nieprawidłowy format.")
            return

        name = self.sector_name_var.get().strip() or obj.get("sector")
        obj["sector"] = name
        try:
            config.save_sector_config(name, obj)
            self.refresh_list()
            self._select_by_name(name)
            messagebox.showinfo("OK", f"Zapisano konfigurację sektora '{name}'.")
        except Exception as e:
            messagebox.showerror("Błąd zapisu", f"Nie udało się zapisać: {e}")

    def _select_by_name(self, name: str) -> None:
        for i in range(self.listbox.size()):
            if self.listbox.get(i) == name:
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(i)
                self.listbox.activate(i)
                self.on_select_sector()
                break
