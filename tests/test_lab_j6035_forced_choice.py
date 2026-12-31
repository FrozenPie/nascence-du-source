"""J-6035 trial script, offline: temp data dir, stubbed model call. No core import."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import lab_j6035_forced_choice as fc  # noqa: E402


def _data(tmp_path):
    d = tmp_path / "data"
    (d / "study").mkdir(parents=True)
    drills, essays = [], []
    for i in range(60):
        drills.append({"level": 5, "problem": "p%d %s" % (i, "HARD" if i % 2 else "easy"), "his_answer": "1",
                       "correct": not i % 2})
    drills.append({"level": 5, "problem": "no attempt", "his_answer": "", "correct": False})
    for i in range(50):
        body = "Essay %d opens here. " % i * 30 + "THE END"
        (d / "study" / ("ESSAY_%02d.md" % i)).write_text("# t\n\n*by me*\n\n" + body, encoding="utf-8")
        essays.append({"title": "b%d" % i, "essay": body[:400], "measured": 0.8 if i % 2 else 0.3})
    for name, rows in (("math_drill_log.jsonl", drills), ("essay_lesson_log.jsonl", essays)):
        (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return d


def _run(tmp_path, monkeypatch, answer):
    seen = []

    def fake(url, model, system, user, a):
        seen.append(user)
        return answer(system, user), 100

    monkeypatch.setattr(fc, "ask", fake)
    out = tmp_path / "out"
    args = ["--data", str(_data(tmp_path)), "--out", str(out), "--lane", "x=u=m", "--lane", "y=u=m",
            "--pairs", "25", "--reps", "2"]
    assert fc.main(args) == 0
    return out, seen, args


def test_items_are_whole_and_empty_answers_dropped(tmp_path):
    items = fc.build(_data(tmp_path), 25, 1)
    assert items["counts"] == {"drill_unique": 60, "drill_missed": 30, "essays_whole": 50}
    assert all(p["target"].endswith("THE END") and p["other"].endswith("THE END") for p in items["essay_pick"])
    assert all("HARD" in p["target"] and "easy" in p["other"] for p in items["drill_pick"])


def test_a_reader_of_the_content_passes_and_resume_asks_nothing(tmp_path, monkeypatch):
    def reads(system, user):
        if "\n\nB:\n" not in user:
            return {"step": "s", "claim": "c"}
        a, _ = user.split("\n\nB:\n")
        return {"choice": "A" if "HARD" in a else "B"}

    out, seen, args = _run(tmp_path, monkeypatch, reads)
    res = fc.report(out)
    assert res["x/drill_pick"]["verdict"] == "PASS" and res["y/drill_pick"]["accuracy"] == 1.0
    n = len(seen)
    assert fc.main(args) == 0 and len(seen) == n
    first = json.loads((out / "observations.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert first["label"] == fc.LABEL and not {"correct", "score", "target"} & set(first)


def test_always_a_fails(tmp_path, monkeypatch):
    out, _, _ = _run(tmp_path, monkeypatch, lambda s, u: {"choice": "A", "step": "s", "claim": "c"})
    res = fc.report(out)["x/drill_pick"]
    assert res["verdict"] == "FAIL" and res["same_position"] == 1.0 and res["swap_followed"] == 0.0
