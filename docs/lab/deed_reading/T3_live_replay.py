"""T3: the live code (core/deed_vote.judge) over the 1200 labelled T2 sentences: does it give T2's numbers, and how
many voted deeds find a hand? Not a new measurement: same sentences as F-7596.

usage: <parser venv python> T3_live_replay.py read      (dependency reader, saves T2_unread/reader_records.json)
       python T3_live_replay.py judge                   (grammar + live judge, needs the :11433 lane)
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = HERE / "T2_unread"
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))


def jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


rows = jsonl(SUB / "T0_candidates.jsonl")
if sys.argv[1] == "read":
    sys.path.append(str(ROOT / "core"))
    import sentence_shadow as ss
    import sentence_reader_worker as worker
    reader, out = ss.ReaderC(), []
    for i in range(0, len(rows), 50):
        out += worker.read(reader, ss, [[x["clause"], []] for x in rows[i:i + 50]])
    (SUB / "reader_records.json").write_text(json.dumps(out), encoding="utf-8")
    print("read", len(out))
else:
    sys.path.insert(0, str(ROOT))
    import maker_trigger_replay_J5962 as replay
    replay.launcher_flags()
    from core import literal_will as lw, deed_vote, dispatch
    label = {r["row_id"]: r["label"]
             for r in csv.DictReader(open(SUB / "T0_claude_blind_labels_D1600.csv", encoding="utf-8"))}
    records = json.loads((SUB / "reader_records.json").read_text(encoding="utf-8"))
    hit = false = wills = asked = unknown = hand_hit = hand_false = 0
    for row, rec in zip(rows, records):
        j = deed_vote.judge(row["clause"], rec, row["thought"], row.get("intention") or "", lw.classify, 20.0)
        w = label[row["row_id"]] == "WILL"
        wills += w
        asked += j["g"] != j["r"]
        unknown += j["yes"] is None
        if j["yes"]:
            hand = j["family"] in dispatch._BY_FAMILY
            hit += w
            false += not w
            hand_hit += w and hand
            hand_false += (not w) and hand
    print(f"{len(rows)} sentences, {wills} WILL; model asked {asked}, not answered {unknown}")
    print(f"voted deed: {hit} real, {false} false")
    print(f"voted deed with a hand to do it: {hand_hit} real, {hand_false} false")
    # What dispatch would be handed, before and after: the old combination against the vote, one sentence as a thought.
    from core import sentence_reader_live as srl
    srl._decided = lambda *a: None
    deed_vote._write = lambda r: None
    count = {"before": [0, 0], "after": [0, 0]}
    for row, rec in zip(rows, records):
        s = row["clause"]
        w = label[row["row_id"]] == "WILL"
        cands = [(x["family"], x.get("object") or "", x, s) for x in lw.classify(s, "", location="study")
                 if x.get("verdict") == "DEED"]
        for name in count:
            rd = srl.Reading("", [s], [rec], [])
            out = (srl._apply(rd, s, "", list(cands), "study", lw.classify) if name == "before"
                   else deed_vote.apply(rd, s, "", list(cands), "study", lw.classify)[0])
            if any(f in dispatch._BY_FAMILY for f, _o, _c, _t in out):
                count[name][0 if w else 1] += 1
    for name, (a, b) in count.items():
        print(f"reaches a hand, {name}: {a} real, {b} false")
