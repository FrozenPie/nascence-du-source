"""Test for the test hole and the drain trench (J-6504, D-1638, plan world_answers_the_act cases 3.1, 3.2, 3.3).
Temp paths only: the world is the J-6502 sandbox; the live stores are never written. No model call.

The switch `garden_earthworks` is OFF by default. This test turns it ON for its own process (the env line, set
before core is imported, because the dig row reads it at import) and reads the off state in a child process and by
flipping the env line back.

Run: python scripts/_test_J-6504_garden_earthworks.py
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
ENV = "NASCENCE_FLOW_GARDEN_EARTHWORKS"

# the off state of the table, read in a child process before anything here imports core
_env_off = {k: v for k, v in os.environ.items() if k != ENV}
_off = subprocess.run([sys.executable, "-c",
                       "import sys, json; sys.path.insert(0, sys.argv[1]); import core; from core import actions as a, garden_earthworks as e; "
                       "r = a.BY_FAMILY['dig']; print(json.dumps([list(r.objects), list(r.verb_bound), a.DIG_EARTHWORKS_ON, e.on()]))", str(ROOT)],
                      capture_output=True, text=True, env=_env_off, cwd=str(ROOT))

os.environ[ENV] = "1"

import core  # noqa: E402  (first, and from this tree)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core came from {core.__file__}"

import replay_refusal_pairs as rrp  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FAILS = []
OLD_WET = "The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain."
NEW_WET = "You push the fork in and the bed closes over it like porridge; water fills the cut. Nothing turns."
NO_TOOL = "You would want the trowel or the fork to hand for digging."
HOLE = "You cut a small hole a hand deep."
HOLE_HAND = "You scoop out a small hole with your fingers, half a hand deep."
TRENCH = "You cut a narrow trench along the low edge of the bed."
HINT_WORDS = ("try", "should", "could", "would want", "wait", "until", "before", "instead", "first", "need to", "let it")
# plan section 4 test (a): the nouns a line may use are in the deed, in my hands, or at the bed
SCENE_NOUNS = {"hole", "hand", "water", "sides", "bottom", "soil", "top", "trench", "edge", "bed", "surface", "end", "side",
               "fingers", "fork", "trowel", "porridge", "cut"}


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def lint(sentence: str) -> list:
    low = " " + sentence.lower() + " "
    return [w for w in HINT_WORDS if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]


def main() -> int:
    from core import actions as AC
    # 1. the table, off and on
    try:
        objs, bound, tab_on, hand_on = json.loads(_off.stdout.strip().splitlines()[-1])
    except Exception:
        objs, bound, tab_on, hand_on = None, None, None, None
    check("OFF (child process, env unset): the dig row is the old one, no hole, no trench, nothing bound",
          objs == ["soil", "earth", "ground", "bed", "patch", "plot", "clods"] and bound == [] and tab_on is False and hand_on is False,
          (_off.stdout + _off.stderr)[-300:])
    row = AC.BY_FAMILY["dig"]
    check("ON: the dig row holds hole and trench after the old objects, and not channel",
          row.objects == ("soil", "earth", "ground", "bed", "patch", "plot", "clods", "hole", "trench") and "channel" not in row.objects)
    check("ON: hole and trench are bound to the verb dig", dict(row.verb_bound) == {"hole": ("dig",), "trench": ("dig",)})

    sb = rrp.Sandbox(seed="fresh").build()
    try:
        from core import garden, garden_earthworks as EW, literal_will as lw, sensorium, profile  # noqa: F401
        from core import garden_knowledge, garden_soil, garden_life, light, smell, life  # noqa: F401  (loaded so their paths are rebased too)
        sb.rebase_modules(); sb.assert_safe()
        check("profile.LIVE is False and the switch reads on", profile.LIVE is False and EW.on() is True)

        # 2. the gate
        def dig_verdict(text):
            return {r["family"]: r["verdict"] for r in lw.classify(text, "", location="garden")}.get("dig")
        check("gate: 'I will dig a small test hole' is a dig deed", dig_verdict("I will dig a small test hole now.") == "DEED")
        check("gate: 'I will dig a trench' is a dig deed", dig_verdict("I will dig a trench now.") == "DEED")
        for text in ("The mouse pauses in the leaves, then vanishes into a hole.",
                     "I must stop digging this same hole and write back.",
                     "The knot I loved has shifted, leaving a hole where my certainty once was.",
                     "The trench between the two ideas is wide."):
            check(f"gate: no dig reading for '{text[:44]}...'", dig_verdict(text) is None, str(dig_verdict(text)))

        # 3. which dig
        for text, want in (("i will dig a small test hole", "hole"), ("i must dig a small hole to feel the soil's breath.", "hole"),
                           ("i want to dig a small trench to test the soil's drainage.", "trench"),
                           ("i will dig a trench now to channel the water away.", "trench"),
                           ("i must dig with my hands to see the truth of the soil's condition.", "hole_by_hand"),
                           ("i will dig the bed by hand.", "hole_by_hand"),
                           ("i will dig the bed", None), ("i will dig the soil and transplant lettuces", None),
                           ("the hole in my certainty. i will dig the bed.", None),
                           # J-6564: a hole or trench placed at another thing of the garden than the bed
                           ("i must act with my hands now: dig a trench around the tree's base to channel water away.", "elsewhere"),
                           ("i want to dig a trench around the tree base.", "elsewhere"),
                           ("i will dig a trench round the base of the tree.", "elsewhere"),
                           ("i will dig a small hole by the wall.", "elsewhere"),
                           ("i will dig a trench along the bed by the wall.", "trench"),
                           ("i will dig a hole in the bed near the fence.", "hole"),
                           ("i will dig a trench now, and then sit under the tree.", "trench"),
                           ("i will dig a trench. the tree drips.", "trench")):
            check(f"which: '{text[:40]}' -> {want}", EW.which(text) == want, str(EW.which(text)))

        def world(moisture, fork=True, trowel=True, **more):
            sb.reset()
            sensorium.state["location"] = "garden"
            g = garden._load()
            g["moisture"] = moisture
            g["weeds"] = 0.4
            sb._garden_item("hand_fork", here=fork); sb._garden_item("trowel", here=trowel)
            g.update(more)
            return g

        def dig(text):
            return sb.call_hand("dig", text, "", "garden")

        # 4. the test hole, by moisture
        said = []
        for m, tail in ((0.95, " Brown water seeps in from the sides and stands in the bottom."),
                        (0.80, " The sides shine wet and hold; no water gathers."),
                        (0.55, " The soil is dark and damp all the way down."),
                        (0.20, " Pale and dry at the top, a little darker at the bottom.")):
            g = world(m)
            a1 = dig("I will dig a small test hole")
            said.append(a1)
            check(f"hole at moisture {m}: the cut and what the soil shows", a1 == HOLE + tail, str(a1))
            g = garden._load()
            check(f"hole at {m}: the bed is not turned (weeds, moisture, dug_ts untouched) and the hole is in the state",
                  g["weeds"] == 0.4 and g["moisture"] == m and "dug_ts" not in g and isinstance(g.get("hole"), dict))
            a2, a3 = dig("I will dig a small test hole"), dig("I must dig a hole in the bed to see.")
            said.append(a2)
            check(f"hole at {m}: the repeat is the already line, and it repeats byte-identical",
                  bool(a2) and a2.startswith("The hole is already there, ") and a2 == a3 and a2 != a1, f"{a2} | {a3}")
        rows = [json.loads(x) for x in Path(garden._LEDGER).read_text(encoding="utf-8").splitlines() if x.strip()]
        check("ledger: one test_hole row per cut (four worlds), none for the repeats, and no number in it",
              [r.get("deed") for r in rows].count("test_hole") == 4
              and not any(isinstance(v, float) for r in rows if r.get("deed") == "test_hole" for k, v in r.items() if k != "ts"), str(rows[-3:]))
        check("ledger and state file are in the sandbox", Path(garden._LEDGER).resolve().is_relative_to(sb.world.resolve())
              and Path(garden._F).resolve().is_relative_to(sb.world.resolve()))

        # by hand: named, or no tool at the bed
        world(0.95)
        a = dig("I must dig with my hands to see the truth of the soil's condition.")
        said.append(a)
        check("dig with my hands is a shallower test hole", a == HOLE_HAND + " Brown water seeps in from the sides and stands in the bottom.", str(a))
        world(0.55, fork=False, trowel=False)
        a = dig("I will dig a small test hole")
        check("a test hole with no tool at the bed is cut by hand", a == HOLE_HAND + " The soil is dark and damp all the way down.", str(a))
        world(0.55, fork=False, trowel=False)
        check("a plain dig with no tool keeps its old line", dig("I will dig the bed") == NO_TOOL)

        # J-6564: a trench or hole placed at the tree gets no answer; nothing is cut and the bed is not dug in its stead
        for text in ("I must act with my hands now: dig a trench around the tree's base to channel water away.",
                     "I will dig a small hole by the wall."):
            g0 = world(0.55)
            n0 = len(Path(garden._LEDGER).read_text(encoding="utf-8").splitlines()) if Path(garden._LEDGER).exists() else 0
            a = dig(text)
            g = garden._load()
            n1 = len(Path(garden._LEDGER).read_text(encoding="utf-8").splitlines()) if Path(garden._LEDGER).exists() else 0
            check(f"J-6564 elsewhere: '{text[:44]}' -> no answer, no hole, no trench, bed not dug, no ledger row",
                  not a and "hole" not in g and "trench" not in g and "dug_ts" not in g and g["weeds"] == 0.4 and g["moisture"] == 0.55 and n1 == n0,
                  f"{a!r} {n0}->{n1}")

        # the water goes down: the same hole, looked at again in a drier bed
        world(0.95)
        dig("I will dig a small test hole")
        garden._load()["moisture"] = 0.6
        a = dig("I will dig a small test hole")
        check("after the bed has drained the already line says what is in the hole now", a == "The hole is already there, its sides dark and damp.", str(a))

        # 5. the trench
        g = world(0.95)
        a1 = dig("I want to dig a small trench to test the soil's drainage.")
        said.append(a1)
        g = garden._load()
        check("trench on a waterlogged bed: the cut, the water running in", a1 == TRENCH + " Water runs off the surface into it and stands there, creeping toward the end.", str(a1))
        check("trench: the surface water goes at once (0.95 -> 0.92), the bed is not turned",
              g["moisture"] == 0.92 and g["weeds"] == 0.4 and "dug_ts" not in g and isinstance(g.get("trench"), dict), str(g.get("moisture")))
        a2, a3 = dig("I will dig a trench now to channel the water away."), dig("I will dig a trench")
        said.append(a2)
        check("trench: the repeat is the already line, it repeats, and the water does not drop again",
              a2 == "The trench is already cut along the low edge of the bed, water standing in it." and a2 == a3 and garden._load()["moisture"] == 0.92, f"{a2} | {a3}")
        world(0.80)
        a = dig("I will dig a trench"); said.append(a)
        check("trench on a wet bed: water seeps in, moisture untouched", a == TRENCH + " Water seeps from the cut side and gathers along the bottom." and garden._load()["moisture"] == 0.80, str(a))
        said.append(dig("I will dig a trench"))
        world(0.5)
        a = dig("I will dig a trench"); said.append(a)
        check("trench on a bed that is not wet stays empty", a == TRENCH + " It stays empty.", str(a))
        a = dig("I will dig a trench"); said.append(a)
        check("its already line says empty", a == "The trench is already cut along the low edge of the bed, empty.", str(a))
        world(0.95, fork=False, trowel=False)
        check("a trench with no tool at the bed gets the old no-tool line", dig("I will dig a trench") == NO_TOOL)

        # 6. the plain dig
        world(0.95)
        a1, a2 = dig("I will dig the bed"), dig("I will dig the bed now")
        said.append(a1)
        check("plain dig, waterlogged: still a no, says what happened, repeats byte-identical", a1 == NEW_WET and a2 == NEW_WET, str(a1))
        check("plain dig, waterlogged: nothing changed", garden._load()["moisture"] == 0.95 and "dug_ts" not in garden._load())
        world(0.95, fork=False)
        check("with only the trowel at the bed the line names the trowel", (dig("I will dig the bed") or "").startswith("You push the trowel in"))
        world(0.5, hole={"ts": time.time(), "by": "fork"}, trench={"ts": time.time()})
        a = dig("I will dig the bed")
        g = garden._load()
        check("a full dig still digs, and fills the hole and the trench", bool(a) and a.startswith("You turn the fork") and "hole" not in g and "trench" not in g, str(a))

        # 7. seven days
        old = time.time() - 7.1 * 86400
        world(0.95, hole={"ts": old, "by": "fork"}, trench={"ts": old})
        g = garden._load()
        check("after 7 days neither is open", not EW.hole_open(g) and not EW.trench_open(g) and EW.scene_line(g) == "")
        check("and a new hole is a new cut", (dig("I will dig a small test hole") or "").startswith(HOLE))

        # 8. the drain
        now = time.time()
        check("drain half-life: 0.25 days with a trench open, 0.5 without, 0.5 once it has silted shut",
              EW.drain_half_days({"trench": {"ts": now}}, now, 0.5) == 0.25 and EW.drain_half_days({}, now, 0.5) == 0.5
              and EW.drain_half_days({"trench": {"ts": old}}, now, 0.5) == 0.5)
        m_plain, _ = garden._water_step(0.95, 0.0, 0.5, "overcast", 8.0, False)
        m_tr, _ = garden._water_step(0.95, 0.0, 0.5, "overcast", 8.0, False, 0.25)
        m_def, _ = garden._water_step(0.95, 0.0, 0.5, "overcast", 8.0, False, garden._DRAIN_HALF_DAYS)
        check("_water_step: half a day, no rain: 0.95 -> 0.83 without, 0.79 with the trench",
              abs(m_plain - 0.83) < 1e-9 and abs(m_tr - 0.79) < 1e-9 and m_def == m_plain, f"{m_plain} {m_tr}")
        m_dry_a, _ = garden._water_step(0.6, 0.0, 0.5, "overcast", 8.0, False)
        m_dry_b, _ = garden._water_step(0.6, 0.0, 0.5, "overcast", 8.0, False, 0.25)
        check("_water_step: below field capacity the trench changes nothing", m_dry_a == m_dry_b)
        g = world(0.95, trench={"ts": time.time()}, _last=time.time() - 43200.0)
        sensorium.state["weather"] = "overcast"
        t0 = float(g["_last"])
        garden.advance(t0 + 43200.0, 43200.0)
        m_adv_tr = garden._load()["moisture"]
        g = world(0.95, _last=t0)
        sensorium.state["weather"] = "overcast"
        garden.advance(t0 + 43200.0, 43200.0)
        m_adv = garden._load()["moisture"]
        check("advance(): the same half day leaves the trenched bed less wet", m_adv_tr < m_adv - 0.02, f"{m_adv_tr} {m_adv}")

        # 9. the scene
        g = world(0.95, hole={"ts": time.time(), "by": "fork"})
        s1 = garden.bed_summary()
        check("scene: an open hole is in the bed's own line with what stands in it", " A small hole is cut in the bed, water standing in the bottom of it." in s1, s1[-200:])
        garden._load()["moisture"] = 0.5
        s2 = garden.bed_summary()
        check("scene: later the same hole shows the water gone down", " A small hole is cut in the bed, its sides dark and damp." in s2, s2[-200:])
        g = world(0.8, trench={"ts": time.time()})
        s3 = garden.bed_summary()
        check("scene: an open trench is in the line", " A narrow trench runs along the low edge of the bed, a little water lying along the bottom of it." in s3, s3[-200:])
        world(0.8)
        s4 = garden.bed_summary()
        check("scene: nothing cut, nothing said", "hole" not in s4 and "trench" not in s4)
        said += [EW.scene_line({"hole": {"ts": time.time()}, "trench": {"ts": time.time()}, "moisture": m}) for m in (0.95, 0.8, 0.5, 0.2)]

        # 10. hint lint over every sentence this module can say (plan section 4, tests a and b)
        every = set(x for x in said if x)
        for tool in ("fork", "trowel"):
            every.add(EW.waterlogged_line(tool))
        for lead in (HOLE, HOLE_HAND):
            every |= {lead + t for t in EW._HOLE_CUT.values()}
        every |= {"The hole is already there, " + t for t in EW._HOLE_NOW.values()}
        every |= {TRENCH + t for t in EW._TRENCH_CUT.values()}
        every |= {"The trench is already cut along the low edge of the bed, " + t for t in EW._TRENCH_NOW.values()}
        bad = {s: lint(s) for s in every if lint(s)}
        check(f"hint lint (b): none of the {len(every)} lines holds a hint word", not bad, str(bad))
        check("hint lint: no line names a number", not any(re.search(r"\d", s) for s in every))
        other = ("spring", "barrel", "tomorrow", "later", "drain", "dry out", "pail", "wood", "shore", "study", "rain")
        named = {s: [w for w in other if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", s.lower())] for s in every}
        check("hint lint (a): no line names another place, another vessel, a time or the weather", not any(named.values()), str({k: v for k, v in named.items() if v}))

        # 11. the switch off, in this process (the env line; the hand reads it live, the table only at import)
        os.environ[ENV] = "0"
        try:
            check("off: the switch reads off", EW.on() is False)
            world(0.95)
            check("off: a test hole on a waterlogged bed gets the old stock line", dig("I must dig a small hole in the soil to see.") == OLD_WET)
            check("off: a plain dig gets the old stock line", dig("I will dig the bed") == OLD_WET)
            g = garden._load()
            check("off: no hole, no trench in the state", "hole" not in g and "trench" not in g)
            g = world(0.95, hole={"ts": time.time(), "by": "fork"}, trench={"ts": time.time()})
            check("off: a hole and trench left in the state are not shown and do not drain",
                  EW.scene_line(g) == "" and "hole" not in garden.bed_summary() and EW.drain_half_days(g, time.time(), 0.5) == 0.5)
            world(0.5)
            a = dig("I must dig a small hole in the soil to see.")
            check("off: on a bed that is not wet the dig hand turns the bed as before", bool(a) and a.startswith("You turn the fork"), str(a))
        finally:
            os.environ[ENV] = "1"

        # 12. the refusal pairs, switch on (skipped when the logs are not here)
        real = rrp.TREE_DATA
        if not (real / "procedures_log.jsonl").exists() and (rrp.CANONICAL_DATA / "procedures_log.jsonl").exists():
            real = rrp.CANONICAL_DATA        # a worktree has no data/: the live logs are read, never written
        if all((real / n).exists() for n in ("procedures_log.jsonl", "deed_records.jsonl", "hands_trace.jsonl")):
            rb = rrp.build_refusals(real)
            problems = rrp.check_numbering(rb["rows"])
            check("real logs: 60 linked refusals, anchors hold", not problems, "; ".join(problems))
            if not problems:
                res = rrp.run(rb["rows"], sb)
                r1, r2, r5 = res["rule1"], res["rule2"], res["rule5"]
                check("rule 1, switch ON: 4 of 4 changed acts differ from the stock line, 4 distinct answers",
                      r1["of"] == 4 and r1["differ_from_stock"] == 4 and r1["distinct_answers"] == 4 and r1["stock_found"] == 4,
                      str({k: v for k, v in r1.items() if k != "rows"}))
                by = {x["n"]: x["answer"] for x in r1["rows"]}
                check("rule 1: R9 is the test hole, R16 the trench", (by.get(9) or "").startswith(HOLE) and (by.get(16) or "").startswith(TRENCH), str(by))
                na = r2["new_act"]
                check("rule 2, switch ON: 18 of 18 old repeats keep the first sentence (today's wording); R10, R23, R17 get the already line and it repeats",
                      r2["of"] == 18 and r2["identical_reworded"] == 18 and na["of"] == 3 and na["already_line"] == 3 and na["repeats_identical"] == 3,
                      str({k: v for k, v in r2.items() if k != "rows"}))
                check("rule 5, switch ON: 14 of 14 true refusals unchanged but for the reworded waterlogged line",
                      r5["of"] == 14 and r5["same_reworded"] == 14 and r5["same_as_recorded"] == 12, str({k: v for k, v in r5.items() if k != "rows"}))
        else:
            print("SKIP real-log replay (logs not in this tree)")
        check("no network and no model was reached", sb.net_refused == 0)
        check("every state path still in the sandbox after the hands ran", sb.assert_safe() is None)
    finally:
        world_dir = sb.world
        sb.close()
    check("the temp world is removed", not world_dir.exists())

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
