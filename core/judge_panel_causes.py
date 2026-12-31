"""J-5355 (D-1169, du-pulse spec 1/4): judge-panel cause split by hub, last 24 h, worst caller keys.

Read-only over rows already parsed from data/judge_panel_log.jsonl. No model calls, no prompt text.
J1 = err1/v1 (:11439), J2 = err2/v2 (:11440). err3 is the tiebreak model, counted under neither hub.
"""
from __future__ import annotations

import json
import time
from collections import Counter


def _hub_block(rows: list, vkey: str, ekey: str) -> dict:
    causes = Counter(r.get(ekey) for r in rows if r.get(ekey))
    return {"n": len(rows), "null": sum(1 for r in rows if r.get(vkey) is None),
            "causes": dict(causes)}


def split_by_hub(rows: list) -> dict:
    return {"j1": _hub_block(rows, "v1", "err1"), "j2": _hub_block(rows, "v2", "err2")}


def cause_view(all_rows: list, recent_rows: list, now: float | None = None) -> dict:
    """Return {"by_hub", "last_24h", "worst_keys"} to merge into judge_panel.status()."""
    now = time.time() if now is None else now
    cut = now - 86400
    day = [r for r in all_rows if (r.get("ts") or 0) >= cut]
    unavail = Counter(r.get("key") for r in day if r.get("how") == "unavailable")
    return {"by_hub": split_by_hub(recent_rows),
            "last_24h": {**split_by_hub(day),
                         "rulings": len(day),
                         "unavailable": sum(unavail.values())},
            "worst_keys": [{"key": k, "unavailable": n, "rulings": sum(1 for r in day if r.get("key") == k)}
                           for k, n in unavail.most_common(3)]}


def _fmt(hub: dict, label: str, port: str) -> str:
    c = hub.get("causes") or {}
    cs = " [" + " ".join(f"{k}:{v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1])) + "]" if c else ""
    return f"{label} ({port}) null {hub.get('null', 0)}/{hub.get('n', 0)}{cs}"


def pulse_lines(status: dict) -> list:
    """Pulse text lines for the by-hub (recent-50) and last-24h views; empty if status lacks them."""
    out = []
    bh, d = status.get("by_hub"), status.get("last_24h")
    for tag, blk in (("by hub (recent-50)", bh), ("by hub (last 24h) ", d)):
        if not blk:
            continue
        j1, j2 = blk["j1"], blk["j2"]
        dom = ""
        if max(j1["null"], j2["null"]) >= 3 and max(j1["null"], j2["null"]) >= 1.5 * min(j1["null"], j2["null"]):
            dom = "  <- " + ("J1" if j1["null"] > j2["null"] else "J2") + " dominant"
        out.append(f"{tag}: {_fmt(j1, 'J1', ':11439')} · {_fmt(j2, 'J2', ':11440')}{dom}")
    wk = status.get("worst_keys")
    if wk:
        out.append("worst keys (24h): " + " · ".join(f"{w['key']} {w['unavailable']}/{w['rulings']}" for w in wk))
    return out


def load_rows(path) -> list:
    """Parse the log, skipping any line that is not valid JSON (a crash-damaged NUL line used to make
    status() return {"rulings": 0} and blind the pulse entirely)."""
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict):
                rows.append(r)
    return rows
