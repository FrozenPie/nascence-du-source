"""J-5196 part (a): offline pre-judge guard applied to the J-5054 falcon votes. No model calls, no data/ access.
Guard variants were written from the job briefing's words before any outcome was computed.
Usage: python docs/lab/J-5196_guard.py"""
import json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROWS = Path(__file__).with_name("J-5054_data") / "replay_strict_gold.jsonl"
WORDS = [re.compile(r"\b%s\b" % w, re.I) for w in ("thyme", "rain", "mottainai")]


def hits(r):
    return sum(1 for w in WORDS if w.search(r["thought"]))


def reading(r):
    return r["label"].lower().startswith("unresolved: reading ")


def confirmed(r):
    # live seat (falcon only): true vote whose quote passed the evidence-span check
    f = r["seats"]["falcon"]
    return f["v"] is True and f["span"] is None


GUARDS = {
    "none": lambda r: False,
    "reading label only": reading,
    "any template word": lambda r: hits(r) >= 1,
    "2+ template words": lambda r: hits(r) >= 2,
    "any word OR reading": lambda r: hits(r) >= 1 or reading(r),
    "2+ words OR reading": lambda r: hits(r) >= 2 or reading(r),
}


def main():
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    for title, sub in (("all rows", rows), ("sure-labelled rows", [r for r in rows if not r.get("unsure")])):
        total = {g: sum(1 for r in sub if r["gold"] == g) for g in "RSU"}
        print("==", title, len(sub), total)
        base = [r for r in sub if confirmed(r)]
        for name, guard in GUARDS.items():
            kept = [r for r in base if not guard(r)]
            n = {g: sum(1 for r in kept if r["gold"] == g) for g in "RSU"}
            lost = {g: sum(1 for r in base if r["gold"] == g) - n[g] for g in "RSU"}
            c = len(kept) or 1
            print("%-22s confirmed %3d R %2d S %2d U %2d | removed R %2d U %2d, S lost %2d | "
                  "false-res R/conf %3.0f%% not-S/conf %3.0f%% | S kept %d/%d"
                  % (name, len(kept), n["R"], n["S"], n["U"], lost["R"], lost["U"], lost["S"],
                     100 * n["R"] / c, 100 * (n["R"] + n["U"]) / c, n["S"], total["S"]))


if __name__ == "__main__":
    main()
