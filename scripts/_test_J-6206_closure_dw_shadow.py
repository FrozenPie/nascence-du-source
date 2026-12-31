"""
J-6206 (D-1514 A): the SHADOW commitment closure arm reads done_when from the second-call shadow log when the side store
has none. Achieved matching (commitment_ledger, done_when.get) is unchanged. Hermetic: every log in a temp dir, composer
and live write stubbed, no model call.
Run:  python scripts/_test_J-6206_closure_dw_shadow.py   (from the tree under test)
"""
from __future__ import annotations
import sys, tempfile, json
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # BEFORE anything lab-ish
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
import core.closure as cl
import core.commitment_ledger as led
import core.done_when as dw
import core.memory.store as _st
import core.memory_edges as _me

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

tmp = Path(tempfile.mkdtemp(prefix="J-6206_"))
cl.SHADOW_LOG = tmp / "closure_shadow.jsonl"
dw.STORE = tmp / "done_when.jsonl"
dw.SHADOW_LOG = tmp / "second_call.jsonl"
writes = []
_st.store_fragment = lambda **kw: writes.append(kw) or "fid-1"
_me.add_edge = lambda *a, **kw: True
cl._compose_sync = lambda s, u: {"resolution": " ".join(["I"] + ["opened"] * 49)}

def stand(i):
    return {"id": i, "statement": "I must open that book now."}

DEED = "librarian cliff swallows - 1 time(s)"
EV = "action: " + DEED

def run(i):
    return cl.record_commitment_achieved(stand(i), EV, DEED)

check("no logs at all -> None", run("S0") is None)
dw.SHADOW_LOG.write_text("\n".join([
    "not json",
    json.dumps({"stand_id": "S1", "done_when": "", "error": "no_reply"}),
    json.dumps({"stand_id": "S1", "done_when": "when I have opened the book"}),
    json.dumps({"stand_id": "S2", "done_when": "when I have opened the book", "prompt_version": 2}),
    json.dumps({"stand_id": "S3", "done_when": ""}),
    json.dumps({"stand_id": "S4", "done_when": "when I have opened the book", "prompt_version": 2}),
]) + "\n", encoding="utf-8")
r1, r2 = run("S1"), run("S2")
check("shadow line -> resolution row, marked second_call_shadow v1", r1 and r1["kind"] == "resolution"
      and r1["done_when_source"] == "second_call_shadow" and r1["done_when_prompt_version"] == 1)
check("new wording is marked v2", r2 and r2["done_when_prompt_version"] == 2)
check("nothing written to memory", not writes and not r1["written_live"] and not r2["written_live"])
check("empty shadow line -> None", run("S3") is None)
check("unknown stand -> None", run("S9") is None)
check("get() does not see the shadow line", dw.get("commitment", "S4") is None)
check("achieved match still ignores it", led._dw_text("S4") == "")
check("side store not written", not dw.STORE.exists())
dw.record("commitment", "S4", "when I have opened the book", "test")
r4 = run("S4")
check("side store wins when it has a line", r4 and r4["done_when_source"] == "side_store"
      and "done_when_prompt_version" not in r4)
cl.CLOSURE_ARMS = set(cl.CLOSURE_ARMS) | {"commitment"}
dw.SHADOW_LOG.write_text(json.dumps({"stand_id": "S5", "done_when": "when I have opened the book"}) + "\n",
                         encoding="utf-8")
check("arm flipped live -> shadow line is not read", run("S5") is None and not writes)
print("ALL PASS" if ok_all else "FAILURES")
sys.exit(0 if ok_all else 1)
