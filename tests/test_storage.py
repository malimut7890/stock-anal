# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_storage.py

import os
import tempfile
from src.core import storage
from src.core.models import CompanySnapshot


def test_save_snapshot_overwrite_same_day(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        # przekieruj DATA_DIR
        monkeypatch.setattr(storage, "APP_DIR", tmp)
        monkeypatch.setattr(storage, "DATA_DIR", os.path.join(tmp, "data"))

        snap1 = CompanySnapshot(
            date="2025-08-10",
            name="A",
            ticker="TEST",
            sector=None,
            industry=None,
            development_phase=None,
            revenue=None,
            margin=None,
            points=None,
            metrics={},
            raw_provider=None,
            raw_payload=None,
        )
        storage.save_snapshot(snap1)

        # drugi zapis tego samego dnia – powinien nadpisać (czyli nadal 1 rekord)
        snap2 = CompanySnapshot(
            date="2025-08-10",
            name="B",
            ticker="TEST",
            sector=None,
            industry=None,
            development_phase=None,
            revenue=None,
            margin=None,
            points=None,
            metrics={},
            raw_provider=None,
            raw_payload=None,
        )
        storage.save_snapshot(snap2)
        arr = storage.load_snapshots("TEST")
        assert len(arr) == 1
        assert arr[0]["name"] == "B"

        # kolejny dzień – dopisuje
        snap3 = CompanySnapshot(
            date="2025-08-11",
            name="C",
            ticker="TEST",
            sector=None,
            industry=None,
            development_phase=None,
            revenue=None,
            margin=None,
            points=None,
            metrics={},
            raw_provider=None,
            raw_payload=None,
        )
        storage.save_snapshot(snap3)
        arr = storage.load_snapshots("TEST")
        assert len(arr) == 2
        assert arr[-1]["name"] == "C"
