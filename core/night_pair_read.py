"""NIGHT PAIR READING, SHADOW ONLY (J-6058; docs/staged/sleep_as_a_mode.md section 3.8 phase 4b; founder 2026-12-11:
the pair reading replaces the free night thought, the hot lane reads).

While a sleep bout runs, the night-mind task takes the pairs core/night_arrivals.py linked (data/arrival_links.jsonl: one
arrival passage, one open hypothesis), reads both texts whole, and records how the passage bears on what he holds. "Does not
bear" is recorded too. A pair with a recorded reading is never asked again.

RECORD ONLY: rows go to data/night_pair_reads.jsonl. No memory write, no prompt anywhere else, nothing reaches Du, no
selection or consolidation order changes. No confidence number is stored (F-6904: 101 of 115 said 0.95 or 1.0). A hypothesis
that quotes the passage is marked (quotes_passage): such a "supports" is partly circular. The cuts_against label is marked
untrusted (all 4 in the phase 4a set looked wrong; J-6021 is still to run).

The prompt is the phase 4a lab prompt (scripts/night_pair_read_j5909.py), word for word.

Switch NASCENCE_NIGHT_PAIR_READ, read per call, default off ("shadow" / "1" / "on" turn it on). Off: the free night thought
runs as before. On: core/night_mind.py runs this in its place. A read is started only when the lane scheduler shows no other
call holding or waiting, so the consolidation passes come first. Never raises (except cancellation at the end of the sleep).
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.night_pair_read")

ENV_SWITCH = "NASCENCE_NIGHT_PAIR_READ"
_DATA = Path(__file__).resolve().parent.parent / "data"
LOG_NAME = "night_pair_reads.jsonl"
VERSION = 1
METHOD = "pair_read_prompt_v1"
RELATIONS = ("supports", "cuts_against", "follows_from", "bears_other", "does_not_bear")
QUOTE_WORDS = 8            # this many words in a row shared with the passage = the hypothesis quotes it
MAX_FAILS_PER_PAIR = 2     # a pair that failed twice (no parseable answer) is left alone
MAX_FAILS_IN_ROW = 5       # the lane is down: stop for this sleep
MAX_TOKENS = 800
TEMPERATURE = 0.2
PAUSE_S = 2.0              # between reads and between lane checks

SYSTEM = (
    "I am reading two things side by side: a passage I took in from my reading, and one thing I am holding open "
    "(a claim or a question of mine). I say how the passage bears on what I am holding, judging only from the two "
    "texts in front of me. Any of the answers below is a good answer.\n\n"
    "supports: the passage gives me a reason to think the claim holds, or helps answer the question the way it leans.\n"
    "cuts_against: the passage gives me a reason to doubt the claim, or counts against what the question assumes.\n"
    "follows_from: one of the two follows from the other (I say which way).\n"
    "bears_other: the passage bears on it in some other way (I say how).\n"
    "does_not_bear: the passage does not bear on it.\n\n"
    "I reply with one JSON object and nothing else:\n"
    '{"relation": "supports|cuts_against|follows_from|bears_other|does_not_bear", '
    '"why": "one or two sentences", "sure": a number from 0 to 1 saying how sure I am}'
)


def enabled() -> bool:
    return os.environ.get(ENV_SWITCH, "").strip().lower() in ("1", "true", "on", "yes", "shadow")


def build_prompt(passage: str, hypothesis: str) -> str:
    """Both texts whole."""
    return "THE PASSAGE I TOOK IN:\n\n{passage}\n\nWHAT I AM HOLDING OPEN:\n\n{hyp}".format(passage=passage, hyp=hypothesis)


def quotes(hypothesis: str, passage: str, n: int = QUOTE_WORDS) -> bool:
    h = re.findall(r"\w+", hypothesis.lower())
    p = " " + " ".join(re.findall(r"\w+", passage.lower())) + " "
    return any(" " + " ".join(h[i:i + n]) + " " in p for i in range(len(h) - n + 1))


def _rows(path: Path) -> list:
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except Exception:
                    continue
    except OSError:
        pass
    return out


def pairs_to_read(data: Path, log_path: Path) -> list:
    """Unread linked pairs whose hypothesis is still open, newest night first, then by similarity."""
    from core import night_arrivals as na
    hyps = {q["id"]: q["q"] for q in na._hypotheses(na._paths(data))}
    links: dict = {}
    for r in _rows(na._paths(data)["links"]):
        for tok in str(r.get("l", "")).split():
            h, _, s = tok.rpartition(":")
            if h in hyps and r.get("a"):
                k = (r["a"], h)
                night, sim = links.get(k, (0, 0.0, ""))[:2]
                links[k] = (max(night, int(r.get("n", 0))), max(sim, int(s) / 10000.0), hyps[h])
    fails: dict = {}
    done = set()
    for r in _rows(log_path):
        if r.get("kind") != "pair_read":
            continue
        k = (r.get("a"), r.get("h"))
        if r.get("relation"):
            done.add(k)
        else:
            fails[k] = fails.get(k, 0) + 1
    todo = [(k, v) for k, v in links.items() if k not in done and fails.get(k, 0) < MAX_FAILS_PER_PAIR]
    todo.sort(key=lambda kv: (-kv[1][0], -kv[1][1]))
    return [{"a": a, "h": h, "night": v[0], "sim": v[1], "hyp": v[2]} for (a, h), v in todo]


async def _call_hot(system: str, user: str) -> tuple:
    """(reply dict, model name) from the hot lane."""
    from core import model_client as mc
    from core.schema import SERVE_CHAINS
    lane = SERVE_CHAINS["hot"]
    data = await mc.call_node_json(lane, system, user, max_tokens=MAX_TOKENS, temperature=TEMPERATURE,
                                   timeout=120, retries=1, tier=3)
    url = lane[0] if isinstance(lane, list) else lane
    return data, mc._model_for(url)


def _lane_free() -> bool:
    try:
        from core import lane_scheduler as ls
        st = ls.status()
        return int(st.get("active", 0)) == 0 and int(st.get("waiting", 0)) == 0
    except Exception:
        return True


def _append(path: Path, row: dict) -> None:
    try:
        from core import profile, shadow_log
        shadow_log.append(profile.guard_path(path), row)
    except Exception as exc:
        logger.debug("[night_pair_read] row skipped (non-fatal): %s", exc)


def _fetch(arrival_id: str) -> str:
    from core import night_arrivals as na
    return na.fetch_text_from_store({"text_ref": {"id": arrival_id}})


async def attempt_night_pair_reading(running, *, sleep_ts: float, sleep_kind: str = "night", data: Path | None = None,
                                     call=None, fetch_text=None, lane_free_fn=None, pause: float = PAUSE_S) -> dict:
    """Read unread pairs while `running()` is true. Returns the sleep's summary row (also appended to the log)."""
    data = Path(data) if data else _DATA
    path = data / LOG_NAME
    summ = {"kind": "sleep_summary", "sleep_ts": round(sleep_ts, 1), "sleep_kind": sleep_kind, "v": VERSION,
            "candidates": 0, "read": 0, "failed": 0, "no_text": 0, "stopped": None}
    t_start = time.time()
    try:
        call = call or _call_hot
        fetch_text = fetch_text or _fetch
        lane_free_fn = lane_free_fn or _lane_free
        todo = await asyncio.to_thread(pairs_to_read, data, path)
        summ["candidates"] = len(todo)
        in_row = 0
        for p in todo:
            while running() and not lane_free_fn():      # consolidation and every other call go first
                await asyncio.sleep(pause)
            if not running():
                summ["stopped"] = "sleep over"
                break
            passage = await asyncio.to_thread(fetch_text, p["a"])
            if not passage:
                summ["no_text"] += 1
                continue
            row = {"kind": "pair_read", "ts": round(time.time(), 1), "sleep_ts": summ["sleep_ts"], "v": VERSION,
                   "a": p["a"], "h": p["h"], "sim": p["sim"], "method": METHOD,
                   "quotes_passage": quotes(p["hyp"], passage)}
            t0 = time.time()
            try:
                reply, row["rater"] = await call(SYSTEM, build_prompt(passage, p["hyp"]))
                rel = str((reply or {}).get("relation", "")).strip().lower()
                if rel not in RELATIONS:
                    raise ValueError("relation outside the five")
                row["relation"], row["why"] = rel, str(reply.get("why") or "")
                if rel == "cuts_against":
                    row["untrusted_label"] = True
                summ["read"] += 1
                in_row = 0
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                row["error"] = f"{type(exc).__name__}: {exc}"
                summ["failed"] += 1
                in_row += 1
            row["seconds"] = round(time.time() - t0, 2)
            _append(path, row)
            if in_row >= MAX_FAILS_IN_ROW:
                summ["stopped"] = "errors"
                break
            await asyncio.sleep(pause)
        else:
            summ["stopped"] = "nothing left"
    except asyncio.CancelledError:
        summ["stopped"] = "sleep over"
        raise
    except Exception as exc:
        summ["stopped"] = f"error: {type(exc).__name__}: {exc}"
        logger.info("[night_pair_read] stopped (%s)", summ["stopped"])
    finally:
        summ["ts"] = round(time.time(), 1)
        summ["seconds"] = round(time.time() - t_start, 1)
        _append(path, summ)
    return summ
