"""J-5580: the sealed-ruling harness on a temp data dir. No model call, nothing read from the live data/."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docket_sealed_ruling as d

TS = 1795000000.0


def write(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="J-5580_test_"))
    whole = "I hold the stone and ask what it keeps. " * 9                 # longer than the 200 / 300 field cuts
    write(tmp / "judge_panel_log.jsonl", [
        {"ts": TS, "key": "genuine", "context": "self_interrogation:abcd1234", "v1": True, "v2": True, "how": "agreed"},
        {"ts": TS + 50, "key": "conflict", "context": "goal_conflict:stand:aa|want:bb", "v1": False, "v2": False,
         "how": "agreed"}])
    write(tmp / "monologue_log.jsonl", [{"ts": TS - 100, "thought": whole}])
    write(tmp / "self_interrogation_shadow.jsonl", [
        {"ts": TS - 20, "kind": "interrogate", "cycle_id": "abcd1234-x", "thought": whole[:300], "reflection": "R."}])
    sample = {"ids": {"self_interrogation|genuine": [f"{TS}|genuine"],
                      "goal_conflict|conflict": [f"{TS + 50}|conflict"]}}

    cases = d.build_cases(tmp, sample)
    assert cases[0]["source"] == "rebuilt" and whole in cases[0]["user"], cases[0]      # whole, not the 300-char cut
    assert cases[0]["system"].startswith(d.source_string("core/self_interrogation.py", "_GRADE_SYSTEM")[:40])
    assert cases[1]["source"] == "unrebuildable" and "0 conflict rows" in cases[1]["reason"], cases[1]
    assert not any(k in c for c in cases for k in ("v1", "v2", "verdict"))               # blind

    # D-1523 (a): the unrebuildable row is swapped for an unsampled, rebuildable row of its stratum
    with open(tmp / "judge_panel_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": TS + 90, "key": "conflict", "context": "goal_conflict:stand:cc|want:dd", "v1": True,
                            "v2": True, "how": "agreed"}) + "\n")
    write(tmp / "logs" / "goal_conflict_shadow.jsonl", [
        {"ts": TS + 85, "kind": "inherent", "a": "stand:cc", "b": "want:dd", "text_a": "A.", "text_b": "B."}])
    drawn: dict = {}
    swapped = d.build_cases(tmp, sample, True, drawn)
    assert swapped[1]["id"] == f"{TS + 90}|conflict" and swapped[1]["replaces"] == cases[1]["id"], swapped[1]
    assert swapped[1]["user"] == "FIRST: A.\n\nSECOND: B." and drawn["goal_conflict|conflict"]["pool"] == 1

    assert d.is_cut_of("QUESTION: ab\n\nEPISODE (x): y", "QUESTION: abcd\n\nEPISODE (x): y")
    assert not d.is_cut_of("QUESTION: xb\n\nEPISODE (x): y", "QUESTION: abcd\n\nEPISODE (x): y")

    # follow_line goes through the live builder with the panel call captured
    calls = d.follow_calls({"grounds": [{"origin": "lived", "text": "G."}], "why": {"text": "W."},
                            "consequences": [{"text": "C."}], "against": {"text": "O."}}, "Claim?", "q1")
    assert sorted(k for k, _, _ in calls) == ["cuts", "follows", "supported"], calls
    for key, system, user in calls:
        assert system == d.system_for("follow_line", key) and user.startswith("CLAIM: Claim?")

    async def ask(system, user, key):
        return {"v1": True, "v2": False, "verdict": None, "how": "split_no_tiebreak"}

    async def down(system, user, key):
        return {"v1": None, "v2": None, "verdict": None, "how": "unavailable"}

    out = tmp / "sealed.json"
    try:
        d.seal(cases, out, down)
        raise AssertionError("sealed with the judges down")
    except RuntimeError:
        assert not out.exists()
    body = d.seal(cases, out, ask, now=TS)
    assert body["n_rulings"] == 1 and body["unrulable"] == [f"{TS + 50}|conflict"]
    sealed = json.loads(out.read_text(encoding="utf-8"))
    assert d.verify(cases, sealed)
    sealed["rulings"][f"{TS}|genuine"]["verdict"] = True
    assert not d.verify(cases, sealed)
    assert not d.verify(cases + [{}], json.loads(out.read_text(encoding="utf-8")))
    try:
        d.seal(cases, out, ask)
        raise AssertionError("seal overwritten")
    except FileExistsError:
        pass
    # a stopped run goes on from its partial file: the judged row is not asked again
    two = [c for c in cases if c["source"] != "unrebuildable"] + [swapped[1]]
    asked: list = []

    async def once(system, user, key):
        if asked:
            return {"verdict": None, "how": "unavailable"}
        asked.append(key)
        return {"verdict": True, "how": "single"}

    async def rest(system, user, key):
        asked.append(key)
        return {"verdict": False, "how": "single"}

    again = tmp / "sealed_two.json"
    try:
        d.seal(two, again, once, judge="x")
        raise AssertionError("sealed with the judge down")
    except RuntimeError:
        assert again.with_suffix(".partial.jsonl").exists()
    body = d.seal(two, again, rest, judge="x")
    assert asked == ["genuine", "conflict"] and body["n_rulings"] == 2 and d.verify(two, body)
    assert not again.with_suffix(".partial.jsonl").exists()

    path = tmp / "cases.jsonl"
    write(path, cases)
    assert d.main(["rule", "--cases", str(path), "--sealed", str(tmp / "none.json")]) == 2   # no --run, no call
    print("PASS J-5580 sealed-ruling harness")
    return 0


if __name__ == "__main__":
    sys.exit(main())
