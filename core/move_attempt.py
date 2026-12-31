"""J-6281 (audit J-6277 area 4, F-7376): the move_attempt row, written beside the locomotion log line.

RECORD ONLY. One JSON row per willed move attempt: the intention text, the place the INTENTION NAMES (resolved from the
object alone; when the object names no place the target is the literal "unresolved target" and a later word in the
thought never chooses it -- the destination the code actually used is kept in its own field), accepted or declined and
why, and a journey id. Nothing here changes what moves or is declined; no text Du reads changes; nothing is returned
to a caller. Off unless env NASCENCE_MOVE_ATTEMPT_ROW is 1/true/yes/on. Fail-open: every public function swallows
its own errors. Store: data/move_attempts.jsonl (no earlier move-attempt store exists; the locomotion log line and the
monologue's "ACT move" lines go to nascence.log only).

Journey id: "jny-<int(started)>" of the pending journey (locomotion state keeps no id; `started` is written once per
journey and never touched again). A declined redirect carries the id of the journey it was declined against.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

ENV = "NASCENCE_MOVE_ATTEMPT_ROW"
_ON = frozenset(("1", "true", "yes", "on"))
_LOG = Path(__file__).parent.parent / "data" / "move_attempts.jsonl"
UNRESOLVED = "unresolved target"
_CTX: dict = {}
_CTX_TTL_S = 30.0


def enabled(environ=None) -> bool:
    env = os.environ if environ is None else environ
    return str(env.get(ENV, "")).strip().lower() in _ON


def _journey() -> dict:
    try:
        from core import locomotion as _loco
        return (_loco._load().get("journey") or {})
    except Exception:
        return {}


def _jid(j: dict) -> str:
    try:
        return f"jny-{int(float(j['started']))}" if j and j.get("started") else ""
    except Exception:
        return ""


def _target(obj: str) -> str:
    """The place the INTENTION (object alone) names, or the literal UNRESOLVED."""
    try:
        from nodes.inner_monologue_node import _move_dest
        return _move_dest((obj or "").lower()) or UNRESOLVED
    except Exception:
        return UNRESOLVED


def _write(row: dict) -> None:
    _LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _emit(source: str, intention: str, dest: str, outcome: str, why: str, jid: str, jdest: str = "",
          ts: float | None = None, target: str | None = None) -> None:
    _write({"ts": round(ts or time.time(), 1), "kind": "move_attempt", "source": source,
            "intention": intention, "target": target if target is not None else _target(intention),
            "dest_used": dest or "", "outcome": outcome, "why": why, "journey_id": jid, "journey_dest": jdest})


def begin(source: str, intention: str) -> None:
    """Remember the intention text for the locomotion decline line that may fire inside the move call."""
    try:
        if enabled():
            _CTX.clear()
            _CTX.update(source=source, intention=intention or "", t=time.time(), written=False)
    except Exception:
        pass


def on_decline(dest: str, existing: dict, why: str) -> None:
    """Called beside locomotion._log_decline's log line."""
    try:
        if not enabled():
            return
        live = _CTX and time.time() - _CTX.get("t", 0) < _CTX_TTL_S
        src = _CTX["source"] if live else "locomotion"
        text = _CTX["intention"] if live else ""
        _emit(src, text, dest, "declined", why, _jid(existing or {}), (existing or {}).get("dest") or "")
        if live:
            _CTX["written"] = True
    except Exception:
        pass


def finish(source: str, intention: str, dest: str, answer) -> None:
    """Called after the world answered the move. `answer` falsy = no walk happened. Skips when on_decline already
    wrote this attempt's row."""
    try:
        if not enabled():
            return
        if _CTX.get("written") and _CTX.get("source") == source:
            _CTX.clear()
            return
        _CTX.clear()
        j = _journey()
        if not dest:
            _emit(source, intention, "", "declined", "no-destination", "")
        elif answer:
            _emit(source, intention, dest, "accepted", "moved", _jid(j), j.get("dest") or "")
        else:
            _emit(source, intention, dest, "declined", "already-there-or-no-path", _jid(j), j.get("dest") or "")
    except Exception:
        pass


# ---- offline replay of a nascence.log hour (no live reads, no writes) ------------------------------------------
_TS = r"(?P<ts>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+"
_ACT = re.compile(_TS + r".*\[monologue\] ACT move -> (?P<dest>\S+?) \((?P<obj>.*)\)\s*$")
_ACT_DECL = re.compile(_TS + r".*\[monologue\] ACT move declined: .*\((?P<obj>.*)\)\s*$")
_DECL = re.compile(_TS + r".*\[locomotion\] redirect declined: (?P<dest>\S+) while journey to (?P<jd>\S+) \((?P<why>[\w-]+)\)")


def replay(lines) -> list[dict]:
    """Rows the flag would have written for these log lines. The log carries no journey start time, so the replayed
    journey id is 'jny-<ACT line time>' of the last accepted ACT move toward that journey's destination (or '' when
    that move is not in the lines). An ACT line whose very next decline line has the same dest and time is one attempt,
    as in the live pairing (the decline row carries the intention)."""
    from datetime import datetime
    rows, last_act = [], {}
    pend = None
    for ln in lines:
        m = _ACT.search(ln)
        if m:
            t = datetime.strptime(m["ts"], "%Y-%m-%d %H:%M:%S").timestamp()
            pend = {"ts": t, "dest": m["dest"], "obj": m["obj"], "tstr": m["ts"]}
            last_act[m["dest"]] = m["ts"]
            rows.append({"ts": t, "kind": "move_attempt", "source": "route_act", "intention": m["obj"],
                         "target": _target(m["obj"]), "dest_used": m["dest"], "outcome": "accepted", "why": "moved",
                         "journey_id": "jny-" + m["ts"].replace(" ", "T"), "journey_dest": m["dest"]})
            continue
        m = _ACT_DECL.search(ln)
        if m:
            t = datetime.strptime(m["ts"], "%Y-%m-%d %H:%M:%S").timestamp()
            rows.append({"ts": t, "kind": "move_attempt", "source": "route_act", "intention": m["obj"],
                         "target": _target(m["obj"]), "dest_used": "", "outcome": "declined",
                         "why": "no-destination", "journey_id": "", "journey_dest": ""})
            continue
        m = _DECL.search(ln)
        if m:
            t = datetime.strptime(m["ts"], "%Y-%m-%d %H:%M:%S").timestamp()
            act = pend if pend and pend["tstr"] == m["ts"] and pend["dest"] == m["dest"] else None
            if act:   # the accepted-looking ACT line was really declined: replace its row
                rows = [r for r in rows if not (r["ts"] == act["ts"] and r["source"] == "route_act" and r["outcome"] == "accepted")]
            jstart = last_act.get(m["jd"])
            rows.append({"ts": t, "kind": "move_attempt", "source": "route_act" if act else "locomotion",
                         "intention": act["obj"] if act else "",
                         "target": _target(act["obj"]) if act else UNRESOLVED, "dest_used": m["dest"],
                         "outcome": "declined", "why": m["why"],
                         "journey_id": ("jny-" + jstart.replace(" ", "T")) if jstart else "",
                         "journey_dest": m["jd"]})
    return rows
