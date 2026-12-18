"""J-5935 (D-1461): over-window pre-fire material goes in several calls, whole items only. No model, temp paths only.
Run: python scripts/_test_J-5935_prefire_parts.py"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import curiosity_flow as cf        # noqa: E402
from core import curiosity_prefire as cp     # noqa: E402
from core import judge_panel as jp           # noqa: E402
from core import prefire_parts as pp         # noqa: E402

FAILS = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {str(extra)[:300]}"))
    if not ok:
        FAILS.append(name)


def covered(parts, world, own):
    w = [x for p in parts for x in p[0]]
    o = [x for p in parts for x in p[1]]
    return set(w) == set(world) and o == own


def fits(parts, room):
    return all(pp._size(w, "\n\n") + pp._size(o, "\n\n") <= room for w, o in parts)


# -- planning ------------------------------------------------------------------------------------------------
world, own = ["w" * 100, "x" * 100], [f"{i:02d}" + "o" * 298 for i in range(12)]
parts, big = pp.plan_parts(world, own, 1000)
check("small evidence repeated in every part", not big and len(parts) > 1 and all(p[0] == world for p in parts))
check("own shared out whole, in order", covered(parts, world, own) and fits(parts, 1000), parts)
world2 = [f"W{i}" + "w" * 398 for i in range(7)]
parts, big = pp.plan_parts(world2, own, 1000)
check("big evidence split, nothing lost", not big and covered(parts, world2, own) and fits(parts, 1000))
check("every part has evidence", all(p[0] for p in parts), [(len(w), len(o)) for w, o in parts])
parts, big = pp.plan_parts(world, own + ["z" * 5000], 1000)
check("one item too big: no parts", parts == [] and [(b, len(x)) for b, x in big] == [("own", 5000)])
old = "Recent themes:\n  - a\n  - b\nstill b\n\nUnresolved threads:\n  - c"
check("older items", pp.old_items(old) == ["Recent themes:", "  - a", "  - b\nstill b", "Unresolved threads:", "  - c"],
      pp.old_items(old))

# -- combine -------------------------------------------------------------------------------------------------
P = lambda a, u, **k: dict({"answerable": a, "unsupported_link": u, "err": None}, **k)    # noqa: E731
c = pp.combine([P(False, True), P(True, False)])
check("any answerable, any support", (c["answerable"], c["unsupported_link"], c["score"]) == (True, False, 2), c)
c = pp.combine([P(False, True), P(False, True)])
check("none", c["score"] == 0, c)
c = pp.combine([P(True, False), {"err": "timeout"}])
check("a failed part: no score", c["score"] is None and c["err"] == "timeout", c)

# -- end to end ----------------------------------------------------------------------------------------------
reads = [f"{i:03d} " + "A cow and a pig give manure for an acre. " * 5 for i in range(3)]
thoughts = [f"{i:03d} " + "private musing about twine " * 40 for i in range(60)]
items = [(1.0, "From what I read", t.strip()) for t in reads] + [(2.0, "A thought I had", t.strip()) for t in thoughts]
material = cp.material_from_prompt(cf.compose("Q: soil?\nA: yes\n\nmore of it", items, False))
seen = []


async def ask(system, user):
    seen.append(user)
    sup = "manure for an acre" if len(seen) == 2 else ""
    return {"support": sup, "answerable": bool(sup), "unsupported_link": not sup, "why": "x"}, None, 0.1


cands = ["How much manure?", "What is time?"]
room = pp.window_chars(jp.CURIOSITY_PREFIRE_URL, jp.CURIOSITY_PREFIRE_NUM_PREDICT)
with tempfile.TemporaryDirectory() as td:
    log = Path(td) / "shadow.jsonl"
    old_live = cp.profile.LIVE
    cp.profile.LIVE = True
    try:
        row = asyncio.run(cp._run(cands, cands[0], material, ask=ask, path=log))
        n = len(seen)
        huge = cp.material_from_prompt(cf.compose("Q: soil?", [(1.0, "From what I read", "y " * 20000)], False))
        row2 = asyncio.run(cp._run(cands, cands[0], huge, ask=ask, path=log))
        saved = [json.loads(x) for x in open(Path(td) / cp._INPUTS_NAME, encoding="utf-8")]
        f = cp.status(log)["formats"]["flow"]
    finally:
        cp.profile.LIVE = old_live
    k = row["n_parts"]
    check("several calls per candidate", k > 1 and n == 2 * k, (k, n))
    check("every call within the window", all(len(jp.CURIOSITY_PREFIRE_SYSTEM) + len(u) <= room for u in seen))
    check("every item carried whole", all(any(t.strip() in u for u in seen[:k]) for t in reads + thoughts)
          and any("more of it" in u for u in seen[:k]))
    check("per-part verdicts logged", len(row["candidates"][0]["parts"]) == k
          and row["candidates"][0]["parts"][1]["answerable"] is True)
    check("combined", row["candidates"][0]["score"] == 2 and row["candidates"][1]["score"] == 0, row["candidates"][0])
    check("too big: no call, marked", row2["too_big"] and len(seen) == n
          and [x["err"] for x in row2["candidates"]] == ["too_big", "too_big"] and row2["would_pick_i"] is None, row2)
    check("whole inputs saved", [s["material"] for s in saved] == [material, huge] and row["input_saved"])
    check("status counts", f["split_rows"] == 1 and f["too_big_rows"] == 1, f)

print("FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
