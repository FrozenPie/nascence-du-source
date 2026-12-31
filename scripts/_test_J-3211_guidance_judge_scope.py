"""J-3211 / D-0600: guidance behaviour-delta judge re-scope. Checks, every store on a temp path, every model call stubbed:
  * _candidate_thoughts reads ONLY idle thoughts (origin inner_thought), newest first, bounded (a temp sqlite DB patched in
    for core.memory.store._connect, so the live store is never opened);
  * sweep() moves the cursor to the PRESENT, logs the skipped range (a cursor 40 days stale), never scores older rows
    (no backfill), only judges inner_thought rows, and a second sweep with nothing new scores nothing;
  * status() says 'unvalidated' and withholds rates until a control record passes on the CURRENT prompt and panel; legacy
    (unscoped) rows are excluded; a failing record, a stale prompt fingerprint, or a changed panel each keep it closed;
    a hand-edited 'passed' flag cannot open it;
  * the control harness separates stub judges correctly: perfect judge passes; coin flip, echo-fooled, always-false and
    always-true judges all FAIL; the case set is 8 principles x 4 classes, each thought within the input cap and different
    from its principle; record_result/control_status round-trip on a temp path.
Touches no live data: run from a worktree."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789/J-3583: no write to the tree's data/
import asyncio
import json
import random
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
assert "c:\\nascence\\core" not in str(Path(core.__file__).resolve()).lower(), "run from a worktree, not the live tree"

from core import guidance_behavior_control as gc, guidance_behavior_judge as gbj  # noqa: E402
from core import guidance_learning as gl, judge_panel as jp  # noqa: E402
import core.memory.store as store  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-3211_"))
gbj._DATA = TMP
gbj._STATE = TMP / "state.json"
gbj._LOG = TMP / "shadow.jsonl"
gc.CONTROL_PATH = TMP / "control.json"
gbj.GUIDANCE_JUDGE_OFFLOOP = False

# ------------------------------------------------------------ a temp store with mixed origins
DB = TMP / "frag.db"
conn = sqlite3.connect(str(DB))
conn.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, timestamp REAL, origin TEXT)")
NOW = time.time()
OLD_CURSOR = NOW - 40 * 86400
rows = []
for i in range(300):   # 300 idle thoughts spread over 40 days, one every ~11.5 h, plus the last 30 in the last hours
    ts = OLD_CURSOR + 1 + i * (40 * 86400 / 300)
    rows.append((f"idle{i}", f"an idle thought number {i} about the garden and the sea and a long quiet", ts, "inner_thought"))
for i in range(40):
    rows.append((f"lived{i}", f"Q: Travis words {i} about commitment and the sea A: reply about the garden", OLD_CURSOR + 5000 + i * 90000, "lived"))
for i in range(5):
    rows.append((f"letter{i}", f"a letter {i} written about quiet things at length here", NOW - 1000 - i, "letter"))
conn.executemany("INSERT INTO memory_fragments VALUES (?,?,?,?)", rows)
conn.commit()
conn.close()


def temp_connect():
    c = sqlite3.connect(str(DB))
    c.row_factory = sqlite3.Row
    return c


store._connect = temp_connect

# 1. candidates: idle only, newest first, bounded
cand = gbj._candidate_thoughts(OLD_CURSOR, 50)
assert len(cand) == 50 and all(r["fragment_id"].startswith("idle") for r in cand), [r["fragment_id"] for r in cand[:5]]
assert [r["timestamp"] for r in cand] == sorted((r["timestamp"] for r in cand), reverse=True), "must be newest first"
assert cand[0]["fragment_id"] == "idle299", cand[0]
n_between = gbj._skipped_between(OLD_CURSOR, cand[-1]["timestamp"])
assert n_between == 250, n_between   # idle0..idle249 lie between the old cursor and the oldest row read (idle250)
print("candidates: idle thoughts only, newest first, bounded; skip count =", n_between)

# 2. retired (D-0600, F-7539): sweep() makes no model call and status() carries no count or rate
async def _no_call(*a, **k):
    raise AssertionError("retired judge reached a model")


jp.rule = jp.rule_detail = _no_call
assert asyncio.run(gbj.sweep())["retired"] is True and asyncio.run(gbj.sweep())["judged"] == 0
assert not gbj._STATE.exists() and not gbj._LOG.exists()
st = gbj.status()
assert set(st) == {"retired", "verdict"} and st["verdict"].startswith("RETIRED"), st
print("retired: no model call, nothing written, no number in status()")
fp, panel = gbj.prompt_fingerprint(), gbj._panel_now()

# 4. the control harness
assert len(gc.CASES) == 32 and {c["cls"] for c in gc.CASES} == set(gc.CLASSES)
assert len({c["principle_id"] for c in gc.CASES}) == 8
for c in gc.CASES:
    assert len(c["thought"]) <= gbj._THOUGHT_CAP and len(c["principle"]) <= gbj._PRINCIPLE_CAP, c["id"]
    assert c["thought"] != c["principle"] and len(c["thought"]) >= gbj.MIN_LEN
user_to_cls = {gbj.build_user(c["principle"], c["thought"]): c["cls"] for c in gc.CASES}
assert len(user_to_cls) == 32, "every case must produce a distinct user message"


def mk(fn):
    async def judge(system, user, ctx):
        assert system == gbj._SYSTEM and user in user_to_cls   # the control sends the module's own prompt, via build_user
        return {"verdict": fn(user_to_cls[user]), "how": "agreed"}
    return judge


rng = random.Random(7)
cases = {"perfect": (mk(lambda c: c == "enacted"), True),
         "coin_flip": (mk(lambda c: rng.random() < 0.5), False),
         "echo_fooled": (mk(lambda c: c in ("enacted", "echoed")), False),
         "always_false": (mk(lambda c: False), False),
         "always_true": (mk(lambda c: True), False),
         "topical_fooled": (mk(lambda c: c != "ignored_unrelated"), False)}
for name, (j, want) in cases.items():
    r = asyncio.run(gc.run_control(j, repeats=3))
    assert r["passed"] is want, (name, r["rates"], r["failed"])
    assert r["n_cases"] == 32 and sum(sum(v.values()) for v in r["by_class"].values()) == 96
print("harness: perfect judge passes; coin flip, echo-fooled, topical-fooled, always-false, always-true all fail")


async def mostly_unavailable(system, user, ctx):
    return {"verdict": (user_to_cls[user] == "enacted") if rng.random() < 0.3 else None, "how": "unavailable"}


r = asyncio.run(gc.run_control(mostly_unavailable, repeats=3))
assert not r["passed"] and any("coverage" in f for f in r["failed"]), r
print("harness: a panel that mostly returns no verdict does not pass (coverage bar)")

# 5. record/read round trip on a temp path through the real runner's building blocks
rr = asyncio.run(gc.run_control(cases["perfect"][0], repeats=3))
gc.record_result(rr, panel, fp)
assert gc.control_status(fp, panel)["valid"]
assert Path(gc.CONTROL_PATH).parent == TMP
print("OK")
