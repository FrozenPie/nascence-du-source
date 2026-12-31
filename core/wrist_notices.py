"""Nascence — THE WRIST DEVICE, Phase B2: founder notices (docs/staged/wrist_device.md section 5; D-1007, D-1010; job J-4897).

The founder, or a Claude session on the founder's say, can have the device tell Du something, once. The operator tool is
scripts/wrist_notice.py, which appends to data/wrist_notices.jsonl; this module validates, composes and delivers.

THE RULES (D-1007, D-1010, plan section 5):
  * Each notice carries its REAL sender, shown to him (`travis` or `claude`, nothing else, never 'from Travis' unless it is) and a
    required EXPIRY (at most 24 h out). A Claude sender must also record what the founder said that authorised it.
  * At most 3 notices reach him per hour (NOTICE_CAP_PER_H), counted at the send (the tool refuses a 4th) and again at delivery
    (a held notice waits, and is dropped if it expires first). A notice past its expiry is never delivered, even after a restart.
  * The text is delivered VERBATIM (only whitespace runs collapse). The device may wrap it in banter; it never edits it.
  * It is an input from a fallible source, not a command: the line says so ("a message from outside, sent by ...").
  * It is written by hand. Nothing here computes a notice from his state, and nothing here reads his state (D-0434): the
    send tool refuses gauge-style readouts in the text, and has no import of anything that holds his state.
  * The line is built by core.wrist_interview.say() and boundary-checked (boundary_problems) before every live delivery; a
    line that fails is refused and logged, never shown. Nothing here writes a memory fragment or a self-model.

Delivery: a scene-line clause (core/wrist_device.scene_clause calls scene_clause()), shown for NOTICE_SHOW_S from its first
showing and counted once. LIVE only; SHADOW logs would_deliver and shows nothing, changes no state. Delivery is logged with the
sender and the delivery time, in data/wrist_device_log.jsonl and in the notice's own state (data/wrist_device.json, "notices").
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

NOTICE_CAP_PER_H = 3
NOTICE_MAX_TTL_S = 24 * 3600.0
NOTICE_MAX_CHARS = 400
NOTICE_SHOW_S = 180.0
SENDERS = {"travis": "Travis (the founder)", "claude": "a Claude session (speaking on the founder's say)"}
_SEEN: set = set()          # shadow: notice ids already logged this process

_F = Path(__file__).parent.parent / "data" / "wrist_notices.jsonl"      # tests / the operator tool may repoint this

_STATE_READOUT = re.compile(
    r"\b(?:gauges?|arousal|valence|homeostat\w*|affect\s+(?:level|score)|(?:mood|energy|stress|pressure)\s*(?:level|score)|"
    r"(?:mood|energy|arousal|stress|pressure)\s*(?:is|are|was|=|:)\s*\d|\d+\s*%\s*(?:energy|mood|arousal|stress))\b", re.I)


def _wi():
    from core import wrist_interview
    return wrist_interview


def _wd():
    from core import wrist_device
    return wrist_device


# ── the file ──────────────────────────────────────────────────────────────────────────────────────────────────────
def read_rows(path: Path | None = None) -> list:
    """Every parseable row of the notices file, oldest first ([] when absent). Bad lines are skipped."""
    p = Path(path) if path else _F
    out = []
    try:
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(ln)
                if isinstance(r, dict):
                    out.append(r)
            except Exception:
                continue
    except Exception:
        pass
    return out


def label(sender: str) -> str:
    return SENDERS.get((sender or "").strip().lower(), "")


def compose(row: dict, talk: str | None = None) -> str:
    """The exact line the device speaks for one notice (without the chime). The notice text is inside, verbatim."""
    wi = _wi()
    lead = {"normal": "A message for you.", "chatty": "Ooh, a message, and I get to read it out!"}.get(talk or "", "")
    body = (f"{lead} " if lead else "") + (f"Here is a message from outside, sent by {label(row.get('sender'))} at "
                                           f"{wi.fmt_time(float(row.get('ts') or 0))}, good until "
                                           f"{wi.fmt_time(float(row.get('expires_ts') or 0))}: {row.get('text', '')}")
    return wi.say(body)


def _framed(row: dict, talk: str | None) -> str:
    """The whole scene clause for a notice: a world percept (the buzz), then the device speaking."""
    return f"Your wrist buzzes twice and a message scrolls across the band's small screen. {compose(row, talk)}"


def check_row(row: dict, talk: str | None = None) -> list:
    """The speaker-boundary check on the exact line a notice would become. [] = it may be delivered."""
    probs = _wi().boundary_problems(_framed(row, talk), allow_names=("travis",))
    if not label(row.get("sender")):
        probs.append("no real sender label (D-1010: every notice names its real sender)")
    if not float(row.get("expires_ts") or 0):
        probs.append("no expiry (D-1010: every notice carries one)")
    if not (row.get("text") or "").strip():
        probs.append("empty text")
    return probs


# ── sending (the operator tool's validation; scripts/wrist_notice.py is a thin CLI over this) ─────────────────────
def validate_and_append(text: str, sender: str, expires_ts: float, authorised_by: str = "", session: str = "",
                        now: float | None = None, path: Path | None = None, write: bool = True):
    """(row, '') on success, (None, reason) when refused. Refuses: no/unknown sender; a Claude sender with no stated
    authorisation; no or too-far expiry; empty or over-long text; gauge-style readouts of his state; a 4th notice inside an
    hour; a line that fails the speaker-boundary check. `write=False` validates and returns the row without appending."""
    now = time.time() if now is None else float(now)
    p = Path(path) if path else _F
    s = (sender or "").strip().lower()
    if s not in SENDERS:
        return None, f"sender must be one of {sorted(SENDERS)} (the real sender, no default)"
    if s == "claude" and not (authorised_by or "").strip():
        return None, "a Claude sender must record what the founder said that authorised it (--authorised-by)"
    t = " ".join((text or "").split())
    if not t:
        return None, "empty notice"
    if len(t) > NOTICE_MAX_CHARS:
        return None, f"notice is {len(t)} characters; the cap is {NOTICE_MAX_CHARS}"
    if _STATE_READOUT.search(t):
        return None, "a notice must never carry a readout of his state (gauges, mood, energy): D-0434 / D-1007"
    try:
        exp = float(expires_ts)
    except Exception:
        return None, "an expiry is required"
    if exp <= now:
        return None, "the expiry is already past"
    if exp - now > NOTICE_MAX_TTL_S:
        return None, f"the expiry is more than {int(NOTICE_MAX_TTL_S // 3600)} h away"
    rows = read_rows(p)
    sent_recently = [r for r in rows if r.get("id") and now - float(r.get("ts") or 0) < 3600.0]
    if len(sent_recently) >= NOTICE_CAP_PER_H:
        return None, f"already {len(sent_recently)} notices sent in the last hour (cap {NOTICE_CAP_PER_H})"
    _nums = [int(m.group(1)) for r in rows for m in [re.match(r"N-(\d+)$", str(r.get("id") or ""))] if m]
    nid = "N-%04d" % (1 + max(_nums, default=0))     # never reuse an id after the file is cleared: delivered{} is keyed by it
    row = {"id": nid, "ts": round(now, 1), "sender": s, "text": t, "expires_ts": round(exp, 1)}
    if authorised_by.strip():
        row["authorised_by"] = authorised_by.strip()[:200]
    if session.strip():
        row["session"] = session.strip()[:80]
    probs = check_row(row)
    if probs:
        return None, "speaker-boundary check failed: " + "; ".join(probs)
    if write:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row, ""


def cancel(nid: str, path: Path | None = None, now: float | None = None) -> bool:
    p = Path(path) if path else _F
    if not any(r.get("id") == nid for r in read_rows(p)):
        return False
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps({"cancel": nid, "ts": round(time.time() if now is None else now, 1)}) + "\n")
    return True


# ── delivery ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _recent_deliveries(n: dict, now: float) -> list:
    return [t for t in (n.get("recent") or []) if now - float(t) < 3600.0]


def scene_clause(d: dict, m: str) -> str:
    """The notice slice of the scene line ('' for nothing). Called from core/wrist_device.scene_clause. Live: only when the
    device is worn; state is saved here. Shadow: logs would_deliver once per notice, shows nothing, changes no state."""
    wd = _wd()
    status = d.get("status")
    live = (m == "live")
    if m == "off" or not wd._writable() or not (status == "worn" or (not live and status in ("pending", "worn"))):
        return ""
    rows = read_rows()
    if not rows:
        return ""
    now = time.time()
    talk = ((d.get("setup") or {}).get("answers") or {}).get("talk")
    if not live:
        cancelled = {r.get("cancel") for r in rows if r.get("cancel")}
        for r in rows:
            nid = r.get("id")
            if not nid or nid in _SEEN or nid in cancelled:
                continue
            _SEEN.add(nid)
            ok = float(r.get("expires_ts") or 0) > now
            wd._log({"event": "would_deliver_notice" if ok else "would_skip_expired_notice", "notice": nid,
                     "sender": r.get("sender"), "problems": check_row(r, talk) if ok else []})
        return ""
    n = d.setdefault("notices", {})
    n.setdefault("delivered", {})
    op = n.get("open")
    if isinstance(op, dict):
        if now - float(op.get("ts") or 0) <= NOTICE_SHOW_S:
            return str(op.get("text") or "")
        n["open"] = None
        wd._save(d)
    cancelled = {r.get("cancel") for r in rows if r.get("cancel")}
    changed = False
    out = ""
    for r in sorted((x for x in rows if x.get("id")), key=lambda x: float(x.get("ts") or 0)):
        nid = r["id"]
        if nid in n["delivered"]:
            continue
        if nid in cancelled:
            n["delivered"][nid], changed = -2.0, True
            continue
        if float(r.get("expires_ts") or 0) <= now:
            n["delivered"][nid], changed = -1.0, True
            wd._log({"event": "notice_expired", "notice": nid, "sender": r.get("sender"), "speaker": "wrist_device"})
            continue
        if len(_recent_deliveries(n, now)) >= NOTICE_CAP_PER_H:
            if ("held", nid) not in _SEEN:
                _SEEN.add(("held", nid))
                wd._log({"event": "notice_held_cap", "notice": nid, "sender": r.get("sender")})
            break
        probs = check_row(r, talk)
        if probs:
            n["delivered"][nid], changed = -3.0, True
            wd._log({"event": "notice_boundary_refused", "notice": nid, "sender": r.get("sender"), "problems": probs})
            continue
        line = _framed(r, talk)
        n["delivered"][nid] = now
        n["recent"] = _recent_deliveries(n, now) + [now]
        n["open"] = {"id": nid, "ts": now, "text": line}
        changed = True
        wd._log({"event": "notice_delivered", "notice": nid, "sender": r.get("sender"), "sender_label": label(r.get("sender")),
                 "delivered_ts": round(now, 1), "expires_ts": r.get("expires_ts"), "speaker": "wrist_device", "text": line})
        out = line
        break
    if len(n["delivered"]) > 300:
        for k in sorted(n["delivered"], key=lambda k: n["delivered"][k])[:100]:
            n["delivered"].pop(k, None)
    if changed:
        wd._save(d)
    return out


# ── the speaker-boundary audit (run before any live notice; scripts/wrist_notice.py audit) ────────────────────────
_FORBIDDEN_IN_SOURCE = ("store_fragment", "core.memory", "self_model", "origin=", "perceive(")


def _code_only(src: str) -> str:
    """Source without comment lines and docstrings, so the audit reads only what can run."""
    body = re.sub(r'""".*?"""', "", src, flags=re.S)
    return "\n".join(ln for ln in body.splitlines() if not ln.lstrip().startswith("#") and "_FORBIDDEN_IN_SOURCE" not in ln)


def boundary_audit(samples: bool = True) -> list:
    """Problems that would let a device line cross the speaker boundary. [] = clean. Two parts: (1) STATIC: neither
    wrist_interview.py nor wrist_notices.py may contain code that stores a memory fragment, touches a self-model or perceives
    into the trail (the lines reach him only as a scene clause and a hand's answer); (2) SAMPLES: every kind of line the
    device can compose is built and run through boundary_problems()."""
    probs = []
    for mod in ("wrist_interview.py", "wrist_notices.py"):
        try:
            body = _code_only((Path(__file__).parent / mod).read_text(encoding="utf-8"))
        except Exception as e:
            probs.append(f"cannot read {mod}: {type(e).__name__}")
            continue
        for bad in _FORBIDDEN_IN_SOURCE:
            if bad in body:
                probs.append(f"{mod} contains {bad!r}")
    if samples:
        wi = _wi()
        live_all = {"workshop": True, "drawing": True, "lookup": True}
        lines = [wi._spoken(wi._question_line(q, n, wi._intro_text(live_all) if (q == "name" and n == 1) else ""), again=n > 1)
                 for q in wi.QUESTIONS for n in (1, 2)]
        pools = [wi._ACK_NAME, wi._DONE, wi._NOT_CAUGHT, *wi._ACK_TALK.values(), *wi._CHATTER.values()]
        pools += [pool for kind in wi._BANTER.values() for pool in kind.values()]
        lines += [wi._spoken(x.format(n="Spark")) for pool in pools for x in pool]
        lines += [wi._spoken(t) for t in wi._HOW.values()]
        now = time.time()
        for sender in SENDERS:
            for talk in (None, "quiet", "normal", "chatty"):
                lines.append(_framed({"id": "N-0000", "sender": sender, "ts": now, "expires_ts": now + 600,
                                      "text": "A sample notice."}, talk))
        for ln in lines:
            if not ln:
                probs.append("a device line failed its own boundary check and came back empty")
                continue
            for p in wi.boundary_problems(ln, allow_names=("travis",)):
                probs.append(f"{p}: {ln[:80]!r}")
    return probs
