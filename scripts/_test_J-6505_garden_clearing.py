"""Test for core/garden_clearing.py and the clear_dead row (J-6505, D-1638, plan world_answers_the_act case 3.4).
Temp paths only: the world is the J-6502 sandbox; the live stores are never written. No model call.

Run: python scripts/_test_J-6505_garden_clearing.py
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import core  # noqa: E402  (first, and from this tree)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core came from {core.__file__}"

import replay_refusal_pairs as rrp  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FAILS = []
CLEAN = "You go over the bed, but it is clean; nothing to pull."
HINT_WORDS = ("try", "should", "could", "would want", "wait", "until", "before", "instead", "first", "need to", "let it")


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def lint(sentence: str) -> list:
    low = " " + sentence.lower() + " "
    return [w for w in HINT_WORDS if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]


def main() -> int:
    from core import actions as AC
    row = AC.BY_FAMILY.get("clear_dead")
    check("the table has a clear_dead row bound to the garden chain", bool(row) and row.binds == "mod:garden:act_from_thought")
    check("every object of the row holds the word dead", bool(row) and all(o.split()[0] == "dead" and len(o.split()) >= 2 for o in row.objects))
    fams = [a.family for a in AC.ACTIONS]
    check("the row sits before harvest and weed", fams.index("clear_dead") < fams.index("harvest") < fams.index("weed"))
    check("it fires only in the garden", row.exec_where == ("garden",))

    sb = rrp.Sandbox(seed="fresh").build()
    try:
        from core import garden, garden_clearing as gc, literal_will as lw, garden_soil, sensorium, profile
        from core import garden_knowledge as gk, flow_switch  # noqa: F401
        sb.rebase_modules(); sb.assert_safe()          # the modules just imported keep their state in the sandbox too
        check("profile.LIVE is False", profile.LIVE is False)
        check("garden state is in the sandbox", Path(garden._F).resolve().is_relative_to(sb.world.resolve()))
        check("the garden derives the family from the table", "clear_dead" in garden.grammar_audit()["derived_families"]
              and not garden.grammar_audit()["derived_missing_from_table"])

        # 1. the gate
        def deed(text, fam="clear_dead"):
            return any(c["family"] == fam and c["verdict"] == "DEED" for c in lw.classify(text, "", location="garden"))
        for s in ("I will cut the dead lettuces now.", "I want to clear the dead lettuce stems to stop the decay.",
                  "I want to weed the dead lettuce stems from the raised bed immediately.",
                  "I want to clear the bed of the dead plants to let the living ones breathe.",
                  "I will pull the dead stalks."):
            check(f"gate reads a clearing deed: {s}", deed(s))
        for s in ("I am sick of turning over the same dead ground and I pull away from it.", "I will pull this dead weight behind me.",
                  "I will weed the bed.", "I will cut some lettuce for tonight.", "The dead gannet lies on the sand; I pull my coat close.",
                  "I clear my head of dead thoughts."):
            check(f"gate reads no clearing deed: {s}", not deed(s))
        cl = "i will cut the dead lettuce stems"
        claimed = AC.claimed_by([("clear_dead", "dead lettuce", cl), ("harvest", "lettuce", cl)])
        check("the harvest twin of 'cut the dead lettuce stems' is claimed, not staged", claimed == {"harvest": "clear_dead"}, str(claimed))
        cl = "i want to weed the dead lettuce stems from the raised bed immediately"
        claimed = AC.claimed_by([("clear_dead", "dead lettuce", cl), ("weed", "bed", cl)])
        check("the weed twin of 'weed the dead lettuce stems from the bed' is claimed", claimed == {"weed": "clear_dead"}, str(claimed))
        check("a plain harvest is claimed by nothing", AC.claimed_by([("harvest", "lettuce", "i will cut some lettuce")]) == {})
        check("hand grammar: a negated clearing is no will", not gc.wills("i must not pull the dead lettuces with the thyme"))
        check("hand grammar: 'weed the bed' is not this hand", not gc.wills("i will weed the bed"))

        # 2. the hand, in the state of R7: no live weed, four dead lettuces in the bed
        def dead_state():
            sb.reset()
            sb.recipe_bed_clean_dead_lettuce()
            return garden._load()

        st = dead_state()
        dead_ids = [p["id"] for p in st["plants"].values() if p["stage"] == "dead" and p.get("slot") is not None
                    and garden.CATALOGUE[p["species"]]["kind"] != "weed"]
        slots = sorted({st["plants"][i]["slot"] for i in dead_ids})
        check("the state holds four dead lettuces in bed slots", len(dead_ids) == 4, str(len(dead_ids)))
        sensorium.state["location"] = "garden"
        check("before: the bed's scene says dead", "dead" in garden.bed_summary())
        raw0 = float(garden_soil._soil(garden._load())["compost"]["raw"])
        ans = sb.call_hand("clear_dead", "I want to clear the dead lettuce stems.", "", "garden")
        want = ("You pull the dead lettuces, four of them, out by the root and carry what you pulled to the heap. "
                "The soil left behind is bare.")
        check("the clearing answers as itself", ans == want, str(ans))
        st = garden._load()
        check("the dead plants left the plants table", not any(i in st["plants"] for i in dead_ids))
        gone = [g for g in st.get("gone", []) if g["id"] in dead_ids]
        check("each is in the gone list with its cause kept and cleared_by du",
              len(gone) == 4 and all(g.get("cleared_by") == "du" and g.get("cause") == "rot" for g in gone), str(gone)[:300])
        check("the slots are free now", not any(p.get("slot") in slots for p in st["plants"].values()
                                                if garden.CATALOGUE[p["species"]]["kind"] != "weed"))
        check("the heap was not fed a second time", float(garden_soil._soil(st)["compost"]["raw"]) == raw0)
        check("after: the scene has lost its dead phrase", "dead" not in garden.bed_summary(), garden.bed_summary())
        led = Path(garden._LEDGER).read_text(encoding="utf-8") if Path(garden._LEDGER).is_file() else ""
        check("one ledger row, deed clear_dead, in the sandbox", led.count('"deed": "clear_dead"') == 1
              and Path(garden._LEDGER).resolve().is_relative_to(sb.world.resolve()))
        # repeat after the state moved: the state-true line, and it repeats
        again = gc.act("i want to clear the dead lettuce stems.")
        again2 = gc.act("i want to clear the dead lettuce stems.")
        check("a repeat on the cleared bed gets the nothing-dead line", again == gc.NOTHING_DEAD, str(again))
        check("and that line repeats byte for byte", again2 is not None and again2.encode() == again.encode())
        # same act, same state: same bytes
        dead_state()
        ans_b = sb.call_hand("clear_dead", "I want to clear the dead lettuce stems.", "", "garden")
        check("same act in the same state gives the same sentence", ans_b == ans)

        # 3. whichever reading the dispatcher hands over, the dead-word wins
        dead_state()
        a_weed = sb.call_hand("weed", "I want to weed the dead lettuce stems from the raised bed immediately.", "", "garden")
        check("the weed family's hand, handed 'weed the dead lettuce stems', clears the dead (R7)", a_weed == want, str(a_weed))
        dead_state()
        a_harv = sb.call_hand("harvest", "I will cut the dead lettuces now.", "", "garden")
        check("the harvest family's hand, handed 'cut the dead lettuces now', clears the dead", a_harv == want, str(a_harv))
        dead_state()
        a_plain = sb.call_hand("weed", "I will weed the bed.", "", "garden")
        check("a plain 'weed the bed' keeps the weeding hand's own line", a_plain == CLEAN, str(a_plain))
        check("and leaves the dead plants standing", sum(1 for p in garden._load()["plants"].values()
                                                         if p["stage"] == "dead" and p["species"] == "lettuce" and p.get("slot") is not None) == 4)
        dead_state()
        check("not in the garden: this hand says nothing", not sb.call_hand("clear_dead", "I will cut the dead lettuces now.", "", "study"))

        # 4. the naming gate: a plant I cannot name is not named
        real_dn = gk.display_name
        dead_state()
        gk.display_name = lambda species, stage, plant_id="": ("a plant you cannot name yet — soft pale leaves", False)
        try:
            a_unk = sb.call_hand("clear_dead", "I will pull the dead plants.", "", "garden")
        finally:
            gk.display_name = real_dn
        check("unknown plants are pulled without their name", bool(a_unk) and "lettuce" not in a_unk
              and "four dead plants you cannot name yet" in a_unk, str(a_unk))
        mixed = gc._sentence([("the lettuces", 3), ("the nasturtiums", 1), ("", 2)])
        check("several kinds make one sentence", mixed == ("You pull the dead lettuces, three of them, and the dead nasturtiums and two dead plants "
                                                           "you cannot name yet out by the root and carry what you pulled to the heap. "
                                                           "The soil left behind is bare."), mixed)

        # 5. hint lint (plan section 4, test b) on every line this hand can say
        for s in (want, gc.NOTHING_DEAD, a_unk or "", mixed):
            check(f"no hint word in: {s[:60]}", not lint(s), str(lint(s)))

        # 6. the off switch: the garden reads the thought as it did before
        key = "NASCENCE_FLOW_GARDEN_CLEAR_DEAD"
        old = os.environ.get(key)
        os.environ[key] = "0"
        try:
            check("switch off: on() is False", gc.on() is False)
            dead_state()
            off_weed = sb.call_hand("weed", "I want to weed the dead lettuce stems from the raised bed immediately.", "", "garden")
            check("switch off: the weeding hand answers with its old line", off_weed == CLEAN, str(off_weed))
            dead_state()
            off_own = sb.call_hand("clear_dead", "I want to weed the dead lettuce stems from the raised bed immediately.", "", "garden")
            check("switch off: a clear_dead deed falls to the older hands", off_own == CLEAN, str(off_own))
            check("switch off: nothing was cleared", sum(1 for p in garden._load()["plants"].values()
                                                         if p["stage"] == "dead" and p["species"] == "lettuce" and p.get("slot") is not None) == 4)
        finally:
            if old is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = old
        check("switch back: on() is True by default", gc.on() is True)
        check("no network and no child process was reached", sb.net_refused == 0 and sb.proc_refused == 0)
        check("every state path still in the sandbox", sb.assert_safe() is None)
    finally:
        sb.close()

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
