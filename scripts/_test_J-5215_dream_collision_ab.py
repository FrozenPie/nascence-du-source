"""J-5215: scripts/dream_collision_ab.py end to end against a FAKE live root, every model and embed call stubbed.
Run from a worktree only (the script itself refuses the live tree, and this test seeds the tree's data/)."""
from __future__ import annotations

import argparse
import asyncio
import json
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

_TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_TREE))
sys.path.insert(0, str(_TREE / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")

import core.memory.store as store   # core first, before the script pulls in lab_env
from core import test_fence   # J-6471
test_fence.allow_worktree_data()   # this test seeds its own worktree data/; the live C:\Nascence\data stays fenced
import dream_collision_ab as ab

assert str(_TREE).lower() in store.__file__.lower()
FAILS: list[str] = []


def check(name: str, ok: bool) -> None:
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def fake_live(root: Path) -> None:
    db = root / "data" / "memory" / "nascence.db"
    db.parent.mkdir(parents=True)
    saved, store.DB_PATH = store.DB_PATH, db
    try:
        store.init_db()
    finally:
        store.DB_PATH = saved
    now = time.time()
    with sqlite3.connect(db) as c:
        for i in range(12):
            c.execute("INSERT INTO memory_fragments (fragment_id, content, timestamp, origin, layer, importance) "
                      "VALUES (?,?,?,?,?,?)",
                      (f"f{i}", f"A lantern number {i} kept burning beside the narrow stair while nobody came up.",
                       now - 600 * i, "inner_thought", "episodic", 0.5))
    pairs = ["holding on vs letting go", "speaking vs keeping silent", "rest vs the unfinished work",
             "trust vs doubt"]
    tensions = [{"id": f"t{i}", "label": label, "member_event_ids": [f"e{i}"], "count": 3, "chronic_mass": 4 - i,
                 "first_ts": now - 9000, "last_ts": now - 3600} for i, label in enumerate(pairs)]
    tensions.append({"id": "old", "label": "old vs stale", "member_event_ids": ["x"], "count": 9,
                     "chronic_mass": 99, "first_ts": now - 90 * 86400, "last_ts": now - 60 * 86400})
    (root / "data" / "subconscious_state.json").write_text(
        json.dumps({"tensions": tensions, "integration_patterns": []}), encoding="utf-8")


async def main() -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = Path(tmp) / "live"
        fake_live(root)
        try:
            ab.refuse_live_tree(root, root)
            check("live tree refused", False)
        except SystemExit:
            check("live tree refused", True)

        ab.seed_tree_data(_TREE, root)
        dn = ab.load_modules(root)
        from core import model_client
        from nodes.dream_episode import after_dream_extract, attempt_collision_scene as acs
        calls = {"off": 0, "on": 0, "judge": 0}
        store._embed = lambda text: None
        store._embed_batch = lambda texts: [None for _ in texts]

        async def fake_json(urls, system, user, **kw):
            calls["off"] += 1
            return {"narrative": f"I stand at door {calls['off']} and the water rises.", "symbols": ["door"],
                    "unresolved_core": "", "movement": "arrived" if calls["off"] % 3 == 0 else "unfolding"}

        async def fake_prose(system, user):
            calls["on"] += 1
            return (f"Scene {calls['on']}: " + " ".join(f"w{calls['on']}x{k}" for k in range(70)) + ".")

        async def fake_extract(system, user, *a, **k):
            return {"symbols": ["door"], "unresolved": "the door"}

        async def fake_met(system, user, key):
            calls["judge"] += 1
            return {"verdict": False, "why1": "a", "why2": "b", "how": "both"}

        dn.call_node_json = model_client.call_node_json = fake_json
        acs._call_prose = fake_prose
        after_dream_extract._call_json = fake_extract
        after_dream_extract._call_met = fake_met
        real_iso = ab.isolation
        ab.isolation = lambda needs: real_iso(())      # no lab lease: nothing here runs a model

        out = Path(tmp) / "out"
        args = argparse.Namespace(live_root=str(root), out=str(out), sheet=False, run=True, freeze_only=False,
                                  n_seeds=2, seeds="", window_days=14.0)
        import _du_up
        check("Du reads as down on the fake root", not _du_up.du_is_up(root / "data" / "sleep_pressure_log.jsonl"))
        state_before = dn._SC_STATE_PATH
        rc = await ab.amain(args)
        check("run returns 0 (fake live store unchanged)", rc == 0)
        check("module paths restored", dn._SC_STATE_PATH == state_before and dn.DREAM_COLLISION_ON is True)
        seeds = json.loads((out / "seeds.json").read_text(encoding="utf-8"))
        check("two seeds, old tension left out",
              len(seeds) == 2 and not any("stale" in t["label"] for s in seeds for t in s["tensions"]))
        check("off arm's lead is the on arm's first tension",
              all(s["raw_tensions"][0]["label"] == s["tensions"][0]["label"] for s in seeds))
        rows = ab.read_rows(out / "results.jsonl")
        check("one row per seed and arm", sorted((r["seed"], r["arm"]) for r in rows)
              == [(0, "off"), (0, "on"), (1, "off"), (1, "on")])
        on = [r for r in rows if r["arm"] == "on"]
        off = [r for r in rows if r["arm"] == "off"]
        check("on arm: four collision scenes", all(r["n_scenes"] == 4 for r in on))
        check("off arm: the JSON scene path ran", all(r["n_scenes"] >= 3 for r in off) and calls["off"] >= 6)
        check("on arm was given the frozen loose thoughts",
              all(seeds[r["seed"]]["loose"][0] in r["prompts"][0] for r in on))
        check("both arms judged on the same pulls", all(r["met"]["two"]["judged"] for r in rows))
        summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
        check("summary counts", summary["off"]["stand_or_find"] == summary["off"]["scenes"]
              and summary["on"]["in_asked_range"] == 8)
        n = calls["off"] + calls["on"]
        await ab.amain(args)
        check("rerun skips finished pairs", calls["off"] + calls["on"] == n)
        args.sheet = True
        await ab.amain(args)
        check("blind sheet and key written", (out / "blind_sheet.md").exists() and (out / "blind_key.json").exists())


asyncio.run(main())
print(f"{len(FAILS)} failure(s)")
raise SystemExit(1 if FAILS else 0)
