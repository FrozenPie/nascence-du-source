"""J-4642: the live train fork is record only, off by default, gated, whole-text. Fakes only; temp paths; no model."""
import os as _os
_os.environ["NASCENCE_JUDGE1_ENGINE"] = "12b"   # J-5940: written against the :11439 hub (the revert seat)
import ast
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import flow_switch, judge_panel, profile, stream_topic_habituation as sth   # noqa: E402
from nodes.idle_thought import after_thought_train_fork_shadow as fk                  # noqa: E402

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


# prompts and user texts equal the lab's (the lab file is parsed, never imported)
tree = ast.parse((ROOT / "scripts" / "train_state_invitro.py").read_text(encoding="utf-8"))
lab = {}
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        try:
            lab[node.targets[0].id] = ast.literal_eval(node.value)
        except Exception:
            pass
check("prove prompt equals lab", fk._PROVE_SYSTEM == lab["_PROVE_SYSTEM"])
check("disprove prompt equals lab", fk._DISPROVE_SYSTEM == lab["_DISPROVE_SYSTEM"])
check("scope prompt equals lab", fk._SCOPE_SYSTEM == lab["_SCOPE_SYSTEM"])
check("seat prompt equals lab", fk._SEAT_SYSTEM == lab["_SCOPE_SYSTEM"][:-len(lab["_SCOPE_TAIL_BOOL_FIRST"])]
      + lab["_SHADOW_TIEBREAK_TAIL_POLARITY"])
check("seat and url equal lab", (fk.SCOPE_TIEBREAK_SEAT, fk.SEAT_URL)
      == (lab["SCOPE_TIEBREAK_SEAT"], lab["CANDIDATE_TIEBREAK_URL"]))

tmp = Path(tempfile.mkdtemp(prefix="J-4642_"))
fk._LOG_F = tmp / "fork.jsonl"
sth._LOG = tmp / "hab.jsonl"
profile.guard_path = lambda p: p
sth._LOG.write_text("\n".join(json.dumps(r) for r in (
    {"train_id": "t_fresh", "anchors": {"morepork_call": {}}, "would_suppress_any": False},
    {"train_id": "t_stale", "anchors": {"morepork_call": {}}, "would_suppress_any": True})) + "\n", encoding="utf-8")

LONG = "a whole thought " * 200
calls, answers, seen = [], [], []


async def fake_prove(urls, system, user, **kw):
    calls.append(user)
    return {"support": [LONG + str(i) for i in range(4)]}


async def fake_rule(system, user, key, context="", **kw):
    seen.append((key, user))
    return answers.pop(0)


async def fake_seat(user):
    return True, "the narrower claim", None


judge_panel.rule_detail = fake_rule
fk._ask_seat = fake_seat


def rows():
    return [json.loads(l) for l in fk._LOG_F.read_text(encoding="utf-8").splitlines()] if fk._LOG_F.exists() else []


async def run(tid):
    t = fk.after_thought_train_fork_shadow(tid, LONG, [LONG], "thought", call_node_json=fake_prove)
    if t:
        await t
    return t


async def main():
    flow_switch.on = lambda n: False
    await run("t_fresh")
    check("switch off: no call, no file", not calls and not fk._LOG_F.exists())
    flow_switch.on = lambda n: n == fk.SWITCH
    await run("t_none")
    await run("t_stale")
    check("gate: no model call without a fresh anchor", not calls and [r["gate"] for r in rows()] ==
          ["no_anchor", "habituated"])
    answers[:] = [{"verdict": True, "how": "agreed", "why": "w"}, {"verdict": False, "how": "tiebreak", "why": "g"}]
    await run("t_fresh")
    r = rows()[-1]
    check("gemma seat decides the split", r["status"] == "held_within_scope" and r["granite_verdict"] is False
          and r["seat"] == "gemma4:12b" and r["forked"] and r["record_only"])
    check("text whole in prompts", LONG in calls[0] and calls[0].count(LONG) == 2
          and all(LONG + str(i) in seen[0][1] for i in range(4)))
    answers[:] = [{"verdict": True, "how": "tiebreak", "why": "w"}]
    await run("t_fresh")
    check("first-call tiebreak is UNDETERMINED", rows()[-1]["status"] == "UNDETERMINED")
    answers[:] = []                                       # the judge raises
    await run("t_fresh")
    check("a judge fault never raises and frees the slot", fk._state["busy"] is False)


asyncio.run(main())
print("ALL OK" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
