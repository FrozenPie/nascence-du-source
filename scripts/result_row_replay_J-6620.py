"""J-6620 (D-1670): how many of the fired acts that left no deed record would have one under the result row.

Read only. Reads the logs in --data through scripts/result_record_read.py (the step 1 reader), finds the fired
acts of the window that no deed record answers for, and for each works out what core/result_row.py writes for
that act by construction:

  fired by the dispatcher (a firing in hands_trace): the dispatcher notes the whole answer, and the bind step puts
      `family` on the deed row that carries that same answer. Replayed as: the deed record within TRACE_S seconds
      whose answer begins with the trace's answer (the trace keeps 160 characters) gains `family`.
  graded outside the dispatcher (a procedures_log row, no firing): the grader notes the name it graded under, and
      the bind step puts `graded_as` on the row with that answer, or writes the row if there is none. Replayed as:
      the deed record within GRADE_S seconds gains `graded_as`; if there is none a row is added.

The patched deed records exist in memory only. The reader is then run again over them and the acts still without
a record are counted. This replays the JOIN. It does not run a hand, the dispatcher or a model, and it cannot show
that the live path fills the fields: that needs live rows (the 12-hour read).

    python scripts/result_row_replay_J-6620.py [--data C:/Nascence/data] [--out <dir, never data/>]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
sys.path.insert(0, str(ROOT / "scripts"))
import result_record_read as rrr  # noqa: E402

GRADE_S = 2.0


def missing(rows: list) -> list:
    return [r for r in rows if r["decision"] == "FIRE" and r["act_type"] == "hand" and "deed" not in r["src"]]


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    data = Path(a.data)
    before = rrr.build(data)
    miss = missing(before["rows"])
    deeds = rrr.read_jsonl(data / "deed_records.jsonl")
    shadow = rrr.read_jsonl(data / "procedures_refusal_kind_shadow.jsonl")
    patched = [dict(d) for d in deeds]
    taken, how, detail = set(), collections.Counter(), []

    def near(ts, within, ok):
        best = None
        for i, d in enumerate(patched):
            t = d.get("ts")
            if not isinstance(t, (int, float)) or abs(t - ts) > within or i in taken or not ok(d):
                continue
            if best is None or abs(t - ts) < abs(patched[best]["ts"] - ts):
                best = i
        return best

    for r in sorted(miss, key=lambda r: r["ts"]):
        hand, ans = r["hand"], (r["answer"] or "").strip()
        if "trace" in r["src"]:
            i = near(r["ts"], rrr.TRACE_S, lambda d: bool(ans) and (d.get("answer") or "").strip().startswith(ans))
            if i is not None:
                taken.add(i)
                patched[i].update(row_v=2, family=hand)
                kind = "existing row gains family (same answer)"
            else:
                kind = "no deed record carries the answer: not settled by this replay"
        else:
            k = [s for s in shadow if s.get("key", "").endswith(":" + hand) and isinstance(s.get("ts"), (int, float))
                 and abs(s["ts"] - r["ts"]) <= rrr.SHADOW_S]
            cut = (k[0].get("answer") or "").strip() if k else ""
            i = near(r["ts"], GRADE_S, lambda d: (bool(cut) and (d.get("answer") or "").strip().startswith(cut))
                     or (not cut and (d.get("hand") or "") in ("fieldcraft", "act.answer")))
            if i is not None:
                taken.add(i)
                patched[i].update(row_v=2, graded_as=hand)
                kind = "existing row gains graded_as (%s)" % ("same answer" if cut else "nearest in time, under 2 s")
            else:
                patched.append({"ts": r["ts"], "bound_ts": r["ts"], "mid": None, "fid": None, "cycle_id": None,
                                "thought": "", "hand": hand, "deed": "", "answer": r["answer"] or "", "place": r["place"],
                                "engine": "", "asked_basis": "graded", "source_class": "earned_world_percept",
                                "row_v": 2, "family": hand, "graded_as": hand, "decision": "FIRE", "held": []})
                kind = "a row is written by the grader's note"
        how[kind] += 1
        detail.append({"ts": r["ts"], "hand": hand, "src": r["src"], "replay": kind})

    real = rrr.read_jsonl
    rrr.read_jsonl = lambda p: patched if Path(p).name == "deed_records.jsonl" else real(p)
    try:
        after = rrr.build(data)
    finally:
        rrr.read_jsonl = real
    still = missing(after["rows"])
    out = {"window_end": rrr.WINDOW_END, "fired_acts_without_a_deed_record_before": len(miss),
           "before_by_hand": dict(collections.Counter(r["hand"] for r in miss).most_common()),
           "replay_by_kind": dict(how.most_common()),
           "fired_acts_without_a_deed_record_after": len(still),
           "after_by_hand": dict(collections.Counter(r["hand"] for r in still).most_common()),
           "would_now_have_a_row": len(miss) - len(still),
           "j6476_reproduced_before_and_after": [before["summary"]["j6476"]["reproduced"],
                                                 after["summary"]["j6476"]["reproduced"]],
           "deed_records_read": len(deeds), "deed_records_changed_on_disk": 0}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if a.out:
        o = Path(a.out)
        assert "data" not in [x.lower() for x in o.resolve().parts[-2:]], "never write under data/"
        o.mkdir(parents=True, exist_ok=True)
        (o / "J-6620_replay.json").write_text(json.dumps({"summary": out, "acts": detail}, ensure_ascii=False, indent=1),
                                              encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
