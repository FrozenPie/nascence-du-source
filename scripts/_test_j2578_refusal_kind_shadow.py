"""
J-2578 (F-3308, plan error_pathway): core.procedures refusal-kind shadow.

1. refusal_kind() on the real world answer strings F-3308 quoted (copied from data/procedures.json evidence and
   core/garden.py's water answer): grass short already / soil already wet -> already; no seed to hand, choked grate,
   no matches left, bed clean -> precond; the clock ("turn the key ... until it will not turn") -> NOT skill (the live
   _REFUSAL regex flags it as a refusal: a false positive, so a skill-only dock rule would not dock it).
2. observe_hand() on a refusal: the live dock is unchanged (dock_pending=1, rung held down as before) and one shadow
   row lands in the redirected side log with kind + skill-only counterfactual rung. A success writes no shadow row.
3. Kill switch REFUSAL_KIND_SHADOW=False writes nothing.
4. J-6538 (F-7773, D-1647): the plain precond sentences (core.procedures._PRECOND_SAID) are a row of the live table.
   Each fragment is still a sentence its module returns (read from the source, so a reworded sentence fails here), is
   graded a refusal and tagged precond; a skill word in the same answer still wins; the carrier note stays unknown
   (object needs a ruling). J-6599 (D-1654): the cat's handling-budget refusal is now precond too (3 fragments). Under observe_hand the new tag moves nothing but the tag:
   the row is the same as for an unknown refusal (no dock, no failure, no defeater, same rung, last_outcome kept).
Run from a throwaway worktree: python scripts/_test_j2578_refusal_kind_shadow.py
"""
import ast
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")

import core  # noqa: E402  -- core BEFORE lab_env (F-2570-era leak rule)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
import core.procedures as procedures  # noqa: E402
import lab_env  # noqa: E402
from lab_env import isolate  # noqa: E402

# keep the lab sandbox inside the tree under test (lab_env hardcodes C:\Nascence\data\_lab)
lab_env._ROOT = ROOT
lab_env._LAB_ROOT = ROOT / "data" / "_lab"
lab_env._ISOLATE_OUTCOMES_LOG = lab_env._LAB_ROOT / "_isolate_outcomes.jsonl"

CASES = [
    ("The grass is short already; there is nothing to cut.", "already"),
    ("You water the bed, but the soil was already wet through; it pools on the surface and stands there.", "already"),
    ("You have no seed to hand \u2014 the tin is not here.", "precond"),
    ("You lay the fire on the choked grate and light it; it smoulders, will not draw, and goes out in its ", "skill"),  # J-4181: skill before precond
    ("No matches left to light it with.", "precond"),
    ("You go over the bed, but it is clean; nothing to pull.", "precond"),
    ("The knot slips.", "skill"),
]
CLOCK = "You turn the key in the back of the clock until it will not turn, set the hands by the light as best"

fails = 0


def check(cond, msg):
    global fails
    print(("PASS " if cond else "FAIL ") + msg)
    fails += 0 if cond else 1


# 1. classifier
for ans, want in CASES:
    got = procedures.refusal_kind(ans)
    check(got == want, f"refusal_kind({ans[:40]!r}) = {got} (want {want})")
check(bool(procedures._REFUSAL.search(CLOCK)), "clock answer IS flagged by the live _REFUSAL regex (false positive)")
check(procedures.refusal_kind(CLOCK) == "unknown", f"clock answer kind = {procedures.refusal_kind(CLOCK)} (want unknown, not skill)")

# 4a. J-6538: the plain precond sentences, as the logs hold them (F-7758 counts them: 41 of the 49 once-unknown)
J6538 = [
    "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry. It needs rain.",
    "The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain.",
    "You would need the water pail, filled, or a scoop of sand; you have neither to hand.",
    "There are no dry logs to split; only the green stack, which would only bruise.",
    "There is nothing here to saw.",
    "You turn up the wick and strike a match \u2014 nothing. The lamp is dry; it wants oil before it will burn.",
    "There is nothing in the grate to bank.",
    "Not in the dark.",
    "You cannot see the book from the garden.",
]
for ans in J6538:
    check(procedures.refusal_kind(ans) == "precond", f"J-6538 refusal_kind({ans[:40]!r}) = {procedures.refusal_kind(ans)} (want precond)")
