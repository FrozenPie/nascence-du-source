"""J-5464 (F-6435): narrative_quality.observe logs a title-only t4_arc without sending it to the coder.

Offline: the coder is a stub, and the log global is pointed at a temp folder before any call.
Run: python scripts/_test_J-5464_title_only_arc.py      (exit 0 = every check passed)
"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import narrative_quality as nq  # noqa: E402

assert Path(nq.__file__).resolve().is_relative_to(ROOT), nq.__file__
CALLS, FAILS = [], []


async def stub(urls, sys_p, user_p, **kw):
    CALLS.append(user_p)
    return {"agency": 0.8, "communion": 0.5, "transformation": "flat", "reasoning": "r"}


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def observe(kind, text):
    CALLS.clear()
    det = asyncio.run(nq.observe(stub, ["http://stub.invalid"], kind, text, ts=100.0))
    return det, json.loads(nq._LOG.read_text(encoding="utf-8").splitlines()[-1])


with tempfile.TemporaryDirectory() as tmp:
    nq._LOG = Path(tmp) / "narrative_quality_log.jsonl"
    det, r = observe("t4_arc", "  Chapter IV: The Permeable Boundary  ")
    check("title-only arc: no coder call", not CALLS)
    check("row: llm null, reason title_only, no coder named",
          r["llm"] is None and r["llm_skip_reason"] == "title_only"
          and r["coder_model"] is None and r["coder_endpoint"] is None)
    check("row: no llm-derived keys, det still returned and logged",
          "agency_disagree" not in r and "transform_agree" not in r and r["det"] == det)
    for label, kind, text in (("arc of exactly 60 chars", "t4_arc", "I" * 60),
                              ("short self-concept", "t4_self_concept", "A title"),
                              ("short chapter", "chapter", "A title")):
        _, r = observe(kind, text)
        check("still coded: " + label, len(CALLS) == 1 and r["llm"] is not None and "llm_skip_reason" not in r)

print("\nALL OK" if not FAILS else f"\nFAILED: {FAILS}")
sys.exit(1 if FAILS else 0)
