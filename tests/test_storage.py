# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_storage.py

import os
import tempfile
from datetime import date, timedelta

from src.core.models import CompanySnapshot
from src.core.storage import save_snapshot, load_ticker


def test_save_snapshot_overwrite_same_day(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        monkeypatch.setenv("APP_DATA_DIR", tmp)
        t = "TEST"

        snap1 = CompanySnapshot(date=date.today().isoformat(), ticker=t, name="A")
        save_snapshot(snap1)
        snap2 = CompanySnapshot(date=date.today().isoformat(), ticker=t, name="B")
        save_snapshot(snap2)

        data = load_ticker(t)
        assert len(data) == 1
        assert data[0]["name"] == "B"


def test_save_snapshot_append_next_day(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        monkeypatch.setenv("APP_DATA_DIR", tmp)
        t = "TEST2"

        d1 = date.today()
        d2 = d1 + timedelta(days=1)

        snap1 = CompanySnapshot(date=d1.isoformat(), ticker=t, name="A")
        save_snapshot(snap1)
        snap2 = CompanySnapshot(date=d2.isoformat(), ticker=t, name="B")
        save_snapshot(snap2)

        data = load_ticker(t)
        assert len(data) == 2
        assert {d["name"] for d in data} == {"A", "B"}
