"""D-1432/D-1433/D-1434 (J-5890 gates): six switched-off judges call no model and save their whole input; switched off
again (switch false) each judge runs as before. No model or network calls; every store is temp-pathed."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import flow_switch, unread_judges, profile, judge_panel, model_client  # noqa: E402
from core import self_interrogation as si, closure_gate as cg, lane2, evidence_recall as ev, frontier  # noqa: E402
from nodes import subconscious_node as sub  # noqa: E402
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402  (after core, so its path entry cannot take over the import)

_LAB = lab_env.isolate(db="empty", allow_contention=True)
_LAB.__enter__()

TMP = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = TMP / "flow_switches.json"
unread_judges.PENDING = TMP / "pending.jsonl"
profile.guard_path = lambda p, *a, **k: Path(p)
# J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
import importlib as _il
for _mn, _an in (("core.coupling_rides", "_LOG"), ("core.memory_edges", "_CO_LEDGER"), ("core.memory_service", "_SHADOW_LOG"), ("core.opponent_process", "_STATE"), ("core.opponent_process", "_LOG"), ("core.spring_ledger", "_STATE"), ("core.spring_ledger", "_LOG")):
    _mo = _il.import_module(_mn)
    setattr(_mo, _an, type(getattr(_mo, _an))(TMP / Path(str(getattr(_mo, _an))).name))
fails = []
NAMES = ("self_interrogation", "active_imagination", "closure_gate", "lane2_metaphor", "lane2_coherence", "evidence")


def check(ok, name):
    print(("ok   " if ok else "FAIL ") + name)
    ok or fails.append(name)


def switches(on):
    d = {"judge_off_" + n: on for n in NAMES}
    d.update(obs_evidence=True, whole_text=True)
    flow_switch._SWITCH_F.write_text(json.dumps(d), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None)


def rows(judge=None):
    p = unread_judges.PENDING
    r = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
    return [x for x in r if judge is None or x["judge"] == judge]


calls = []


async def boom(*a, **k):
    raise AssertionError("a model was called")


async def panel_yes(system, user, key, **k):
    calls.append(key)
    return {"verdict": True, "how": "agree", "v1": True, "v2": True, "why": "stub"}


long = "word " * 2000

# ---- switch ON: zero model calls, whole input saved
switches(True)
judge_panel.rule_detail = boom
model_client.call_node_json = boom

si._DATA, si._STATE, si._LOG = TMP, TMP / "si_state.json", TMP / "si_log.jsonl"
thought = "I keep returning to the same window. " + long
res = asyncio.run(si.interrogate(thought, train_origin="origin " + long, cycle_id="cyc12345", _sample=lambda: 0.0))
r = rows("self_interrogation")
check(res is None and len(r) == 1 and long.strip() in r[0]["user"] and r[0]["meta"]["thought"] == thought.strip()
      and set(r[0]["systems"]) == {"reflection", "about", "genuine"}, "self-interrogation saved whole, no model")

sub_self = object()
asyncio.run(sub.SubconsciousNode._judge_active_imagination_novelty(sub_self, "seed " + long, "tension", "entry " + long, 0.5))
r = rows("active_imagination")
check(len(r) == 1 and r[0]["user"].count(long.strip()) == 2, "active imagination saved whole, no model")

frontier.get = lambda q: {"q": "What is the light?", "finding": "Finding. " + long, "finding_title": "T", "finding_ts": 1.0,
                          "status": "open"}
frontier.finding_from_lookup = lambda e: True
frontier.resolve = lambda qid, how="line": True
cg._write = lambda row: None
cg._judge = boom
cg.mode = lambda: "enforce"
out = asyncio.run(cg.settle_yes("q1234567", {}))
r = rows("closure_gate")
check(len(r) == 1 and long.strip() in r[0]["user"] and out["resolved"] and out["mode"] == "observer"
      and out["verdict"] == "unavailable", "closure gate saved whole, his yes closes, no model")

o = {"notice": "The room is quiet. " + long, "uncertain": "u", "expect_next": "e"}
res = asyncio.run(lane2._judge_metaphor(o))
r = rows("lane2_metaphor")
check(res["how"] == "judge_off" and len(r) == 1 and long.strip() in r[0]["user"] and r[0]["meta"]["notice"] == o["notice"],
      "lane2 metaphor saved whole, no model")
store = {"factual": [{"notice": "The fire is lit.", "place": "study", "standpoint": "desk"}]}
res = asyncio.run(lane2._coherence_check(o, store, {"world": {"place": "study"}, "standpoint": "desk"}))
r = rows("lane2_coherence")
check(res["how"] == "judge_off" and len(r) == 1 and long.strip() in r[0]["user"], "lane2 coherence saved whole, no model")

now = 1.0e9
ev._candidates = lambda q, *a, **k: [{"fragment_id": f"f{i}", "origin": "journal", "sim": 0.5, "timestamp": now,
                                      "content": f"episode {i} " + long} for i in range(3)]
ev._LOG = TMP / "ev_log.jsonl"
res = asyncio.run(ev.gather("Does the light change at dusk in the study?"))
r = rows("evidence")
check(len(r) == 3 and all(long.strip() in x["user"] for x in r) and res["outcome"] == "found" and len(res["episodes"]) == 3,
      "evidence saved whole per episode, shortlist returned, no model")

# ---- switch OFF (judges run as before)
switches(False)
n_before = len(rows())
judge_panel.rule_detail = panel_yes


async def gen(chain, system, user, **k):
    calls.append("generate")
    return {"reflection": "I do not know why this window draws me back; I never looked at what I assumed."}


model_client.call_node_json = gen
si._STATE.unlink(missing_ok=True)
rec = asyncio.run(si.interrogate(thought, cycle_id="cyc12345", _sample=lambda: 0.0))
check(rec is not None and rec["genuine"] is True and "generate" in calls and calls[-2:] == ["about", "genuine"], "self-interrogation runs when switch false")
import core.shadow_log as _sl  # noqa: E402
_sl.append = lambda *a, **k: None
asyncio.run(sub.SubconsciousNode._judge_active_imagination_novelty(sub_self, "s", "tension", "e", 0.5))
check("genuine" in calls[3:], "active imagination judge runs when switch false")
cg._judge = lambda s, u: panel_yes(s, u, "answers")
o_cg = asyncio.run(cg.settle_yes("q1234567", {}))
check("answers" in calls and o_cg["verdict"] == "yes", "closure gate asks the judge when switch false")
res = asyncio.run(lane2._judge_metaphor(o))
check("metaphor" in calls and res["verdict"] == "metaphor", "lane2 metaphor runs when switch false")
res = asyncio.run(lane2._coherence_check(o, store, {}))
check("coherent" in calls and res["verdict"] == "coherent", "lane2 coherence runs when switch false")
import core.observer_sink as _os  # noqa: E402
_os.observe = lambda *a, **k: None
res = asyncio.run(ev.gather("Does the light change at dusk in the study?"))
check(calls.count("bears") == 3, "evidence panel runs when switch false")
check(len(rows()) == n_before, "nothing saved while switches are false")

# ---- fail-open: a broken flow switch reader leaves every judge running
flow_switch.on = lambda name: (_ for _ in ()).throw(RuntimeError("boom"))
check(unread_judges.off("evidence") is False, "switch read error -> judge runs")

_LAB.__exit__(None, None, None)
print("FAILED" if fails else "PASS")
sys.exit(1 if fails else 0)
