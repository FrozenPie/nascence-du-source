"""J-6312: the shadow second competence axis. Hermetic: every store is a temp dir; the live data/ is not touched.
Run: python scripts/_test_j6312_tested_competence.py"""
import json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import self_claims as sc, tested_competence as tc, competence

ok = True


def check(name, cond):
    global ok
    ok = ok and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")


tmp = Path(tempfile.mkdtemp(prefix="J-6312_"))


def put(name, rows):
    (tmp / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


put("math_drill_log.jsonl", [{"ts": i, "correct": i >= 3} for i in range(30)] + [{"ts": 99, "note": "no answer"}])
put("music_drill_log.jsonl", [{"ts": 1, "correct": True}])
put("practical_log.jsonl", [{"ts": 1, "attempted": True, "ok": False}, {"ts": 2, "attempted": False, "ok": None}, {"ts": 3, "event": "issued"}])
T = competence.tier4_cutoff_ts()
put("accuracy_observations.jsonl", [{"ts": T + 1, "source": "tier4_user", "domain": "science", "measured": 0.0},
                                    {"ts": T - 1, "source": "tier4_user", "domain": "science", "measured": 0.0},
                                    {"ts": T + 2, "source": "tier3_model", "domain": "science", "measured": 1.0}])
B = {d: {"confidence": .9, "accuracy": None, "accuracy_count": 0} for d in ("mathematics", "music", "science", "dream_work")}
put("capability_beliefs.json", [B])
before = {p.name: p.read_bytes() for p in tmp.iterdir()}

r = tc.read(tmp, domains=B)
check("drills: mathematics measured 27 of 30", r["mathematics"]["status"] == "measured" and r["mathematics"]["right"] == 27 and r["mathematics"]["share"] == 0.9)
check("recent share is the last 20 deeds", r["mathematics"]["recent_share"] == 1.0)
check("one drill is too few and carries no share", r["music"]["status"] == "too_few" and r["music"]["share"] is None)
check("no deed: not measured, never 0.5", r["dream_work"] == {"status": "not_measured", "n": 0, "right": 0, "share": None, "recent_share": None, "by_source": {}})
check("a task not attempted is not a deed", r["fieldcraft"]["n"] == 1 and r["fieldcraft"]["right"] == 0)
check("a person's correction counts; the old detector's row and a model verdict do not", r["science"]["by_source"] == {"correction": [0, 1]})
check("missing ledgers read as not measured", tc.read(tmp / "nowhere", domains=["music"])["music"]["status"] == "not_measured")

sc._DATA, sc.SHADOW_LOG = tmp, tmp / "logs" / "self_claims_shadow.jsonl"
sc._shadow_last.update(sig=None, ts=0.0)
live = ["I am capable at science"]
sc._shadow_log_claims(live, now=1000.0)
row = json.loads(sc.SHADOW_LOG.read_text(encoding="utf-8").splitlines()[-1])
check("the shadow row carries the axis", row["tested_axis"]["mathematics"]["share"] == 0.9 and row["live_claims"] == live)
check("beliefs and ledgers unchanged", all((tmp / n).read_bytes() == b for n, b in before.items()))
print("ALL PASS" if ok else "FAILED")
sys.exit(0 if ok else 1)
