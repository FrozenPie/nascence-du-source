"""Hermetic test for J-5946 (DuX1 S3): core.dux1n_door. Temp-path volume, no live data, no model calls."""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # BEFORE lab_env
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import dux1n_door as door, flow_switch
from scripts.dux1n import model as M

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

tmp = Path(tempfile.mkdtemp(prefix="J-5946_"))
door._VOL_DIR = tmp / "dux1n"
door._TIMING_F = tmp / "timing.jsonl"
flow_switch._SWITCH_F = tmp / "flow_switches.json"
def sw(v):
    flow_switch._SWITCH_F.write_text(json.dumps({"dux1n_door": v}))
    flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})
flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})

def rec(i, **kw):
    r = M.text_block("thought number %d" % i, by="script", who="j5946_test", via="test/1", src="test:%d" % i,
                     conf=0.5, visibility="lab", at=1797000000.0 + i)
    r.update(kw)
    return r

check("switch registered", "dux1n_door" in flow_switch.SWITCHES)
# off by default
check("off: submit False", door.submit(rec(0)) is False)
check("off: no thread, no files", door._state["thread"] is None and not door._VOL_DIR.exists())
check("off: reconcile None", door.reconcile() is None)

sw(True)
# envelope refusals
for f in ("by", "who", "via", "src", "conf"):
    r = rec(1); r.pop(f)
    check("refused without %s" % f, door.submit(r) is False)
check("refused conf bool", door.submit(rec(1, conf=True)) is False)
check("refused conf negative", door.submit(rec(1, conf=-0.1)) is False)
check("refusals counted", door.stats()["refused"] == 7)

# writes
N = 200
check("queued", all(door.submit(rec(i)) for i in range(2, 2 + N)))
top = rec(9999, conf=1.0)
check("conf 1.0 accepted at the door (capped)", door.submit(top) is True)
bad = rec(5000, k="nonsense")
door.submit(bad)
check("commit", door.commit())
st = door.stats()
check("written %d" % (N + 1), st["written"] == N + 1)
check("bad record counted not fatal", st["refused"] == 8 and st["failed"] >= 1)
check("write time logged", st["mean_ms"] > 0 and st["ms_max"] >= st["mean_ms"])
vol = Path(door.volume_path())
jl = (vol / "text" / "journal.jsonl").read_text(encoding="utf-8").splitlines()
check("journal beside the volume holds every record", len(jl) == N + 1)
last = json.loads(jl[-1])
check("conf never 1.0 (0.9999)", last["conf"] == 0.9999)
check("author source conf on every journal line", all(all(json.loads(l).get(f) not in (None, "") for f in
      ("by", "who", "via", "src", "conf")) for l in jl))
res = door.reconcile()
check("reconcile ok on a clean volume", res is not None and res["ok"] and res["last_seq"] == N + 1)
check("check.log written", (vol / "text" / "check.log").exists())

# timing file
door.FLUSH_S = 0.0
door.submit(rec(7000)); door.commit(); time.sleep(1.5)
door.close()
check("timing rows written", door._TIMING_F.exists() and json.loads(door._TIMING_F.read_text().splitlines()[-1])["written"] >= N)
check("closed: worker gone", door._state["thread"] is None)

# recovery: a torn tail frame is repaired from the journal on the next open
from scripts.dux1n import fmt
tails = sorted((vol / "tail").iterdir())
raw = tails[-1].read_bytes()
tails[-1].write_bytes(raw[:-9])
door._stats.update(written=0, ms_total=0.0, ms_max=0.0)
door.submit(rec(8000)); door.commit()
res = door.reconcile()
check("torn tail recovered from journal, volume agrees", res is not None and res["ok"])
check("no record lost across the tear", res["last_seq"] >= N + 2)
door.close()

# recovery: journal ahead of the tail (killed between the two writes)
tails = sorted((vol / "tail").iterdir())
n_before = len((vol / "text" / "journal.jsonl").read_text(encoding="utf-8").splitlines())
extra = door_line = None
from scripts.dux1n.jcs import canon_jcs
r = rec(8100); r["seq"] = n_before + 1
(vol / "text" / "journal.jsonl").open("ab").write(canon_jcs(r).encode("utf-8") + b"\n")
info = door.recover()
check("recover reports the journal catch-up", any("journal ran past the tail" in n for n in info["notes"]))
check("recover leaves last_seq at journal end", info["last_seq"] == n_before + 1)
door.submit(rec(8200)); door.commit()
res = door.reconcile()
check("agrees after journal catch-up", res is not None and res["ok"])
door.close()

# reconcile detects a disagreement
jp = vol / "text" / "journal.jsonl"
lines = jp.read_bytes().split(b"\n")
lines[3] = lines[3].replace(b"thought number", b"thought NUMBER")
jp.write_bytes(b"\n".join(lines))
from scripts.dux1n.prove import check_volume
bad = check_volume(str(vol), log_result=False)
check("reconcile catches a changed journal line", not bad["ok"])

# fail open: the volume is held by another writer
vol2 = tmp / "locked"
door._VOL_DIR = vol2
door._stats.update(written=0, failed=0, dropped=0)
from scripts.dux1n.writer import Writer
holder = Writer(str(vol2 / "du_live.dux1n"), name="du_live", create=True) if (os.makedirs(vol2, exist_ok=True) or True) else None
check("locked volume: submit does not raise", door.submit(rec(1)) in (True, False))
door.commit(); time.sleep(0.5)
st = door.stats()
check("locked volume: counted, no write, no crash", st["written"] == 0 and st["failed"] >= 1)
holder.close()
door.close()

# fail open: switch flipped off mid-run
sw(False)
check("off again: submit False", door.submit(rec(3)) is False)
door.close()
import subprocess
out = subprocess.run([sys.executable, "-c", "import core.dux1n_door as d, sys; assert 'scripts.dux1n' not in sys.modules"], cwd=str(ROOT))
check("import of the door loads no format code", out.returncode == 0)
print("ALL PASS" if ok_all else "SOME FAILED")
sys.exit(0 if ok_all else 1)
