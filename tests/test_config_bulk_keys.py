# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\tests\test_config_bulk_keys.py

import os
import tempfile

from src.core import config


def test_bulk_set_api_keys_from_env_blob(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        # przełącz config/ do katalogu tymczasowego
        app_dir = os.path.join(tmp, "app")
        os.makedirs(app_dir, exist_ok=True)
        # monkeypatch ścieżek
        monkeypatch.setattr(config, "APP_DIR", app_dir)
        monkeypatch.setattr(config, "CONFIG_DIR", os.path.join(app_dir, "config"))
        monkeypatch.setattr(config, "API_KEYS_PATH", os.path.join(config.CONFIG_DIR, "api_keys.json"))
        monkeypatch.setattr(config, "SECTORS_PATH", os.path.join(config.CONFIG_DIR, "sectors.json"))

        blob = """ALPHA_VANTAGE_API_KEY=AAA
FINNHUB_API_KEY_1=BBB
FINNHUB_API_KEY_2=CCC
SOME_UNKNOWN_KEY=DDD
"""
        saved = config.bulk_set_api_keys_from_env_blob(blob)
        assert saved == 4  # zapisujemy także nieznane -> jako 'some_unknown_key'
        keys = config.get_api_keys()
        # Finnhub łączy wiele kluczy
        assert keys.get("finnhub") == "BBB, CCC"
        assert keys.get("alpha_vantage") == "AAA"
        assert keys.get("some_unknown_key") == "DDD"
