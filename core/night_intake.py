"""D-1754 (travis 2026-12-31, J-6429; partly reverses D-1449): cap the follow line's night-judge intake, newest first.

Intake (F1): at most CAP_PER_DAY runs are queued for the night judge in any rolling 24 h. While the budget is spent the
follow line fires nothing, so entries stay "waiting" (newest first within a source when it reopens) and no five-stop
generation is spent on a run nobody would judge. Order (F2): core/follow_line.night_drain judges newest first and parks
items older than PARK_AFTER_S in <queue>/held/. Parking is a move: nothing is deleted. State: <queue>/intake.json."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from core import night_queue, profile

logger = logging.getLogger("nascence.night_intake")

CAP_PER_DAY = 60                  # one night judged 32-90 follow-line items (F-7967)
DAY_S = 86400.0
PARK_AFTER_S = 3 * DAY_S
HELD = "held"


def _recent(folder, now: float) -> list:
    p = Path(folder) / "intake.json"
    try:
        stamps = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
        return [t for t in stamps if now - float(t) < DAY_S]
    except Exception as exc:
        logger.warning("[night_intake] ledger unreadable, starting empty (%s: %s)", type(exc).__name__, exc)
        return []


def has_room(folder, now: float) -> bool:
    return len(_recent(folder, now)) < CAP_PER_DAY


def record(folder, now: float) -> None:
    """Count one run put on the queue. Never blocks the queueing."""
    try:
        night_queue.write(Path(profile.guard_path(folder)) / "intake.json", _recent(folder, now) + [now])
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[night_intake] not counted (%s: %s)", type(exc).__name__, exc)


def park(path: Path) -> Path:
    """Move one queue file, whole, into held/ beside it."""
    dest = path.parent / HELD / path.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    os.replace(path, dest)
    return dest


def park_old(folder, now: float) -> list:
    """Park unjudged items queued more than PARK_AFTER_S ago (the time is the file name's ms prefix). Returns their ids."""
    ids = []
    for path in night_queue.files(folder, "wait"):
        try:
            stamp, q_id = path.name[: -len(".wait.json")].split("_", 1)
            if now - int(stamp) / 1000.0 <= PARK_AFTER_S:
                continue
            profile.guard_path(folder)
            park(path)
            ids.append(q_id)
        except profile.NonLiveWriteError:
            raise
        except Exception as exc:
            logger.warning("[night_intake] %s not parked (%s: %s)", path.name, type(exc).__name__, exc)
    if ids:
        logger.info("[night_intake] %d unjudged run(s) older than %.0f days parked in held/", len(ids), PARK_AFTER_S / DAY_S)
    return ids
