"""J-5820: one judge answering pauses the new-self probation. J-5818: deep memory comes back labelled.
No model or network calls; every write is redirected (lab_env + stubs)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import provisional_identity as pi, scholar, model_client  # core BEFORE lab_env
from nodes.idle_thought.seed_part_deep_memory import seed_part_deep_memory

sys.path.append(r"C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


with isolate(also=[(pi, ["_PROV"])]):
    events, reverts = [], []
    pi._log = events.append
    pi._revert = lambda *a, **k: reverts.append(k)
    pi.delta_free_energy = lambda rec, now: {}
    pi.evidence_ready = lambda now=None: False
    for verdict in (True, False):
        # extensions already exhausted and a very old absence stamp: the two ways the old code reverted
        pi._atomic_write_prov({"theme": "t", "expires_ts": 1.0, "extends": pi.MAX_EXTENDS, "judge_wait_since": 1.0})
        d = pi.evaluate(now=10_000_000.0, integration={"integrated": False, "confidence": 0.0,
                                                       "agreed_verdict": "single_leg",
                                                       "judge1": {"integrated": verdict}})
        rec = pi.current()
        check(f"single leg {verdict} pauses", d["decision"] == "extend" and d["why"] == "single_judge_paused"
              and not reverts and rec["expires_ts"] == 10_000_000.0 + pi.PAUSE_RECHECK_S
              and rec["extends"] == pi.MAX_EXTENDS and "judge_wait_since" not in rec)
    pi._atomic_write_prov({"theme": "t", "expires_ts": 1.0})
    d = pi.evaluate(now=10_000_000.0, integration={"integrated": False, "confidence": 0.9,
                                                   "agreed_verdict": "not_integrated"})
    check("two judges saying no still reverts", d["decision"] == "revert" and len(reverts) == 1)


async def _fake(*a, **k):
    return "The tide is raised mainly by the Moon's pull, with a smaller share from the Sun."


model_client.call_node = _fake
got = asyncio.run(scholar.Scholar().consult("What raises the tide?"))
check("consult is labelled", got.startswith(scholar.DEEP_MEMORY_LABEL))
check("label added once", scholar.labelled(got) == got)
check("idle seed is labelled", seed_part_deep_memory("An answer.").count(scholar.DEEP_MEMORY_LABEL) == 1)
check("prompt is first person", "You " not in scholar._LIBRARY_PROMPT and "library" not in scholar._LIBRARY_PROMPT)

print("FAILED: %s" % FAILS if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
