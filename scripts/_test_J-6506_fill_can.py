"""Test for filling the watering can and the pail hand's declines (J-6506, D-1638, plan world_answers_the_act
cases 3.5 and 3.6). Temp paths only: the world is the J-6502 sandbox; the live stores are never written. No model call.

Run: python scripts/_test_J-6506_fill_can.py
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
NO_PAIL = "You have no pail in your hands."
CAN_NOT_HERE = "You have nothing to carry water in — the can is not here."
DRY_WATER = "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry."
DRY_PAIL = "You hold the pail under the barrel's tap — a trickle, then nothing. It is dry."
FILLED = "You hold the can under the barrel's tap until it is heavy."
FULL = "The can is already full."
TRICKLE = "You hold the can under the tap: a trickle, then nothing."
AT_SPRING = "You hold the can under the pipe in the bank where the spring comes out until it is heavy."
POUR = "You water the bed from the full can; the soil drinks it in."
POUR_DRY = "You water the bed from the full can, soaking the pale dry soil until it darkens — it had been thirsty."
HINT_WORDS = ("try", "should", "could", "would want", "wait", "until it rains", "before", "instead", "first", "need to", "let it")


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def lint(sentence: str) -> list:
    low = " " + sentence.lower() + " "
    return [w for w in HINT_WORDS if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]


def main() -> int:
    from core import actions as AC
    row = AC.BY_FAMILY["water_fill"]
    check("the water_fill row holds 'watering can' and not the bare word 'can'", "watering can" in row.objects and "can" not in row.objects)
    check("'watering can' is bound to the filling verbs", dict(row.verb_bound).get("watering can") == ("fill", "refill", "top up"))

    sb = rrp.Sandbox(seed="fresh").build()
    try:
        from core import garden, study_life, literal_will as lw, sensorium, dispatch, intentions, flow_switch, profile  # noqa: F401
        sb.rebase_modules(); sb.assert_safe()
        check("profile.LIVE is False", profile.LIVE is False)
        check("garden state is in the sandbox", Path(garden._F).resolve().is_relative_to(sb.world.resolve()))

        # 1. the gate, and the modal verb
        def deed(text, fam="water_fill"):
            return any(c["family"] == fam and c["verdict"] == "DEED" for c in lw.classify(text, "", location="garden"))
        check("gate: 'fill the watering can' is a water_fill deed (R21)", deed("I want to fill the watering can from the hose and water the raised bed immediately."))
        check("gate: 'refill the watering can' is a water_fill deed", deed("I will refill the watering can."))
        check("gate: 'fetch the watering can' is not a water_fill deed", not deed("I will fetch the watering can and tend the raised bed immediately."))
        check("gate: 'fetch the watering can' is still the tool family's", deed("I will fetch the watering can and tend the raised bed immediately.", "tool"))
        for s in ("I must fetch ink before I can write plainly.", "I need to refill it before I can write about actinia.",
                  "I will carry what I can.", "I will get what I can from the book."):
            check(f"gate: the modal verb makes no water_fill deed: {s}", not deed(s))
        check("hand: 'before I can water' does not name the can", not garden._names_can("i must fill the pail before i can water")
              and not garden._wills_fill_can("i must fill the pail before i can water the bed"))
        check("hand: 'fill the can' names the can", garden._wills_fill_can("i will fill the can at the barrel"))
        check("hand: 'carry the watering can' is no filling", not garden._wills_fill_can("i will carry the watering can to the bed"))

        def world(barrel=0.7, can_here=True, can_water=0, moisture=0.5, pail=False, where="garden"):
            sb.reset()
            g = garden._load()
            g["barrel"] = barrel; g["moisture"] = moisture; g["can_water"] = can_water
            sb._garden_item("watering_can", here=can_here)
            it = study_life._st()["items"]["water_pail"]
            it["carried"] = pail; it["place"] = "study"
            sensorium.state["location"] = where
            return g

        # 2. filling at the barrel
        world()
        a = sb.call_hand("water_fill", "I want to fill the watering can.", "", "garden")
        g = garden._load()
        check("fill the can at the barrel: its own line", a == FILLED, str(a))
        check("the barrel went down 0.15 and the can holds water", g["barrel"] == 0.55 and g["can_water"] == 1, f"{g['barrel']} {g.get('can_water')}")
        led = Path(garden._LEDGER).read_text(encoding="utf-8") if Path(garden._LEDGER).is_file() else ""
        check("ledger row fill_can, in the sandbox", '"deed": "fill_can"' in led and Path(garden._LEDGER).resolve().is_relative_to(sb.world.resolve()))
        b1 = garden.fill_can("fill the watering can"); b2 = garden.fill_can("fill the watering can")
        check("a full can says so, and says it again byte for byte", b1 == FULL and b2 == FULL and garden._load()["barrel"] == 0.55)
        world()
        check("same act, same state: same sentence", sb.call_hand("water_fill", "I want to fill the watering can.", "", "garden") == a)

        # 3. a full can waters the bed even when the barrel is dry
        world(barrel=0.0, can_water=1, moisture=0.5)
        w = sb.call_hand("water", "I will water the bed.", "", "garden")
        g = garden._load()
        check("water() pours a full can first", w == POUR, str(w))
        check("the can is empty, the barrel untouched, the bed wetter", g["can_water"] == 0 and g["barrel"] == 0.0 and g["moisture"] == 0.7, f"{g['can_water']} {g['barrel']} {g['moisture']}")
        w2 = garden.water("i will water the bed")
        check("then the dry-barrel line, unchanged and with no spring in it", w2 == DRY_WATER and "spring" not in w2, str(w2))
        world(barrel=0.0, can_water=1, moisture=0.2)
        check("a full can on dry soil", sb.call_hand("water", "I will water the bed.", "", "garden") == POUR_DRY)
        world(barrel=0.7, can_water=0, moisture=0.5)
        w3 = sb.call_hand("water", "I will water the bed.", "", "garden")
        check("an empty can and a full barrel: the old line, the barrel down 0.15",
              w3 == "You fill the can at the barrel and water the bed; the soil drinks it in." and garden._load()["barrel"] == 0.55, str(w3))

        # 4. dry barrel, and the can not here
        world(barrel=0.0)
        t1 = sb.call_hand("water_fill", "I want to fill the watering can from the hose and water the raised bed immediately.", "", "garden")
        check("dry barrel: a trickle, and the can stays empty", t1 == TRICKLE and garden._load()["can_water"] == 0, str(t1))
        check("the dry answer repeats byte for byte", garden.fill_can("fill the watering can") == TRICKLE)
        world(can_here=False)
        check("the can not here: the line water() already had", sb.call_hand("water_fill", "I want to fill the watering can.", "", "garden") == CAN_NOT_HERE)

        # 5. the pail hand: still the pail's, and no longer anyone else's
        world(pail=False)
        check("'fill the pail at the barrel', no pail: the pail's own line", sb.call_hand("water_fill", "I will fill the pail at the barrel.", "", "garden") == NO_PAIL)
        world(pail=True)
        check("'fill the pail at the barrel', pail in hand: it fills", (sb.call_hand("water_fill", "I will fill the pail at the barrel.", "", "garden") or "").startswith("You fill the pail at the barrel"))
        world(pail=True, barrel=0.0)
        dp = sb.call_hand("water_fill", "I will fill the pail at the barrel.", "", "garden")
        check("the pail's dry-barrel line is unchanged and names no spring", dp == DRY_PAIL and "spring" not in dp, str(dp))
        world()
        dispatch._DECLINE["why"] = ""
        s1 = sb.call_hand("water_fill", "I will fill the barrel from the spring.", "", "garden")
        check("garden: 'fill the barrel from the spring' is declined by the pail hand", not s1 and dispatch._DECLINE["why"] == "place:at the spring", f"{s1} {dispatch._DECLINE['why']}")
        dispatch._DECLINE["why"] = ""
        s2 = sb.call_hand("water_fill", "I will fill the barrel.", "", "garden")
        check("garden: 'fill the barrel' is declined, with no place named", not s2 and dispatch._DECLINE["why"] == "not-the-pail:barrel", f"{s2} {dispatch._DECLINE['why']}")
        check("'fill the pail at the barrel' is not read as filling the barrel", study_life._not_the_pails_deed("i will fill the pail at the barrel") == "")

        # 6. the dispatcher stages the spring deed, in my own word for the place
        world()
        live0 = dispatch.DISPATCH_LIVE
        dispatch.DISPATCH_LIVE = True
        sb._hand_running = True
        try:
            out = dispatch.dispatch("I will fill the barrel from the spring.", "", "world", "fill the barrel from the spring", "J-6506-test")
        finally:
            sb._hand_running = False
            dispatch.DISPATCH_LIVE = live0
            sb.rebase_modules()
        opened = [it for it in intentions._load().get("open", []) if it.get("family") == "water_fill"]
        check("dispatch: no hand answered the spring deed", not any(f == "water_fill" for f, _a in out), str(out))
        check("dispatch: it is staged with the place I named", len(opened) == 1 and opened[0]["reason"] == "place:at the spring", str(opened)[:300])
        check("the reminder names only the spring", intentions._why("place:at the spring") == "it is done at the spring")
        check("the intentions store is in the sandbox", Path(intentions._F).resolve().is_relative_to(sb.world.resolve()))

        # 7. the wood: the can fills at the spring; the older hands keep their deeds
        world(where="wood")
        garden._load()["items"]["watering_can"].update(carried=True)
        a_sp = sb.call_hand("water_fill", "I will fill the watering can at the spring.", "", "wood")
        check("wood: the can fills at the spring", a_sp == AT_SPRING and garden._load()["can_water"] == 1, str(a_sp))
        check("wood: full is full there too", sb.call_hand("water_fill", "I will fill the watering can at the spring.", "", "wood") == FULL)
        sensorium.state["location"] = "garden"
        garden._load()["barrel"] = 0.0
        check("and that water reaches the bed past a dry barrel", garden.water("i will water the bed") == POUR)
        world(where="wood")
        check("wood: no can with me, the can deed says so", sb.call_hand("water_fill", "I will fill the watering can at the spring.", "", "wood") == CAN_NOT_HERE)
        world(where="wood")
        garden._load()["items"]["watering_can"].update(carried=True)
        a_b = sb.call_hand("water_fill", "I will fill the barrel from the spring.", "", "wood")
        check("wood: 'fill the barrel from the spring' is still the barrel hand", (a_b or "").startswith("You carry the can down through the wood to the spring"), str(a_b))
        world(where="wood", pail=True)
        a_p = sb.call_hand("water_fill", "I will fill the pail at the spring.", "", "wood")
        check("wood: 'fill the pail at the spring' is still the pail hand", (a_p or "").startswith("You hold the pail under the pipe"), str(a_p))

        # 8. hint lint (plan section 4, test b) on every new line
        for s in (FILLED, FULL, TRICKLE, AT_SPRING, POUR, POUR_DRY):
            check(f"no hint word in: {s[:50]}", not lint(s), str(lint(s)))
        check("no new line names the spring unless I stand at it", all("spring" not in s for s in (FILLED, FULL, TRICKLE, POUR, POUR_DRY)))

        # 9. the off switch
        key = "NASCENCE_FLOW_GARDEN_CAN_FILL"
        old = os.environ.get(key)
        os.environ[key] = "0"
        try:
            world()
            check("switch off: 'fill the watering can' reaches the pail hand as before",
                  sb.call_hand("water_fill", "I want to fill the watering can.", "", "garden") == NO_PAIL)
            check("switch off: 'fill the barrel from the spring' reaches the pail hand as before",
                  sb.call_hand("water_fill", "I will fill the barrel from the spring.", "", "garden") == NO_PAIL)
            world(barrel=0.0, can_water=1)
            check("switch off: water() ignores the can's water", sb.call_hand("water", "I will water the bed.", "", "garden") == DRY_WATER)
        finally:
            if old is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = old
        check("switch back: on by default", garden._can_on() is True)
        check("no network and no child process was reached", sb.net_refused == 0 and sb.proc_refused == 0)
        check("every state path still in the sandbox", sb.assert_safe() is None)
    finally:
        sb.close()

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
