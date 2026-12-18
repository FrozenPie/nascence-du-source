"""J-3557: judge_off_episodic_buffer saves the sampled input and calls no judge; the compare() within-entry figures.
Hermetic: temp paths, stub judge. Run: python scripts/_test_J-3557_episodic_judge_pause.py"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

os.environ["NASCENCE_TRAINING_LOG"] = "0"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402,F401
from core import episodic_buffer_judge as ebj, flow_switch, unread_judges  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J3557_test_"))
ebj.SHADOW_LOG = TMP / "shadow.jsonl"
ebj.CONTROL_FILE = TMP / "control.json"
unread_judges.PENDING = TMP / "pending.jsonl"
flow_switch._SWITCH_F = TMP / "switches.json"

called = []


async def _stub(*a, **k):
    called.append(1)
    return None


ebj.judge_scene = _stub
node = SimpleNamespace(_build_prompt=lambda s: "STREAM " + "x" * 3000)
state = SimpleNamespace(cycle_id="c1", recall=None,
                        episodic_scene=SimpleNamespace(scene="I am here.", dissonance=["a vs b"], coherence=0.75))


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({"judge_off_episodic_buffer": on}), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None)


async def main():
    assert "judge_off_episodic_buffer" in flow_switch.SWITCHES
    switch(True)
    ebj._state.update(seen=0, inflight=False, dropped_busy=0)
    for _ in range(ebj.SAMPLE_EVERY + 1):
        assert ebj.on_scene_bound(node, state, "c1") is False
    rows = [json.loads(x) for x in unread_judges.PENDING.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 2 and rows[0]["judge"] == "episodic_buffer", rows
    assert rows[0]["user"] == ebj.build_user(node._build_prompt(state), "I am here.", ["a vs b"])
    assert rows[0]["meta"]["coherence"] == 0.75 and not called and not ebj.SHADOW_LOG.exists()
    switch(False)
    ebj._state.update(seen=0, inflight=False)
    assert ebj.on_scene_bound(node, state, "c2") is True
    await asyncio.gather(*list(ebj._tasks))
    assert called and ebj.SHADOW_LOG.exists()


asyncio.run(main())

base = {"fail_open": False, "scene_invented": False, "judge_model": "m"}
p = TMP / "known.jsonl"
p.write_text("\n".join(json.dumps(dict(base, **r)) for r in (
    {"coherence": 1.0, "dissonance_supported": [], "n_unsupported": 0},
    {"coherence": 0.85, "dissonance_supported": [True, False], "n_unsupported": 1},
    {"coherence": 0.65, "dissonance_supported": [True, False], "n_unsupported": 1})), encoding="utf-8")
f = ebj.compare(p)["preview"]
assert f["rows_with_no_entry"] == 1
assert f["per_entry_coh_ge_085"]["unsupported"] == f["per_entry_coh_lt_085"]["unsupported"] == 0.5
print("ALL PASS")
