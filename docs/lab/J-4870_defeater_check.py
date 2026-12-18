"""J-4870: read-only check of D-0815's defeater. Run from anywhere: python docs/lab/J-4870_defeater_check.py [--sample]
Reads data/logs/commitment_achieved_shadow.jsonl, the commitment ledger, active set, second-look log and night queue.
Writes nothing. --sample prints 12 'fulfilled' rows (seed 4870) for reading by eye."""
import collections
import datetime
import glob
import json
import random
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
GATE_TS = 1795229403.2672393   # J-4870 gate anchor (the flip)


def rows(name):
    out = []
    for line in open(DATA / name, encoding="utf-8"):
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    g = [r for r in rows("logs/commitment_achieved_shadow.jsonl") if r.get("gated") and r["ts"] >= GATE_TS]
    led = [r for r in rows("commitment_ledger.jsonl") if r.get("ts", 0) >= GATE_TS]
    act = json.loads((DATA / "commitment_active.json").read_text(encoding="utf-8"))
    kinds = {r["stand_id"]: r["kind"] for r in rows("commitment_second_look_shadow.jsonl")
             if r.get("kind") and r.get("stand_id")}
    judged = [r for r in g if r.get("judge_verdict")]
    stands = {r["stand_id"] for r in g}
    passed = {r["stand_id"] for r in judged if r["judge_verdict"] == "fulfilled"}
    pairs = collections.defaultdict(set)
    for r in judged:
        pairs[(r["stand_id"], r["deed_key"])].add(r["judge_verdict"])
    print("gated rows", len(g), "no verdict", len(g) - len(judged), "errors",
          collections.Counter(r["error"] for r in g if r.get("error")))
    print("proposed stands", len(stands), "with a fulfilled", len(passed))
    print("judged (stand,deed) pairs", len(pairs), "fulfilled", sum("fulfilled" in v for v in pairs.values()))
    asks = collections.Counter(r["stand_id"] for r in judged)
    first = {}
    for r in sorted(judged, key=lambda r: r["ts"]):
        first.setdefault(r["stand_id"], r["judge_verdict"])
    print("judged asks per stand: median", sorted(asks.values())[len(asks) // 2], "max", max(asks.values()),
          "| first ask", dict(collections.Counter(first.values())))
    weeks = collections.defaultdict(dict)
    for r in judged:
        w = datetime.datetime.fromtimestamp(r["ts"]).isocalendar()[1]
        weeks[w][r["stand_id"]] = weeks[w].get(r["stand_id"], False) or r["judge_verdict"] == "fulfilled"
    for w, s in sorted(weeks.items()):
        print("  ISO week", w, "stands", len(s), "with a fulfilled", sum(s.values()))
    ach = collections.Counter(r["id"] for r in led if r.get("event") == "achieved")
    print("achieved events", sum(ach.values()), "distinct stands", len(ach), "repeats", sum(ach.values()) - len(ach))
    print("  most repeated", ach.most_common(3))
    waits = [json.loads(Path(p).read_text(encoding="utf-8")) for p in glob.glob(str(DATA / "commitment_night" / "*.wait.json"))]
    held = {c["id"] for c in act}
    gate_held = held & (stands | {w["row"]["stand_id"] for w in waits})
    print("held", len(held), "by kind", dict(collections.Counter(kinds.get(i) for i in held)))
    print("held that the judge gate has proposed or queued", len(gate_held))
    print("night queue waiting", len(waits), "stands", len({w["row"]["stand_id"] for w in waits}), "queued by day",
          sorted(collections.Counter(datetime.datetime.fromtimestamp(w["queued"]).strftime("%m-%d") for w in waits).items()))
    if "--sample" in sys.argv:
        random.seed(4870)
        for r in random.sample([r for r in judged if r["judge_verdict"] == "fulfilled"], 12):
            print("\nSTAND", r["statement"], "\nDEED", r["deed"], "\nWHY", r["judge_why"])


if __name__ == "__main__":
    main()
