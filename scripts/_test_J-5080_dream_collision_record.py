"""Hermetic test for J-5080 / J-5081 / J-5082 (collision dream: saved inputs, failed extraction, judged pulls).

Stubbed model, stubbed stores, the dream journal pointed at a temp file: no hub, no live data, no live writes. Checks:
  [1] four scenes: every scene's exact user prompt is kept; scene_inputs names what the prompt really contains
  [2] the journal stamp: engine 'collision', tensions, loose thoughts with source, scenes, judge input; JSON-safe
  [3] J-5082 two-scene dream: the judge is given only the pulls a scene supplied (never tension B)
  [4] J-5082 two-scene dream on a carried one-line pull: the judge is not asked; no verdict
  [5] J-5081 extraction fails: marked failed, the stock phrase is flagged, never 'resolved'
  [6] J-5081 the carry guard: a stock-phrase row is not carried; a real phrase is
  [7] J-5081 _bridge_final writes no shadow and no light event for a stock phrase; a real phrase still shadows
  [8] J-5081 the extraction call gets the per-hub time budget, not the flat one
  [9] J-5080 the judge context carries the dream id through the real synthesise loop

Run:  python scripts/_test_J-5080_dream_collision_record.py
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("t4980", str(ROOT / "scripts" / "_test_J-4980_dream_collision.py"))
t4980 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t4980)

from nodes import dream_node as dn                                    # noqa: E402
from nodes.dream_episode import attempt_collision_scene as acs        # noqa: E402
from nodes.dream_episode import after_dream_extract as ade            # noqa: E402
from nodes.dream_episode import after_dream_record as adr             # noqa: E402
from nodes.dream_episode.seed_part_scene_prompt import scene_inputs   # noqa: E402

_TMP = Path(tempfile.mkdtemp(prefix="j5080_"))
dn._DREAM_LOG = _TMP / "dream_log.jsonl"          # nothing in this test may reach data/dream_log.jsonl
_REAL_CALL_JSON = ade._call_json

FAILS: list = []
check = t4980.check
t4980.FAILS = FAILS
TENSIONS, LOOSE, STATE = t4980.TENSIONS, t4980.LOOSE, t4980.STATE


class Stub(t4980.Stub):
    def __init__(self, js_fails=False):
        super().__init__()
        self.js_fails = js_fails
        self.met_calls: list = []

    async def js(self, system, user):
        if self.js_fails:
            raise TimeoutError("stub: extraction timed out")
        return await super().js(system, user)

    async def met(self, system, user, context):
        self.met_calls.append((user, context))
        return {"verdict": False, "how": "agreed", "why1": "they stay apart", "why2": "they stay apart"}


async def scenes(stub, phases, carried=None):
    t4980.install(stub)
    node = SimpleNamespace(_dream_id="dream_test")
    prev = carried
    outs = []
    for i, ph in enumerate(phases):
        out = await acs.attempt_collision_scene(node, STATE, "material", prev, i, ph, carried_over=bool(carried and i == 0))
        outs.append(out)
        prev = out
    return node, outs


def main():
    print("[1] four scenes: prompts kept, inputs named")
    stub = Stub()
    node, outs = asyncio.run(scenes(stub, ["open", "develop", "develop", "develop"]))
    run = node._collision_run
    log = run["scene_log"]
    check("four scene entries", len(log) == 4 and all(e["outcome"] == "ok" for e in log))
    check("each kept prompt is the exact prompt sent", [e["user_prompt"] for e in log] == [u for _, u in stub.prompts[:4]])
    ok = True
    for e in log:
        given = scene_inputs(e["role"], run["tensions"], run["loose"])
        if e["tension_idx"] is not None:
            ok = ok and all(p in e["user_prompt"] for p in run["tensions"][e["tension_idx"]]["poles"])
        ok = ok and all(run["loose"][j] in e["user_prompt"] for j in e["loose_idx"])
        ok = ok and given["tension_idx"] == e["tension_idx"]
        others = [t for k, t in enumerate(run["tensions"]) if k != e["tension_idx"]]
        new_part = e["user_prompt"].split("NEW:")[-1] if e["role"] > 0 else e["user_prompt"]
        ok = ok and not any(p in new_part for t in others for p in t["poles"])
    check("scene_inputs matches what each prompt contains", ok)
    check("tensions 0, 1, 2 recorded as supplied", run["supplied_tensions"] == [0, 1, 2])
    check("word and sentence-end facts kept", all("words" in e and e["ends_mid_sentence"] is False for e in log))
    user, ctx = stub.met_calls[-1]
    check("judge asked about tensions 0 and 1", all(p in user for p in TENSIONS[0]["poles"] + TENSIONS[1]["poles"]))
    check("judge context names the dream", ctx == "dream:dream_test", ctx)
    check("last scene carries poles_met False, no placeholder", outs[-1]["poles_met"] is False and outs[-1]["core_placeholder"] is False)

    print("[2] journal stamp")
    rec = {"engine": "legacy", "dream_id": "dream_test"}
    adr.stamp_collision_row(node, rec)
    c = rec.get("collision") or {}
    check("engine says collision", rec["engine"] == "collision")
    check("three tensions with poles", [t["poles"] for t in c.get("tensions", [])] == [t["poles"] for t in TENSIONS])
    check("five loose thoughts, whole, with source", [x["text"] for x in c.get("loose", [])] == run["loose"]
          and all(x["source"] == "recent" for x in c["loose"]))
    check("scenes and judge input in the row", len(c.get("scenes", [])) == 4 and c["after"]["judge_user"] == user
          and c["after"]["judged"] is True and c["after"]["extraction"] == "ok")
    check("row is JSON-safe", bool(json.dumps(rec, ensure_ascii=False)))
    bare = {"engine": "legacy"}
    adr.stamp_collision_row(SimpleNamespace(), bare)
    check("a row with no collision run is untouched", bare == {"engine": "legacy"})

    print("[3] two-scene dream: judge sees only supplied pulls")
    stub = Stub()
    node, outs = asyncio.run(scenes(stub, ["open", "close"]))
    run = node._collision_run
    user, _ = stub.met_calls[-1]
    check("only tension 0 supplied", run["supplied_tensions"] == [0])
    check("judge given tension A's two poles", all(p in user.split("The dream:")[0] for p in TENSIONS[0]["poles"]))
    check("judge NOT given tension B", not any(p in user.split("The dream:")[0] for p in TENSIONS[1]["poles"]))
    check("tension B never in a scene prompt", not any(TENSIONS[1]["poles"][1] in u for _, u in stub.prompts))

    print("[4] two-scene dream on a carried one-line pull: not judged")
    stub = Stub()
    carried = {"narrative": "an earlier dream", "symbols": [], "unresolved_core": "I never opened the second door"}
    node, outs = asyncio.run(scenes(stub, ["open", "close"], carried=carried))
    after = node._collision_run["after"]
    check("judge not called", stub.met_calls == [])
    check("no verdict, marked not judged", outs[-1]["poles_met"] is None and after["judged"] is False)
    check("the read phrase stands, no placeholder", outs[-1]["unresolved_core"].startswith("I still cannot") and not outs[-1]["core_placeholder"])

    print("[5] extraction fails")
    stub = Stub(js_fails=True)
    node, outs = asyncio.run(scenes(stub, ["open", "develop", "develop", "develop"]))
    after = node._collision_run["after"]
    check("marked failed with the error", after["extraction"] == "failed" and "TimeoutError" in after["extraction_error"])
    check("stock phrase stored and flagged", outs[-1]["unresolved_core"] == ade.PLACEHOLDER_CORE and outs[-1]["core_placeholder"] is True)
    check("not logged as resolved", bool(outs[-1]["unresolved_core"]))
    stub = Stub(js_fails=True)
    node, outs = asyncio.run(scenes(stub, ["open", "close"], carried=carried))
    check("failed and not judged: still flagged, still unresolved",
          outs[-1]["core_placeholder"] is True and outs[-1]["unresolved_core"] == ade.PLACEHOLDER_CORE)

    print("[6] carry guard")
    check("stock phrase is not carried", adr.carry_is_real({"final_unresolved_core": ade.PLACEHOLDER_CORE}) is False)
    check("flagged row is not carried", adr.carry_is_real({"final_unresolved_core": "x", "collision": {"after": {"core_placeholder": True}}}) is False)
    check("a real phrase is carried", adr.carry_is_real({"final_unresolved_core": "I'm not sure if I'm the dreamer or the dream"}) is True)
    n = dn.DreamNode()
    row = {"ended_unresolved": True, "close_reason": "ended-unfaced", "final_narrative": "n", "final_symbols": [],
           "final_unresolved_core": ade.PLACEHOLDER_CORE}
    dn._DREAM_LOG.write_text(json.dumps(row) + "\n", encoding="utf-8")
    check("_last_unresolved_arc returns None for a stock-phrase row", n._last_unresolved_arc() is None)
    row["final_unresolved_core"] = "I never opened the second door"
    dn._DREAM_LOG.write_text(json.dumps(row) + "\n", encoding="utf-8")
    got = n._last_unresolved_arc()
    check("_last_unresolved_arc still returns a real thread", isinstance(got, dict) and got["unresolved_core"] == row["final_unresolved_core"])
    dn._DREAM_LOG.unlink()

    print("[7] _bridge_final")
    import core.memory.store as store
    calls = []
    store.store_shadow_event = lambda **k: calls.append(("shadow", k))
    store.store_light_event = lambda **k: calls.append(("light", k))
    last = {"unresolved_core": ade.PLACEHOLDER_CORE, "core_placeholder": True, "symbols": [], "tension_source": "t", "narrative": "n"}
    n._bridge_final(last, "ended-unfaced")
    check("stock phrase: no shadow event, no light event", calls == [], str([c[0] for c in calls]))
    last = {"unresolved_core": "I never opened the second door", "symbols": ["door"], "tension_source": "t", "narrative": "n"}
    n._bridge_final(last, "ended-unfaced")
    check("real phrase: one shadow event", [c[0] for c in calls] == ["shadow"])

    print("[8] extraction time budget")
    import core.model_client as mc
    seen = {}

    async def fake_json(urls, system, user, **kw):
        seen.update(kw)
        return {"symbols": [], "unresolved": ""}
    mc.call_node_json = fake_json
    asyncio.run(_REAL_CALL_JSON("s", "u"))
    by_hub = dn._dream_timeout_by_hub() or {}
    want = max([dn._DREAM_TIMEOUT] + [int(by_hub.get(u, 0)) for u in dn._DREAM_URLS])
    check("extraction timeout equals the scene calls' budget", seen.get("timeout") == want, f"{seen.get('timeout')} vs {want}")

    print("[9] dream id through the real loop")
    stub = Stub()
    t4980.install(stub)
    node = t4980.node_for_loop()
    asyncio.run(t4980.run_arc(node))
    did = getattr(node, "_dream_id", "")
    check("node carries the dream id", did.startswith("dream_"))
    check("judge context is dream:<id>", bool(stub.met_calls) and stub.met_calls[-1][1] == f"dream:{did}",
          stub.met_calls[-1][1] if stub.met_calls else "no judge call")
    if dn._DREAM_LOG.exists():
        r = json.loads(dn._DREAM_LOG.read_text(encoding="utf-8").splitlines()[-1])
        check("journal row written by the loop carries the collision record", r.get("engine") == "collision" and len(r["collision"]["scenes"]) == 4)

    print("\nRESULT: " + ("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED: {FAILS}"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
