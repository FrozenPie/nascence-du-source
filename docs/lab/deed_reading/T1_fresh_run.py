"""D-1601: run the unchanged grammar baseline and the unchanged J-5372 translator over the fresh labelled draws.
Only the folder they read and write is changed (T1_fresh/, which holds the first 800 draws and Claude's labels
under the file names the two scripts expect). No prompt, setting or code of either is touched.

usage: python T1_fresh_run.py grammar | run [--max-seconds N] | score
"""
import argparse, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = HERE / "T1_fresh"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "scripts"))

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["grammar", "run", "score"])
ap.add_argument("--max-seconds", type=float, default=560)
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()

if a.mode == "grammar":
    SUB.mkdir(exist_ok=True)
    rows = (HERE / "T1_fresh_rows.jsonl").read_text(encoding="utf-8").split("\n")[:800]
    (SUB / "T0_candidates.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")
    shutil.copy(HERE / "T1_fresh_claude_blind_labels_D1600.csv", SUB / "T0_claude_blind_labels_D1600.csv")
    import deed_reading_t0_score as g
    g.LAB = SUB
    g.main()
else:
    import T1_3_translator as t
    t.HERE = SUB
    t.OUT = SUB / "T1_3_results_qwen3.5_9b.jsonl"
    t.run(a) if a.mode == "run" else t.score()
