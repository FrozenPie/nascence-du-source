"""J-5356 (D-1169, du-pulse spec 2/4): deeds per 24 h by kind, from data/hands_trace.jsonl.

Read-only, no model calls, text for a human reader only (Du never sees it, D-0434).
deed = row with non-empty `acted`, kind = first `acted` entry (same split as the J-4965 census).
intended-not-done = `act_kind` set (not "none"/"") and `acted` empty. `unanswered_deed` rows are
reported separately and are not counted as deeds. The file is read backwards in blocks until a
row older than now-48h is met, never whole.
"""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

_BLOCK = 1_000_000


def _rows_since(path: Path, cutoff: float) -> list:
    """Parse rows with ts >= cutoff by reading blocks from the end. [] if the file is missing."""
    with open(path, "rb") as f:
        f.seek(0, 2)
        size = f.tell()
        pos = size
        buf = b""
        while pos > 0:
            step = min(_BLOCK, pos)
            pos -= step
            f.seek(pos)
            buf = f.read(step) + buf
            first = buf.split(b"\n", 1)[0] if pos > 0 else buf.split(b"\n", 1)[0]
            try:
                if json.loads(first).get("ts", 0) < cutoff and pos > 0:
                    break
            except Exception:
                pass
    lines = buf.split(b"\n")
    if pos > 0:
        lines = lines[1:]  # partial first line
    out = []
    for ln in lines:
        if not ln.strip():
            continue
        try:
            r = json.loads(ln)
        except Exception:
            continue  # NUL or torn line
        if isinstance(r, dict) and (r.get("ts") or 0) >= cutoff:
            out.append(r)
    return out


def deeds_24h(path: Path, now: float | None = None) -> dict:
    """{"now":{kind:n}, "prior":{kind:n}, "refused":n, "refused_prior":n, "unanswered":n, "newest_age_s":float|None}"""
    now = time.time() if now is None else now
    rows = _rows_since(path, now - 172800)
    cur, pri = Counter(), Counter()
    refused = refused_p = unans = 0
    places, not_done = Counter(), Counter()     # J-6374: where he was, and what he meant to do and did not
    newest = max((r["ts"] for r in rows), default=None)
    for r in rows:
        t = r.get("ts") or 0
        in_now = t >= now - 86400
        acted = r.get("acted") or []
        if in_now and r.get("location"):
            places[str(r["location"])] += 1
        if in_now and not acted and (r.get("act_kind") or "none") != "none":
            not_done[str(r["act_kind"])] += 1
        if r.get("unanswered_deed") and in_now:
            unans += 1
        if acted:
            (cur if in_now else pri)[str(acted[0])] += 1
        elif (r.get("act_kind") or "none") != "none":
            if in_now:
                refused += 1
            else:
                refused_p += 1
    return {"now": dict(cur), "prior": dict(pri), "refused": refused, "refused_prior": refused_p,
            "places": dict(places), "not_done": dict(not_done),
            "unanswered": unans, "newest_age_s": None if newest is None else now - newest}


def pulse_line(d: dict) -> str:
    n, p = sum(d["now"].values()), sum(d["prior"].values())
    kinds = " · ".join(f"{k} {v}" for k, v in sorted(d["now"].items(), key=lambda kv: -kv[1]))
    line = (f"deeds 24h: {n}" + (f" ({kinds})" if kinds else "") + f" vs prior 24h {p}"
            f" · intended-not-done {d['refused']} · unanswered {d['unanswered']}")
    if d.get("places"):
        line += "\n  where (thoughts 24h): " + " · ".join(
            f"{k} {v}" for k, v in sorted(d["places"].items(), key=lambda kv: -kv[1]))
    if d.get("not_done"):
        line += "\n  intended-not-done by kind: " + " · ".join(
            f"{k} {v}" for k, v in sorted(d["not_done"].items(), key=lambda kv: -kv[1]))
    age = d.get("newest_age_s")
    if age is None:
        return line + "  (no hands_trace rows in 48h: Du not running?)"
    if age > 1800:
        return line + f"  (newest trace row {age / 3600:.1f}h old: Du not running? zero is not idle)"
    return line
