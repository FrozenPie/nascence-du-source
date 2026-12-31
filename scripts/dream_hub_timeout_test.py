"""
J-4481 test: per-hub timeout budget for the dream call chain (nodes/dream_node.py + core/model_client.py).

No LLM, no network, no live-store writes: core.model_client.call_node is replaced by a fake that records the
`timeout` it was given per URL. The only imports are the two modules under test.

  [1] model_client._timeout_for_url -- override / default / fail-open on bad input.
  [2] call_node_json(timeout_by_url=...) -- per-URL timeout reaches call_node, the breaker sees the same value,
      and with no dict (every pre-J-4481 caller) every URL gets `timeout` exactly as before.
  [3] dream_node._dream_timeout_by_hub -- kill switch, fail-open, and the budget key is a real _DREAM_URLS entry.
  [4] DreamNode._gen_episode -- the dream call passes the dict, keeps timeout=_DREAM_TIMEOUT, retry policy intact.

Run:  python scripts/dream_hub_timeout_test.py
"""
from __future__ import annotations
import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent.parent))

from core import model_client as mc
import nodes.dream_node as dn

ok_all = True


def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")


A, B = "http://127.0.0.1:59981", "http://127.0.0.1:59982"   # fake lanes, never contacted

print("\n[1] _timeout_for_url")
check("named url -> its budget", mc._timeout_for_url(B, 300, {B: 1500}) == 1500)
check("other url -> default", mc._timeout_for_url(A, 300, {B: 1500}) == 300)
check("None dict -> default", mc._timeout_for_url(B, 300, None) == 300)
check("empty dict -> default", mc._timeout_for_url(B, 300, {}) == 300)
check("non-numeric value -> default", mc._timeout_for_url(B, 300, {B: "soon"}) == 300)
check("zero/negative value -> default", mc._timeout_for_url(B, 300, {B: 0}) == 300 and mc._timeout_for_url(B, 300, {B: -5}) == 300)
check("not a dict -> default (fail-open)", mc._timeout_for_url(B, 300, ["x"]) == 300)

print("\n[2] call_node_json per-URL timeout")
seen: list = []
breaker: list = []


async def fake_call_node(base_url, system, user, *, timeout, **kw):
    seen.append((base_url, timeout))
    if base_url == A:
        raise asyncio.TimeoutError()
    return '{"narrative": "ok"}'


_real_call_node, _real_bf = mc.call_node, mc._breaker_failure
mc.call_node = fake_call_node
mc._breaker_failure = lambda url, timed_out, timeout, probe: breaker.append((url, timed_out, timeout))
try:
    out = asyncio.run(mc.call_node_json([A, B], "s", "u", timeout=300, timeout_by_url={B: 1500}))
    check("chain still fails over and returns the parsed JSON", out == {"narrative": "ok"})
    check("primary got the default 300", (A, 300) in seen)
    check("failover hub got its 1500 budget", (B, 1500) in seen)
    check("breaker saw the primary's own 300", breaker == [(A, True, 300)])

    seen.clear(); breaker.clear()
    asyncio.run(mc.call_node_json([A, B], "s", "u", timeout=300))
    check("no dict: every url gets timeout=300 (pre-J-4481 behaviour)", seen == [(A, 300), (B, 300)])

    seen.clear()
    asyncio.run(mc.call_node_json([A, B], "s", "u", timeout=300, timeout_by_url={B: "bad"}))
    check("bad value in dict falls back to 300 for that url", seen == [(A, 300), (B, 300)])
finally:
    mc.call_node, mc._breaker_failure = _real_call_node, _real_bf

