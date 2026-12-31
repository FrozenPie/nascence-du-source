"""J-6464 / D-1622: a split between the two judges pauses the new-self hearing and re-asks; it is not a failed
hearing. No model or network calls; every write is redirected (lab_env + stubs)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import provisional_identity as pi  # core BEFORE lab_env

sys.path.append(r"C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


with isolate(also=[(pi, ["_PROV"])]):
    events, reverts, solid = [], [], []
    pi._log = events.append
    pi._revert = lambda *a, **k: reverts.append(k)
    pi._solidify = lambda *a, **k: solid.append(1) or True
    pi.delta_free_energy = lambda rec, now: {}
    pi.evidence_ready = lambda now=None: False
    split = {"integrated": False, "confidence": 0.0, "agreed_verdict": "split",
             "judge1": {"integrated": False}, "judge2": {"integrated": True}}
    pi._atomic_write_prov({"theme": "t", "expires_ts": 1.0, "extends": pi.MAX_EXTENDS, "judge_wait_since": 1.0})
    now = 10_000_000.0
    for n in (1, 2, 3):
        d = pi.evaluate(now=now, integration=split)
        rec = pi.current()
        check(f"split {n} pauses", d["decision"] == "extend" and d["why"] == "split_judges_paused"
              and not reverts and not solid and rec["split_waits"] == n
              and rec["expires_ts"] == now + pi.PAUSE_RECHECK_S and rec["extends"] == pi.MAX_EXTENDS
              and "judge_wait_since" not in rec and events[-1]["event"] == "paused_split_judges"
              and events[-1]["integration"] is split)
        check(f"split {n} not asked again before the clock", pi.evaluate(now=now + 60)["decision"] == "pending")
        now += pi.PAUSE_RECHECK_S + 1
    d = pi.evaluate(now=now, integration={"integrated": True, "confidence": 0.9, "agreed_verdict": "integrated"})
    check("a later agreed yes still solidifies", d["decision"] == "solidify" and len(solid) == 1)
    d = pi.evaluate(now=now + pi.PAUSE_RECHECK_S + 1,
                    integration={"integrated": False, "confidence": 0.9, "agreed_verdict": "not_integrated"})
    check("an agreed no still reverts", d["decision"] == "revert" and len(reverts) == 1)

print("FAILED: %s" % FAILS if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
