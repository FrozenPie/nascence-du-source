"""J-5934 (D-1457, D-1458, D-1460): the four paused record-only judges make no model call. Hermetic: temp paths only.
  python scripts/_test_J-5934_pause_four.py     (exit 0 = all pass)
The episodic buffer switch itself is covered by scripts/_test_J-3557_episodic_judge_pause.py."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT)
from core import decomposed_critic as dc, flow_switch, judge_panel, model_client, stand_deed_link as dl, unread_judges  # noqa: E402
import nodes.dream_node as dn  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J5934_"))
unread_judges.PENDING = TMP / "pending.jsonl"
flow_switch._SWITCH_F = TMP / "flow_switches.json"
dc._ALONGSIDE = TMP / "alongside.jsonl"
dc._SHADOW = TMP / "shadow.jsonl"
dl._LOG = TMP / "deed_link.jsonl"
dn._RESOLUTION_SHADOW_LOG = TMP / "resolution.jsonl"
CALLS, FAILS = [], []


async def fake_node_json(*a, **k):
    CALLS.append("node_json")
    return {}


async def fake_panel(system, user, key=None, context=None):
    CALLS.append("panel")
    return {"verdict": True, "how": "fake"}


model_client.call_node_json = fake_node_json
judge_panel.rule_detail = fake_panel


def check(label, cond):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond:
        FAILS.append(label)


def switches(**kw):
    flow_switch._SWITCH_F.write_text(json.dumps(kw), encoding="utf-8")
    flow_switch._reset_cache()


async def main():
    dl.STAND_DEED_LINK_SHADOW = False    # resumed by D-1536 (J-6218); the off switch itself must still work
    launched = dl.attempt_deed_link_shadow([{"id": "s1", "statement": "x", "held_since": 1.0}], "c")
    check("deed link: no batch, no call, no row", launched is False and not dl._tasks and not CALLS and not dl._LOG.exists())

    check("critic shadow ships paused", dc.SHADOW_ALONGSIDE_ON is False)
    rec = await dc.shadow_alongside("a draft", "hello", legacy_approved=True, cycle_id="c")
    check("critic shadow: no call, no row", rec is None and not CALLS and not dc._ALONGSIDE.exists() and not dc._SHADOW.exists())

    arc = "z" * 9000
    scenes = [{"narrative": arc, "unresolved_core": "the door"}, {"narrative": "END-MARK", "unresolved_core": "the door"}]
    switches(judge_off_dream_resolution=True, obs_dream=True, whole_text=True)
    out = await dn.DreamNode()._judge_resolution_shadow(scenes, "d1", "ended-unfaced")
    rows = [json.loads(x) for x in unread_judges.PENDING.read_text(encoding="utf-8").splitlines()]
    check("dream judge paused: self-report returned, no call, no verdict row",
          out == "ended-unfaced" and not CALLS and not dn._RESOLUTION_SHADOW_LOG.exists())
    check("dream judge paused: whole input saved",
          len(rows) == 1 and rows[0]["judge"] == "dream_resolution" and arc in rows[0]["user"]
          and "END-MARK" in rows[0]["user"] and rows[0]["systems"]["resolved"] and rows[0]["meta"]["dream_id"] == "d1")
    switches(judge_off_dream_resolution=False, obs_dream=True)
    await dn.DreamNode()._judge_resolution_shadow(scenes, "d2", "ended-unfaced")
    check("dream judge switch off: the panel runs as before", CALLS == ["panel"])


asyncio.run(main())
print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
