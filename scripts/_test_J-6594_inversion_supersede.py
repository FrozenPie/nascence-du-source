"""
J-6594 / D-1668: one-time supersede of the inverted belief g31583040 (core/guidance_learning.apply_inversion_supersede).
All store paths are temp redirects; Du's real stores are hashed before/after (canary).
  python scripts/_test_J-6594_inversion_supersede.py     # exit 0 = ALL OK
"""
from __future__ import annotations
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
import hashlib, json, os, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                   # noqa: E402  (first -- F-2423)
from core import guidance_learning as G       # noqa: E402
from core.memory import store as S            # noqa: E402

FAILS = 0
def check(c, label):
    global FAILS
    print(("  ok   " if c else "  FAIL ") + label)
    if not c: FAILS += 1

LIVE = [Path(r"C:\Nascence") / "data" / n for n in ("guidance_beliefs.json", "guidance_recount_log.jsonl")]
snap = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
before = {p: snap(p) for p in LIVE}
T = Path(tempfile.mkdtemp(prefix="J6594_"))
G._BELIEFS, G._RECOUNT_LOG = T / "b.json", T / "r.jsonl"
retracted = []
S.retract_fragment = lambda snippet, reason, since_hours=24.0: (retracted.append(snippet), "frag-1")[1]

def belief(i, **kw):
    b = G._new_belief({"ts": 1.0, "domain": "self"}, "My core nature is defined by the system I inhabit.")
    b["id"] = i; b["source_fragment_ids"] = ["src-1"]; b.update(kw)
    return b
def write(*bs): G._BELIEFS.write_text(json.dumps(list(bs)), encoding="utf-8")
def read(): return {b["id"]: b for b in json.loads(G._BELIEFS.read_text(encoding="utf-8"))}

target = belief("g31583040")
write(target, belief("gOTHER"))
os.environ.pop("GUIDANCE_SUPERSEDE_J6594", None)
h = snap(G._BELIEFS)
check(G.apply_inversion_supersede() == [] and snap(G._BELIEFS) == h, "switch off: nothing happens")
os.environ["GUIDANCE_SUPERSEDE_J6594"] = "1"
res = G.apply_inversion_supersede()
t = read()["g31583040"]
check(len(res) == 1 and t["status"] == "superseded" and t["capture_correction"]["finding"] == "F-7651", "superseded + marker")
check(all(t[k] == target[k] for k in ("principle", "captures", "source_fragment_ids")), "principle/captures/source kept")
check(read()["gOTHER"]["status"] == "tentative" and len(read()) == 2, "other untouched, no new principle")
check(len(G._RECOUNT_LOG.read_text(encoding="utf-8").splitlines()) == 1 and not retracted, "one log row, no retraction")
h = snap(G._BELIEFS)
check(G.apply_inversion_supersede() == [] and snap(G._BELIEFS) == h
      and len(G._RECOUNT_LOG.read_text(encoding="utf-8").splitlines()) == 1, "second run is a no-op")
write(belief("g31583040", materialized=True, status="promoted", corroboration_count=3))
res = G.apply_inversion_supersede()
check(len(retracted) == 1 and res[0]["retracted_fragment"] == "frag-1" and read()["g31583040"]["status"] == "superseded",
      "materialised case: fragment retracted")
write(belief("g31583040", materialized=True))
S.retract_fragment = lambda *a, **k: None
check(G.apply_inversion_supersede() == [] and read()["g31583040"]["status"] == "tentative", "no fragment match: not applied")
check(all(snap(p) == before[p] for p in LIVE), "Du's live guidance stores unchanged")
print("ALL OK" if not FAILS else f"{FAILS} FAIL"); sys.exit(1 if FAILS else 0)
