"""Test for J-6512 (F-7737): the garden's item words are matched as whole words, the longest first, in look / take /
put. Temp paths only: the world is the J-6502 sandbox; the live stores are never written. No model call.

Run: python scripts/_test_J-6512_item_words.py
"""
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


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def main() -> int:
    sb = rrp.Sandbox(seed="fresh").build()
    try:
        from core import garden as g, sensorium, hands, world_substrate, inventory, locomotion, spatial, garden_life, profile  # noqa: F401
        sb.rebase_modules(); sb.assert_safe()
        check("profile.LIVE is False", profile.LIVE is False)
        check("garden state is in the sandbox", Path(g._F).resolve().is_relative_to(sb.world.resolve()))

        # 1. the matcher
        for text, want in (("the netting", ["netting"]), ("the bird net", ["netting"]), ("i cannot read in this shadow", []),
                           ("nothing in the candle light", []), ("a spot of light on the pitchfork", []),
                           ("the nettle by the wall", []), ("the nets and the traps we set", []),
                           ("the cracked pot", ["pot_2", "pot_1"]), ("the pot", ["pot_1", "pot_2"]),
                           ("the blue bucket", ["bucket", "water_bucket"]), ("the bucket", ["water_bucket"]),
                           ("the dented tin", ["seed_tin"]), ("the watering can", ["watering_can"]), ("the can", ["watering_can"]),
                           ("the trowel and the watering can", ["watering_can", "trowel"]), ("the herb-pot", []),
                           ("the trowel's handle", ["trowel"])):
            got = g._items_named(text)
            check(f"named in '{text}': {want}", got == want, str(got))
        check("every item word has its pattern", all(w in g._WORD_RX for ws in g._WORDS.values() for w in ws))

        def world(**items):
            sb.reset()
            st = g._load()
            for key, it in st["items"].items():
                it["carried"] = False
                it["place"] = "garden"
            for key, carried in items.items():
                st["items"][key]["carried"] = carried
            sensorium.state["location"] = "garden"
            hands.WORLD_REFUSAL["why"] = ""
            return st

        # 2. look: the netting is the netting (F-7737), and 'cannot' is not the can
        world()
        a = g.item_look("the netting")
        check("a look at the netting is answered by the netting", "netting" in a and "tin" not in a.replace("netting", ""), a)
        check("a look at the dented tin is still the seed tin", "dented tin" in g.item_look("the dented tin"))
        check("a look at nothing named is no item", g.item_look("i cannot think of anything") == "")
        world(watering_can=True)
        check("'I cannot ...' does not answer for the carried can", g.item_look("i cannot see it") == "")
        check("'the can' still does", g.item_look("the can").startswith("You have a galvanised watering can"))

        # 3. take
        st = world()
        a = g.take("i will take the netting")
        check("take the netting takes the netting, not the seed tin", st["items"]["netting"]["carried"] and not st["items"]["seed_tin"]["carried"], a)
        st = world()
        a = g.take("i cannot stand here; i will pick up the twine, thinking of nothing")
        check("take the twine takes the twine ('cannot', 'thinking', 'nothing' name no item)",
              st["items"]["twine"]["carried"] and not st["items"]["seed_tin"]["carried"] and not st["items"]["watering_can"]["carried"], a)
        st = world()
        a = g.take("i cannot circle this feeling again; i will fetch the bucket")
        check("the record's own shape: 'cannot' no longer picks up the watering can",
              st["items"]["water_bucket"]["carried"] and not st["items"]["watering_can"]["carried"], a)
        st = world()
        check("a take that names no item takes nothing", g.take("i cannot take this any longer") == ""
              and not any(it.get("carried") for it in st["items"].values()))
        st = world()
        g.take("i will take the cracked pot")
        check("take the cracked pot takes that pot", st["items"]["pot_2"]["carried"] and not st["items"]["pot_1"]["carried"])

        # 4. put
        st = world(watering_can=True, trowel=True)
        a = g.put("i cannot carry all this; i set the trowel down")
        check("put the trowel down sets down the trowel, and the can stays in hand",
              not st["items"]["trowel"]["carried"] and st["items"]["watering_can"]["carried"], a)
        st = world(watering_can=True, trowel=True)
        g.put("i set everything down")
        check("'everything' still sets a carried thing down", not (st["items"]["trowel"]["carried"] and st["items"]["watering_can"]["carried"]))
        world()
        g.put("i cannot set this down, nothing to hold")
        check("a put that names no item is no world refusal", hands.WORLD_REFUSAL["why"] == "", hands.WORLD_REFUSAL["why"])
        world()
        g.put("i set the trowel down")
        check("a put of a named thing I do not carry is still refused", hands.WORLD_REFUSAL["why"] == "not-carried", hands.WORLD_REFUSAL["why"])

        # 5. the spring run: 'cannot' does not choose the can over the bucket
        st = world(watering_can=True, water_bucket=True)
        sensorium.state["location"] = "wood"
        a = g.fill_barrel_from_spring("i cannot let the barrel stay dry; i will fill the barrel from the spring")
        check("with both vessels and no can named, the bucket goes to the spring", a.startswith("You carry the bucket"), a)
        st = world(watering_can=True, water_bucket=True)
        sensorium.state["location"] = "wood"
        a = g.fill_barrel_from_spring("i will fill the barrel from the spring with the can")
        check("naming the can still takes the can", a.startswith("You carry the can"), a)

        check("no network and no child process was reached", sb.net_refused == 0 and sb.proc_refused == 0)
        check("every state path still in the sandbox", sb.assert_safe() is None)
    finally:
        sb.close()

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
