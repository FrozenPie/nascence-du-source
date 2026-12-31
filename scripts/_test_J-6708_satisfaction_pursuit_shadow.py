"""J-6708 (D-1704 b): per-item pursuit shadow log. Hermetic: no model, no embedder, lab_env.isolate(db="empty").
Run:  python scripts/_test_J-6708_satisfaction_pursuit_shadow.py   (exit 0 = ALL OK)"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # BEFORE lab_env (F-2423)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import frontier as fr, satisfaction as sat, letter_store as ls, flow_switch
flow_switch._SWITCH_F = Path(tempfile.mkdtemp()) / "flow_switches.json"
sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
from lab_env import isolate

def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c: sys.exit(1)

REAL = ROOT / "data" / "satisfaction_pursuit_shadow.jsonl"
existed = REAL.exists()
with isolate([(fr, ["_F"]), (sat, ["_LOG", "_STATE", "_PURSUIT_SHADOW"])], db="empty"):
    log = sat._PURSUIT_SHADOW
    ok("_lab" in str(log) and "_lab" in str(fr._F), "isolation active")
    rows = lambda: [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    old = time.time() - 10 * 86400
    fr._save({"questions": [{"id": "q1", "q": "why do granite coatings form on stones", "status": "open",
                             "toks": ["coatings", "form", "granite", "stones"], "born": old,
                             "last_seen": time.time(), "last_offered": 0.0, "offers": 0, "source": "study"}]})
    os.environ.pop("NASCENCE_SATISFACTION_PURSUIT_SHADOW", None)
    ok(fr.open_questions(1) and not rows(), "flag off writes nothing")
    os.environ["NASCENCE_SATISFACTION_PURSUIT_SHADOW"] = "1"
    d = fr._load(); d["questions"][0]["last_offered"] = 0.0; fr._save(d)
    fr.open_questions(1)
    ok([(r["event"], r["item"]) for r in rows()] == [("question_return", "q1")], "return row carries the id")
    fr.attach_finding("q1", "t", "water leaves minerals behind")
    fr.attach_finding("q1", "t", "water leaves minerals behind")
    fr.record_pursuit("q1", True); fr.record_pursuit("q1", False)
    ok([r["event"] for r in rows()][1:] == ["question_progress"] * 2, "new finding and progress only")
    ok(fr.resolve("q1", "line") and rows()[-1]["event"] == "question_resolved", "resolved row")
    slog = sat._LOG.read_text(encoding="utf-8") if sat._LOG.exists() else ""
    ok("question_" not in slog, "satisfaction_log untouched by the new events")
    log.unlink()
    L = lambda i, frm, ts: {"id": i, "peer": "smith", "from": frm, "ts": ts}
    objs = [L("s0", "smith", 1.0), L("d1", "du", 2.0), L("d2", "du", 3.0), L("s1", "smith", 4.0), L("s2", "smith", 5.0),
            L("d3", "du", 6.0)]
    ls._pursuit_rows(objs, set())
    got = [(r["event"], r["item"]) for r in rows()]
    ok(got == [("letter_sent", "d1"), ("letter_sent", "d2"), ("letter_answered", "d1"), ("letter_answered", "d2"),
               ("letter_sent", "d3")], "letters: sent and answered by my letter id")
    n = len(rows()); ls._pursuit_rows(objs, {o["id"] for o in objs})
    ok(len(rows()) == n, "already indexed letters write nothing")
    sat._PURSUIT_SHADOW = log.parent  # a directory: the write fails
    ok(sat.pursuit_note("letter_sent", "x") is False, "fail-open")
    sat._PURSUIT_SHADOW = log
ok(REAL.exists() == existed, "no real data file created")
print("ALL OK")
