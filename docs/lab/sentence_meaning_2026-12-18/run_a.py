"""Reader A: today's word gate (literal_will.classify -> dispatcher's weak-intent drop -> hand bound; _look/_move also
parse, on a stubbed sensorium that cannot act). Usage: python run_a.py WORKTREE   (a throwaway copy of the repo).
Other families' own hand parse is NOT run, so for them this is an upper bound on what would act."""
import os, re, sys, time
from pathlib import Path
WT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(WT)); os.chdir(WT)
sys.path.append(str(Path(__file__).resolve().parent))
from core import literal_will as lw, dispatch as dp  # noqa: E402
assert str(WT).lower() in str(Path(lw.__file__).resolve()).lower()
from common import load, dump  # noqa: E402

class Stub:
    state = {"location": "study"}
    def look(self, *a, **k): return "ok"
    def move(self, *a, **k): return "ok"
    def standpoint_move(self, *a, **k): return "ok"
stub = Stub()
dp._sens = lambda: stub
WEAK = re.compile(r"\b(perhaps|maybe|might|could|would like to|i wonder|someday|one day)\b")
rows = load()
import nodes.inner_monologue_node  # noqa: E402,F401  (load cost outside the timing)
preds = []
for r in rows:
    t0 = time.perf_counter()
    stub.state["location"] = r["location"] or "study"
    acts, readings = [], []
    for c in lw.classify(r["text"], "", location=stub.state["location"]):
        readings.append((c["family"], c["verdict"]))
        fam = c["family"]
        if c["verdict"] != "DEED" or fam not in dp._BY_FAMILY or WEAK.search((c.get("clause") or "").lower()):
            continue
        if fam in ("look", "move") and not dp._BY_FAMILY[fam].fn(r["text"], ""):
            continue
        acts.append(fam)
    preds.append(dict(id=r["id"], acts=acts, readings=readings, secs=time.perf_counter() - t0))
dump("A", preds)
print("A done", len(preds), "acting", sum(bool(p["acts"]) for p in preds), "hands", len(dp._BY_FAMILY))
