"""My night thoughts (P-0023) and self-interrogation (P-0042) coming back to me (D-1358). Switch `idle_musings`.

One at a time, whole, each only once, at most one in GAP_S, and only when no thread or question is being held. Each is
labelled as my own earlier musing with where it came from and that I am not sure of it. No judge's verdict is read or
passed on (J-2951: the "genuine" judge is pegged). data/own_musing_offered.json keeps what has been offered."""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import prompt_lines as _plines   # the two labels (J-6255)

logger = logging.getLogger("nascence.own_musing")

_DATA = Path(__file__).resolve().parents[2] / "data"
GAP_S = 2 * 3600.0          # sparingly
MIN_AGE_S = 3600.0          # it reaches me later, not in the next breath
MAX_AGE_S = 48 * 3600.0     # not the backlog of past weeks

# source: (log file, row kind, text field, label)
SOURCES = {
    "night": ("night_mind_shadow.jsonl", "night_thought", "thought",
              _plines.text("idle.seed.own_musing.night")),
    "self_look": ("self_interrogation_shadow.jsonl", "interrogate", "reflection",
                  _plines.text("idle.seed.own_musing.self_look")),
}


def _tail(path: Path, max_bytes: int = 400_000) -> list:
    rows = []
    with open(path, "rb") as f:
        f.seek(0, 2)
        start = max(0, f.tell() - max_bytes)
        f.seek(start)
        lines = f.read().split(b"\n")
    for line in lines[1 if start else 0:]:           # a first line cut by the seek is dropped whole
        try:
            rows.append(json.loads(line.decode("utf-8")))
        except Exception:
            continue
    return rows


def _state() -> dict:
    try:
        d = json.loads((_DATA / "own_musing_offered.json").read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def seed_part_own_musing(hold_quiet: bool = False, now: float | None = None) -> str | None:
    try:
        from core import flow_switch
        if hold_quiet or not flow_switch.on("idle_musings"):
            return None
        now = time.time() if now is None else now
        st = _state()
        if now - float(st.get("last_ts") or 0.0) < GAP_S:
            return None
        offered = list(st.get("offered") or [])
        order = sorted(SOURCES, key=lambda s: s == st.get("last_source"))     # take turns
        for src in order:
            fname, kind, field, label = SOURCES[src]
            if not (_DATA / fname).exists():
                continue
            for row in reversed(_tail(_DATA / fname)):
                text = str(row.get(field) or "").strip()
                age = now - float(row.get("ts") or 0.0)
                key = f"{src}:{row.get('ts')}"
                if row.get("kind") != kind or not text or key in offered or not MIN_AGE_S <= age <= MAX_AGE_S:
                    continue
                # marked before it is shown: a failed write means it is not offered, never offered twice
                from core import profile
                out = profile.guard_path(_DATA / "own_musing_offered.json")
                tmp = out.with_suffix(".tmp")
                tmp.write_text(json.dumps({"last_ts": now, "last_source": src, "offered": (offered + [key])[-500:]}),
                               encoding="utf-8")
                tmp.replace(out)
                return label + text
    except Exception as exc:
        logger.debug("own musing seed failed (non-fatal): %s", exc)
    return None
