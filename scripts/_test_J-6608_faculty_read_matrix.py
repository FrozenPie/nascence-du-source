"""_test_J-6608_faculty_read_matrix.py -- the writer-without-reader census on a small made-up tree.

Pure AST on a temp directory: imports nothing from core/, calls no model, needs no lab isolation and writes nothing
outside its own temp dir (it checks that the scanned tree is byte-for-byte unchanged).

  python scripts/_test_J-6608_faculty_read_matrix.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import faculty_read_matrix as frm  # noqa: E402

FILES = {
    "core/__init__.py": "",
    "nodes/__init__.py": "",
    "core/store_util.py": '''
import json
def append_jsonl(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row))
def read_rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]
def save_json(name, obj):
    from pathlib import Path
    p = Path(__file__).parent.parent / "data" / name
    p.write_text(json.dumps(obj))
''',
    "core/mood.py": '''
import json
from pathlib import Path
_DATA = Path(__file__).parent.parent / "data"
_LOG = _DATA / "mood_log.jsonl"
_STATE = _DATA / "mood_state.json"
def tick(v):
    with open(_LOG, "a") as f:
        f.write(str(v))
    tmp = _STATE.with_suffix(".tmp"); tmp.write_text(json.dumps({"v": v})); tmp.replace(_STATE)
def level():
    return json.loads(_STATE.read_text())
''',
    "core/recall_arm.py": '''
from pathlib import Path
from core.store_util import append_jsonl, read_rows, save_json
from core import mood
DATA = Path("data")
def serve(row):
    append_jsonl(DATA / "recall_served.jsonl", row)       # written through a helper, read by nobody
    save_json("recall_index.json", {})                    # bare name, the helper builds the path
    return read_rows(mood._STATE)                         # memory reads what affect wrote
''',
    "core/school.py": '''
import os
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
def drill(row):
    with open(os.path.join(DATA, "math_drill_log.jsonl"), "a") as f:
        f.write(row)
    with open(os.path.join(DATA, "training", "school.jsonl"), "a") as f:
        f.write(row)
''',
    "core/competence_x.py": '''
from pathlib import Path
from core.store_util import read_rows
def deeds(data=Path("data")):
    out = []
    for domain, name in (("mathematics", "math_drill_log.jsonl"), ("music", "music_drill_log.jsonl")):
        out += read_rows(data / name)
    return out
''',
    "core/study.py": '''
from pathlib import Path
STUDY = Path(__file__).resolve().parent.parent / "data" / "Study"
def write_work(n, text):
    (STUDY / f"WORK_{n}.md").write_text(text)
def works():
    return sorted(STUDY.glob("WORK_*.md"))
''',
    "core/night_queue.py": '''
from pathlib import Path
def _paths(data=None):
    data = data or Path("data")
    return {"pending": data / "arrivals_pending.jsonl", "state": data / "night_state.json"}
def record(row):
    with _paths()["pending"].open("a") as f:
        f.write(row)
def state():
    return _paths()["state"].read_text()
''',
    "core/memory/__init__.py": "",
    "core/memory/store.py": '''
import sqlite3
from pathlib import Path
DB = Path(__file__).parent.parent.parent / "data" / "memory" / "x.db"
def init():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS fragments (id INTEGER, text TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS world_context (id INTEGER)")
    c.execute("INSERT INTO fragments VALUES (?, ?)", (1, "a"))
    c.execute("INSERT INTO world_context VALUES (?)", (1,))
    # we create table for nothing here; this is prose and must not become a table
''',
    "nodes/dream_node.py": '''
import sqlite3
from core.memory import store
class DreamNode:
    def __init__(self):
        self._log = store.DB.parent.parent / "dream_log.jsonl"
    def run(self):
        c = sqlite3.connect(store.DB)
        rows = c.execute("SELECT text FROM fragments").fetchall()
        self._write(self._log, rows)
    def _write(self, path, rows):
        with path.open("a") as f:
            f.write(str(rows))
''',
}


def _digest(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        h.update(p.relative_to(root).as_posix().encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def main() -> int:
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ((" -- " + str(detail)) if (detail and not cond) else ""))
        if not cond:
            fails.append(name)

    with tempfile.TemporaryDirectory(prefix="J-6608_") as td:
        root = Path(td) / "tree"
        for rel, text in FILES.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        before = _digest(root)
        c, rows, fac_of = frm.build(root)
        by = {r["store"]: r for r in rows}
        S = frm.summarise(rows)
        orphans = {r["store"] for r in S["orphans"]}

        check("no module failed to parse", not c.syntax_errors, c.syntax_errors)
        check("mood_log.jsonl: direct writer, no reader", "mood_log.jsonl" in orphans and by["mood_log.jsonl"]["write_grade"] == ["direct"],
              by.get("mood_log.jsonl"))
        ms = by.get("mood_state.json", {})
        check("mood_state.json: atomic tmp.replace counted as a write", ms.get("writers") == ["core.mood"], ms.get("writers"))
        check("mood_state.json: read by its writer and, through an imported constant and a helper, by memory",
              ms.get("readers") == ["core.mood", "core.recall_arm"] and "memory" in ms.get("reader_faculties", []), ms)
        check("mood_state.json: counted as affect -> memory", any(r["store"] == "mood_state.json" for r in S["cross_named"]))
        rs = by.get("recall_served.jsonl", {})
        check("recall_served.jsonl: writer found through a helper parameter, attributed to the caller",
              rs.get("writers") == ["core.recall_arm"] and rs.get("write_grade") == ["helper"] and "recall_served.jsonl" in orphans, rs)
        ri = by.get("recall_index.json", {})
        check("recall_index.json: bare name joined to the directory the helper builds", ri.get("writers") == ["core.recall_arm"], sorted(by))
        md = by.get("math_drill_log.jsonl", {})
        check("math_drill_log.jsonl: os.path.join writer in school, for-tuple reader in self-model",
              md.get("writers") == ["core.school"] and md.get("readers") == ["core.competence_x"]
              and md.get("reader_faculties") == ["self-model"], md)
        check("music_drill_log.jsonl: read with no writer", any(r["store"] == "music_drill_log.jsonl" for r in S["read_only"]))
        tl = by.get("training/school.jsonl", {})
        check("training/school.jsonl: classed as a training log", tl.get("class") == "training log" and "training/school.jsonl" in orphans, tl)
        wk = by.get("Study/WORK_*.md", {})
        check("Study/WORK_*.md: f-string writer and glob reader are one store", wk.get("writers") == ["core.study"] and wk.get("readers") == ["core.study"], wk)
        check("dict of paths picked by key: pending is written only, state is read only",
              "arrivals_pending.jsonl" in orphans and not by.get("night_state.json", {}).get("writers")
              and by.get("night_state.json", {}).get("readers") == ["core.night_queue"],
              (by.get("arrivals_pending.jsonl"), by.get("night_state.json")))
        fr = by.get("sql:fragments", {})
        check("sql:fragments: written by memory, read by dreams", fr.get("writers") == ["core.memory.store"] and fr.get("readers") == ["nodes.dream_node"], fr)
        check("sql:world_context: a table with a writer and no reader", "sql:world_context" in orphans)
        check("prose 'create table for' is not a table", "sql:for" not in by, [k for k in by if k.startswith("sql:")])
        dl = by.get("dream_log.jsonl", {})
        check("dream_log.jsonl: self.attribute path into a method parameter", dl.get("writers") == ["nodes.dream_node"] and "dream_log.jsonl" in orphans, dl)
        check("the .db file is not listed as a writer-without-reader store", "memory/x.db" not in orphans)
        check("matrix: affect row has one store read by memory", S["matrix"]["affect"]["memory"] == 1, S["matrix"]["affect"])
        check("matrix: memory row counts sql:fragments under dreams", S["matrix"]["memory"]["dreams"] == 1, S["matrix"]["memory"])
        check("faculty rules: mood=affect, dream_node=dreams, store_util=infrastructure",
              fac_of("core.mood") == "affect" and fac_of("nodes.dream_node") == "dreams" and fac_of("core.store_util") == frm.INFRA)
        check("faculty override is honoured", frm.faculty_of("core/mood", {"core/mood": "social"}) == "social")

        # the command-line run writes only under --out-dir and --report
        out = Path(td) / "out"
        r = subprocess.run([sys.executable, str(HERE / "faculty_read_matrix.py"), "--root", str(root), "--out-dir", str(out),
                            "--report", str(out / "report.md"), "--offline-dirs", ""], capture_output=True, text=True)
        check("command line exits 0", r.returncode == 0, r.stderr[-400:])
        check("outputs written", all((out / n).is_file() for n in ("faculty_read_matrix.json", "module_faculty.tsv", "report.md")))
        check("the scanned tree is unchanged (read-only)", _digest(root) == before)
        check("no core or nodes module was imported", not any(k == "core" or k.startswith(("core.", "nodes.")) for k in sys.modules))

    print("\n%d failed" % len(fails) if fails else "\nALL PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
