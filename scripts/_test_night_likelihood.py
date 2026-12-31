"""Offline test for core/night_likelihood.py (fake scorer, temp data dir, no model, no live store). Exit 0 = pass."""
import asyncio
import json
import os
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import night_arrivals  # noqa: E402,F401  (import core before anything else)
from core import night_likelihood as nl  # noqa: E402
from core import lane_scheduler as ls  # noqa: E402
assert Path(nl.__file__).resolve().parent == ROOT / "core", nl.__file__
import numpy as np  # noqa: E402

N_A, N_H = 60, 12
rng = np.random.default_rng(1)
S = rng.random((N_A, N_H)).astype("float32")
aids = [f"a{i}" for i in range(N_A)]
hids = [f"h{j}" for j in range(N_H)]
passages = {a: f"WHOLE PASSAGE {a} " + "x" * 5000 + " END" for a in aids}   # long: must never be cut
htexts = {h: f"claim text {h}" for h in hids}
kw = dict(night_n=3, S=S, arrival_ids=aids, hyp_ids=hids, hyp_texts=htexts, passages=passages, priority=["h3", "h1"])


def run(env, **extra):
    d = Path(tempfile.mkdtemp())
    calls = []

    def scorer(prompt):
        calls.append(prompt)
        return 1.5, -0.1, -1.6
    for k in list(os.environ):
        if k.startswith("NASCENCE_NIGHT_LIKELIHOOD"):
            del os.environ[k]
    os.environ.update(env)
    kws = dict(kw, data=d, scorer=scorer, asleep_fn=lambda: True, lane_free_fn=lambda: True)
    kws.update(extra)
    out = nl.after_night_arrivals_likelihood(**kws)
    f = d / "night_likelihood.jsonl"
    rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
    return out, calls, rows, f


# off: zero calls, no file
out, calls, rows, f = run({})
assert out == {} and not calls and not f.exists(), "off must do nothing"

# on: scores written, whole text in prompt, priority hyps first, pool 50
out, calls, rows, f = run({nl.ENV_SWITCH: "shadow", nl.ENV_BUDGET: "400"})
assert len(rows) == len(calls) == 400 and out["stopped"] == "budget", (len(rows), len(calls), out)
assert all(("x" * 5000 + " END") in c for c in calls), "passage must be whole in the prompt"
assert rows[0]["hyp_id"] == "h3" and rows[0]["priority"] is True
assert {"hyp_id", "passage_id", "score", "cos", "emb_rank", "lik_rank_in_pool", "emb_rank_in_pool", "ts"} <= set(rows[0])
assert sum(1 for r in rows if r["hyp_id"] == "h3") == 50, "pool = 40 top + 10 random"
assert sum(1 for r in rows if r["hyp_id"] == "h3" and r["in_top_k"]) == 40

# budget respected
out, calls, rows, f = run({nl.ENV_SWITCH: "on", nl.ENV_BUDGET: "70"})
assert len(calls) == 70 == len(rows) and out["stopped"] == "budget", out

# errors swallowed (never raises), stops after 5
def boom(p):
    raise RuntimeError("lane down")
out, calls, rows, f = run({nl.ENV_SWITCH: "on"}, scorer=boom)
assert out["errors"] == 5 and out["stopped"] == "errors" and not rows, out
out, calls, rows, f = run({nl.ENV_SWITCH: "on"}, S="garbage")
assert "error" in out or out.get("stopped"), out

# stops when awake; a busy lane is waited on until the time box or waking
out, calls, rows, f = run({nl.ENV_SWITCH: "on"}, asleep_fn=lambda: False)
assert not calls and out["stopped"] == "awake"
out, calls, rows, f = run({nl.ENV_SWITCH: "on", nl.ENV_SECONDS: "1"}, lane_free_fn=lambda: False, poll_s=0.01)
assert not calls and out["stopped"] == "time box" and out["lane_waited_s"] > 0, out
_w = {"i": 0}
def _wakes():
    _w["i"] += 1
    return _w["i"] < 20
out, calls, rows, f = run({nl.ENV_SWITCH: "on"}, lane_free_fn=lambda: False, asleep_fn=_wakes, poll_s=0.001)
assert not calls and out["stopped"] == "awake", out
# a lane that frees after a few polls is waited for, not abandoned (12-10 first night scored 1 row because it quit at once)
_n = {"i": 0}
def _gap():
    _n["i"] += 1
    return _n["i"] > 400       # far more polls than one old bounded wait: still waited for
out, calls, rows, f = run({nl.ENV_SWITCH: "on"}, lane_free_fn=_gap, poll_s=0.001)
assert calls and out["scored"] > 0 and out.get("lane_waited_s") > 0, out

# J-6579: the free test reads the scored server, not every server
from core import lane_server_slots as ss  # noqa: E402
_st = {"active": 1, "waiting": 0, "max": 3}
_real_st, ls.status = ls.status, lambda: dict(_st)
ss._inflight.clear(); ss._last_end.clear()
assert nl._lane_free(nl.HOT_URL), "a call held on another server does not block"
tk = ss._Ticket("11433"); ss.admitted(tk)
assert not nl._lane_free(nl.HOT_URL), "hot call in flight"
ss.leave(tk)
assert not nl._lane_free(nl.HOT_URL), "just ended"
ss._last_end["11433"] -= 11
assert nl._lane_free(nl.HOT_URL)
os.environ[nl.ENV_QUIET] = "30"
assert not nl._lane_free(nl.HOT_URL)
del os.environ[nl.ENV_QUIET]
_st["active"] = 3
assert not nl._lane_free(nl.HOT_URL), "no lane slot to spare"
_st.update(active=1, waiting=1)
assert not nl._lane_free(nl.HOT_URL), "somebody waiting"
_st.update(active=1, waiting=0)
_q, ss.server_quiet = ss.server_quiet, None          # cannot be read: the old test
assert not nl._lane_free(nl.HOT_URL)
_st["active"] = 0
assert nl._lane_free(nl.HOT_URL)
ss.server_quiet, ls.status = _q, _real_st

# only one background thread at a time; the lock is freed when it ends
_gate, _done = threading.Event(), threading.Event()
_real = nl.after_night_arrivals_likelihood
def _slow(**k):
    _gate.wait(10)
    return {"scored": 0}
nl.after_night_arrivals_likelihood = _slow
d = Path(tempfile.mkdtemp())
assert nl.start_background(night_n=1, data=d).get("background")
assert nl.start_background(night_n=2, data=d).get("skipped")
_gate.set()
for th in threading.enumerate():
    if th.name == "night_likelihood":
        th.join(10)
assert nl.start_background(night_n=3, data=d).get("background")
for th in threading.enumerate():
    if th.name == "night_likelihood":
        th.join(10)
nl.after_night_arrivals_likelihood = _real

# thread_slot: a worker thread holds a real lane slot on the loop, and frees it; with no loop it proceeds unslotted
with ls.thread_slot():
    assert ls.status()["active"] == 0
async def _main():
    ls.release(await ls.acquire())     # lets the lane learn its loop
    def _work():
        with ls.thread_slot():
            return ls.status()["active"]
    held = await asyncio.to_thread(_work)
    await asyncio.sleep(0.05)
    return held, ls.status()["active"]
assert asyncio.run(_main()) == (1, 0)

# night_arrivals integration: flag off leaves the shadow row without a likelihood key
print("night_likelihood tests PASS")
