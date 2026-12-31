"""Observation-only GC pause timer for the retrieve() latency probe (J-5666, F-6602). Stdlib only.

A gc.callbacks hook keeps process-wide running totals; a caller takes snapshot() before and since() after a span.
Process-wide on purpose: a collection holds up every Python thread, whichever thread triggered it. Collections do
not overlap, so the plain globals need no lock (a lock inside a GC callback could deadlock). It changes no GC
setting: no freeze, no threshold, no forced collection.
"""
from __future__ import annotations

import gc
import time

_t0: float | None = None
_ms = 0.0
_n = 0
_collected = 0


def _on_gc(phase: str, info: dict) -> None:
    global _t0, _ms, _n, _collected
    if phase == "start":
        _t0 = time.perf_counter()
    elif _t0 is not None:
        _ms += (time.perf_counter() - _t0) * 1000.0
        _n += 1
        _collected += info.get("collected", 0)
        _t0 = None


def install() -> None:
    """Idempotent, also across a module reload (a stale hook from this module is replaced)."""
    gc.callbacks[:] = [cb for cb in gc.callbacks if getattr(cb, "__module__", None) != __name__]
    gc.callbacks.append(_on_gc)


def snapshot() -> tuple[float, int, int]:
    return _ms, _n, _collected


def total_ms() -> float:
    return _ms


def since(start: tuple[float, int, int]) -> dict:
    return {"gc_ms": _ms - start[0], "gc_n": _n - start[1], "gc_collected": _collected - start[2]}


install()
