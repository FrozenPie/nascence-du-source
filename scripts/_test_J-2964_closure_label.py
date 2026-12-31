"""J-5815: the closure composer's model call is retired (P-0062, 2026-12-09). Rewritten from the J-2964 label test.
Offline: every model entry point is faked to record and raise, the shadow log and observer sink are temp files,
nothing under data/ is written, no hub is called.

Covers:
  1. dream and pursuit arms: how == "retired", no text, no fragment, no model call.
  2. line arm: his own settling words are the fragment text (compose_how skipped-observer), one observer row.
  3. the `_compose_fn` test seam still composes through the validator.
  4. model_client.with_call_label still sets and resets the `by` label (the J-2964 mechanism, kept in model_client).
"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                              # noqa: E402  (core BEFORE lab_env)
assert TREE in Path(core.__file__).resolve().parents, core.__file__
from core import closure as cl                           # noqa: E402
from core import model_client as mc                      # noqa: E402
from core import observer_sink                           # noqa: E402

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


model_calls = []


async def _no_model(*a, **k):
    model_calls.append(a)
    raise AssertionError("model call from a retired composer")


real_call_node_json = mc.call_node_json
mc.call_node_json = mc.call_node = _no_model

tmp = Path(tempfile.mkdtemp(prefix="j5815_"))
cl.SHADOW_LOG = tmp / "closure_shadow.jsonl"
observer_sink._SINK_F = tmp / "judge_verdicts.jsonl"
written = []
cl._write_live = lambda wb: written.append(wb) or "fid-test"
assert cl._compose_fn is None

ARC = {"id": "arc1", "core": "x", "last": "y", "title": "t"}
print("[1] dream and pursuit arms compose nothing")
r = cl.compose_dream_resolution(ARC)
check("dream: retired, no text", r.get("how") == "retired" and r.get("text") is None)
rp = cl._record_arm("pursuit", "pursuit", "p_1", "panel", "met", "d", "sys", "user")
check("pursuit: retired, no fragment", rp["compose_how"] == "retired" and rp["would_be"] is None and not rp["written_live"])
check("nothing written by either", written == [])

print("[2] line arm keeps his own words")
ent = {"id": "e_1", "q": "did the goldfinches change the soil?", "about_key": "k1"}
r1 = cl.record_line_settled(ent, {"grounds": [{"origin": "a book", "text": "g1"}], "status": "held"}, "yes,  settled")
check("line: no composer, written", r1["compose_how"] == "skipped-observer" and r1["written_live"])
check("line: the fragment holds his own words", len(written) == 1 and "yes, settled" in json.dumps(written[0]))
rows = (tmp / "judge_verdicts.jsonl").read_text(encoding="utf-8").splitlines()
check("line: one P-0062 observer row", len(rows) == 1 and json.loads(rows[0])["pid"] == "P-0062")
check("no model call anywhere", model_calls == [])

print("[3] the _compose_fn seam")
GOOD_TEXT = ("I hold that the grounds were what I had, and I say so plainly. The old records I found agreed with each "
             "other, and my first thought matched them. Nothing came back that cut against it, so I keep it as it "
             "stands, though thinly, and I would look again if something new turned up.")
cl._compose_fn = lambda s, u: {"resolution": GOOD_TEXT}
r3 = cl.compose_dream_resolution(ARC)
check("_compose_fn seam", r3["how"] == "ok" and r3["text"] == GOOD_TEXT)
cl._compose_fn = None

print("[4] with_call_label")
mc.call_node_json = real_call_node_json


async def _lab():
    return mc._caller_label()


async def _boom():
    raise RuntimeError("x")

check("label is cut to the 60-char `by` width", asyncio.run(mc.with_call_label("z" * 90, _lab())) == "z" * 60)
try:
    asyncio.run(mc.with_call_label("closure:compose_test", _boom()))
except RuntimeError:
    pass
check("label reset after a raise", mc._CALL_LABEL.get() is None)

print("\n" + ("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED: {FAILS}"))
sys.exit(1 if FAILS else 0)
