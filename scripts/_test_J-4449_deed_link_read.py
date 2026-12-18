"""J-4449: scripts/deed_link_shadow_read.py on temp data (temp sqlite, temp ledger), and the logger's whole-text row.
Nothing under the real data/ is read or written. Run: python scripts/_test_J-4449_deed_link_read.py (exit 0 = pass)."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deed_link_shadow_read as rd   # noqa: E402

FAILS = []


def check(label, cond):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        FAILS.append(label)


long_text = "a letter " * 80
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE memory_fragments (content TEXT, origin TEXT, timestamp REAL)")
con.execute("CREATE TABLE activity_events (ts REAL, action_type TEXT, target TEXT)")
con.execute("INSERT INTO memory_fragments VALUES (?,?,?)", (long_text, "letter", 1000.1234))
base = {"stand_id": "s1", "stand_statement": "I will write", "candidate_type": "deed", "candidate_origin": "letter",
        "ts": 2000.0, "model": "m", "overlap_fired": True}
rows = [dict(base, candidate_ref="a", candidate_ts=1000.123, candidate_text=long_text[:300], verdict="not_linked",
             error=None),
        dict(base, candidate_ref="b", candidate_ts=5.0, candidate_text="x" * 300, verdict="linked", error=None),
        dict(base, candidate_ref="c", candidate_ts=6.0, candidate_text="y", verdict="unclear", error="ValueError")]
key = [{"id": "C1", "stand_id": "s1", "candidate_ref": "a", "judge_verdict": "not_linked", "overlap_fired": True},
       {"id": "C2", "stand_id": "s1", "candidate_ref": "b", "judge_verdict": "linked", "overlap_fired": False}]
ledger = [{"event": "formed", "id": "s1", "ts": 900.0, "statement": "I will write", "scope": "a letter"}]

s = rd.summary(rows)
check("unclear share with and without error rows", s["unclear_share_all"] == 0.333
      and s["unclear_share_without_errors"] == 0.0 and s["error_rows"] == 1)
pack = rd.whole_pack(key, rows, con, ledger)
check("deed recovered whole from the database", pack[0]["candidate"] == long_text and pack[0]["candidate_whole"])
check("an unrecoverable cut text is marked", pack[1]["candidate_whole"] is False)
check("the pack carries nothing from the judge", not any("verdict" in k or "overlap" in k for r in pack for k in r))
res = rd.score([{"id": "C1", "label": "not_linked"}, {"id": "C2", "label": "linked"}], key, rows)
check("score: full agreement passes", res["all"]["agreement"] == 1.0 and res["all"]["pass"] and res["m"]["n"] == 2)
res = rd.score([{"id": "C1", "label": "linked"}, {"id": "C2", "label": "not_linked"}], key, rows)
check("score: disagreement fails", res["all"]["agree"] == 0 and not res["all"]["pass"])
print("FAILED" if FAILS else "ALL PASS")
raise SystemExit(1 if FAILS else 0)
