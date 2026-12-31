"""J-6272 / F-7359: bed_summary skips dead weeds, says a repeated dead crop once with a count. Temp copy only."""
import json, shutil, sys, tempfile
from pathlib import Path
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import core  # noqa  (before lab_env)
from core import garden as g

live = Path("C:/Nascence/data/garden.json")
tmp = Path(tempfile.mkdtemp(prefix="J-6272_"))
shutil.copy(live, tmp / "garden.json")
g._DATA = tmp; g._F = tmp / "garden.json"; g._LEDGER = tmp / "l.jsonl"; g._EVENTS = tmp / "e.jsonl"
g._state = None
from core import garden_knowledge as gk
gk._F = tmp / 'gk.json'
g._save = lambda *a, **k: None
st = g._load()
st["weeds"] = 0.0
print("BEFORE-FIX-STATE plants:", sorted((p["species"], p["stage"]) for p in st["plants"].values() if p.get("slot") is not None))
out = g.bed_summary()
print(out)
fails = []
if "Weeds are getting in" in out: fails.append("dead weeds listed")
if out.count("lettuce") > 1 and "of them" not in out: fails.append("lettuce repeated")
# unit: collapse
r = g._collapse_dead_phrases([(True, "a dead"), (False, "b live"), (True, "a dead"), (True, "c dead"), (False, "b live")])
if r != ["a dead, two of them", "b live", "c dead", "b live"]: fails.append(f"collapse {r}")
# live weed still reported
wid = next((k for k, p in st["plants"].items() if g.CATALOGUE[p["species"]]["kind"] == "weed" and p.get("slot") is not None), None)
if wid:
    st["plants"][wid]["stage"] = "leaf"; st["plants"][wid]["height"] = 3
    if "Weeds are getting in" not in g.bed_summary(): fails.append("live weed missing")
print("FAIL" if fails else "PASS", fails)
sys.exit(1 if fails else 0)
