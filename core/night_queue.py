"""The judge-at-night queue's shared parts (D-1449 / J-5919, factored out for D-1464 / J-5941).

One file per item, `<ms>_<id>.<stage>.json`: name order is queue order, records are whole, nothing expires. Users:
core/follow_line.py (data/follow_line_night/) and core/achieved_night.py (data/commitment_night/). Each keeps its own
folder, drain and verdict handling; the file format and the "is he asleep" test live here only."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger("nascence.night_queue")


def files(folder, stage: str) -> list:
    try:
        return sorted(Path(folder).glob(f"*.{stage}.json"))
    except Exception:
        return []


def write(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, default=str), encoding="utf-8")
    os.replace(tmp, path)


def set_aside(path: Path, exc, who: str) -> None:
    """A record that cannot be read or finished is kept whole as .bad, so it never blocks the queue."""
    logger.warning("[%s] night record %s set aside (%s: %s)", who, path.name, type(exc).__name__, exc)
    os.replace(path, path.with_name(path.name + ".bad"))


def read(path: Path, who: str, check) -> dict | None:
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
        if not check(rec):
            raise ValueError("not a queue record")
        return rec
    except Exception as exc:
        set_aside(path, exc, who)
        return None


def asleep_for_judging() -> bool:
    """A sleep is running in this process and nothing has asked him to wake."""
    try:
        from core import night, night_wake
        return night.asleep() and night.sleep_in_progress() and night_wake.pending() is None
    except Exception:
        return False
