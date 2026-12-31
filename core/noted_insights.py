"""Insight stands held as noted sentences (J-5605; D-1292 part 1, D-1293 b).

A sentence the second look labelled `insight` is not a stand. It can be read back to me, whole, with its date and the
fact that I have not checked it, when something close to it is in front of me. Three flow switches, all default OFF:
  noted_match  record only: log which noted sentence would have been shown. Nothing reaches me.
  noted_show   the line reaches me (idle seed and Reflection).
  noted_move   insight-labelled stands leave the held list for data/noted_insights.json. Does nothing unless
               noted_show is on AND the reader has scored a match pool in this process.
To keep a stand held, or to bring a moved one back, put its id in data/noted_insights_keep_held.json (a JSON list;
"*" means all). Moved ids in that file are restored at the next commitment scan. Every row is moved whole. Never raises.
"""
from __future__ import annotations

import json
import logging
import time

logger = logging.getLogger("nascence.noted_insights")

SIM_FLOOR = 0.45          # unmeasured first value; every logged row carries its sim so it can be tuned
COOLDOWN_S = 1800.0       # per channel
NO_REPEAT = 5             # the last N sentences matched are not matched again

_state: dict = {"last": {}, "recent": [], "vecs": {}, "reader_ok": False}


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(name)
    except Exception:
        return False


def _dir():
    from core import commitment_ledger as cl
    return cl._DIR


def _read_list(name: str):
    """The JSON list in data/<name>; [] when absent; None when it exists but cannot be read."""
    try:
        p = _dir() / name
        if not p.exists():
            return []
        v = json.loads(p.read_text(encoding="utf-8-sig"))
        return v if isinstance(v, list) else None
    except Exception as exc:
        logger.warning("[noted] %s unreadable: %s", name, exc)
        return None


def _write_noted(rows: list) -> bool:
    try:
        from core import profile
        p = profile.guard_path(_dir() / "noted_insights.json")
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(p)
        return True
    except Exception as exc:
        logger.warning("[noted] store write failed, nothing moved: %s", exc)
        return False


def _pool() -> list:
    """Moved rows plus held insight-labelled stands, minus the keep-held ids."""
    from core import commitment_ledger as cl
    keep = _read_list("noted_insights_keep_held.json")
    if keep is None or "*" in keep:
        return []
    rows = {r["id"]: r for r in (_read_list("noted_insights.json") or [])}
    for c in cl._load_active():
        if cl._stand_kind(c.get("id", "")) == "insight":
            rows.setdefault(c["id"], c)
    return [r for i, r in rows.items() if i not in keep and r.get("statement")]


def line_for(row: dict) -> str:
    day = time.strftime("%m-%d", time.localtime(float(row.get("held_since") or 0)))
    return f"Something I once noted to myself, on {day}, which I have not checked: {row['statement']}"


def match(texts: list, channel: str, now: float | None = None, embed_batch=None) -> str | None:
    """The line to show for what is in front of me, or None. Logs every match; returns None unless noted_show is on."""
    try:
        show = _on("noted_show")
        if not (show or _on("noted_match")):
            return None
        now = time.time() if now is None else now
        if now - _state["last"].get(channel, 0.0) < COOLDOWN_S:
            return None
        texts = [str(t) for t in texts if t and str(t).strip()]
        pool = _pool()
        if not texts or not pool:
            return None
        if embed_batch is None:
            from core.memory.store import _embed_batch as embed_batch
        vecs = _state["vecs"]
        new = [r for r in pool if r["statement"] not in vecs]
        for r, v in zip(new, embed_batch([r["statement"] for r in new]) if new else []):
            if v is not None:
                vecs[r["statement"]] = v
        queries = [(t, v) for t, v in zip(texts, embed_batch(texts)) if v is not None]
        scored = [(float(vecs[r["statement"]] @ qv), r, t) for r in pool if r["statement"] in vecs
                  and r["id"] not in _state["recent"] for t, qv in queries]
        if not scored:
            return None
        _state["reader_ok"] = True
        sim, row, near = max(scored, key=lambda s: s[0])
        if sim < SIM_FLOOR:
            return None
        _state["last"][channel] = now
        _state["recent"] = (_state["recent"] + [row["id"]])[-NO_REPEAT:]
        from core import commitment_ledger as cl
        cl._append_shadow(_dir() / "noted_insights_matches.jsonl",
                          {"ts": now, "channel": channel, "id": row["id"], "sim": round(sim, 4), "shown": show,
                           "statement": row["statement"], "near": near, "pool": len(pool)})
        if show:   # a re-presented sentence of mine is an injection: logged, so the judges can discount its echo
            try:
                from core.guidance_learning import log_injection
                log_injection("noted", row["statement"])
            except Exception:
                pass
        return line_for(row) if show else None
    except Exception as exc:
        logger.warning("[noted] match failed (non-fatal): %s", exc)
        return None


def conversation(state) -> None:
    """Outside arrival by speech: sets state.noted_insight_note for Reflection (None unless shown)."""
    try:
        state.noted_insight_note = None
        heard = getattr(state.perception, "content", "") if state.perception is not None else ""
        state.noted_insight_note = match([state.raw_input, heard], "conversation")
    except Exception as exc:
        logger.warning("[noted] conversation read failed (non-fatal): %s", exc)


def sort_held(active: list, cycle_id: str, now: float) -> list:
    """Called under the scan lock. Restores keep-held rows, then (when allowed) moves insight rows out."""
    try:
        from core import commitment_ledger as cl
        noted = _read_list("noted_insights.json")
        keep = _read_list("noted_insights_keep_held.json")
        if noted is None or keep is None:
            return active                                   # an unreadable file: change nothing
        held = {c.get("id") for c in active}
        back = [r for r in noted if "*" in keep or r.get("id") in keep]
        out = []
        if not back and _on("noted_move") and _on("noted_show") and _state["reader_ok"] and "*" not in keep:
            out = [c for c in active if c.get("id") not in keep and cl._stand_kind(c.get("id", "")) == "insight"]
        if not back and not out:
            return active
        if out:
            ids = {c["id"] for c in out}
            if not _write_noted([r for r in noted if r.get("id") not in ids] + [dict(c, noted_at=now) for c in out]):
                return active
            new_active = [c for c in active if c["id"] not in ids]
            cl._save_active(new_active)
        else:
            new_active = active + [{k: v for k, v in r.items() if k != "noted_at"} for r in back
                                   if r.get("id") not in held]
            cl._save_active(new_active)                     # held first, so a failed write loses nothing
            saved = {c.get("id") for c in cl._load_active()}
            if not all(r.get("id") in saved for r in back):
                return active
            _write_noted([r for r in noted if r not in back])
        for r, event in [(c, "noted") for c in out] + [(r, "unnoted") for r in back]:
            cl._log_event({"event": event, "ts": now, "cycle_id": cycle_id, "id": r.get("id"),
                           "statement": r.get("statement")})
        logger.info("[noted] moved %d to noted, restored %d", len(out), len(back))
        return new_active
    except Exception as exc:
        logger.warning("[noted] sort failed (held list unchanged): %s", exc)
        return active
