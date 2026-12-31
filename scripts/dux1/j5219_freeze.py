"""J-5219 step 4: freeze the question set (sha256 sidecar) after the leakage check, before any method.
Usage: python j5219_freeze.py QUESTIONS_CANDIDATES_JSON LEAKAGE_JSON OUT_FROZEN_JSON"""
import hashlib, json, sys
sys.stdout.reconfigure(encoding="utf-8")
QC, LK, OUT = sys.argv[1:4]
Q = json.load(open(QC, encoding="utf-8")); L = json.load(open(LK, encoding="utf-8"))
verd = {k: {"verdict": v["verdict"], "testable": v["testable"], "n_questions": v["n_questions"], "why": v["why"], "embedding_flag": v["embedding_flag"]} for k, v in L["strata"].items()}
body = {"protocol": "frozen after the leakage check and before any retrieval method was run (J-5219)", "prereg": "docs/lab/J-5219_data/PREREG.md",
        "ground_truth_set_by": "Claude (Sonnet 5.5), job J-5219, by the truth rules in PREREG.md from the DB copy; NOT a founder label; no human checked these.",
        "candidates": "all 210,092 fragments of the DB copy", "stats": Q["stats"], "per_cell_cap": Q["per_cell_cap"], "df_max": Q["df_max"],
        "strata_verdicts": verd, "questions": Q["questions"]}
raw = json.dumps(body, indent=1, sort_keys=True)
open(OUT, "w", encoding="utf-8").write(raw)
sha = hashlib.sha256(raw.encode()).hexdigest()
open(OUT.replace(".json", ".sha256"), "w").write(sha + "  " + OUT.replace("\\", "/").split("/")[-1] + "\n")
print("sha256", sha, "questions", len(Q["questions"]))
for k, v in sorted(verd.items()): print(k, v["n_questions"], v["verdict"], "testable" if v["testable"] else "NOT testable", v["why"])
