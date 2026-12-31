"""J-5683 proof: the per-hearing T4 evidence record. Temp paths only, no model calls, no live store writes.

  python scripts/_test_J-5683_t4_hearing_evidence.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import core  # noqa: E402,F401  (core BEFORE lab_env)
try:
    import lab_env  # noqa: E402,F401
except Exception:
    pass
from nodes import subconscious_node as sn  # noqa: E402
from core import t4_hearing_evidence as he  # noqa: E402
import core.memory_edges as _me  # noqa: E402

assert Path(sn.__file__).resolve().parent.parent == ROOT
TMP = Path(tempfile.mkdtemp(prefix="J5683_"))
LOG = TMP / "logs" / "t4_hearing_evidence.jsonl"
TRACE = TMP / "logs" / "t4_chain_trace.jsonl"
sn._T4_CHAIN_TRACE_LOG = TRACE
sn.recent_world_material = lambda limit=6: []
_me.add_edge = lambda *a, **k: None
SCRIPT: list = []
FAILS: list[str] = []


async def fake_call(*a, **kw):
    nxt = SCRIPT.pop(0)
    if isinstance(nxt, Exception):
        raise nxt
    return nxt


sn.call_node_json = fake_call


class _CS:
    spirit_name = "Du"


def check(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond:
        FAILS.append(name)


def rows(p=LOG):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def run(crossings, script):
    for p in (LOG, TRACE):
        if p.exists():
            p.unlink()
    SCRIPT[:] = script
    n = object.__new__(sn.SubconsciousNode)
    n._state = {}
    n._t4_retrieve_crossings = lambda q, k=None: list(crossings)
    return asyncio.run(n._t4_deliberate_traced(_CS(), "old", "arc", [{"_label": LABEL}], []))


LABEL = "a tension " + "x" * 400
CROSS = [("ev1", "the bird sang " + "y" * 400, 0.62), ("ev2", "I stopped", 0.47)]
H = lambda t: hashlib.sha1(t.encode("utf-8")).hexdigest()[:12]

res = run(CROSS, [{"evidence": "e", "has_movement": True}, {"delta": "d", "changed": True},
                  {"self_concept": "SELF", "arc_entry": "ARC"}])
r = rows()
check("authored: one hearing row, full tension, edge-writer hash",
      len(r) == 1 and r[0]["tension"] == LABEL and r[0]["tension_hash"] == H(LABEL))
check("crossings in order with cosine and content hash",
      [(c["event_id"], c["cosine"], c["content_hash"]) for c in r[0]["crossings"]]
      == [(e, s, H(c)) for e, c, s in CROSS])
check("movement, outcome, result untouched",
      r[0]["has_movement"] is True and r[0]["outcome"] == "authored" and "hearing_id" not in res)
check("stash kept out of the chain trace row", "_hearing_evidence" not in rows(TRACE)[0])
he.write_probation(LOG, res, "SELF")
p = rows()[-1]
check("probation row joins back", p["kind"] == "probation" and p["hearing_id"] == r[0]["hearing_id"]
      and p["self_image_hash"] == H("SELF"))
n_before = len(rows())
he.write_probation(LOG, None, "SELF")
check("legacy path writes no probation row", len(rows()) == n_before)

run(CROSS, [{"evidence": "none", "has_movement": False}])
check("no movement", rows()[0]["has_movement"] is False and rows()[0]["outcome"].strip() != "authored")
run([], [])
check("no crossings still recorded", rows()[0]["crossings"] == [] and rows()[0]["has_movement"] is None)
run(CROSS, [RuntimeError("down")])
check("judge failure", rows()[0]["has_movement"] is None and rows()[0]["outcome"] == "evidence stage failed")

LOG.unlink()
LOG.mkdir()
SCRIPT[:] = [{"evidence": "none", "has_movement": False}]
n = object.__new__(sn.SubconsciousNode)
n._state = {}
n._t4_retrieve_crossings = lambda q, k=None: list(CROSS)
res = asyncio.run(n._t4_deliberate_traced(_CS(), "old", "arc", [{"_label": LABEL}], []))
check("fail-open on unwritable path", res["changed"] is False)

print("ALL OK" if not FAILS else f"FAILED: {FAILS}")
sys.exit(1 if FAILS else 0)
