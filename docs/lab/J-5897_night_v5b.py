"""J-5897 (D-1418): V5b reword candidate of the V5 night prompt, retested on the same 84 seeds as J-5653/J-5758.
Lab only: core/night_mind.py is NOT edited; V5b lives here as a monkeypatch of nm.SYSTEM_PROMPT_V5. Nothing switched.
Change from V5: one added positive sentence after the opening form, steering the image to the seed thing's own parts and
away from its surroundings, with no quiet/silence/dust word named (naming plants it, D-0579). OPENING_FORMS unchanged.
    python docs/lab/J-5897_night_v5b.py            # seed check, no model calls
    python docs/lab/J-5897_night_v5b.py --run      # V5b arm only, V4/V5 baselines read from J-5653_data/runs.jsonl
"""
import argparse, asyncio, importlib.util, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("j5653", ROOT / "docs/lab/J-5653_night_v4_v5.py")
j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j)
nm = j.nm
EXTRAS = {"a": "", "b": "Stay with the thing's own parts, material and workings, and leave its surroundings out. ",
          "c": "Let the image be one that belongs only to this thing and would not fit in any other thought. "}
_ap = argparse.ArgumentParser(add_help=False); _ap.add_argument("--variant", default="b"); EXTRA = EXTRAS[_ap.parse_known_args()[0].variant]
nm.SYSTEM_PROMPT_V5 = nm.SYSTEM_PROMPT_V3.replace("Do not address anyone.", "{opening} " + EXTRA + "Do not address anyone.", 1)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--run", action="store_true"); ap.add_argument("--variant", default="b")
    ap.add_argument("--out", default=None); a = ap.parse_args(); a.out = a.out or str(ROOT / f"docs/lab/J-5897_data/runs_v5{a.variant}.jsonl")
    base = [json.loads(l) for l in open(ROOT/"docs/lab/J-5653_data/runs.jsonl", encoding="utf-8")]
    b5 = [(r["sleep_ts"], r["slot"]) for r in base if r["arm"] == 5]
    # The shadow log grew after J-5758, so "the last 84" moved. Pin the ORIGINAL 84 by (sleep_ts, slot) and rebuild the
    # do-not-repeat prior as the thoughts logged before the first of them, as J-5758 had it.
    allseeds, _, _ = j.load_seeds(400, j.LIVE_ROOT/"data/night_mind_shadow.jsonl", j.LIVE_ROOT/"data/memory/nascence.db")
    key = {(x["sleep_ts"], x["slot"]): x for x in allseeds}
    seeds = [key[k] for k in b5 if k in key]; dropped = len(b5) - len(seeds)
    rows = [json.loads(l) for l in open(j.LIVE_ROOT/"data/night_mind_shadow.jsonl", encoding="utf-8", errors="replace") if l.strip().startswith("{")]
    rows = [r for r in rows if r.get("kind") == "night_thought" and r.get("generated") and r.get("seed_snippet")]
    first = next(i for i, r in enumerate(rows) if (r["sleep_ts"], r["slot"]) == b5[0])
    prior = [r["thought"] for r in rows[:first]][-nm.AVOID_RECENT_THOUGHTS:]
    same = b5 == [(s["sleep_ts"], s["slot"]) for s in seeds]
    print("seeds", len(seeds), "dropped", dropped, "same as J-5758:", same)
    for arm in (4, 5):
        print("baseline V%d" % arm, json.dumps(j.measures([r["thought"] for r in base if r["arm"] == arm and r["thought"]])))
    if not a.run or not same: return 0 if not a.run else 3
    sys.path.append(str(j.SKILLS)); import claims
    why = claims.lab_conflict(("cpu", "gpu"))
    if why: print("REFUSED:", why); return 2
    from lab_env import isolate
    p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True)
    with isolate(db="empty", telemetry=True, allow_contention=False), p.open("w", encoding="utf-8") as out:
        print("V5b", json.dumps(j.measures(asyncio.run(j.run_arm(5, seeds, prior, "http://127.0.0.1:11433", out)))))
    return 0
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
