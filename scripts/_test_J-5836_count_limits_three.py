"""J-5836 (D-1389..D-1391): three more count limits behind count_limits_off. No model, no live data."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import flow_switch, garden_knowledge as gk, affections, spatial  # noqa: E402  (core before lab_env)
import core.node_base as NB  # noqa: E402
import nodes.consolidation_node as CN  # noqa: E402
from core.schema import CognitiveState, SERVE_CHAINS  # noqa: E402
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
from lab_env import isolate  # noqa: E402

sw = Path(tempfile.mkdtemp()) / "sw.json"
flow_switch._SWITCH_F = sw


def switch(on):
    sw.write_text(json.dumps({"count_limits_off": on}))
    flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})


# The scene comes from a fixture, not from data/ (world_geometry is untracked, and the live study rarely offers
# more than 3 clauses): fire, cat, rain at the window and the desk anchor make 4, so the D-1391 cap is exercised.
from core import spatial_sketch, world_substrate  # noqa: E402
fx = Path(tempfile.mkdtemp())
(fx / "geo").mkdir()
(fx / "geo" / "study.json").write_text(json.dumps({
    "standpoints": {s: {"pos": [2.0, 2.0, 0.0], "facing_deg": 0} for s in ("at_the_desk", "at_the_hearth")},
    "features": {"fireplace": {"pos": [2.0, 4.0, 0.0]}, "window": {"pos": [2.0, 5.0, 1.5]},
                 "desk": {"pos": [3.0, 2.0, 0.8]}, "rug": {"pos": [1.0, 3.0, 0.0]}},
    "cat_spots": {"rug": "rug"},
}), encoding="utf-8")
(fx / "room_state.json").write_text(json.dumps({"fire": "burning", "weather": "steady rain"}), encoding="utf-8")
(fx / "cat_state.json").write_text(json.dumps({"phase": "kept", "location": "rug"}), encoding="utf-8")
spatial._DATA, spatial._GEO = fx, fx / "geo"
spatial._layout_cache.clear()
spatial_sketch.SKETCH_SHADOW_LIVE = False
world_substrate.get_objects_at_location = lambda room: []

seen_urls = []


async def fake_call(base_urls, system, prompt, **kw):
    seen_urls.append((list(base_urls), len(prompt)))
    return {"wisdom_extracted": None}


NB.call_node_json = fake_call
NB.log_failure = lambda *a, **k: None

with isolate(db="empty"):
    gk._load = lambda: {"witnessed": {f"kale:e{i}": 1 for i in range(5)}}
    for on, n in ((False, 3), (True, 5)):
        switch(on)
        assert gk.habit_line("kale").count(",") == n - 1, gk.habit_line("kale")
        node = CN.ConsolidationNode()
        node._log_teacher_example = lambda *a, **k: None
        own = node.base_urls
        node.add_cycle_summary("x" * 20000)
        asyncio.run(node.run(CognitiveState(spirit_name="Du", axiom="A")))
        urls, size = seen_urls[-1]
        assert size > 20000 and urls == (SERVE_CHAINS["hot"] if on else own), (on, urls)
        assert node.base_urls == own
        for sp in ("at_the_desk", "at_the_hearth"):
            r = spatial.render("study", sp)
            assert r and len(r["clauses"]) == (4 if on else 3), (on, sp, r)
            print(on, sp, len(r["clauses"]))
print("ok")
