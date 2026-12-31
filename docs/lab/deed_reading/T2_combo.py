"""T2: combine three readers by majority vote (founder 12-19: "can we use a multi prong approach?").

  G  the old word grammar      (T0_rows_claude.jsonl, grammar_fired)
  T  the model translator      (T1_3_results_qwen3.5_9b.jsonl, at least 3 of 5 samples name a deed)
  R  the dependency reader C2  (scripts/sentence_shadow.py, no LLM): a clause read as will/means, not negated

RULE, fixed here before any further labelled set is read: a deed when at least 2 of G, T, R say so. Exactly one
vote = unsure. The translator's verifier is not used (it rejected most real wills).
Read over the design set (646 rows) and the random set (800 rows); both were seen when the rule was chosen, so
neither is a clean test. Rows 801-2000 of T1_fresh_rows.jsonl are unlabelled and unread.
Labels are Claude's (D-1600), not the founder's.

usage (parser venv): C:/Users/USER/venvs/nascence_parse/Scripts/python.exe docs/lab/deed_reading/T2_combo.py
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.append(str(ROOT / "core"))   # append: core/profile.py must not hide the standard library's profile
import sentence_shadow as ss  # noqa: E402
import sentence_reader_worker as worker  # noqa: E402


def jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def main():
    reader = ss.ReaderC()
    for name, folder in (("design", HERE), ("random", HERE / "T1_fresh")):
        label = {r["row_id"]: r["label"]
                 for r in csv.DictReader(open(folder / "T0_claude_blind_labels_D1600.csv", encoding="utf-8"))}
        grammar = {r["id"]: r["grammar_fired"] for r in jsonl(folder / "T0_rows_claude.jsonl")}
        model = {r["id"]: sum(r["samples"]) >= 3 for r in jsonl(folder / "T1_3_results_qwen3.5_9b.jsonl")}
        rows = [r for r in jsonl(folder / "T0_candidates.jsonl") if label[r["row_id"]] != "UNSURE"]
        votes = []
        for i in range(0, len(rows), 50):
            chunk = rows[i:i + 50]
            for row, rec in zip(chunk, worker.read(reader, ss, [[x["clause"], []] for x in chunk])):
                k = row["row_id"]
                r = any(c["mod"] in ("will", "means") and not c["neg"] for c in rec["clauses"])
                votes.append((label[k] == "WILL", grammar[k], model[k], r))
        wills = sum(v[0] for v in votes)
        print(f"{name}: {len(votes)} rows, {wills} WILL")
        for title, f in (("grammar", lambda g, t, r: g), ("translator", lambda g, t, r: t),
                         ("reader", lambda g, t, r: r), ("2 of 3", lambda g, t, r: g + t + r >= 2),
                         ("3 of 3", lambda g, t, r: g + t + r == 3), ("unsure (1 of 3)", lambda g, t, r: g + t + r == 1)):
            hit = sum(w for w, g, t, r in votes if f(g, t, r))
            false = sum(not w for w, g, t, r in votes if f(g, t, r))
            print(f"  {title:16s} caught {hit}/{wills}  false {false}")
        print(f"  model needed (G and R disagree): {sum(g != r for _, g, _, r in votes)} of {len(votes)}")


if __name__ == "__main__":
    main()
