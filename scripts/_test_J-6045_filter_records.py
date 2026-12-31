"""J-6045 (F-7021): the two ingress filters and the Lane 2 broke guard leave a record of what they did.

HERMETIC: temp data paths, stub generator / judges, no hub contacted, no model loaded.
Run from the worktree: python scripts/_test_J-6045_filter_records.py   (exit 0 = every check passed)
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
import tempfile
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402  (core BEFORE anything that touches lab_env)
from core import ingress_boilerplate as ib, judge_panel as jp, lane2, night  # noqa: E402
from core import lane2_break_habituation as hab, telemetry  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__

fails = 0


def check(name, cond):
    global fails
    print(("PASS" if cond else "FAIL"), "-", name)
    fails += 0 if cond else 1


class Grab(logging.Handler):
    def __init__(self):
        super().__init__(logging.INFO)
        self.lines: list[str] = []

    def emit(self, record):
        self.lines.append(record.getMessage())


def grab(name):
    h = Grab()
    log = logging.getLogger(name)
    log.addHandler(h)
    log.setLevel(logging.INFO)
    return h


TMP = Path(tempfile.mkdtemp(prefix="J-6045_"))

# ── reading filter ────────────────────────────────────────────────────────────────────────────────────────
g = grab("nascence.ingress")
boiler = "End of the Project Gutenberg etext of this book."
prose = "The river ran low under the bridge all summer and nobody spoke of it."
os.environ.pop("NASCENCE_INGRESS_READING_BOILERPLATE", None)
check("flag off: admits, logs nothing", ib.admit_reading_piece(boiler) and not g.lines)
os.environ["NASCENCE_INGRESS_READING_BOILERPLATE"] = "1"
check("flag on: prose admitted, nothing logged", ib.admit_reading_piece(prose) and not g.lines)
check("flag on: boilerplate rejected with one line naming reason and text",
      ib.admit_reading_piece(boiler) is False and len(g.lines) == 1 and "gutenberg" in g.lines[0] and boiler in g.lines[0])
g.lines.clear()
r = ib.first_admitted([{"content": boiler}, {"content": prose}])
check("first_admitted: same choice as before, the skipped row is logged", r["content"] == prose and len(g.lines) == 1)

# ── dream filter ──────────────────────────────────────────────────────────────────────────────────────────
g = grab("nascence.night")
night._DATA = TMP
night._RECENT = TMP / "recent_dreams.json"
os.environ["NASCENCE_INGRESS_DREAM_JSON"] = "1"
night.remember_dream("I walk along a shore.", "")
check("a dream that is kept logs no drop", night._RECENT.exists() and not any("not kept" in x for x in g.lines))
before = night._RECENT.read_bytes()
night.remember_dream('{"scene": "shore"}', "")
check("a JSON arc is still not kept, and one line says so",
      night._RECENT.read_bytes() == before and sum("not kept" in x for x in g.lines) == 1)

# ── lane2 broke guard ─────────────────────────────────────────────────────────────────────────────────────
lane2._DATA = TMP
lane2._LOG = TMP / "lane2_shadow.jsonl"
lane2._STATE = TMP / "lane2_store.json"
lane2._HINTS = TMP / "lane2_hints.json"
lane2._LOG_WONDER = TMP / "lane2_would_ask.jsonl"
telemetry.log_llm_call = lambda *a, **k: None
hab.phase1_metric_sheet = lambda: None
cr = types.ModuleType("core.coupling_rides")
cr.publish_witness = lambda rec, store: None
cr.CUP_TTL_S = 1800.0
sys.modules["core.coupling_rides"] = core.coupling_rides = cr
SCRIPT: list = []


async def rule_detail(system, user, key, context="", tiebreak_url=None, **kw):
    return SCRIPT.pop(0)


jp.rule_detail = rule_detail
lane2.percept_lines = lambda p: "PERCEPTS - observed text"
PERCEPTS = {"available": ["world"], "missing": [], "run": 2, "world": {"place": "study", "standpoint": "at_the_desk"},
            "standpoint": "at_the_desk", "world_fields": ["place", "standpoint"]}
lane2.gather_percepts = lambda: dict(PERCEPTS)
lane2.read_weather = lambda: {"valence": None, "arousal": None, "unresolved": None}
MODE = {"empty": False}


async def ask(payload):
    if MODE["empty"]:
        return ({}, 1.0, "empty")
    return ({"notice": "I hear waves.", "uncertain": "how long.", "expect_next": "In about 6 minutes, a warbler.",
             "horizon": "next"}, 1.0, None)


async def coh(out, store, percepts=None):
    return {"verdict": "coherent", "how": None}


async def skip_judge(*a):
    return {"verdict": "not_sampled", "how": None}


lane2._ask, lane2._coherence_check, lane2._judge_metaphor, lane2._judge_notice = ask, coh, skip_judge, skip_judge
night.asleep = lambda: False


def tick(why):
    lane2._save_store({"factual": [], "prediction": [{
        "ts": time.time() - 300, "expect": "the lamp stays on", "horizon": "next", "due_ts": time.time() - 150,
        "standpoint": "at_the_desk", "place": "study", "verdict": None}]})
    SCRIPT[:] = [{"verdict": False, "how": "agreed", "why": "no"}, {"verdict": True, "how": "agreed", "why": why}]
    asyncio.run(lane2.tick())
    pred = next(p for p in lane2._load_store()["prediction"] if p["expect"] == "the lamp stays on")
    rows = [json.loads(x) for x in open(lane2._LOG, encoding="utf-8") if x.strip()]
    return pred, rows


p, rows = tick("the lamp is already on")
row = [r for r in rows if r.get("kind") == "tick"][-1]
check("guarded broke: prediction keeps verdict unsettled + broke_guard",
      p["verdict"] == "unsettled" and p.get("broke_guard") == "why_says_present")
check("guarded broke: tick row carries prior_broke_guard", row.get("prior_broke_guard") == "why_says_present")
p, rows = tick("the lamp is dark")
row = [r for r in rows if r.get("kind") == "tick"][-1]
check("unguarded broke: no new key on prediction or row",
      p["verdict"] == "broke" and "broke_guard" not in p and "prior_broke_guard" not in row)
MODE["empty"] = True
p, rows = tick("the lamp is already on")
row = [r for r in rows if r.get("skip") == "no-output"][-1]
check("no-output tick: skip row and prediction carry it",
      row.get("prior_broke_guard") == "why_says_present" and p.get("broke_guard") == "why_says_present")

print("ALL CHECKS PASSED" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
