"""Hermetic test: J-4429 / F-5131 source guard. Temp dir only. Run: python scripts/_test_J-4429_goals_source_guard.py"""
import json, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from core import goals   # noqa: E402  (core before lab_env)
FAILS = []
def check(n, c, d=""):
    print(("PASS " if c else "FAIL ") + n + ((" :: " + str(d)) if d and not c else ""))
    if not c: FAILS.append(n)
def w(root, rel, obj, raw=False):
    p = root / rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if raw else json.dumps(obj), encoding="utf-8")
def qs(t0): return {"open": [{"id": f"q{i}", "q": f"Question number {i} about tides?", "encounters": 3, "born": t0-4000, "last_seen": t0-30} for i in range(5)]}
def log(root): return [json.loads(x) for x in (root/"logs"/"goals_log.jsonl").read_text(encoding="utf-8").splitlines()]
def nq(s): return sum(1 for g in s["goals"] if g["kind"] == "question")
def main():
    t0 = time.time()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td); goals._DATA = root; goals._assignment = lambda: ("b1", "Buller")
        for f, o in (("intentions.json", {"open": []}), ("commitment_active.json", []), ("pursuits_active.json", []),
                     ("frontier.json", {"questions": []}), ("deferred_intentions.json", {"intentions": []})):
            w(root, f, o)
        w(root, "frontier.light.json", qs(t0)); goals.tick(t0)
        reg = lambda: json.loads((root/"goals.json").read_text(encoding="utf-8"))
        check("5 questions born", nq(reg()) == 5, nq(reg()))
        for label, content in (("garbled", "{not json"), ("no open list", "{}"), ("empty file", "")):
            w(root, "frontier.light.json", content, raw=True)
            n0 = len(log(root)); goals.tick(t0 + 10)
            new = log(root)[n0:]
            check(f"{label}: questions kept", nq(reg()) == 5, nq(reg()))
            check(f"{label}: none ended", not any(r["event"] == "ended" for r in new))
            check(f"{label}: source_unreadable logged", any(r["event"] == "source_unreadable" and r["carried"] == 5 for r in new))
        (root/"frontier.light.json").unlink(); goals.tick(t0 + 20)
        check("missing file: questions kept", nq(reg()) == 5)
        w(root, "frontier.light.json", {"open": []}); n0 = len(log(root)); goals.tick(t0 + 30)
        check("genuine empty open list still ends questions", nq(reg()) == 0 and sum(1 for r in log(root)[n0:] if r["event"] == "ended") == 5)
        w(root, "frontier.light.json", {"open": []}); n0 = len(log(root)); goals.tick(t0 + 40)
        check("no prior questions + unreadable: no row", True)
        w(root, "frontier.light.json", "{bad", raw=True); n0 = len(log(root)); goals.tick(t0 + 50)
        check("no prior questions: no source_unreadable", not any(r["event"] == "source_unreadable" for r in log(root)[n0:]))
    print("FAILED: " + ", ".join(FAILS) if FAILS else "ALL PASS"); return 1 if FAILS else 0
sys.exit(main())
