"""J-5046 (F-5792): partial NUL lines inside a .jsonl are detected, copied-with-warning, and survive the restore drill."""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
import backup_memory as bm, restore_drill as rd

t = Path(tempfile.mkdtemp(prefix="j5046_"))
good = [json.dumps({"i": i}) + "\r\n" for i in range(5000)]
bad = good[:]; bad[1234] = "\x00" * 20 + bad[1234][20:] if len(bad[1234]) > 20 else "\x00" * 8 + "\r\n"
bad[4999] = "\x00\x00" + bad[4999]
f = t / "x.jsonl"; f.write_bytes("".join(bad).encode())
assert bm.source_damage(f) is None                       # old check cannot see it
n, found = bm.nul_run_lines(f, chunk=1000)               # small chunk forces boundary handling
assert n == 2 and [x[0] for x in found] == [1235, 5000], (n, found)
g = t / "g.jsonl"; g.write_bytes("".join(good).encode())
assert bm.nul_run_lines(g, chunk=1000) == (0, [])
assert bm.nul_run_lines(t / "a.json") == (0, [])
# no trailing newline on a damaged final line
h = t / "h.jsonl"; h.write_bytes(b'{"a":1}\n\x00\x00\x00{"b"')
assert bm.nul_run_lines(h)[0] == 1
# backup_state copies, records, still counts
data, dest = t / "data", t / "dest"; data.mkdir()
(data / "co_recall_ledger.jsonl").write_bytes(f.read_bytes())
bm.STATE_FILES = ("co_recall_ledger.jsonl",)
assert bm.backup_state("20260101_000000", data=data, dest=dest) == 1
man = json.loads((dest / "state_20260101_000000" / "_backup_manifest.json").read_text())
assert man["damaged_lines"]["co_recall_ledger.jsonl"]["count"] == 2 and "co_recall_ledger.jsonl" in man["copied"]
# drill: WARN, not FAIL; a NUL-free bad line still FAILs
w = t / "w"; w.mkdir()
rows = rd.drill(dest / "state_20260101_000000", w)
assert rows[0][1] is True and "WARN: 2" in rows[0][2], rows
k = t / "k.jsonl"; k.write_bytes(b'{"a":1}\nnot json\n')
assert rd.load_one(k)[0] is False
print("J-5046 OK")
