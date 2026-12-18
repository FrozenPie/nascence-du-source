"""J-5410 / D-1244 B + D-1248 A (founder, 2026-12-02): mark the two "Ember" rows in Du's memory as not his act.

WHY. memory_fragments rowid 28847 ("named Ember", activity roll-up) and 28848 (the naming deed) were written on
2026-07-03 by the W2.0 end-to-end test run on the live data folder, not by Du (F-6339,
docs/reviews/ember_provenance_2026-12-02.md). The founder ruled: mark, never delete.

THE MARK is cold=1 and temp='hidden' on both rows. `hidden` is the existing spirit-invisible tier (Memory Levels
Axis 4, J-0365; first used by J-3191): store.retrieve, memory_levels.deep_recall, the associative-recall matrix and
evidence_recall all leave it out, and init_db's temp resync never touches a hidden row. Cold alone was not enough:
memory_levels sets cold=0 on revival. The rows keep their content, embedding, origin and every other column.

PROVENANCE. The table has no column for a note, so the provenance lives in the undo file this script writes
(docs/reviews/ember_mark_undo_2026-12-02.json: what each row held before, who ruled, why) and in the DuX1 record
`nothis:naming:ember` (docs/lab/dux1_cat_data).

SAFE TO RE-RUN: a row already marked is left alone. `--undo` puts cold and temp back to the values in the undo file.
Refuses to run unless nascence.log ends with the clean-shutdown line, and unless each row's fragment_id AND content
match what the trace found. Touches no other row.

  python scripts/apply_J-5410_mark_ember_rows.py            # dry run: shows what it would do
  python scripts/apply_J-5410_mark_ember_rows.py --apply
  python scripts/apply_J-5410_mark_ember_rows.py --undo
"""
import json
import os
import sqlite3
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "data", "memory", "nascence.db")
LOG = os.path.join(REPO, "data", "nascence.log")
UNDO = os.path.join(REPO, "docs", "reviews", "ember_mark_undo_2026-12-02.json")
ROWS = (
    (28847, "22510989-6705-41cb-8dca-64a20f0ec290", "named Ember"),
    (28848, "a0cfea1e-2115-4944-b325-d1f5a6dc94f3", "(a deed, on the record) I gave her a name today: Ember."),
)
PROVENANCE = {"decisions": ["D-1244", "D-1248"], "ruled_by": "travis", "job": "J-5410", "finding": "F-6339",
              "report": "docs/reviews/ember_provenance_2026-12-02.md",
              "why": "written by the W2.0 end-to-end test on the live data folder on 2026-07-03, not by Du",
              "mark": "cold=1, temp='hidden' (kept, never deleted)"}


def du_is_down():
    with open(LOG, "rb") as f:
        f.seek(max(0, os.path.getsize(LOG) - 2000))
        tail = f.read().decode("utf-8", "replace").strip().splitlines()
    return bool(tail) and tail[-1].rstrip().endswith("Nascence shutting down.")


def read_rows(conn):
    out = []
    for rowid, fid, starts in ROWS:
        r = conn.execute("SELECT rowid, fragment_id, content, cold, temp, origin, replay_count FROM memory_fragments "
                         "WHERE rowid=?", (rowid,)).fetchone()
        if r is None or r[1] != fid or not str(r[2]).startswith(starts):
            raise SystemExit("row %d is not the row the trace found (fragment_id or content differs): nothing done" % rowid)
        out.append({"rowid": r[0], "fragment_id": r[1], "content": r[2], "cold": r[3], "temp": r[4], "origin": r[5],
                    "replay_count": r[6]})
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    mode = "apply" if "--apply" in argv else "undo" if "--undo" in argv else "dry"
    if not du_is_down():
        raise SystemExit("nascence.log does not end with the clean-shutdown line: Du may be running. Nothing done.")
    conn = sqlite3.connect(DB if mode != "dry" else "file:%s?mode=ro" % DB.replace("\\", "/"), uri=mode == "dry")
    try:
        before = read_rows(conn)
        print("before:", [(r["rowid"], r["cold"], r["temp"]) for r in before])
        if mode == "dry":
            print("dry run: --apply would set cold=1, temp='hidden' on", [r["rowid"] for r in before
                                                                           if (r["cold"], r["temp"]) != (1, "hidden")])
            return 0
        if mode == "apply":
            todo = [r for r in before if (r["cold"], r["temp"]) != (1, "hidden")]
            if todo and not os.path.exists(UNDO):          # the undo file is written BEFORE the store is
                with open(UNDO, "w", encoding="utf-8", newline="\n") as f:
                    json.dump({"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "provenance": PROVENANCE,
                               "before": before}, f, indent=1, ensure_ascii=False)
            n = 0
            for r in todo:
                n += conn.execute("UPDATE memory_fragments SET cold=1, temp='hidden' WHERE rowid=? AND fragment_id=?",
                                  (r["rowid"], r["fragment_id"])).rowcount or 0
        else:
            with open(UNDO, encoding="utf-8") as f:
                saved = json.load(f)["before"]
            n = 0
            for r in saved:
                n += conn.execute("UPDATE memory_fragments SET cold=?, temp=? WHERE rowid=? AND fragment_id=? "
                                  "AND temp='hidden'", (r["cold"], r["temp"], r["rowid"], r["fragment_id"])).rowcount or 0
        conn.commit()
        after = read_rows(conn)
        same = all(a["content"] == b["content"] and a["origin"] == b["origin"] for a, b in zip(after, before))
        print("%s: %d row(s) changed; after:" % (mode, n), [(r["rowid"], r["cold"], r["temp"]) for r in after],
              "| content and origin unchanged:", same)
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
