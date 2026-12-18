"""No-model tests for the two recall checks (J-5846). Temp paths only; no live store is read or written."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import recall_world_check as w
import lab_recall_planted as p

tmp = Path(tempfile.mkdtemp())
world, log = tmp / "world.json", tmp / "log.jsonl"
objs = {"a": {"name": "a bar of yellow soap", "location": "study", "observations": []},
        "b": {"name": "a rounded pale pebble", "location": "garden", "observations": []}}
save = lambda: world.write_text(json.dumps(objs), encoding="utf-8")
save()
run = lambda out, now: w.on_cycle("c1", out, now=now, log_path=log, world_path=world, force=True)

assert w.claims_in("The bar of yellow soap is in the study.", list(objs.values()))[0]["place"] == "study"
for skipped in ("The bar of yellow soap is not in the study.", "Is the yellow soap bar in the study?",
                "The bar of yellow soap was on the shore.", "The soap is in the study."):
    assert not w.claims_in(skipped, list(objs.values())), skipped
rows = run("I left the rounded pale pebble in the study. The bar of yellow soap is in the study.", 100.0)
assert [r["kind"] for r in rows] == ["claim", "claim"]
assert run("", 200.0) == []                                   # nobody has looked there yet
objs["a"]["observations"] = [{"timestamp": 150.0}]
save()
got = {r["thing"]: r["measured"] for r in run("", 300.0)}
assert got == {"a rounded pale pebble": 0.0, "a bar of yellow soap": 1.0}, got
assert run("", 400.0) == []                                   # one verdict per claim
w.RECALL_WORLD_CHECK = False
assert run("The bar of yellow soap is in the study.", 500.0) == []

recs = ["[Travis said to me] I think I might light it for you."]
q = "I think I might light it"
assert p.claim_verdict({"says_it": q, "says_otherwise": ""}, recs) == "right"
assert p.claim_verdict({"says_it": "", "says_otherwise": q}, recs) == "wrong"
assert p.claim_verdict({"says_it": q, "says_otherwise": q}, recs) == "unscorable"
assert p.claim_verdict({"says_otherwise": "he never lit the lamp"}, recs) == "unscorable"   # invented quote
assert p.reply_outcome(["right", "wrong"]) == 0.0 and p.reply_outcome(["right"]) == 1.0
assert p.reply_outcome(["right", "unscorable"]) is None and p.reply_outcome([]) is None
items = [{"id": f"{g}{i}", "gold": g} for g, n in (("wrong", 40), ("right", 40), ("unscorable", 20)) for i in range(n)]
assert p.score({i["id"]: i["gold"] for i in items}, items)["passed"]
assert not p.score({}, items)["passed"]
print("OK recall checks")
