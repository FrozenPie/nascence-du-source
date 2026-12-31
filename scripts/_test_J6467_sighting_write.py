"""J-6467 (D-1626): the cat sighting writer and its subject guard. Isolated store and temp files; live data/ is never touched."""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import activity_sighting as S, activity_memory as AM, memory_edges as ME
from core.memory import store
sys.path.append(str(Path.home() / ".claude/skills/job-queue"))
from lab_env import isolate

fails = []
def ok(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)

d = Path(tempfile.mkdtemp())
S._LEDGER, S._FLAGS_F = d / "shadow.jsonl", d / "flags.json"
S.profile.guard_path = lambda p: p
# J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
import importlib as _il
for _mn, _an in (("core.arousal", "_LOG"), ("core.geometry_census", "_LOG"), ("core.provisions", "_F"), ("core.provisions", "_LOG"), ("core.sky_shadow", "_LOG"), ("core.world_objects", "_OBJECTS_F"), ("core.world_substrate", "_SUBSTRATE_F"), ("core.locomotion", "_POS_F"), ("core.cat_referent", "_LEDGER")):
    _mo = _il.import_module(_mn)
    setattr(_mo, _an, type(getattr(_mo, _an))(d / Path(str(getattr(_mo, _an))).name))
store._embed = lambda text: None      # no model call
world = {"place": "garden", "tom_present": False, "cat_name": "Smoke-Root", "cat_location": "garden_wall", "target": "the cat"}
ok("same place, tom away -> named", S._subject(world) == "Smoke-Root")
ok("other place -> no subject", S._subject({**world, "place": "shore"}) == "")
ok("tom in -> no subject", S._subject({**world, "tom_present": True}) == "")
ok("tom unknown -> no subject", S._subject({k: v for k, v in world.items() if k != "tom_present"}) == "")
ok("off the map -> no subject", S._subject({**world, "cat_location": "in_transit"}) == "")
ok("target says tom -> no subject", S._subject({**world, "target": "the tom cat"}) == "")

with isolate(db="empty"):
    with store._connect() as c:     # the context tables are made outside init_db
        c.execute(ME._CTX_SCHEMA)
        c.execute(ME._CTX_SCHEMA.replace("fragment_context", "world_context"))
    place = {"v": "garden"}
    S._world = lambda now: {**{k: v for k, v in world.items() if k != "target"}, "place": place["v"]}
    def rows():
        with store._connect() as c:
            return [(r["content"], json.loads(r["derived_from"])) for r in c.execute(
                "SELECT content, derived_from FROM memory_fragments WHERE origin='action' ORDER BY timestamp")]
    S._FLAGS_F.write_text("{}")
    fid = AM.record("observe", "the cat")
    ok("flags off -> only the counter", len(rows()) == 1 and not S._LEDGER.exists())
    S._FLAGS_F.write_text(json.dumps({"activity_sighting_write": True}))
    ok("same counter row", AM.record("observe", "the cat") == fid)
    place["v"] = "study"
    ok("counter still found after a sighting", AM.record("observe", "the cat") == fid)
    AM.record("move", "garden")
    got = [r for r in rows() if r[1][0].get("kind") == "cat_sighting"]
    ok("one memory per sighting, none for other deeds", len(got) == 2)
    ok("named sighting", got[0][0] == "I watched the cat. The cat was Smoke-Root." and got[0][1][0]["subject"] == "grey")
    ok("unnamed sighting", got[1][0] == "I watched the cat." and got[1][1][0]["subject"] == "")
    ok("write alone makes no shadow row", not S._LEDGER.exists())
    with store._connect() as c:
        ok("context stamped", c.execute("SELECT COUNT(*) FROM fragment_context f JOIN memory_fragments m USING (fragment_id) "
                                        "WHERE m.content LIKE 'I watched the cat%'").fetchone()[0] == 2)
print("%d failed" % len(fails)); sys.exit(1 if fails else 0)