NOTE = "You write out a note, but nothing on it is a thing the carrier brings; you fold it and put it back in your pocket."
check(procedures.refusal_kind(NOTE) == "unknown", "J-6538: the carrier note stays unknown in the live table (object is instruments-only)")
# J-6599 (D-1654): the cat's handling-budget refusal is her state refusing, so precond. Whole sentences as core/cat.py
# says them, and the 100-character form the shadow log keeps (the 2 rows that were unknown of 110).
J6599 = [
    "The cat slides out from under your hand and is away, tail lashing; she will not be handled again for a while yet.",
    "the cat slides out from under your hand and is away, tail lashing; she will not be handled again for",
    "Mog slides out from under your hand, tail lashing, and is somewhere you cannot see; she will not be handled again for a while yet.",
    "The cat has plainly had her fill of you for now; she pulls free and stalks off to be somewhere your hands are not.",
    # J-6609: the other three handling-budget sentences (indoors and out) and the sleeping one
    "The cat has had enough of your hands for one stretch \u2014 one flat look, a flick of the tail, and she slips out from under your hand and out of sight.",
    "The cat has had enough of your hands for one stretch \u2014 one flat look, a flick of the tail, and she is gone before you can reach for her again.",
    "The cat has plainly had her fill of you for now; she pulls free and is gone from the room's open places.",
    "The cat is deep asleep and does not stir; whatever you meant for her waits.",
]
for ans in J6599:
    check(procedures.is_refusal(ans) and procedures.refusal_kind(ans) == "precond",
          f"J-6599 refusal_kind({ans[:40]!r}) = {procedures.refusal_kind(ans)} (want precond)")
check(procedures.refusal_kind("She slides out from under your hand.") == "unknown",
      "J-6599: the bare words alone are not tagged; only her whole refusal sentence is")
check(procedures.refusal_kind("The knot slips out from under your hand.") == "skill",
      "J-6609: 'slips' outside her whole sentence is still skill")
check(procedures.refusal_kind("The barrel is dry and the tap handle snaps.") == "skill", "J-6538: a skill word still wins over a plain precond sentence")
check(procedures.refusal_kind("The lantern is dry, and it is already lit.") == "already", "J-6538: already still wins over a plain precond sentence")
check(procedures.REFUSAL_KINDS[-1][0] == "precond" and [k for k, _ in procedures.REFUSAL_KINDS].count("skill") == 2
      and [k for k, _ in procedures.REFUSAL_KINDS].index("skill") < len(procedures.REFUSAL_KINDS) - 1,
      "J-6538: the new row is a precond row placed after both skill rows")
check({k for k, _ in procedures.REFUSAL_KINDS} == {"already", "skill", "precond"}, "J-6538: no new kind in the live table (no object)")


def _said(mod):
    """Every string a module can say: constants, and f-strings with each placeholder shown as {}."""
    out = []
    for n in ast.walk(ast.parse((ROOT / "core" / f"{mod}.py").read_text(encoding="utf-8"))):
        if isinstance(n, ast.JoinedStr):
            out.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
    return out


nfrag = 0
for mod, frags in procedures._PRECOND_SAID.items():
    said = [x for x in _said(mod)] if mod != "procedures" else []
    for frag in frags:
        nfrag += 1
        whole = [x for x in said if frag in x]
        check(bool(whole), f"J-6538 {mod}: still said in the source: {frag[:50]!r}")
        for x in whole:
            ans = x.replace("{}", "thing")
            ok = procedures.is_refusal(ans) and procedures.refusal_kind(ans) in ("precond", "already")
            if not ok:
                check(False, f"J-6538 {mod}: graded refusal={procedures.is_refusal(ans)} kind={procedures.refusal_kind(ans)}: {ans[:70]!r}")
check(nfrag == 18, f"J-6538 13 + J-6599/J-6609 5 cat: 18 plain precond fragments in the live table (got {nfrag})")

