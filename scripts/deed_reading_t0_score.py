"""deed_reading J-5857: map the labelled T0 rows onto scripts/deed_reading_harness.py and give the grammar baseline.

No model call. Labels are T0_claude_blind_labels_D1600.csv: labelled by Claude (D-1600), not the founder.
grammar_fired = literal_will.classify reads DEED on the clause, with the launcher's action flags, at any location
the table knows (the sheet stores no location, so this is the grammar's most generous reading).
Writes docs/lab/deed_reading/T0_rows_claude.jsonl {id, label, grammar_fired}; the translator run (J-5372) adds
samples, verifier and stage4 to these rows and calls score_strata.
"""
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import maker_trigger_replay_J5962 as replay  # noqa: E402

replay.launcher_flags()
from core import literal_will as lw  # noqa: E402

LAB = ROOT / "docs" / "lab" / "deed_reading"


def main() -> None:
    labels = {r["row_id"]: r["label"] for r in csv.DictReader(
        open(LAB / "T0_claude_blind_labels_D1600.csv", encoding="utf-8"))}
    rows = [json.loads(l) for l in open(LAB / "T0_candidates.jsonl", encoding="utf-8")]
    places = sorted({"study", "garden", "wood", "shore"})
    out, fired, total = [], collections.Counter(), collections.Counter()
    for r in rows:
        hit = any(v.get("verdict") == "DEED" for p in places for v in lw.classify(r["clause"], location=p))
        lab = labels[r["row_id"]]
        total[lab] += 1
        fired[lab] += hit
        out.append({"id": r["row_id"], "label": lab, "grammar_fired": hit})
    with open(LAB / "T0_rows_claude.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(o) + "\n" for o in out)
    for lab, n in total.most_common():
        print(f"{lab}: grammar fires {fired[lab]}/{n}")
    will, hits = total["WILL"], sum(fired.values())
    print(f"recall on WILL {fired['WILL']}/{will}; precision {fired['WILL']}/{hits}; false fires {hits - fired['WILL']}")


if __name__ == "__main__":
    main()
