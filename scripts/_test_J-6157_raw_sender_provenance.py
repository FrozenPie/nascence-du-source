"""Hermetic test for J-6157 (F-7180): every raw sender writes a prompt_call_provenance row. No LLM, no live data."""
from __future__ import annotations
import ast, asyncio, json, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import prompt_call_provenance as pcp, flow_switch, telemetry, judge_panel, lane_scheduler
import prompt_site_census as census_mod

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

# 1. static: every census raw_http site has observe_payload in its own function; judge sites go through
#    judge_panel._ask (every rule / rule_detail / _ask ends there), which is one of the raw_http sites.
def hooked(module: str, qual: str) -> bool:
    node = ast.parse((ROOT / (module.replace(".", "/") + ".py")).read_text(encoding="utf-8-sig"))
    for part in qual.split("."):
        node = next(c for c in ast.iter_child_nodes(node)
                    if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and c.name == part)
    return any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "observe_payload" for n in ast.walk(node))

sites, _ = census_mod.census()
raw = [s for s in sites if s["kind"] == "raw_http"]
missing = [s["key"] for s in raw if not hooked(s["module"], s["fn"])]
check(f"all {len(raw)} census raw_http sites call observe_payload (missing: {missing})", raw and not missing)
check("judge_panel._ask, the judge sites' only sender, is hooked", hooked("core.judge_panel", "_ask"))

# 2. runtime
tmp = Path(tempfile.mkdtemp(prefix="J-6157_"))
telemetry.enter_lab_mode()
telemetry.log_llm_call = lambda *a, **k: None
pcp._FILE = tmp / "prov.jsonl"
judge_panel._LOG = tmp / "judge.jsonl"
judge_panel._INPUTS_LOG = tmp / "judge_inputs.jsonl"
judge_panel.JUDGE_1 = judge_panel.JUDGE_2 = judge_panel.TIEBREAK = "http://127.0.0.1:1"
flow_switch._SWITCH_F = tmp / "flow_switches.json"

def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({"prompt_call_provenance": on}))
    flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})

def rows():
    return [json.loads(l) for l in pcp._FILE.read_text(encoding="utf-8").splitlines()] if pcp._FILE.exists() else []

payload = {"model": "judge", "messages": [{"role": "system", "content": "Secret system."},
                                          {"role": "user", "content": "Secret user 42"}], "options": {"num_ctx": 4096}}

def a_station():
    pcp.observe_payload(payload, "http://127.0.0.1:1")

switch(False)
a_station()
check("off: no row", not rows())
switch(True)
a_station()
r = rows()
check("row names the sending function", len(r) == 1 and r[0]["fn"] == "a_station" and r[0]["caller"].startswith("__main__:"))
check("sizes, num_ctx, no text", r[0]["chars_user"] == len("Secret user 42") and r[0]["num_ctx"] == 4096
      and "Secret" not in pcp._FILE.read_text(encoding="utf-8"))
pcp.observe_call("Secret system.", "Secret user 42", 14)
check("same assembly hash as observe_call on the same text", rows()[-1]["assembly_sha256"] == r[0]["assembly_sha256"])
pcp.observe_payload({"messages": [{"role": "user", "content": [{"type": "text", "text": "abc"}, {"type": "image_url"}]}]})
check("list content: text parts only", rows()[-1]["chars_user"] == 3)
pcp.observe_payload(None)
check("fail-open on a bad payload", True)

async def a_ruler():
    return await judge_panel.rule_detail("sys", "user", "ok")

n0 = len(rows())
asyncio.run(a_ruler())
new = rows()[n0:]
check(f"rule_detail rows ({len(new)}) name the caller, not judge_panel", new and all(x["fn"] == "a_ruler" for x in new))

async def a_direct():
    import aiohttp
    async with aiohttp.ClientSession() as s:
        return await judge_panel._ask(s, "http://127.0.0.1:1", "sys", "user", "ok", timeout=2)

n0 = len(rows())
asyncio.run(a_direct())
new = rows()[n0:]
check("direct _ask names the caller", len(new) == 1 and new[0]["fn"] == "a_direct")

print("ALL PASS" if ok_all else "FAILED")
sys.exit(0 if ok_all else 1)
