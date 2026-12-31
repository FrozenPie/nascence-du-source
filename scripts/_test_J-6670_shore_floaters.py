"""J-6670: the floater delivery is off by default, dry writes no world store, on is bounded and takeable back.
Run: python scripts/_test_J-6670_shore_floaters.py (temp stores only)."""
import importlib.util, os, pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(ROOT).lower() in str(pathlib.Path(core.__file__).resolve()).lower(), core.__file__
from core import profile, shore_floaters as sf, world_objects as wo, world_substrate as ws

tmp = pathlib.Path(tempfile.mkdtemp(prefix="J-6670_"))
profile.guard_path = lambda p: p                      # every store below points into tmp
ws._SUBSTRATE_F, wo._OBJECTS_F, sf._LOG = tmp / "sub.json", tmp / "obj.json", tmp / "floaters.jsonl"
assert not str(wo._OBJECTS_F).startswith(str(ROOT))
fails = []
def chk(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond: fails.append(name)

t0 = 1_800_000_000.0
os.environ.pop("NASCENCE_SHORE_FLOATERS", None)
chk("off by default", sf.tick(t0) is None and not sf._LOG.exists())
os.environ["NASCENCE_SHORE_FLOATERS"] = "dry"
chk("dry logs", sf.tick(t0) == "dry" and len(sf._rows()) == 1)
chk("dry writes no world store", not ws._SUBSTRATE_F.exists() and not wo._OBJECTS_F.exists())
chk("dry rate limited", sf.tick(t0 + 3600) is None)
os.environ["NASCENCE_SHORE_FLOATERS"] = "1"
ids = [sf.tick(t0 + i * sf.INTERVAL_S) for i in range(6)]
made = [i for i in ids if i]
chk("bounded to MAX_PRESENT", len(made) == sf.MAX_PRESENT)
chk("all float", all(wo._density_of(i) < 1.0 for i in made))
chk("all in the tideline band", all(wo.pos_of(i)[1] >= 8.5 for i in made))
chk("the sea can take one back", wo.reclaim(made[0], cause="test") and wo.pos_of(made[0]) is None)
chk("then another arrives", bool(sf.tick(t0 + 10 * sf.INTERVAL_S)))
for r in sf._rows():
    print("    ", r["mode"], r["object_class"], r.get("name", ""), r.get("density", ""))
print("ALL OK" if not fails else "FAILED"); sys.exit(1 if fails else 0)
