"""D-1510 (Travis, 12-14, option b) -- the sow hand is exact about what happened: the everyday singular and plain seed
names reach the packet he means, and a named seed the tin lacks is said so and nothing is sown. No season hint.

ISOLATED: the garden state is a synthetic in-memory dict; save / ledger / object registration are stubbed and the paths
are redirected into a lab dir. Run:  python scripts/_test_d1510_sow_names.py
"""
import copy
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import garden as G                      # core BEFORE lab_env (F-2423)
from core import actions, dispatch, hands, procedures
import core

assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
from lab_env import isolate                       # noqa: E402

fails = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def bed(*species):
    G._state = {"plants": {}, "items": {"seed_tin": {"carried": False, "place": "garden"}}, "soil_temp": 20.0,
                "moisture": 0.6, "packets": [{"species": s, "labelled": True, "count": 40} for s in species]}
    return G._state


def sown():
    return [p["species"] for p in G._state["plants"].values()]


with isolate(db="empty", also=[(G, ["_F", "_LEDGER"])]):
    ledger = []
    G._save = lambda force=False: None
    G._log = lambda path, rec: ledger.append(rec)
    G._register_all = lambda: None
    G._cross = lambda *a, **k: None
    G._where = lambda: "garden"
    G._month = lambda t=None: 12

    print("[1] singular and plain names reach the packet meant")
    TIN = ("cabbage", "sunflowers", "silverbeet", "poppies", "radish")
    for said, want in (("i will sow a sunflower by the wall", "sunflowers"), ("i sow the silver beet seed", "silverbeet"),
                       ("i plant some silver-beet", "silverbeet"), ("i put in the radishes", "radish"),
                       ("i take the sunflower seed and sow it", "sunflowers"),
                       ("i open the packet of silver beet and sow", "silverbeet")):
        hit = []
        for i in range(8):
            random.seed(i); bed(*TIN); G.sow(said); hit += sown()
        check(hit == [want] * 8, f"{said!r} -> {want} every time ({set(hit)})")
    bed(*TIN); r = G.sow("i will sow a poppy")
    check("not their season" in r and not sown(), f"'poppy' finds the poppies packet (December refuses it): {r[:60]!r}")

    print("[2] a named seed the tin lacks: said so, nothing sown, no season hint")
    for said, word in (("i will sow the lettuce", "lettuce"), ("i plant a row of radishes", "radish"),
                       ("i sow some broad beans", "broad bean"), ("i sow the mint seed", "mint"),
                       ("sow the lettuce beside the silverbeet", "lettuce"),
                       ("i take the packet of lettuce", "lettuce")):
        st = bed("silverbeet", "sunflowers", "beans"); before = copy.deepcopy(st); ledger.clear()
        r = G.sow(said)
        check(r == f"You have no {word} seed — it is not in the tin, so you sow nothing.", f"{said!r} -> {r!r}")
        check(G._state == before and not ledger, f"{said!r}: nothing sown, no packet spent, no ledger row")
    check("season" not in r and "soil" not in r, "no season or soil hint")
    check(procedures._REFUSAL.search(r) is not None and procedures.refusal_kind(r) == "precond",
          "graded as a refusal by the world's state (not a success, not a skill dock)")
    bed("silverbeet")
    check(G.sow("i sow lettuce and radish seeds") == "You have no lettuce or radish seed — it is not in the tin, so you sow nothing.",
          "two named, neither held")
    bed("radish"); G.sow("i sow lettuce and radish seeds")
    check(sown() == ["radish"], "two named, one held: the held one is sown")

    print("[3] a plant that is only scenery does not refuse; the unnamed pick is as before")
    for said in ("the mint smells strong; i will sow a seed in the bed", "i sow seeds near the parsley",
                 "the dandelion seeds drift past as i sow the bed", "i sow something beside the swan plant"):
        bed("silverbeet"); r = G.sow(said)
        check(sown() == ["silverbeet"], f"{said!r} -> random pick, not refused ({r[:40]!r})")
    bed("silverbeet", "sunflowers"); G.sow("the sunflower by the wall nods; i sow a seed")
    check(sown() == ["sunflowers"], "a tin species merely mentioned still picks its packet, as the exact name did before")
    check(G._seeds_named("i sow broad beans") == ["broad_beans"], "'broad beans' is not also 'beans'")
    st = bed("lettuce"); st["items"]["seed_tin"]["place"] = "wood"
    check(G.sow("i sow the radish") == "You have no seed to hand — the tin is not here.", "tin absent: unchanged, answered first")

    print("[4] the singular and plain names reach the sow hand through the one table")
    row = actions.BY_FAMILY["sow"]
    for said in ("i will sow a sunflower", "i will sow a poppy", "i plant silver beet", "i sow a tomato"):
        check(hands.wants(said, row.verbs, row.objects), f"willed: {said!r}")

print("\nFAILS:", fails)
sys.exit(1 if fails else 0)
