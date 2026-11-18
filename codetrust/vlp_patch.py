"""Tiny, reversible monkey-patch registry used by the optional add-ons.

The shared pipeline (vlp.py, server.py, benchmark/run.py) is never edited. Add-ons replace
functions in-process only when their install() is called, and restore() undoes all of it.
server.py imports some names directly (``from vlp import run_vlp``), so a patch is applied
to both modules when both define the attribute.
"""

from __future__ import annotations

import sys
from typing import Any, Callable

import vlp

_saved: dict[tuple[str, str], Any] = {}


def patch(attr: str, value: Any) -> None:
    for module in (vlp, sys.modules.get("server")):
        if module is not None and hasattr(module, attr):
            _saved.setdefault((module.__name__, attr), getattr(module, attr))
            setattr(module, attr, value)


def wrap(attr: str, make: Callable[[Any], Any]) -> None:
    """Replace vlp.<attr> with make(current_value); composes with earlier patches."""
    patch(attr, make(getattr(vlp, attr)))


def restore() -> None:
    for (module_name, attr), original in _saved.items():
        setattr(sys.modules[module_name], attr, original)
    _saved.clear()


def installed() -> bool:
    return bool(_saved)
