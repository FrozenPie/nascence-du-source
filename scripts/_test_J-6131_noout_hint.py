"""J-6131 (F-7120): a no-output skip row carries the tick row's `hint` dict and `tick_ts` (== hint_consumed ts).

HERMETIC: core.lane2's data paths point at a temp dir; generator, percepts and telemetry are stubs.
Run from the worktree: python scripts/_test_J-6131_noout_hint.py
"""
import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import lane2  # noqa: E402
from core import night as _night  # noqa: E402
from core import second_look  # noqa: E402
from core import telemetry  # noqa: E402

assert Path(lane2.__file__).resolve().is_relative_to(ROOT), lane2.__file__
TMP = Path(tempfile.mkdtemp(prefix="j6131_"))
lane2._DATA = TMP
lane2._LOG = TMP / "lane2_shadow.jsonl"
lane2._STATE = TMP / "lane2_store.json"
lane2._HINTS = TMP / "lane2_hints.json"
lane2._LOG_WONDER = TMP / "lane2_would_ask.jsonl"
telemetry.log_llm_call = lambda *a, **k: None
second_look.record_after_prediction = lambda p: None
_night.asleep = lambda: False

kind = next(iter(lane2.HINT_KINDS))
topic, (src, ref) = next(iter(lane2.HINT_TOPICS.items()))
PERCEPTS = {"available": ["world"], "missing": [], "run": 2, "world": {"place": "study"}, "world_fields": []}
PERCEPTS["world_fields" if src == "world_fields" else "available"] = [ref[0] if src == "world_fields" else ref]
if not PERCEPTS["available"]:
    PERCEPTS["available"] = ["world"]
lane2.gather_percepts = lambda: dict(PERCEPTS)
lane2.read_weather = lambda: {"valence": None, "arousal": None, "unresolved": None}
lane2.percept_lines = lambda p: "PERCEPTS - observed text"


async def _empty(payload):
    return ({}, 1.0, "empty")


lane2._ask = _empty


def rows():
    return [json.loads(x) for x in lane2._LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def noout():
    asyncio.run(lane2.tick())
    return [r for r in rows() if r.get("skip") == "no-output"][-1]


lane2._save_hints({"queue": [{"tag": "t1", "kind": kind, "topic": topic, "pushed_ts": time.time() - 30}],
                   "push_log": []})
r = noout()
used = [x for x in rows() if x["kind"] == "hint_consumed"]
assert len(used) == 1, rows()
assert r["tick_ts"] == used[0]["ts"], (r, used)
h = r["hint"]
assert (h["tag"], h["kind"], h["topic"]) == ("t1", kind, topic) and 29 <= h["age_s"] <= 40, h
r = noout()
assert "hint" in r and r["hint"] is None and isinstance(r["tick_ts"], float), r
print("OK J-6131")
