"""T2 confirmation: draws 801-2000 of T1_fresh_rows.jsonl (never labelled or read before 12-19), in T2_unread/.

The rule is the one in T2_combo.py, unchanged (sha256 6d74bf1c5be87c7eaa6a28f5badce9fb08bdc5a13a8a6287b73eef7a27b6fa46).
The translator is the unchanged J-5372 script. Labels are Claude's (three separate agents, shown the sentence
alone and no reader output), not the founder's.

usage: python T2_unread_run.py model [--max-seconds N]          (the translator, needs the :11433 lane)
       python T2_unread_run.py grammar                          (needs the labels file)
       <parser venv python> T2_unread_run.py score              (all three and the vote; run once)
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = HERE / "T2_unread"
sys.path.insert(0, str(HERE))

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["model", "grammar", "score"])
ap.add_argument("--max-seconds", type=float, default=560)
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()

if a.mode == "model":
    import T1_3_translator as t
    t.HERE = SUB
    t.OUT = SUB / "T1_3_results_qwen3.5_9b.jsonl"
    t.run(a)
elif a.mode == "grammar":
    sys.path.insert(0, str(HERE.parents[2] / "scripts"))
    import deed_reading_t0_score as g
    g.LAB = SUB
    g.main()
else:
    import T2_combo as c
    ss, worker, jsonl = c.ss, c.worker, c.jsonl
    label = {r["row_id"]: r["label"]
             for r in csv.DictReader(open(SUB / "T0_claude_blind_labels_D1600.csv", encoding="utf-8"))}
    grammar = {r["id"]: r["grammar_fired"] for r in jsonl(SUB / "T0_rows_claude.jsonl")}
    model = {r["id"]: sum(r["samples"]) >= 3 for r in jsonl(SUB / "T1_3_results_qwen3.5_9b.jsonl")}
    everything = jsonl(SUB / "T0_candidates.jsonl")
    assert len(model) == len(everything) == len(label) == 1200, (len(model), len(everything), len(label))
    rows = [r for r in everything if label[r["row_id"]] != "UNSURE"]
    reader = ss.ReaderC()
    votes = []
    for i in range(0, len(rows), 50):
        chunk = rows[i:i + 50]
        for row, rec in zip(chunk, worker.read(reader, ss, [[x["clause"], []] for x in chunk])):
            k = row["row_id"]
            r = any(x["mod"] in ("will", "means") and not x["neg"] for x in rec["clauses"])
            votes.append((label[k] == "WILL", grammar[k], model[k], r))
    wills = sum(v[0] for v in votes)
    print(f"unread: {len(votes)} rows, {wills} WILL")
    for title, f in (("grammar", lambda g, t, r: g), ("translator", lambda g, t, r: t), ("reader", lambda g, t, r: r),
                     ("2 of 3", lambda g, t, r: g + t + r >= 2), ("3 of 3", lambda g, t, r: g + t + r == 3),
                     ("unsure (1 of 3)", lambda g, t, r: g + t + r == 1)):
        hit = sum(w for w, g, t, r in votes if f(g, t, r))
        false = sum(not w for w, g, t, r in votes if f(g, t, r))
        print(f"  {title:16s} caught {hit}/{wills}  false {false}")
    print(f"  model needed (G and R disagree): {sum(g != r for _, g, _, r in votes)} of {len(votes)}")
