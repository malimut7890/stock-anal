# -*- coding: utf-8 -*-
# ŚCIEŻKA: C:\Users\Msi\Desktop\stock anal\core\__init__.py
"""
Shim kompatybilności dla starych importów typu:
    from core import config
    from core.metrics import NUMERIC_FIELDS
itp.

Wewnątrz przekierowuje do właściwych modułów w paczce `src.core.*`.
Dzięki temu nie musimy teraz zmieniać wszystkich istniejących plików.
"""

from importlib import import_module as _im
from types import ModuleType as _ModuleType
from typing import Any as _Any

# Załaduj często używane moduły z góry:
config: _ModuleType = _im("src.core.config")
metrics: _ModuleType = _im("src.core.metrics")
storage: _ModuleType = _im("src.core.storage")
error_handler: _ModuleType = _im("src.core.error_handler")
models: _ModuleType = _im("src.core.models")
scoring: _ModuleType = _im("src.core.scoring")

__all__ = ["config", "metrics", "storage", "error_handler", "models", "scoring"]


def __getattr__(name: str) -> _Any:
    """
    Lazy proxy, np. `core.xyz` -> `src.core.xyz` jeśli istnieje.
    """
    try:
        mod = _im(f"src.core.{name}")
        globals()[name] = mod
        __all__.append(name)
        return mod
    except Exception as e:
        raise AttributeError(f"Brak modułu core.{name}: {e}") from e
