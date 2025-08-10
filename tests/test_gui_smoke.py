# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_gui_smoke.py

import os

import pytest

# Test dymny – nie uruchamiamy całego mainloop, tylko sprawdzamy import GUI.
# W środowiskach CI bez ekranu pomijamy ten test.

skip_in_ci = os.environ.get("CI", "") == "true"


@pytest.mark.skipif(skip_in_ci, reason="Pomijamy test GUI w CI bez ekranu.")
def test_can_import_gui():
    from src.gui.app import run_app  # noqa: F401

    assert True
