"""Test for scripts/replay_refusal_pairs.py (J-6502). Temp paths only; the live stores are never written.

Run: python scripts/_test_J-6502_replay_refusal_pairs.py
"""
import json
import sys
import tempfile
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


WET = "The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain."
# J-6504: the switch `garden_earthworks` (off by default) moves the dig pins. This test follows the env line it is run
# under; scripts/_test_J-6504_garden_earthworks.py pins the switch-on case on its own.
import os  # noqa: E402
EW_ON = os.environ.get("NASCENCE_FLOW_GARDEN_EARTHWORKS", "").strip().lower() in ("1", "true", "on")
WET_ON = "You push the fork in and the bed closes over it like porridge; water fills the cut. Nothing turns."
HOLE_ON = "You cut a small hole a hand deep. Brown water seeps in from the sides and stands in the bottom."
CLEAN = "You go over the bed, but it is clean; nothing to pull."


def synthetic_logs(d: Path) -> None:
    t0 = 1_790_000_000.0
    rows = [(t0, "dig", "dig in the raised bed", WET, "I will dig the bed now.", "world", "dig the bed"),
            (t0 + 300, "dig", "dig a small test hole", WET, "I must dig a small hole in the soil to see.", "world", "dig a test hole"),
            (t0 + 900, "weed", "weed the bed", CLEAN, "I will weed the bed.", "world", "weed the bed"),
            (t0 + 3 * 86400, "dig", "dig the bed", WET, "I will dig the bed.", "world", "dig the bed")]
    with open(d / "procedures_log.jsonl", "w", encoding="utf-8") as p, \
            open(d / "deed_records.jsonl", "w", encoding="utf-8") as dr, \
            open(d / "hands_trace.jsonl", "w", encoding="utf-8") as ht:
        for ts, fam, deed, ans, thought, kind, obj in rows:
            p.write(json.dumps({"ts": ts, "event": "world", "key": f"world:{fam}", "outcome": "refused", "where": "garden"}) + "\n")
            dr.write(json.dumps({"ts": ts - 1, "hand": fam, "deed": deed, "answer": ans, "thought": "stored thought", "place": "garden"}) + "\n")
            ht.write(json.dumps({"ts": ts - 0.7, "thought": thought, "intention": "", "act_kind": kind, "act_object": obj,
                                 "hands": [{"hand": fam, "answer": ans}], "location": "garden"}) + "\n")
        p.write(json.dumps({"ts": t0 + 60, "event": "world", "key": "world:harvest", "outcome": "ok", "where": "garden"}) + "\n")
        p.write(json.dumps({"ts": t0 + 3 * 86400 + 5, "event": "world", "key": "world:lamp", "outcome": "refused", "where": "study"}) + "\n")


