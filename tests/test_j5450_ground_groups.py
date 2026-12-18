"""J-5450: the follow line sends each generation stop as groups of WHOLE grounds that fit the lane window.

No model, no store: _gen_json and judge_panel.rule_detail are stubbed. Run: python tests/test_j5450_ground_groups.py
"""
import asyncio
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from core import follow_line as fl          # noqa: E402
from core import judge_panel                # noqa: E402

FAILS = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def grounds(n, size):
    return [{"fragment_id": f"f{i}", "origin": "reading", "age": "2 days ago",
             "text": (f"passage {i} " + "x" * size)[:size] + f" END{i}"} for i in range(1, n + 1)]


CALLS = []


def install(reply):
    async def fake(system, user):
        CALLS.append((system, user))
        return reply(system, user)
    fl._gen_json = fake


def nums_in(user):
    return [int(n) for n in re.findall(r"^\[(\d+)\]", user, flags=re.M)]


async def main():
    window = fl._line_window_chars()
    check("lane window is 12,288 chars (4,096 tokens x 3)", window == 12288, str(window))

    # 1. small grounds: one call, prompt exactly as before
    CALLS.clear()
    g4 = grounds(4, 200)
    install(lambda s, u: {"why": "I found it in the second.", "cites": [2], "supports": "partly"})
    w = await fl._stop_why("Do stars move?", g4)
    old_user = ("QUESTION: Do stars move?\n\nGROUNDS:\n" +
                "\n".join(f"[{i}] ({g['origin']}, {g['age']}) {g['text']}" for i, g in enumerate(g4, 1)))
    check("small: one WHY call", len(CALLS) == 1, str(len(CALLS)))
    check("small: WHY prompt byte-identical to the old one", CALLS[0][1] == old_user)
    check("small: WHY result has the old keys only", set(w) == {"text", "cites", "supports"}, str(sorted(w)))

    # 2. twelve whole passages of about 2,000 chars (the 2026-12-03 failure): several calls, every ground once, whole
    g12 = grounds(12, 2000)
    for stop, fn, sysp in (("why", lambda: fl._stop_why("Stars are not fixed.", g12), fl._WHY_SYS),
                           ("against", lambda: fl._stop_against("Stars are not fixed.", g12), fl._AGAINST_SYS)):
        CALLS.clear()
        if stop == "why":
            install(lambda s, u: {"why": f"I found something in {nums_in(u)[0]}.", "cites": [nums_in(u)[0], 99],
                                  "supports": "yes" if 5 in nums_in(u) else "no"})
        else:
            install(lambda s, u: {"objection": f"Ground [{nums_in(u)[-1]}] is narrower.", "cites": [],
                                  "scope": f"scope{nums_in(u)[0]}"})
        r = await fn()
        seen = [n for _, u in CALLS for n in nums_in(u)]
        check(f"{stop}: more than one call", len(CALLS) > 1, str(len(CALLS)))
        check(f"{stop}: every ground sent exactly once, overall numbers kept", seen == list(range(1, 13)), str(seen))
        check(f"{stop}: every ground whole", all(f"END{i}" in "".join(u for _, u in CALLS) for i in range(1, 13)))
        worst = max(len(sysp) + len(u) + fl.GEN_MAX_TOKENS * 3 for _, u in CALLS)
        check(f"{stop}: every call fits the window with the answer room", worst <= window, f"{worst} > {window}")
        check(f"{stop}: user prompt under model_client's cap", max(len(u) for _, u in CALLS) <= window)
        check(f"{stop}: one part per call, kept", len(r.get("parts") or []) == len(CALLS))
        check(f"{stop}: every group's text is in the answer", all(p["text"] in r["text"] for p in r["parts"]))
        if stop == "why":
            check("why: a cite outside its own group is dropped", 99 not in r["cites"])
            check("why: supports is the strongest group's", r["supports"] == "yes", r["supports"])
            why12 = r
        else:
            check("against: cites recovered from the sentence, per group",
                  r["cites"] == sorted({p["grounds"][-1] for p in r["parts"]}), str(r["cites"]))
            check("against: scopes joined", r["scope"].count(";") == len(r["parts"]) - 1, r["scope"])
            against12 = r

    # 3. consequences: per group, the WHY in every call, duplicates merged
    CALLS.clear()
    install(lambda s, u: {"consequences": [
        {"text": "The same sentence comes back from every group.", "question_word": "what", "check_in": "memory"},
        {"text": f"A sentence only group starting at {nums_in(u)[0]} gives.", "question_word": "when", "check_in": "world"}]})
    cons = await fl._stop_consequences("Stars are not fixed.", g12, why12)
    check("consequences: more than one call", len(CALLS) > 1)
    check("consequences: WHY carried in every call", all(f"WHY: {why12['text']}\n" in u for _, u in CALLS))
    check("consequences: every ground once", [n for _, u in CALLS for n in nums_in(u)] == list(range(1, 13)))
    check("consequences: duplicate merged, the rest kept", len(cons) == 1 + len(CALLS), str(len(cons)))
    worst = max(len(fl._CONS_SYS) + len(u) + fl.GEN_MAX_TOKENS * 3 for _, u in CALLS)
    check("consequences: every call fits the window", worst <= window, f"{worst} > {window}")

    # 4. no grounds: consequences still makes its one call (the old path); why and against skip
    CALLS.clear()
    install(lambda s, u: {"consequences": []})
    await fl._stop_consequences("Stars are not fixed.", [], {"text": ""})
    check("no grounds: one consequences call, no GROUNDS block", len(CALLS) == 1 and "GROUNDS" not in CALLS[0][1])

    # 5. one ground bigger than the window goes alone, whole
    CALLS.clear()
    big = grounds(3, 500)
    big[1]["text"] = "y" * 15000 + " ENDBIG"
    install(lambda s, u: {"why": "I see it.", "cites": [], "supports": "partly"})
    await fl._stop_why("q?", big)
    check("oversize ground: sent alone and whole",
          any(nums_in(u) == [2] and "ENDBIG" in u for _, u in CALLS), str([nums_in(u) for _, u in CALLS]))

    # 6. the judges: one panel call per group, each with only that group's grounds; strongest verdict wins
    J = []

    async def fake_rule(system, user, key, context=""):
        J.append((key, user))
        if key == "cuts":
            return {"verdict": 9 in nums_in(user) or None, "how": "agree", "v1": None, "v2": None} if 9 in nums_in(user) \
                else {"verdict": False, "how": "agree", "v1": None, "v2": None}
        if key == "supported":
            return {"verdict": 1 in nums_in(user), "how": "agree", "v1": None, "v2": None}
        return {"verdict": True, "how": "agree", "v1": None, "v2": None}
    judge_panel.rule_detail = fake_rule
    cargo = {"grounds": g12, "why": why12, "against": against12, "consequences": cons}
    out = await fl._judge("Stars are not fixed.", cargo, "testq0001")
    n_groups = len(why12["parts"])
    cuts = [u for k, u in J if k == "cuts"]
    sup = [u for k, u in J if k == "supported"]
    check("judge c: one call per group", len(cuts) == n_groups, str(len(cuts)))
    check("judge a: one call per group", len(sup) == n_groups, str(len(sup)))
    check("judge: no call carries all twelve grounds", all(len(nums_in(u)) < 12 for u in cuts + sup))
    check("judge: every ground judged once per question",
          sorted(n for u in cuts for n in nums_in(u)) == list(range(1, 13)))
    check("judge c: strongest verdict (yes) wins", out["c"] == "yes", str(out["c"]))
    check("judge a: strongest verdict (yes) wins", out["a"] == "yes", str(out["a"]))
    check("judge: per-group verdicts kept", len(out.get("c_parts") or []) == n_groups and len(out.get("a_parts") or []) == n_groups)
    check("judge: largest judge prompt under 24,576 chars", max(len(u) for u in cuts + sup) < 24576)

    # 7. single-group judge call unchanged in shape
    J.clear()
    out = await fl._judge("q", {"grounds": g4, "why": {"text": "I found it.", "cites": [1], "supports": "yes"},
                                "against": {"text": "Ground [2] is narrower.", "cites": [2], "scope": ""},
                                "consequences": []}, "testq0002")
    check("small: one cuts call and one supported call", [k for k, _ in J] == ["cuts", "supported"], str([k for k, _ in J]))
    check("small: no parts keys", "c_parts" not in out and "a_parts" not in out)

    # 8. flag off = one call with everything
    fl.GROUND_GROUPS_ON = False
    CALLS.clear()
    install(lambda s, u: {"why": "I see.", "cites": [1], "supports": "partly"})
    await fl._stop_why("q?", g12)
    check("flag off: one call with all twelve", len(CALLS) == 1 and nums_in(CALLS[0][1]) == list(range(1, 13)))
    fl.GROUND_GROUPS_ON = True

    print()
    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
