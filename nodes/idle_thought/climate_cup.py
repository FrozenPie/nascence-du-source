"""The completion_tension cup at the idle thought seed (Dosed Coupling raised dose, D-0910, J-4564).

Specification: docs/staged/dosed_coupling_raised_dose.md (sections 1.2, 2 Option 3, 4, 5).

WHAT: when the climate dimension completion_tension spikes, core/coupling_rides.py latches one cup. The next idle seed
that reaches the cup stop takes it through coupling_rides.read() (the one door). Taking it adds NO new text to any
prompt and shows Du no number (D-0434): the cup opens the EXISTING pursuit return (core/pursuits.return_seed) for that
one seed, in place of the wandering requirement and the 0.35 coin. The return's own cooldown and every eligibility rule
stay. The line that reaches the seed is the pursuit return's own registered template, his own open thread in his own
words; this module only decides WHEN.

One deliverable gate pass in three is held back as a same-moment control (D-0910 Q3): the pursuit that would have
returned is recorded, nothing is delivered. The choice is deterministic: deliverable passes are numbered from 0 across
restarts (counted from the outcome log) and every pass with number % 3 == 2 is held back.

OUTCOME LOG (data/coupling_cup_outcomes.jsonl, written through coupling_rides.log_cup_outcome):
  kind "gate_pass", one per cup that reached a seed (or expired): cup_id, stop, line, key, value, z, placed_ts,
      latency_s, arm (delivered | held_back | not_deliverable), reason, holdback_seq, pursuit_id, cycle_id, train_id,
      train_len, train_kind, mid_thread, wandering, bored_streak.
  kind "after", one per gate pass that reached a seed, written at the NEXT idle seed: cup_id, arm, pursuit_id,
      thought_followed, thought_ts, thought_sha, thought_len, about, train_id, train_len, train_kind, same_train,
      bored_streak. The thought text is not copied (join on thought_ts / thought_sha); intention, unresolved and the
      stream values are left to the read script, which joins existing logs.

WIRING: ONE line in InnerMonologueNode._think (frozen function, D-0878), just after the Witness cup and the Phase 2
probe. That is the cup stop, and it is after the wandering block, so an ordinary wandering return in the same seed has
already spent the cooldown and the cup can never double it. The call is made on every idle seed (it must see the quiet
hold to close the previous pass's "after" row) and reads the cup only when the quiet hold is off; a pass that lands
while a train is held is logged as not deliverable (mid_thread) and delivers nothing.

FLAG: core.coupling_rides.COUPLING_RAISED_DOSE (default False, restart-gated). False = this function returns ""
before doing anything: no read, no log row, no pursuit call, prompts byte for byte unchanged.
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

STOP = "idle thought seed"
HOLDBACK_EVERY = 3          # one deliverable gate pass in three is the control (D-0910 Q3)
HOLDBACK_SLOT = 2           # ... the third of each three (seq % 3 == 2)

_seq = None                 # number of deliverable passes so far; None = not yet counted from the outcome log
_pending = None             # the gate pass whose "after" row is still owed: {"cup_id","ts","arm","pursuit_id","train_id"}


def _count_deliverable() -> int:
    """Deliverable gate passes already in the outcome log (delivered + held_back), so the one-in-three sequence
    continues across restarts. A missing or unreadable file counts as 0."""
    try:
        import json
        from core import coupling_rides as _cpl
        n = 0
        with open(_cpl._OUTCOMES, encoding="utf-8", errors="ignore") as f:
            for line in f:
                if '"gate_pass"' not in line:
                    continue
                try:
                    if json.loads(line).get("arm") in ("delivered", "held_back"):
                        n += 1
                except Exception:
                    continue
        return n
    except Exception:
        return 0


def holdback_for(seq: int) -> bool:
    """True when deliverable pass number `seq` (0-based) is a held-back control."""
    return seq % HOLDBACK_EVERY == HOLDBACK_SLOT


def _train_fields(node) -> dict:
    try:
        return {"train_id": getattr(node, "_train_id", None), "train_len": int(getattr(node, "_train_len", 0) or 0),
                "train_kind": getattr(node, "_train_kind", None),
                "bored_streak": int(getattr(node, "_bored_streak", 0) or 0)}
    except Exception:
        return {}


def _close_pending(node, state, now: float) -> None:
    """Write the "after" row for the previous gate pass: what the thought that followed it was. Called at the next
    idle seed, so the row exists whether or not a thought was produced. Never raises."""
    global _pending
    p, _pending = _pending, None
    if not p:
        return
    try:
        import hashlib
        from core import coupling_rides as _cpl
        nxt = None
        for t in (getattr(state, "recent_inner_thoughts", None) or []):
            if float(t.get("ts") or 0) >= float(p["ts"]):
                nxt = t
                break
        row = {"ts": round(now, 3), "kind": "after", "cup_id": p["cup_id"], "arm": p["arm"],
               "pursuit_id": p.get("pursuit_id"), "thought_followed": bool(nxt)}
        if nxt:
            txt = str(nxt.get("thought") or "")
            row.update({"thought_ts": round(float(nxt.get("ts") or 0), 3),
                        "thought_sha": hashlib.sha1(txt.encode("utf-8", "ignore")).hexdigest()[:12],
                        "thought_len": len(txt), "about": nxt.get("about")})
        tf = _train_fields(node)
        row.update(tf)
        row["same_train"] = bool(p.get("train_id") and tf.get("train_id") == p.get("train_id"))
        _cpl.log_cup_outcome(row)
    except Exception as exc:
        logger.debug("[climate-cup] after row skipped (non-fatal): %s", exc)


def seed_part_climate_cup(node, state, holding: bool, hold_quiet: bool, wandering: bool) -> str:
    """The idle seed's one call. Returns the pursuit return's own line when a cup is delivered, else "".
    Never raises; "" and no side effect at all while COUPLING_RAISED_DOSE is False."""
    global _seq, _pending
    try:
        from core import coupling_rides as _cpl
        if not _cpl.COUPLING_RAISED_DOSE:
            return ""
        import time
        now = time.time()
        _close_pending(node, state, now)
        if hold_quiet:                      # the cup stop sits behind the quiet hold; the cup waits (or expires)
            return ""
        cup = _cpl.read(STOP, "climate", keys=["cup_id", _cpl.CLIMATE_CUP_KEY, "z", "ts"], dose="cup")
        if not cup or not cup.get("cup_id"):
            return ""
        placed = float(cup.get("ts") or now)
        row = {"ts": round(now, 3), "kind": "gate_pass", "cup_id": cup["cup_id"], "stop": STOP, "line": "climate",
               "key": _cpl.CLIMATE_CUP_KEY, "value": cup.get(_cpl.CLIMATE_CUP_KEY), "z": cup.get("z"),
               "placed_ts": round(placed, 3), "latency_s": round(now - placed, 1),
               "arm": "not_deliverable", "reason": None, "holdback_seq": None, "pursuit_id": None,
               "cycle_id": str(getattr(state, "cycle_id", "") or ""), "mid_thread": bool(holding),
               "wandering": bool(wandering)}
        row.update(_train_fields(node))
        line = ""
        try:
            from core import pursuits as _pur
            if holding:
                row["reason"] = "mid_thread"
            elif not _pur.PURSUITS_LIVE:
                row["reason"] = "pursuits_off"
            elif now - _pur._last_return < _pur._RETURN_COOLDOWN:
                row["reason"] = "cooldown"
                row["cooldown_left_s"] = round(_pur._RETURN_COOLDOWN - (now - _pur._last_return), 1)
            else:
                pk = _pur.return_seed(by_cup=True, peek=True)
                if not pk:
                    row["reason"] = "no_eligible_pursuit"
                else:
                    row["pursuit_id"] = pk[1]
                    if _seq is None:
                        _seq = _count_deliverable()
                    row["holdback_seq"] = _seq
                    held = holdback_for(_seq)
                    _seq += 1
                    if held:
                        row["arm"], row["reason"] = "held_back", "control"
                    else:
                        rs = _pur.return_seed(by_cup=True)
                        if not rs:
                            row["reason"] = "return_failed"
                        else:
                            line, row["pursuit_id"] = rs[0], rs[1]
                            row["arm"] = "delivered"
        except Exception as exc:
            row["reason"] = "error:" + type(exc).__name__
            line = ""
        _cpl.log_cup_outcome(row)
        _pending = {"cup_id": cup["cup_id"], "ts": now, "arm": row["arm"], "pursuit_id": row.get("pursuit_id"),
                    "train_id": row.get("train_id")}
        if line:
            # the same two side steps the wandering return takes (nodes/inner_monologue_node.py, PURSUITS PHASE 1):
            # the optional set_down offer for that pursuit, and the injection log row.
            try:
                from core import goal_offer as _go
                pg = _go.offered_pursuit(row["pursuit_id"])
                if pg and not getattr(node, "_goal_offered", None):
                    node._goal_offered = pg
            except Exception:
                pass
            try:
                from core.guidance_learning import log_injection as _pli
                _pli("pursuit_return:" + str(row["pursuit_id"]), line[:250])
            except Exception:
                pass
        return line
    except Exception as exc:
        logger.debug("[climate-cup] seed part failed (non-fatal): %s", exc)
        return ""
