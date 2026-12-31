"""J-5699: seat resolver and lints. Temp files only; no network (aiohttp session is faked)."""
import os as _os
_os.environ["NASCENCE_JUDGE1_ENGINE"] = "12b"   # J-5940: written against the :11439 hub (the revert seat)
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import flow_switch, seat_table, model_client as mc
mc._HOT_SELF_CHECKED = True   # J-6586: no self-check of the live hot lane (:11433) from a test

tmp = Path(tempfile.mkdtemp(prefix="J-5699_"))
flow_switch._SWITCH_F = tmp / "switches.json"
seat_table.TABLE = str(tmp / "table.json")
seat_table.REGISTRY = str(tmp / "registry.jsonl")
rows = [("P-1", "call", "__main__:caller_json"), ("P-2", "call", "__main__:two#a"), ("P-3", "call", "__main__:two#b"),
        ("P-4", "judge", "x:y"), ("P-9", "call", "x:gen")]
Path(seat_table.REGISTRY).write_text("".join(json.dumps(
    {"id": i, "kind": k, "keys": [key], "lane": "hot :11433"}) + "\n" for i, k, key in rows), encoding="utf-8")
SEEN = []
mc._cap_prompt = lambda p, u="": (SEEN.append(u), p)[1]


class Stop(Exception):
    pass


async def fake_call(url, *a, **k):
    SEEN.append(url)
    return '{"a": 1}'


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({"seat_resolver": on}), encoding="utf-8")
    flow_switch._reset_cache()


def table(row, pid="P-1", **extra):
    Path(seat_table.TABLE).write_text(json.dumps({"rows": {pid: row}, **extra}), encoding="utf-8")


HOT = ["http://127.0.0.1:11433"]
LIVE = {"seats": ["judge_falcon3", "judge_gemma"], "mode": "live", "ruling": "D-1", "bank": "b"}


async def caller_json(urls, **k):
    return await mc.call_node_json(urls, "s", "u", **k)


async def two(urls):
    return await mc.call_node_json(urls, "s", "u")


async def first(coro_fn, urls, **k):
    SEEN.clear()
    await coro_fn(urls, **k)
    return SEEN[0]


async def main():
    real = mc.call_node
    mc.call_node = fake_call
    table(LIVE)
    switch(False)
    assert mc._resolve_seats(HOT) is HOT
    assert await first(caller_json, HOT) == HOT[0]
    switch(True)
    falcon = "http://127.0.0.1:11440"
    assert await first(caller_json, HOT) == falcon
    assert await first(caller_json, HOT, model_override="m") == HOT[0]
    with mc.prompt_seat(mc.SEAT_PIN):
        assert await first(caller_json, HOT) == HOT[0]
    assert await first(two, HOT) == HOT[0]
    table(LIVE, "P-2")
    assert await first(two, HOT) == HOT[0]          # two prompts in one function: inherit
    with mc.prompt_seat("P-2"):
        assert await first(two, HOT) == falcon
    for bad in ({**LIVE, "mode": "shadow"}, {**LIVE, "ruling": ""}, {**LIVE, "bank": ""}, {**LIVE, "seats": ["nope"]},
                {**LIVE, "family_must_differ_from": "P-9", "seats": ["hot"]}):
        table(bad)
        assert await first(caller_json, HOT) == HOT[0], bad
    # direct call_node is resolved too (stopped before any network by a failing session)
    mc.call_node = real
    table(LIVE)

    def boom(*a, **k):
        raise Stop
    mc.aiohttp.ClientSession = boom
    import core.telemetry as tel
    for n in ("log_llm_call", "log_thought_station", "log_llm_latency"):
        setattr(tel, n, lambda *a, **k: None)
    import core.speech_timing_shadow as sts
    sts.log_call = lambda *a, **k: None
    for on, want in ((True, falcon), (False, HOT[0])):
        switch(on)
        SEEN.clear()
        try:
            await caller_direct()
        except Stop:
            pass
        assert SEEN == [want], (on, SEEN)


async def caller_direct():
    return await mc.call_node(HOT[0], "s", "u")


Path(seat_table.REGISTRY).write_text(Path(seat_table.REGISTRY).read_text(encoding="utf-8").replace(
    '"__main__:caller_json"', '"__main__:caller_json", "__main__:caller_direct"'), encoding="utf-8")
asyncio.run(main())
table({**LIVE, "seats": ["judge_falcon3"]}, "P-4")
assert any("family_must_differ_from" in p for p in seat_table.lint())
table({**LIVE, "seats": ["hot"], "family_must_differ_from": "P-9"}, "P-4")
assert any("same model family" in p for p in seat_table.lint())
table({**LIVE, "family_must_differ_from": "P-9"}, "P-4")
assert seat_table.lint() == [], seat_table.lint()
table({"mode": "inherit"}, cpu_threads={"bonsai": 16})
assert any("thread budget" in p for p in seat_table.lint())
print("J-5699 seat resolver: PASS")
