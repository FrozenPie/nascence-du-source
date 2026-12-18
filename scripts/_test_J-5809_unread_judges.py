"""J-5809: a switched-off judge calls no model and saves its whole input; switched on again it behaves as before.
No model or network calls; every store is temp-pathed."""
import asyncio, json, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import flow_switch, unread_judges, voice_fidelity as vf, goal_change as gc, goal_conflict as gcf  # noqa: E402
from core import curiosity_worth as cw, profile  # noqa: E402
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402  (after core, so its path entry cannot take over the import)

_LAB = lab_env.isolate(db="empty", allow_contention=True)  # no model calls
_LAB.__enter__()

TMP = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = TMP / "flow_switches.json"
unread_judges.PENDING = TMP / "pending.jsonl"
profile.guard_path = lambda p, *a, **k: Path(p)
fails = []


def check(ok, name):
    print(("ok   " if ok else "FAIL ") + name)
    ok or fails.append(name)


def switches(on):
    flow_switch._SWITCH_F.write_text(json.dumps({k: on for k in (
        "judge_off_what_changed", "judge_off_goal_conflict", "judge_off_voice_fidelity", "judge_off_curiosity_worth",
        "obs_worth", "whole_text")}), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None)


def rows():
    p = unread_judges.PENDING
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


async def boom(*a, **k):
    raise AssertionError("a model was called")


switches(True)
long = "word " * 2000
vf.LEDGER = TMP / "vf.jsonl"
vf._ask = boom
vf.schedule(synthesis=long, reply=long + "END", raw_input="hi", input_type="human", cycle_id="c1")
r = rows()[-1]
check(r["judge"] == "voice_fidelity" and r["meta"]["reply"].endswith("END") and long.strip() in r["user"], "voice saved whole")
check(not vf.LEDGER.exists(), "voice judge not run")

gc._ask_fn = boom
queued = gc.record_later([{"id": "g1", "kind": "stand", "first": "a", "end": long, "note": ""},
                          {"id": "g2", "kind": "stand", "first": "same", "end": "same", "note": ""}])
r = rows()[-1]
check(not queued and r["judge"] == "what_changed" and long in r["user"] and len(r["systems"]) == 3, "what-changed saved whole")
check(sum(x["judge"] == "what_changed" for x in rows()) == 1, "identical wording not saved")

from core import goal_offer  # noqa: E402
goal_offer._register = lambda: {"goals": [
    {"id": i, "kind": gcf.PAIR_KINDS[0] if isinstance(gcf.PAIR_KINDS, (tuple, list)) else next(iter(gcf.PAIR_KINDS)),
     "state": "held", "text": f"I will do {i} " + long} for i in ("a", "b")]}
gcf.log_path = lambda: TMP / "conflict.jsonl"
gcf.cache_path = lambda: TMP / "pairs.json"
gcf.resource_conflicts = lambda *a: []
gcf._judge = boom
asyncio.run(gcf.sweep(time.time()))
asyncio.run(gcf.sweep(time.time()))
got = [x for x in rows() if x["judge"] == "goal_conflict"]
check(len(got) == 1 and got[0]["user"].count(long.strip()) == 2, "conflict pair saved once, whole")


async def yes(system, user):
    return {"verdict": False, "how": "stub"}


switches(False)
gcf._judge = yes
out = asyncio.run(gcf.sweep(time.time()))
check(bool(out and out["asked"]), "conflict judge asks the saved pair when switched back on")

switches(True)
from core import frontier, curiosity_progress  # noqa: E402
cw._LOG, cw._SCORES = TMP / "cw.jsonl", TMP / "scores.json"
frontier._load_ro = lambda: {}
frontier.pursuit_candidates = lambda *a: [{"q": long + "?", "source": "study", "born": 1}]
out = asyncio.run(cw.shadow_pass(boom, []))
r = rows()[-1]
check(out.get("saved") == 1 and r["judge"] == "curiosity_worth" and long in r["user"], "curiosity worth saved whole")

sys.path.insert(0, str(ROOT / "scripts"))
import unread_judge_queue as q  # noqa: E402
unread_judges.PENDING.replace(TMP / "pending.jsonl")
check(len(q.awaiting(TMP)) == 4, "queue lists four items")
_LAB.__exit__(None, None, None)
print("FAILED" if fails else "PASS")
sys.exit(1 if fails else 0)
