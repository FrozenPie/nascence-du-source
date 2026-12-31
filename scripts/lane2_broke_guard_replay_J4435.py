"""J-4435 / F-5143 offline replay of core.lane2._broke_guard_reason over the post-10-19 broke rows of
data/lane2_shadow.jsonl (read-only, no hub calls). Run from the worktree: python scripts/lane2_broke_guard_replay_J4435.py"""
import sys, json, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import core  # before lab_env
from core import lane2
SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence/data/lane2_shadow.jsonl")
# hand labels (index in the ts-ordered list of post-10-19 strict broke rows): the 9 overcalls of F-5143
OVER = {2, 6, 7, 9, 11, 13, 14, 19, 20}
cut = datetime.datetime(2026, 10, 19).timestamp()
rows = []
for l in SRC.open(encoding="utf-8"):
    try:
        r = json.loads(l)
    except Exception:
        continue
    if r.get("prior_verdict") == "broke" and r.get("prior_contradicted_how") and r["ts"] >= cut:
        rows.append(r)
caught = lost = 0
for i, r in enumerate(rows):
    g = lane2._broke_guard_reason(r["judged_expect"] or "", r["percept_lines"] or "", r["prior_contradicted_why"])
    tag = "OVERCALL" if i in OVER else "clear"
    if g:
        print(i, tag, "->", g, "|", (r["judged_expect"] or "")[:70])
    caught += bool(g and i in OVER)
    lost += bool(g and i not in OVER)
print("rows", len(rows), "overcalls caught", caught, "of", len(OVER), "clear rows lost", lost, "of", len(rows) - len(OVER))