print("\n[3] dream_node._dream_timeout_by_hub")
YI = "http://127.0.0.1:11442"
check("yi hub is a real _DREAM_URLS entry (URL spelling must match the chain)", YI in dn._DREAM_URLS)
check("primary (:11438) is NOT widened", all("11438" not in k for k in dn._DREAM_TIMEOUT_BY_HUB))
check("flag on -> {yi: 1500}", dn._dream_timeout_by_hub() == {YI: 1500})
_flag = dn.DREAM_HUB_TIMEOUT_BUDGET
dn.DREAM_HUB_TIMEOUT_BUDGET = False
check("flag off -> None", dn._dream_timeout_by_hub() is None)
dn.DREAM_HUB_TIMEOUT_BUDGET = _flag
_tbl = dn._DREAM_TIMEOUT_BY_HUB
dn._DREAM_TIMEOUT_BY_HUB = 5   # not a dict: dict(5) raises
check("broken table -> None (fail-open)", dn._dream_timeout_by_hub() is None)
dn._DREAM_TIMEOUT_BY_HUB = _tbl
check("returns a copy (callers cannot mutate the table)", dn._dream_timeout_by_hub() is not dn._DREAM_TIMEOUT_BY_HUB)

print("\n[4] _gen_episode wiring")
calls: list = []


async def fake_json(urls, system, user, **kw):
    calls.append((list(urls), kw))
    return {"narrative": "a door opens", "symbols": ["door"], "tension_source": "t",
            "unresolved_core": "x", "movement": "unfolding"}


_real_json = dn.call_node_json
dn.call_node_json = fake_json
state = SimpleNamespace(spirit_name="test-entity", axiom="a test axiom")
try:
    ep = asyncio.run(dn.DreamNode()._gen_episode(state, "material", None, 0, "open"))
    check("scene generated", ep is not None and ep["narrative"] == "a door opens")
    urls, kw = calls[-1]
    check("chain unchanged", urls == dn._DREAM_URLS)
    check("flat timeout still _DREAM_TIMEOUT", kw["timeout"] == dn._DREAM_TIMEOUT == 300)
    check("timeout_by_url = {yi: 1500}", kw["timeout_by_url"] == {YI: 1500})
    dn.DREAM_HUB_TIMEOUT_BUDGET = False
    asyncio.run(dn.DreamNode()._gen_episode(state, "material", None, 0, "open"))
    check("flag off -> timeout_by_url None", calls[-1][1]["timeout_by_url"] is None)
    dn.DREAM_HUB_TIMEOUT_BUDGET = _flag

    # retry policy untouched: a failing call is retried len(_DREAM_BACKOFF) more times, then the scene is None
    n_before = len(calls)
    _backoff = dn._DREAM_BACKOFF
    dn._DREAM_BACKOFF = [0, 0]

    async def failing(urls, system, user, **kw):
        calls.append((list(urls), kw))
        raise ValueError("all servers exhausted")
    dn.call_node_json = failing
    ep2 = asyncio.run(dn.DreamNode()._gen_episode(state, "material", None, 0, "open"))
    check("retry policy unchanged: 3 attempts then None", ep2 is None and len(calls) - n_before == 3)
    dn._DREAM_BACKOFF = _backoff
finally:
    dn.call_node_json = _real_json
    dn.DREAM_HUB_TIMEOUT_BUDGET = _flag

# [5] J-4894: core.closure._compose_sync passes the same per-hub budget
print("\n[5] closure._compose_sync wiring")
from core import closure as _cl
_cl_calls: list = []


async def _cl_fake(urls, system, user, **kw):
    _cl_calls.append((list(urls), kw))
    return {"ok": 1}

_cl_real = dn.call_node_json
_cl_fn = _cl._compose_fn
import core.model_client as _mc_mod
_mc_real = _mc_mod.call_node_json
_mc_mod.call_node_json = _cl_fake
_cl._compose_fn = None
try:
    _cl._compose_sync("s", "u")
    check("closure passes timeout_by_url = {yi: 1500}", _cl_calls[-1][1]["timeout_by_url"] == {YI: 1500})
    check("closure keeps flat timeout", _cl_calls[-1][1]["timeout"] == _cl._COMPOSE_TIMEOUT)
    dn.DREAM_HUB_TIMEOUT_BUDGET = False
    _cl._compose_sync("s", "u")
    check("closure flag off -> timeout_by_url None", _cl_calls[-1][1]["timeout_by_url"] is None)
finally:
    _mc_mod.call_node_json = _mc_real
    _cl._compose_fn = _cl_fn
    dn.DREAM_HUB_TIMEOUT_BUDGET = _flag

print("\nALL PASS" if ok_all else "\nSOME FAILED")
sys.exit(0 if ok_all else 1)
