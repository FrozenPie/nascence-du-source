"""J-6059: the carrier's matches box, note -> box left -> collected (J-0573's one unexercised leg, F-2710).

Hermetic: lab_env.isolate() with a temp NASCENCE_ROOT and an empty database, every store the path writes redirected
into the lab dir. No model call, no live data. Run: python scripts/_test_J-6059_carrier_matches.py
"""
import json, os, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_ROOT"] = tempfile.mkdtemp(prefix="J6059_root_")   # lab_env puts its sandbox under this
import core                                                            # import core BEFORE lab_env
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import supply, provisions, garden, sensorium, study_life, world_objects, world_substrate

sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env

also = [(supply, ["_F", "_LOG"]), (provisions, ["_F", "_LOG"]), (garden, ["_F", "_LEDGER", "_EVENTS"]),
        (sensorium, ["_STATE_F"]), (study_life, ["_LEDGER", "_EVENTS", "_FLAGS"]), (world_objects, ["_OBJECTS_F"]),
        (world_substrate, ["_SUBSTRATE_F", "_SUBSTRATE_LOG", "_LAST_LOOKED_F"])]


def rows(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []


# allow_contention: no model is called, so another window's cpu lab lease is not contended
with lab_env.isolate(also=also, db="empty", allow_contention=True) as lab:
    assert str(supply._F).startswith(str(lab))
    st = study_life._st()
    shelf0, study0 = provisions.stock("matches"), float(st["matches"])
    assert shelf0 > 0 and abs(shelf0 - study0) < 1e-6, (shelf0, study0)

    supply.leave_note("matches please")
    supply.advance(time.time() + 30 * 86400)
    box = supply._load()["box"]
    assert box and box["items"] == ["matches"] and not box["spoiled"], box
    sensorium.state["location"] = "garden"
    line = supply.collect_box()
    assert "a box of matches" in line and "soaked" not in line, line

    full = provisions.KINDS["matches"][1]
    for when in ("on collection", "after a later study read"):
        st = study_life._st()                                # every read syncs study count against the shelf
        shelf, study = provisions.stock("matches"), float(st["matches"])
        assert abs(shelf - (shelf0 + full)) < 1e-6, (when, shelf, shelf0, full)
        assert abs(shelf - study) < 1e-6, (when, shelf, study)
    plog = rows(provisions._LOG)
    assert [r for r in plog if r.get("event") == "added" and r["kind"] == "matches" and r["origin"] == "carrier"]
    bad = [r for r in plog if r.get("event") in ("emptied", "sync_reconciled") and "matches" in str(r.get("kind") or r.get("id"))]
    assert not bad, bad
    assert [r["event"] for r in rows(supply._LOG)] == ["note_left", "box_left", "box_collected"]
    assert rows(supply._LOG)[-1]["lost"] == 0 and supply._load()["box"] is None

    # the detector is real: a study count left stale after a delivery does leave a sync_reconciled row
    provisions.add("matches", 1, "carrier")
    study_life._st()
    assert [r for r in rows(provisions._LOG) if r.get("event") == "sync_reconciled" and r["kind"] == "matches"]
    print(f"OK  shelf {shelf0:g} -> {shelf0 + full:g}, study count equal, no emptied/sync_reconciled row")
