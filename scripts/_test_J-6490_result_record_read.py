"""J-6490: scripts/result_record_read.py on a small made-up log set in a temp directory. No live store is read or
written, no model is called. Run: python scripts/_test_J-6490_result_record_read.py"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core  # noqa: E402

assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
import result_record_read as R  # noqa: E402

DRY = "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry. It needs rain."
NET = "The netting is already stretched over the bed."
T0 = 1_000_000.0


def _w(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def fixture(d: Path) -> None:
    deed = lambda ts, hand, deed, ans, fid, thought: {  # noqa: E731
        "ts": ts, "bound_ts": ts + 2, "mid": "m" + fid, "fid": fid, "cycle_id": "c1", "thought": thought,
        "hand": hand, "deed": deed, "answer": ans, "place": "garden", "engine": "x:1", "asked_basis": "explicit",
        "source_class": "earned_world_percept"}
    _w(d / "deed_records.jsonl", [
        deed(T0 + 10, "water", "water the bed", DRY, "f1", "I will water the bed."),
        deed(T0 + 500, "water", "give the lettuces a drink", DRY, "f2", "The lettuces want a drink."),
        deed(T0 + 900, "look.answer", "the bees", "small tawny bees work the flowers", "f3", "I look at the bees."),
        deed(T0 + 1500, "harvest", "pick the thyme", "You cut a handful of thyme.", "f4", "I pick thyme."),
        deed(T0 + 2000, "act.answer", "light the fire", "There is nothing in the grate to bank.", "f5", "I bank it."),
        deed(T0 + 999999, "water", "after the window", DRY, "f9", "Later."),
    ])
    proc = lambda ts, fam, out: {"ts": ts, "event": "world", "key": "world:" + fam, "outcome": out,  # noqa: E731
                                 "rung": "occurred", "where": "garden"}
    _w(d / "procedures_log.jsonl", [
        proc(T0 + 10.02, "water", "refused"), proc(T0 + 500.03, "water", "refused"),
        proc(T0 + 1500.01, "harvest", "ok"), proc(T0 + 2000.02, "fire", "refused"),
        proc(T0 + 3000, "net", "refused"),
        {"ts": T0 + 5, "event": "compiled", "key": "conv:x", "rung": "occurred", "sources": []},
        proc(T0 + 999999, "water", "refused"),
    ])
    _w(d / "procedures_refusal_kind_shadow.jsonl", [
        {"ts": T0 + 3000.0, "key": "world:net", "kind": "already", "answer": NET, "where": "garden"}])
    tr = lambda ts, thought, hands, disp, intention="": {  # noqa: E731
        "ts": ts, "cycle": "c1", "thought": thought, "intention": intention, "act_kind": "none", "act_object": "",
        "acted": [], "hands": hands, "unanswered_deed": False, "location": "garden", "dispatch": disp}
    _w(d / "hands_trace.jsonl", [
        tr(T0 + 10.3, "I will water the bed.", [{"hand": "water", "answer": DRY, "ts": T0 + 10.0}],
           [{"family": "water", "decision": "FIRE", "object": "bed"},
            {"family": "move", "decision": "STAGE-busy:water", "object": "sea"}], intention="water before noon"),
        tr(T0 + 60, "The barrel is dry, I know it.", [], []),
        tr(T0 + 900.4, "I look at the bees.", [{"hand": "look", "answer": "small tawny bees work the flowers",
                                               "ts": T0 + 900.1}], [{"family": "look", "decision": "FIRE"}]),
        tr(T0 + 1200, "I would dig, if I had a spade.", [], [{"family": "dig", "decision": "DROP-no-hand",
                                                              "object": "trench"}]),
        tr(T0 + 2000.3, "I bank it.", [{"hand": "fire", "answer": "There is nothing in the grate to bank.",
                                        "ts": T0 + 2000.0}], [{"family": "fire", "decision": "FIRE"}]),
    ])
    _w(d / "own_act_links.jsonl", [
        {"kind": "link", "id": "a", "ts": T0 + 900, "how": "I asked", "claim": "What are the bees doing?",
         "claim_id": "q1", "score": 0.7, "act": {"hand": "look.answer"}, "fid": "f3"},
        {"kind": "after", "id": "a", "ts": T0 + 950, "fid": "zz", "thought": "x"}])
    _w(d / "logs" / "deed_link_shadow.jsonl", [
        {"ts": T0 + 1510, "stand_id": "s1", "stand_statement": "I keep the herbs cut.", "candidate_type": "deed",
         "candidate_ts": T0 + 1500.01, "verdict": "linked"},
        {"ts": T0 + 1511, "stand_id": "s2", "stand_statement": "Other.", "candidate_type": "deed",
         "candidate_ts": T0 + 1500.01, "verdict": "not_linked"}])
    _w(d / "compositions_log.jsonl", [
        {"ts": T0 + 100, "file": "a.abc", "ok": False, "faults": ["measure 2 holds 4 units"], "brief": "a slow air"}])
    _w(d / "conversational_action_log.jsonl", [
        {"ts": T0 + 1499, "cycle_id": "c9", "location": "garden", "reply_excerpt": "I will pick the thyme now",
         "deed_candidates": [{"family": "harvest", "clause": "I will pick the thyme"}, {"family": "move", "clause": "go"}],
         "live": True, "dispatched": [{"family": "harvest", "answer": "You cut a handful of thyme."}]}])


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="J-6490_") as tmp:
        data, out = Path(tmp) / "data", Path(tmp) / "out"
        fixture(data)
        before = {p: p.read_bytes() for p in data.rglob("*.jsonl")}
        res = R.build(data, until=T0 + 4000, days=14)
        rows, s = res["rows"], res["summary"]
        by = {r["fid"]: r for r in rows if r["fid"]}

        # the window cap: nothing after it is in any row
        assert "f9" not in by and all(r["ts"] <= T0 + 4000 for r in rows)
        # classes: pure functions over the whole answer; held and no-hand rows have an empty answer
        assert by["f1"]["answer_class"].startswith("refused_") and by["f4"]["answer_class"] == "ok"
        assert R.answer_class("") == "none" and R.answer_class(NET) == "refused_already"
        # J-6538: the plain precond sentences get their kind from the live table (core.procedures._PRECOND_SAID)
        assert R.answer_class(DRY) == "refused_precond" and R.refusal_kind(DRY) == "precond"
        # J-6530: the carrier note gets "object" from scripts/refusal_kind_table.py (instruments only); live: unknown
        note = "You write out a note, but nothing on it is a thing the carrier brings; you fold it and put it back."
        assert R.answer_class(note) == "refused_object" and R.refusal_kind(note) == "unknown"
        k = s["joins"]["refusal_kind_graded_refusals"]
        assert k["unknown_with_instrument_table"] <= k["unknown_live"] <= k["refusals"], k
        assert k["unknown_live"] == 0, k    # every graded refusal in this fixture is a sentence the live table names
        busy = [r for r in rows if (r["decision"] or "").startswith("STAGE-busy")]
        nohand = [r for r in rows if r["decision"] == "DROP-no-hand"]
        assert len(busy) == 1 and busy[0]["answer_class"] == "held" and busy[0]["answer"] == ""
        assert len(nohand) == 1 and nohand[0]["answer_class"] == "no_hand" and nohand[0]["hand"] == "dig"
        # the grade joins the deed row; a deed kept under another hand name is found through the trace
        assert by["f1"]["graded"]["outcome"] == "refused" and by["f4"]["graded"]["outcome"] == "ok"
        assert by["f5"]["graded"]["outcome"] == "refused" and by["f5"]["family"] == "fire"
        assert by["f3"]["family"] == "look" and by["f3"]["labels"]["trace_join"] == "answer"
        # a refusal with no deed record and no trace still gets a row, its answer marked as cut
        net = [r for r in rows if r["family"] == "net"]
        assert len(net) == 1 and net[0]["answer_cut"] and net[0]["answer_class"] == "refused_already"
        # counts from the rows
        j = s["j6476"]
        assert (j["world_acts"], j["refused"], j["next_tries_same_hand_within_a_day"], j["refused_again"]) == (5, 4, 1, 1)
        assert j["refused_linked_to_deed_record_j6476_rule"] == 2 and j["refused_with_own_deed_row"] == 3
        assert s["joins"]["refusals_no_deed_record"] == 1 and s["joins"]["refusals_no_answer_from_any_log"] == 0
        assert s["f7709"]["same_answer_text_across_retries"] == 1
        assert s["f7709"]["same_answer_text_and_deed_words_changed"] == 1
        # held: each item says how it was linked; a judged link is marked judged, a not_linked one is not held
        how = {(h["kind"], h["how"]) for r in rows for h in r["held"]}
        assert ("intention", "trace_same_thought") in how and ("own_question", "nearest_meaning") in how
        assert [h["how"] for h in by["f4"]["held"] if h["kind"] == "stand"] == ["judged"]
        assert any(h["kind"] == "reply" for h in by["f4"]["held"])
        assert by["f4"]["labels"]["stand_verdicts"] == {"linked": 1, "not_linked": 1}
        tune = [r for r in rows if r["act_type"] == "tune"]
        assert len(tune) == 1 and tune[0]["answer_class"] == "refused_skill" and tune[0]["held"][0]["kind"] == "brief"
        assert sum(1 for r in rows if r["decision"] == "reply-not-dispatched") == 1
        # could it be no: from the hand's own history
        assert by["f1"]["could_be_no"]["value"] is True and by["f4"]["could_be_no"]["value"] is False
        # D-1670 (3): a rate per hand, refused over fired, from the hand's own history
        c1, c4 = by["f1"]["could_be_no"], by["f4"]["could_be_no"]
        assert c1["rate"] == round(c1["hand_refused"] / c1["hand_acts"], 4) and c1["rate"] > 0 and c4["rate"] == 0.0
        assert set(s["could_be_no"]["rate_by_hand"]) == {r["family"] for r in rows if r["decision"] == "FIRE" and r["act_type"] == "hand"}
        # after: next thought whole, next row of the same hand, did the words or the hand change
        a = by["f1"]["after"]
        assert a["next_thought"]["thought"] == "The barrel is dry, I know it."
        assert a["next_same_hand"]["rid"] == by["f2"]["rid"] and a["next_same_hand"]["deed_changed"] is True
        assert a["next_same_hand"]["answer_same"] is True and a["next_act"]["hand_changed"] is False
        assert by["f2"]["after"]["next_act"]["hand"] == "look" and by["f2"]["after"]["next_act"]["hand_changed"]
        # thoughts are whole, ids unique
        assert by["f1"]["thought"] == "I will water the bed." and len({r["rid"] for r in rows}) == len(rows)

        # a second run is byte-identical, and the inputs are untouched
        i1 = R.write(res, out, data)
        b1 = (out / "result_rows.jsonl").read_bytes()
        i2 = R.write(R.build(data, until=T0 + 4000, days=14), out, data)
        assert i1 == i2 and b1 == (out / "result_rows.jsonl").read_bytes()
        assert before == {p: p.read_bytes() for p in data.rglob("*.jsonl")}
        assert sorted(p.name for p in data.rglob("*") if p.is_file()) == sorted(p.name for p in before)
        # never writes under a data directory
        for bad in (data / "x", ROOT / "data" / "J-6490_never"):
            try:
                R.write(res, bad, data)
            except SystemExit:
                pass
            else:
                raise AssertionError("wrote under a data directory: %s" % bad)
            assert not bad.exists()
        # 'latest' takes the newest graded world act as the window end
        assert R.build(data, until=None, days=14)["summary"]["window"]["end_ts"] == T0 + 999999
    print("J-6490 result_record_read: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
