# -*- coding: utf-8 -*-
"""
Shim: pozwala na stare importy typu `from core import config`,
przekierowując je do modułów w `src.core`.
"""
from importlib import import_module as _im
from types import ModuleType as _ModuleType
from typing import Any as _Any

config: _ModuleType = _im("src.core.config")
metrics: _ModuleType = _im("src.core.metrics")
storage: _ModuleType = _im("src.core.storage")
error_handler: _ModuleType = _im("src.core.error_handler")
models: _ModuleType = _im("src.core.models")
scoring: _ModuleType = _im("src.core.scoring")

__all__ = ["config", "metrics", "storage", "error_handler", "models", "scoring"]

def __getattr__(name: str) -> _Any:
    try:
        mod = _im(f"src.core.{name}")
        globals()[name] = mod
        __all__.append(name)
        return mod
    except Exception as e:
        raise AttributeError(f"Brak modułu core.{name}: {e}") from e