# 2./3. observe_hand under isolation
with isolate(db="empty", also=[(procedures, ["_F", "_LOG", "_REFUSAL_KIND_SHADOW_LOG"])]) as lab:
    shadow = Path(procedures._REFUSAL_KIND_SHADOW_LOG)
    check(str(shadow).startswith(str(lab)), f"shadow log redirected into lab dir ({shadow})")
    # a procedure that has already earned 'persisted' (2 ok days) so a dock is visible as a rung drop
    d = {"procedures": {}, "archive": []}
    row = procedures._new("world:mow", "world", "I can mow", "the world answered my hand")
    row.update({"successes": 2, "days_ok": ["2026-10-01", "2026-10-02"], "last_reinforced": 0.0})
    procedures._climb(row, time.time())
    d["procedures"]["world:mow"] = row
    Path(procedures._F).write_text(json.dumps(d), encoding="utf-8")
    check(row["rung"] == "persisted", f"fixture rung = {row['rung']}")

    p = procedures.observe_hand("mow", "The grass is short already; there is nothing to cut.", "garden")
    check(p.get("dock_pending", 0) == 0 and p["rung"] == "persisted" and p["failures"] == 0, f"J-4181 skill-only: already-refusal does not dock: dock_pending={p.get('dock_pending', 0)} rung={p['rung']}")
    rows = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(len(rows) == 1, f"one shadow row after one refusal (got {len(rows)})")
    r = rows[0]
    check(r["kind"] == "already" and r["rung_live"] == "persisted" and r["rung_skill_only"] == "persisted"
          and r["diverges"] is False and r["would_dock_skill_only"] is False, f"shadow row {r}")

    procedures.observe_hand("knot", "The knot slips.", "porch")
    rows = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(rows[-1]["kind"] == "skill" and rows[-1]["would_dock_skill_only"] is True and rows[-1]["diverges"] is False,
          f"skill refusal row {rows[-1]}")

    # 4b. J-6538: tag only. The same fixture row, once refused by an unknown sentence and once by a plain precond
    # sentence: every field that decides a rung is equal; only the evidence tag and the shadow kind differ.
    def _fresh(fam):
        dd = json.loads(Path(procedures._F).read_text(encoding="utf-8"))
        rr = procedures._new("world:" + fam, "world", "I can " + fam, "the world answered my hand")
        rr.update({"successes": 2, "days_ok": ["2026-10-01", "2026-10-02"], "last_reinforced": 0.0, "last_outcome": "ok"})
        procedures._climb(rr, time.time())
        dd["procedures"]["world:" + fam] = rr
        Path(procedures._F).write_text(json.dumps(dd), encoding="utf-8")
    KEEP = ("rung", "confidence", "dock_pending", "failures", "successes", "defeaters", "docks", "last_outcome",
            "days_ok", "places", "durability")
    _fresh("j6538a"); _fresh("j6538b")
    pa = procedures.observe_hand("j6538a", CLOCK, "garden")
    pb = procedures.observe_hand("j6538b", J6538[0], "garden")
    check({k: pa.get(k) for k in KEEP} == {k: pb.get(k) for k in KEEP},
          f"J-6538: precond tag moves no rung field vs unknown ({ {k: (pa.get(k), pb.get(k)) for k in KEEP if pa.get(k) != pb.get(k)} })")
    check(pb["rung"] == "persisted" and pb.get("dock_pending", 0) == 0 and pb["failures"] == 0 and not pb["defeaters"],
          f"J-6538: plain precond refusal does not dock (rung={pb['rung']})")
    check(pa["evidence"][-1]["outcome"] == "refused_unknown" and pb["evidence"][-1]["outcome"] == "refused_precond",
          f"J-6538: evidence tag {pa['evidence'][-1]['outcome']} / {pb['evidence'][-1]['outcome']}")
    rows = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(rows[-1]["key"] == "world:j6538b" and rows[-1]["kind"] == "precond" and rows[-1]["would_dock_skill_only"] is False
          and rows[-1]["diverges"] is False and rows[-2]["kind"] == "unknown", f"J-6538: shadow rows {rows[-2]['kind']} / {rows[-1]['kind']}")
    for i, ans in enumerate(J6538[1:] + J6599):
        _fresh(f"j6538c{i}")
        pc = procedures.observe_hand(f"j6538c{i}", ans, "garden")
        check(pc is not None and pc["rung"] == "persisted" and pc.get("dock_pending", 0) == 0 and pc["failures"] == 0
              and pc["evidence"][-1]["outcome"] == "refused_precond", f"J-6538: no dock, tagged precond: {ans[:40]!r}")
    rows = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]

    procedures.observe_hand("tea", "You brew the tea; it steams in the cup.", "kitchen")
    rows2 = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(len(rows2) == len(rows), "a success writes no shadow row")

    # J-4181: clock false positive (unknown) does not dock; a skill refusal on mow does
    p = procedures.observe_hand("mow", CLOCK, "study")
    check(p.get("dock_pending", 0) == 0 and p["rung"] == "persisted", "unknown refusal does not dock")
    p = procedures.observe_hand("mow", "The scythe slips.", "garden")
    check(p["dock_pending"] == 1 and p["rung"] == "occurred" and p["failures"] == 1, "skill refusal docks")
    rows = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    procedures.REFUSAL_KIND_SHADOW = False
    procedures.SKILL_ONLY_DOCK = False
    try:
        procedures.observe_hand("lamp", "No matches left to light it with.", "study")
    finally:
        procedures.REFUSAL_KIND_SHADOW = True
        procedures.SKILL_ONLY_DOCK = True
    rows3 = [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(len(rows3) == len(rows), "kill switch off writes nothing")
    live = json.loads(Path(procedures._F).read_text(encoding="utf-8"))["procedures"]["world:lamp"]
    check(live["dock_pending"] == 1, "SKILL_ONLY_DOCK off: legacy dock-on-every-refusal")

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAIL'}")
sys.exit(1 if fails else 0)