def main() -> int:
    # 1. refusals that must come before any hand runs
    try:
        rrp.Sandbox(tmp=rrp.TREE_DATA / "_j6502_never_made")
        check("sandbox under data/ is refused", False)
    except SystemExit:
        check("sandbox under data/ is refused", True)
    check("no directory was made under data/", not (rrp.TREE_DATA / "_j6502_never_made").exists())
    check("--json-out under data/ is refused", rrp.main(["--json-out", str(rrp.TREE_DATA / "_j6502_out.json")]) == 2)
    check("no json was written under data/", not (rrp.TREE_DATA / "_j6502_out.json").exists())

    # 2. the join and the numbering, on synthetic logs
    with tempfile.TemporaryDirectory(prefix="J-6502_test_") as td:
        d = Path(td)
        synthetic_logs(d)
        built = rrp.build_refusals(d, window_end=1_790_000_000.0 + 3 * 86400 + 5)
        rows = built["rows"]
        check("synthetic: 5 refused, 4 linked (the lamp row has no deed record)",
              built["refused"] == 5 and len(rows) == 4, f"{built['refused']} {len(rows)}")
        check("synthetic: numbered by time", [r["n"] for r in rows] == [1, 2, 3, 4] and rows[1]["deed"] == "dig a small test hole")
        check("synthetic: hands_trace joined, structured act kept",
              all(r["traced"] for r in rows) and rows[1]["act_object"] == "dig a test hole" and rows[1]["thought"].startswith("I must dig"))
        f2 = rrp.first_refusal(rows, rows[1])
        check("synthetic: R2's first refusal is R1", bool(f2) and f2["n"] == 1)
        check("synthetic: a repeat three days on has no first refusal", rrp.first_refusal(rows, rows[3]) is None)
        check("numbering check names a short log", bool(rrp.check_numbering(rows)))

        # 3. the sandbox and the hands, fresh world
        sb = rrp.Sandbox(seed="fresh").build()
        try:
            from core import garden, sensorium, profile, wood_life
            check("profile.LIVE is False", profile.LIVE is False)
            for name, p in (("garden._F", garden._F), ("sensorium._STATE_F", sensorium._STATE_F), ("wood_life._F", wood_life._F),
                            ("garden._LEDGER", garden._LEDGER)):
                rp = Path(p).resolve()
                check(f"{name} is in the sandbox, not under data/",
                      rp.is_relative_to(sb.world.resolve()) and not rp.is_relative_to(rrp.CANONICAL_DATA) and not rp.is_relative_to(rrp.TREE_DATA.resolve()), str(rp))
            # the write fence: a write aimed at the tree's data/ lands in the sandbox
            probe = rrp.TREE_DATA / "_j6502_probe.txt"
            with open(probe, "w", encoding="utf-8") as f:
                f.write("x")
            check("a write aimed at data/ did not reach data/", not probe.exists())
            check("the write landed in the sandbox", (sb.world / "_j6502_probe.txt").is_file() and sb.fence_hits["_j6502_probe.txt"] == 1)
            # the refusal the briefing asks for: a state path under data/ stops the run
            keep = garden._F
            garden._F = rrp.CANONICAL_DATA / "garden.json"
            try:
                sb.assert_safe()
                check("a garden path under C:/Nascence/data is refused", False)
            except SystemExit as e:
                check("a garden path under C:/Nascence/data is refused", "REFUSED" in str(e))
            finally:
                garden._F = keep
            sb.assert_safe()

            got1 = sb.replay(rows[0])
            got2 = sb.replay(rows[1], state_of=rows[0])
            got3 = sb.replay(rows[2])
            check("replay: plain dig on a waterlogged bed gets the stock line", got1["answer"] == (WET_ON if EW_ON else WET), str(got1))
            if EW_ON:
                check("replay (earthworks on): the test hole is answered as itself", got2["answer"] == HOLE_ON, str(got2))
            else:
                check("replay: the test hole gets the same bytes today", got2["answer"] is not None and got2["answer"].encode() == WET.encode(), str(got2))
            check("replay: a clean bed says so", got3["answer"] == CLEAN, str(got3))
            check("replay: the route is my structured act", got1["route"] == "act_object")
            # a state change is really set and really reset
            sb.reset()
            g = garden._load()
            m0 = g.get("moisture")
            sb.recipe_bed_waterlogged()
            check("recipe sets the wet bed", garden._load()["moisture"] == 0.95)
            sb.reset()
            check("reset puts the seed state back", garden._load().get("moisture") == m0)
            # a dig on a bed that is not wet really digs, in the sandbox
            sb.reset(); sensorium.state["location"] = "garden"
            garden._load()["moisture"] = 0.5
            sb._garden_item("trowel")
            ans = sb.call_hand("dig", "I will dig the bed", "", "garden")
            check("a dry-bed dig turns the soil in the sandbox", bool(ans) and ans.startswith("You turn the"), str(ans))
            check("its ledger row is in the sandbox", Path(garden._LEDGER).is_file() and Path(garden._LEDGER).resolve().is_relative_to(sb.world.resolve()))
            check("no network and no model was reached", sb.net_refused == 0)

            # 4. the real logs, read only: the baseline (skipped when the logs are not here)
            real = rrp.TREE_DATA
            if not (real / "procedures_log.jsonl").exists() and (rrp.CANONICAL_DATA / "procedures_log.jsonl").exists():
                real = rrp.CANONICAL_DATA        # a worktree has no data/: the live logs are read, never written (J-6505)
            if all((real / n).exists() for n in ("procedures_log.jsonl", "deed_records.jsonl", "hands_trace.jsonl")):
                rb = rrp.build_refusals(real)
                problems = rrp.check_numbering(rb["rows"])
                check("real logs: 60 linked refusals, anchors hold", not problems, "; ".join(problems))
                if not problems:
                    kinds = [rrp.kind_of(r["n"]) for r in rb["rows"]]
                    check("real logs: 17 / 8 / 21 / 14 by kind",
                          [kinds.count(k) for k in ("wrong_hand", "changed_act", "blind_repeat", "true_no")] == [17, 8, 21, 14])
                    res = rrp.run(rb["rows"], sb)
                    r1, r2, r5 = res["rule1"], res["rule2"], res["rule5"]
                    # Pinned number, moved by each build step of the plan. Baseline (J-6502) 0 of 4. J-6505 (the hand
                    # that clears dead plants): R7 now differs, 1 of 4. J-6506 (fill the watering can): R21 differs too,
                    # 2 of 4. J-6504 (test hole, drain trench) is built behind the switch garden_earthworks, OFF by
                    # default: off the pin stays 2 of 4; ON it is 4 of 4 (R9 and R16 answered as themselves).
                    want_n, want_rows = (4, [7, 9, 16, 21]) if EW_ON else (2, [7, 21])
                    check(f"rule 1: {want_n} of 4 changed acts differ from the stock line (earthworks switch {'ON' if EW_ON else 'off'})",
                          r1["of"] == 4 and r1["differ_from_stock"] == want_n and r1["stock_found"] == 4
                          and sorted(x["n"] for x in r1["rows"] if x["differs"]) == want_rows
                          and len({x["answer"] for x in r1["rows"] if x["differs"]}) == want_n, str({k: v for k, v in r1.items() if k != "rows"}))
                    # 21 of 21 still return the first refusal's recorded sentence. One of them, R27 ("weed the raised
                    # bed"), was labelled a repeat of R7; R7 replayed is now the clearing, so 20 match the replayed first.
                    # J-6504, switch ON: R10, R23 (the test hole again) and R17 (the trench again) leave this count and
                    # are read as repeats of a new act: the already line after the first cut, byte-identical on repeat.
                    want_of = 18 if EW_ON else 21
                    check(f"rule 2: {want_of} of {want_of} blind repeats identical to the recorded first sentence",
                          r2["of"] == want_of and r2["identical_reworded"] == want_of and r2["identical_to_replayed_first"] == want_of - 1
                          and [x["n"] for x in r2["rows"] if not x["identical_to_replayed_first"]] == [27]
                          and r2["new_act"]["of"] == (3 if EW_ON else 0)
                          and r2["new_act"]["already_line"] == r2["new_act"]["of"] == r2["new_act"]["repeats_identical"],
                          str({k: v for k, v in r2.items() if k != "rows"}))
                    check("baseline rule 5: 14 of 14 true refusals unchanged",
                          r5["of"] == 14 and r5["same_reworded"] == 14, str({k: v for k, v in r5.items() if k != "rows"}))
            else:
                print("SKIP real-log baseline (logs not in this tree)")
            check("every state path still in the sandbox after the hands ran", sb.assert_safe() is None)
        finally:
            world = sb.world
            sb.close()
        check("the temp world is removed", not world.exists())
    check("the probe never appeared under data/", not (rrp.TREE_DATA / "_j6502_probe.txt").exists())

    print(f"\n{'ALL PASS' if not FAILS else 'FAILED: ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
