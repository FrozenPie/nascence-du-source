"""
Nascence -- the Curiosity PRE-FIRE CHECK, SHADOW (J-3219, D-0608, founder 2026-11-02; row P-0011, F-3504).

What it is: after the Curiosity node has produced its candidate questions and BEFORE Orchestrator.
_on_dissonance_ignition fires one as Du's autonomous cycle, a different-family model
(core/judge_panel.py score_curiosity_candidates: falcon3:7b, TII -- not the generating model's family, not
granite) scores each candidate on two things: answerable from the material the node was offered, and not a
metaphor mash-up (a relation-presupposing verb with no support in the material). This module logs what that
check WOULD have picked beside what actually fired.

J-6089 (from J-5931 / F-7033): the check no longer runs at pre-fire time. With JUDGE_AT_NIGHT the candidates and the
whole material are only saved (data/curiosity_prefire_night/, core/night_queue.py format, no expiry) and are judged
while he sleeps, after the commitment judge's own night queue. The log row has the same shape, plus fired_ts,
night_wait_s and judged_at_night; `ts` is when it was judged.

What it is NOT: a gate. The firing choice is UNCHANGED -- nothing here returns a value to the caller, nothing
here is read by any prompt, and there is no LIVE switch to flip (D-0608: shadow until the founder has read the
log). The judge calls never sit between the node's output and the firing; fail-open and quiet. With JUDGE_AT_NIGHT
off it is judged at once on a background asyncio task, single-flight (if the previous check is still running when the
next ignition comes, this one is dropped, counted, not queued).

THE READER (write-only is the #1 failure): status() below and scripts/curiosity_prefire_report.py read
data/curiosity_prefire_shadow.jsonl and evaluate D-0608's own defeater (same pick as the live choice in over
85 percent of runs, or near-constant scores = the check carries no information). Job J-3219's follow-up (a
gated needs_input job) is the named human read after a week of paired picks.

Shadow rows: data/curiosity_prefire_shadow.jsonl -- one per ignition that reached the check. Observe-only:
no field is read by Du's cognition.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from pathlib import Path

from core import night_queue, profile

logger = logging.getLogger("nascence.curiosity_prefire")

_ROOT = Path(__file__).resolve().parent.parent
_SHADOW = _ROOT / "data" / "curiosity_prefire_shadow.jsonl"
_INPUTS_NAME = "curiosity_prefire_inputs.jsonl"   # D-1461: the whole input of every split or too-big check, beside the log

CURIOSITY_PREFIRE_SHADOW = True      # kill switch for the SHADOW check only; there is no live/gate mode (D-0608)
DEFEATER_SAME_PICK = 0.85            # D-0608 defeater: same pick as live in MORE than this share of runs -> do not gate
JUDGE_WINDOW_CHARS = 24000           # rough: the :11440 hub's 8192 tokens at about 3 chars each (a count, not a cut)
DEFEATER_MIN_ROWS = 40               # fewer paired rows than this is not enough to read the defeater
JUDGE_AT_NIGHT = True                # J-6089: save at pre-fire, judge in sleep. False = judged at once, as before
NIGHT_DIR = None                     # None = beside the log, curiosity_prefire_night/; a test may set a temp path
NIGHT_RETRY_S = 300.0                # judge down at night: wait this long before the next attempt
NIGHT_MAX_TRIES = 3                  # then the row is logged with its errors, so one item never blocks the queue
_TRANSIENT = ("timeout", "http", "exception", "skipped")
_WHO = "curiosity_prefire"
_night_task = None
TURN_EVERY = 5              # J-6535: commitment verdicts between two saved checks (switch prefire_turn)
_since_turn = 0
_turning = False
_retry_after = 0.0

_tasks: set = set()                  # strong refs so a fire-and-forget task is not garbage-collected mid-flight
_inflight = False                    # single-flight guard
_dropped = 0                         # ignitions skipped because the previous check was still running

_ENTITY_RE = re.compile(r"^\s*Entity:[^\n]*\n+", re.I)
_TAIL_RE = re.compile(r"\n*\s*Generate questions and research directions[^\n]*\s*$", re.I)


def material_from_prompt(user_prompt: str) -> str:
    """The material the node was offered = its user prompt minus the Entity line and the closing instruction
    (recent themes, the study block, the unresolved-thread menu). One code path for the live hook and for the
    positive-control set, so the control sees exactly what the live check sees."""
    s = str(user_prompt or "")
    s = _ENTITY_RE.sub("", s, count=1)
    s = _TAIL_RE.sub("", s)
    return s.strip()


def material_split(material: str) -> "tuple[str, str, tuple | None]":
    """(material_format, world, split). format: 'flow' (core.curiosity_flow composition), 'study_block' (the older
    prompt with its studied-or-read section) or 'no_study_block'. split is the (world, own) pair handed to the
    judge for a flow run, None for the older formats (the judge splits those itself)."""
    from core import curiosity_flow as _flow
    from core import judge_panel as _jp
    split = _flow.split_outside(material)
    if split is not None:
        return "flow", split[0], split
    world = _jp._prefire_split_material((material or "").strip())[0]
    return ("study_block" if world else "no_study_block"), world, None


def pick(scores: list) -> "tuple[int | None, bool]":
    """(index the check would have picked, unique_top). Highest score wins; a TIE goes to the lowest index, i.e.
    to the live choice's own position -- so agreement is, if anything, flattered, which is why unique_top is
    reported too (True only when exactly one candidate holds the top score). (None, False) when nothing scored."""
    scored = [(r.get("score"), r.get("i")) for r in (scores or []) if isinstance(r.get("score"), int)]
    if not scored:
        return None, False
    top = max(s for s, _ in scored)
    tops = sorted(i for s, i in scored if s == top)
    return tops[0], len(tops) == 1


def _write_row(row: dict, path: Path | None = None) -> None:
    p = profile.guard_path(path or _SHADOW)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _save_input(ts: float, candidates: list, material: str, res: dict, path: Path | None = None) -> bool:
    """D-1461: keep the whole input of a check that was split or too big, so the combined verdicts can be compared
    with a whole read on a bigger seat. Fail-open: False when nothing was written."""
    try:
        _write_row({"ts": ts, "n_parts": res.get("n_parts"), "too_big": res.get("too_big") or [],
                    "candidates": list(candidates), "material": material},
                   (path or _SHADOW).with_name(_INPUTS_NAME))
        return True
    except Exception as exc:
        logger.debug("[curiosity_prefire] input save failed (non-fatal): %s", exc)
        return False


async def _run(candidates: list, fired: str, material: str, ask=None, path: Path | None = None,
               score_fn=None) -> dict | None:
    """Score, pick, log one paired row. Returns the row (tests read it); never raises."""
    global _inflight
    try:
        row, res = await _judge(candidates, fired, material, ask, score_fn)
        _log(row, res, candidates, material, path)
        return row
    except Exception as exc:
        logger.debug("[curiosity_prefire] check failed (non-fatal, quiet): %s", exc)
        return None
    finally:
        _inflight = False


def _log(row: dict, res: dict, candidates: list, material: str, path: Path | None = None) -> None:
    if res.get("too_big") or (res.get("n_parts") or 0) > 1:
        row["n_parts"], row["too_big"] = res.get("n_parts"), res.get("too_big") or []
        row["input_saved"] = _save_input(row["ts"], candidates, material, res, path)
    try:
        _write_row(row, path)
    except profile.NonLiveWriteError as exc:
        logger.debug("[curiosity_prefire] shadow write refused (non-fatal): %s", exc)


async def _judge(candidates: list, fired: str, material: str, ask=None, score_fn=None) -> "tuple[dict, dict]":
    t0 = time.monotonic()
    if score_fn is None:
        from core import judge_panel as _jp
        score_fn = _jp.score_curiosity_candidates
    fmt, world, split = material_split(material)
    kw = {}
    if ask is not None:
        kw["ask"] = ask
    if split is not None:
        kw["split"] = split
        from core import curiosity_flow as _flow
        kw["items"] = _flow.split_outside_items(material)
    # J-5757: nothing from outside means nothing can be 'answerable': mark the row, make no judge call.
    res = await score_fn(candidates, material, **kw) if world else {}
    scores = res.get("scores") or []
    pick_i, unique = pick(scores)
    fired_i = candidates.index(fired) if fired in candidates else -1
    row = {
        "ts": round(time.time(), 1), "live": False, "judge": res.get("url"),
        "n_candidates": len(candidates), "n_scored": sum(1 for r in scores if r.get("score") is not None),
        "material_chars": len(material or ""), "material_format": fmt, "world_chars": len(world),
        "no_world": not world,
        "candidates": [{"i": r.get("i"), "q": (r.get("q") or "")[:200], "answerable": r.get("answerable"),
                        "unsupported_link": r.get("unsupported_link"), "support_ok": r.get("support_ok"),
                        "score": r.get("score"),
                        "why": r.get("why"), "err": r.get("err"), "s": r.get("s"),
                        "prompt_chars": r.get("prompt_chars"), "n_parts": r.get("n_parts"),
                        **({"parts": r["parts"]} if r.get("parts") else {})} for r in scores],
        "fired_i": fired_i, "fired_q": (fired or "")[:200],
        "would_pick_i": pick_i,
        "would_pick_q": (candidates[pick_i] if pick_i is not None and pick_i < len(candidates) else "")[:200],
        "agree": (pick_i == fired_i) if pick_i is not None else None,
        "unique_top": unique,
        "elapsed_s": round(time.monotonic() - t0, 1),
    }
    return row, res


def night_folder() -> Path:
    return Path(NIGHT_DIR) if NIGHT_DIR is not None else _SHADOW.parent / "curiosity_prefire_night"


def _queue(cands: list, fired: str, material: str) -> bool:
    """Save one unjudged check, whole. No model call. Raises on a refused or failed write."""
    ms = int(time.time() * 1000)
    root = Path(profile.guard_path(night_folder()))
    n = 0
    while (root / f"{ms:015d}_{n:02d}.wait.json").exists():
        n += 1
    night_queue.write(root / f"{ms:015d}_{n:02d}.wait.json",
                      {"queued": ms / 1000, "tries": 0, "candidates": cands, "fired": fired, "material": material})
    return True


async def drain(ask=None, score_fn=None, path: Path | None = None, limit: int | None = None) -> int:
    """Judge saved checks one at a time, oldest first, while the sleep lasts. A wake stops the next one from
    starting. A judge failure leaves the item queued (up to NIGHT_MAX_TRIES). Returns how many rows were logged."""
    global _retry_after
    n = 0
    while (limit is None or n < limit) and (not JUDGE_AT_NIGHT or night_queue.asleep_for_judging()):
        files = night_queue.files(night_folder(), "wait")
        if not files:
            break
        profile.guard_path(night_folder())
        file = files[0]
        rec = night_queue.read(file, _WHO, lambda r: isinstance(r["candidates"], list)
                               and isinstance(r["material"], str) and isinstance(r["fired"], str))
        if rec is None:
            continue
        row, res = await _judge(rec["candidates"], rec["fired"], rec["material"], ask, score_fn)
        failed = bool(rec["material"]) and not row["no_world"] and (
            not row["candidates"] or any(c.get("err") in _TRANSIENT for c in row["candidates"]))
        if failed and int(rec.get("tries") or 0) + 1 < NIGHT_MAX_TRIES:
            rec["tries"] = int(rec.get("tries") or 0) + 1
            night_queue.write(file, rec)
            _retry_after = time.time() + NIGHT_RETRY_S
            break
        row.update(judged_at_night=True, fired_ts=rec.get("queued"),
                   night_wait_s=round(row["ts"] - float(rec.get("queued") or row["ts"])))
        _log(row, res, rec["candidates"], rec["material"], path)
        file.unlink()
        n += 1
        await asyncio.sleep(0)
    if n:
        logger.info("[%s] night judging: %d logged, %d still queued", _WHO, n,
                    len(night_queue.files(night_folder(), "wait")))
    return n


async def turn(ask=None, score_fn=None, path: Path | None = None) -> int:
    """J-6535 (flow switch `prefire_turn`, off by default): called after each commitment verdict of the night. Every
    TURN_EVERY-th one judges ONE saved check before the next commitment item, so a commitment queue that never empties
    no longer holds these back. Awaited inside the commitment drain: still one of the two judges on the hub at a time."""
    global _since_turn, _turning
    try:
        from core import flow_switch
        if not flow_switch.on("prefire_turn"):
            return 0
        _since_turn += 1
        if (_since_turn < TURN_EVERY or time.time() < _retry_after
                or (_night_task is not None and not _night_task.done())
                or not night_queue.files(night_folder(), "wait")):
            return 0
        _since_turn, _turning = 0, True
        try:
            return await drain(ask, score_fn, path, limit=1)
        finally:
            _turning = False
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[%s] turn failed (%s: %s)", _WHO, type(exc).__name__, exc)
        return 0


def _night_done(task) -> None:
    if not task.cancelled() and task.exception() is not None:
        logger.warning("[%s] night judging stopped: %s", _WHO, task.exception())


def tick() -> None:
    """From follow_line.drain_tick (~60 s, awake and asleep): asleep, start the drain, once the commitment judge's
    night queue (same hub, and it does change what he holds) is empty. Fail-open."""
    global _night_task
    try:
        if _turning or (_night_task is not None and not _night_task.done()) or time.time() < _retry_after:
            return
        if JUDGE_AT_NIGHT:
            if not night_queue.asleep_for_judging():
                return
        if not night_queue.files(night_folder(), "wait"):
            return
        from core import achieved_night
        if night_queue.files(achieved_night.folder(), "wait"):
            return
        _night_task = asyncio.get_running_loop().create_task(drain())
        _night_task.add_done_callback(_night_done)
    except Exception as exc:
        logger.warning("[%s] tick failed (%s: %s)", _WHO, type(exc).__name__, exc)


def shadow_spawn(candidates, fired: str, user_prompt: str = "") -> bool:
    """Called by the orchestrator once the firing choice is made, just before run_cycle. With JUDGE_AT_NIGHT it
    saves the check for the night; otherwise it schedules it as a background task. Returns at once (True if saved
    or scheduled). Never raises, never awaits, never changes anything the caller does next. False when disabled,
    when fewer than two candidates exist (nothing to choose between), when the save fails, or (judged at once) when
    there is no running loop or the previous check is still in flight."""
    global _inflight, _dropped
    try:
        if not CURIOSITY_PREFIRE_SHADOW:
            return False
        cands = [str(c).strip() for c in (candidates or []) if str(c).strip()]
        if len(cands) < 2:
            return False
        if JUDGE_AT_NIGHT:
            return _queue(cands, str(fired or "").strip(), material_from_prompt(user_prompt))
        if _inflight:
            _dropped += 1
            return False
        loop = asyncio.get_running_loop()
        _inflight = True
        task = loop.create_task(_run(cands, str(fired or "").strip(), material_from_prompt(user_prompt)))
        _tasks.add(task)
        task.add_done_callback(_tasks.discard)
        return True
    except Exception as exc:
        _inflight = False
        logger.debug("[curiosity_prefire] spawn skipped (non-fatal): %s", exc)
        return False


def by_format(rows: list) -> dict:
    """J-5757: the same figures per material_format, so a pooled number cannot hide a format that stopped working.
    Rows written before the field existed are 'unrecorded'. answerable_rate is over candidates the judge scored."""
    groups: dict = {}
    for r in rows:
        groups.setdefault(r.get("material_format") or "unrecorded", []).append(r)
    out = {}
    for fmt, rs in groups.items():
        cands = [c for r in rs for c in (r.get("candidates") or [])]
        done = [c for c in cands if isinstance(c.get("score"), int)]
        scored = [r for r in rs if r.get("would_pick_i") is not None]
        sizes = [c["prompt_chars"] for c in cands if c.get("prompt_chars")]
        out[fmt] = {
            "rows": len(rs), "no_world": sum(1 for r in rs if r.get("no_world")), "scored_rows": len(scored),
            "answerable_rate": round(sum(1 for c in done if c.get("answerable")) / len(done), 3) if done else None,
            "agree_rate": round(sum(1 for r in scored if r.get("agree")) / len(scored), 3) if scored else None,
            "timeouts": sum(1 for c in cands if c.get("err") == "timeout"),
            "skipped": sum(1 for c in cands if c.get("err") == "skipped"),
            "split_rows": sum(1 for r in rs if (r.get("n_parts") or 0) > 1),
            "too_big_rows": sum(1 for r in rs if r.get("too_big")),
            "max_prompt_chars": max(sizes) if sizes else None,
            "over_window_calls": sum(1 for n in sizes if n > JUDGE_WINDOW_CHARS),
        }
    return out


def status(path: Path | None = None, limit: int = 2000) -> dict:
    """THE READER: summarise the paired picks and evaluate D-0608's defeater. Read-only, fail-open to {"rows": 0}.
    keys: rows, scored_rows, agree_rate (of scored rows), unique_top_rate, agree_when_unique, score_hist (every
    candidate score 0/1/2), flat_rows (rows where every candidate scored the same: the check chose nothing),
    err_rate, defeater: "same_pick" | "near_constant" | "insufficient_rows" | "clear"."""
    try:
        p = path or _SHADOW
        if not p.exists():
            return {"rows": 0}
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()][-limit:]
        if not rows:
            return {"rows": 0}
        scored = [r for r in rows if r.get("would_pick_i") is not None]
        agree = [r for r in scored if r.get("agree")]
        uniq = [r for r in scored if r.get("unique_top")]
        hist = {0: 0, 1: 0, 2: 0}
        flat = 0
        n_cand_scored = 0
        for r in scored:
            sc = [c.get("score") for c in (r.get("candidates") or []) if isinstance(c.get("score"), int)]
            for s in sc:
                hist[s] = hist.get(s, 0) + 1
                n_cand_scored += 1
            if len(sc) > 1 and len(set(sc)) == 1:
                flat += 1
        n_cands = sum(len(r.get("candidates") or []) for r in rows)
        n_err = sum(1 for r in rows for c in (r.get("candidates") or []) if c.get("err"))
        out = {
            "rows": len(rows), "scored_rows": len(scored),
            "agree_rate": round(len(agree) / len(scored), 3) if scored else None,
            "unique_top_rate": round(len(uniq) / len(scored), 3) if scored else None,
            "agree_when_unique": round(sum(1 for r in uniq if r.get("agree")) / len(uniq), 3) if uniq else None,
            "score_hist": hist,
            "flat_rows": flat, "flat_rate": round(flat / len(scored), 3) if scored else None,
            "err_rate": round(n_err / n_cands, 3) if n_cands else None,
            "formats": by_format(rows),
            "first_ts": rows[0].get("ts"), "last_ts": rows[-1].get("ts"),
        }
        if len(scored) < DEFEATER_MIN_ROWS:
            out["defeater"] = "insufficient_rows"
        elif out["agree_rate"] is not None and out["agree_rate"] > DEFEATER_SAME_PICK:
            out["defeater"] = "same_pick"
        elif (out["flat_rate"] is not None and out["flat_rate"] > 0.85) or \
                (n_cand_scored and max(hist.values()) / n_cand_scored > 0.9):
            out["defeater"] = "near_constant"     # D-0608: its scores carry no information
        else:
            out["defeater"] = "clear"
        return out
    except Exception:
        return {"rows": 0}
