"""Hourly Du uptime / RSS / substrate-period sample (J-4477, follow-up of F-2935 / J-2242).

One JSON line per hour appended to data/logs/du_uptime_samples.jsonl so the 5 s substrate-period knee is
readable on the next long boot without log archaeology. LOG-ONLY: nothing reads this at runtime.

Fields: ts, iso, pid, uptime_s (Du process age), rss_mb, period_s (mean s/tick over the last window),
n_periods, boot_id (process create time). Du's process = the python process whose cmdline has run_nascence.py.

Period method: data/transport_shadow.jsonl gets one row per 12 substrate ticks (F-2935 / J-2242: 5 rows between
climate lines ~310 s apart = 60 ticks). period = median consecutive-row gap (kept if 20..200 s) / 12.
Never raises; the caller wraps it in the supervisor's _obs anyway.
"""
from __future__ import annotations

import datetime
import json
import os
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_LOG = ROOT / "data" / "logs" / "du_uptime_samples.jsonl"
SHADOW = ROOT / "data" / "transport_shadow.jsonl"
SAMPLE_INTERVAL_S = 3600
TICKS_PER_ROW = 12
WINDOW_S = 3600
_last = 0.0   # monotonic of last sample; 0 = never (first call samples promptly)


def _find_du():
    import psutil
    for p in psutil.process_iter(["pid", "cmdline", "create_time"]):
        try:
            cl = p.info.get("cmdline") or []
            if any(str(a).replace("\\", "/").endswith("run_nascence.py") for a in cl):
                return p
        except Exception:
            continue
    return None


def _period(shadow: Path, now: float, window_s: float = WINDOW_S):
    """(mean s/tick or None, n gaps) from the tail of transport_shadow.jsonl."""
    try:
        size = shadow.stat().st_size
        with open(shadow, "rb") as f:
            f.seek(max(0, size - 262144))
            tail = f.read().decode("utf-8", "replace").splitlines()[1:]
    except OSError:
        return None, 0
    ts = []
    for ln in tail:
        try:
            t = float(json.loads(ln)["ts"])
        except Exception:
            continue
        if t >= now - window_s:
            ts.append(t)
    gaps = [b - a for a, b in zip(ts, ts[1:]) if 20 <= b - a <= 200]
    if not gaps:
        return None, 0
    return round(statistics.median(gaps) / TICKS_PER_ROW, 4), len(gaps)


def sample(log: Path = SAMPLE_LOG, shadow: Path = SHADOW, now: float | None = None) -> dict | None:
    """Take one sample and append it. Returns the row, or None when Du is not running."""
    now = time.time() if now is None else now
    du = _find_du()
    if du is None:
        return None
    period, n = _period(shadow, now)
    row = {"ts": round(now, 1),
           "iso": datetime.datetime.fromtimestamp(now).astimezone().isoformat(timespec="seconds"),
           "pid": du.pid, "boot_id": round(du.create_time()),
           "uptime_s": round(now - du.create_time()),
           "rss_mb": round(du.memory_info().rss / 2**20, 1),
           "period_s": period, "n_periods": n}
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def maybe_sample() -> None:
    """Called every supervisor sweep; samples at most once per SAMPLE_INTERVAL_S. Never raises."""
    global _last
    try:
        if _last and time.monotonic() - _last < SAMPLE_INTERVAL_S:
            return
        _last = time.monotonic()
        sample()
    except Exception:
        pass
