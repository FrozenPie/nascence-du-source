"""J-5153: rerun the J-4962 list-limit census without overwriting its CSV files, then pre-sort tier C.

    python docs/lab/J-5153_tierC_census.py [OUT_DIR]

Read-only on the repo. Runs docs/lab/J-4962_data/list_limit_census.py with its output folder pointed at OUT_DIR
(default docs/lab/J-5153_data), then writes tierC_sorted.csv there: every tier C row with one extra column `pre`:
  NOPROMPT_PATTERN  the code line itself is a log call, an id/hash/key, a telemetry or stored-record field, a compare
  READ              needs a human read (everything else)
The pattern is a reading aid only. A row marked NOPROMPT_PATTERN was not traced.
"""
import csv, re, sys, collections, io, contextlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "docs" / "lab" / "J-4962_data" / "list_limit_census.py"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "lab" / "J-5153_data"
OUT.mkdir(parents=True, exist_ok=True)

code = SRC.read_text(encoding="utf-8")
code = code.replace("HERE = Path(__file__).resolve().parent\nROOT = HERE.parent.parent.parent",
                    "HERE = _J5153_OUT\nROOT = _J5153_ROOT")
assert "_J5153_OUT" in code, "census script layout changed"
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(code, str(SRC), "exec"), {"_J5153_OUT": OUT, "_J5153_ROOT": ROOT, "__name__": "census"})
print(buf.getvalue().splitlines()[0])
print([l for l in buf.getvalue().splitlines() if l.startswith("text_slices")][0])

NOP = re.compile(
    r"log(ger)?\.(debug|info|warning|error|exception)|_log\(|\.log\(|print\(|uuid|hexdigest|sha1|sha256|md5|"
    r"\.startswith\(|\.endswith\(|== |!= | in seen|_key|key=|\bkey\b|_id\b|\bid\b|\"id\"|'id'|"
    r"isoformat|strftime|\bts\b|_ts\b|timestamp|\[:10\]|\[:19\]|\[:16\]|"
    r"json\.dumps|\.write\(|\"error\"|'error'|repr\(|type\(e|exc|str\(e\)|traceback|"
    r"_shadow|telemetry|metric|\.lower\(\)\[:|sig\b|signature|fingerprint|dedupe|slug", re.I)
rows = []
for name in ("list_limits.csv", "text_slices_other.csv"):
    with open(OUT / name, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["tier"] == "C":
                r["set"] = "LIST" if name.startswith("list") else "TEXT"
                r["pre"] = "NOPROMPT_PATTERN" if NOP.search(r["code"]) else "READ"
                rows.append(r)
with open(OUT / "tierC_sorted.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["set", "pre", "tier", "file", "line", "function", "kind", "bound", "census", "code"])
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: (r["file"], int(r["line"]))))
c = collections.Counter((r["set"], r["pre"]) for r in rows)
print("tier C:", dict(sorted(c.items())))
per = collections.Counter(r["file"] for r in rows if r["pre"] == "READ")
print("READ rows per file (top 40):", ", ".join(f"{f} {n}" for f, n in per.most_common(40)))
print("files with READ rows:", len(per))
