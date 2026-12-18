"""J-5494 / I-0172: founder-side daily attractor-share series, one row per local (NZ) day.

FOUNDER-SIDE ONLY (D-0434, no readout). Never import this from core/nodes, never feed the CSV to Du,
his judges, any prompt or any runtime path. Reads Du's stores read-only; writes only the CSV below.

Append-only: a run adds completed days not yet in the CSV; rows already written are never changed.
Today is left out (partial). A share is blank when that day has no population (n = 0), not zero.

Run from anywhere:  python C:/Nascence/docs/lab/J-5494_attractor_daily.py
Definitions follow the 2026-11-20 evidence review:
  letter_share       dream arcs with the word "letter" in symbols or final_narrative (J-3880, F-5201: 22 of 39)
  reflective_share   non-night memory epochs whose mood word is reflective/contemplative/introspective
                     (J-3597). night_* epochs carry the zero-LLM felt label and are not counted.
  symbol_only_share  emissary groundings with symbol vocabulary and no causal phrasing (F-3553 regexes),
                     from deliberation_log plus the observer sink (obs_deliberation switch)
  modal_share        core/topic_perseveration's own daily row (last row per day), copied
"""
import csv
import datetime as dt
import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
OUT = ROOT / "docs" / "lab" / "J-5494_attractor_daily.csv"

LETTER = re.compile(r"\bletters?\b", re.I)
REFLECTIVE = re.compile(r"reflecti|contemplat|introspect", re.I)
SYMBOL = re.compile(r"\b(symbol\w*|metaphor\w*|allud\w+|alluding|represent\w*|evoke[sd]?|figurative\w*)\b", re.I)
CAUSAL = re.compile(r"\b(because|caused by|due to|results? from|is produced by|is released|is created by|"
                    r"works by|process of|mechanism)\b", re.I)
METRICS = ("letter", "reflective", "symbol_only", "modal")
FIELDS = ["day"] + [f"{m}_{k}" for m in METRICS for k in ("share", "n")]


def day_of(ts):
    return dt.datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d")


def rows(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue  # a half-written last line while Du is running


def tally(pairs):
    acc = defaultdict(lambda: [0, 0])
    for day, hit in pairs:
        acc[day][0] += bool(hit)
        acc[day][1] += 1
    return {d: (round(h / n, 3), n) for d, (h, n) in acc.items()}


def letter():
    def text(r):
        return json.dumps([r.get("symbols"), r.get("final_narrative")], ensure_ascii=False)
    # "\n" inside json.dumps output would glue an 'n' onto the next word and defeat \b
    return tally((day_of(r["ts"]), LETTER.search(text(r).replace("\\n", " "))) for r in rows(DATA / "dream_log.jsonl"))


def reflective():
    con = sqlite3.connect((DATA / "memory" / "nascence.db").as_uri() + "?mode=ro", uri=True)
    try:
        got = con.execute("select formed_at, mood from memory_epochs "
                          "where session_id not like 'night\\_%' escape '\\'").fetchall()
    finally:
        con.close()
    return tally((day_of(ts), REFLECTIVE.search(mood)) for ts, mood in got)


def symbol_only():
    def hit(g):
        return SYMBOL.search(g) and not CAUSAL.search(g)
    got = [(r["ts"], r["grounding"]) for r in rows(DATA / "deliberation_log.jsonl")
           if r.get("source") == "emissary" and r.get("grounding")]
    # flow switch obs_deliberation: the same rows go to the observer sink instead of deliberation_log
    sink = DATA / "observer" / "judge_verdicts.jsonl"
    if sink.exists():
        for r in rows(sink):
            p = r.get("payload") or {}
            if r.get("pid") == "P-0035" and p.get("source") == "emissary" and p.get("grounding"):
                got.append((r["ts"], p["grounding"]))
    return tally((day_of(ts), hit(g)) for ts, g in got)


def modal():
    return {r["day"]: (r["modal_share"], r["n"]) for r in rows(DATA / "topic_perseveration.jsonl")}


def main():
    series = {"letter": letter(), "reflective": reflective(), "symbol_only": symbol_only(), "modal": modal()}
    have = set()
    if OUT.exists():
        with open(OUT, encoding="utf-8", newline="") as fh:
            have = {r["day"] for r in csv.DictReader(fh)}
    today = dt.date.today().isoformat()
    # only days after the last written one, so the file stays in date order
    last = max(have, default="")
    new = sorted(d for d in set().union(*series.values()) if last < d < today)
    fresh = not OUT.exists()
    with open(OUT, "a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if fresh:
            w.writeheader()
        for d in new:
            row = {"day": d}
            for m in METRICS:
                share, n = series[m].get(d, ("", 0))
                row[f"{m}_share"], row[f"{m}_n"] = share, n
            w.writerow(row)
    print(f"{OUT}: +{len(new)} days ({len(have)} already there)")
    both = [d for d in new if all(d in series[m] for m in METRICS)]
    print("new days with all four series:", len(both), both[:1], both[-1:])
    for m in METRICS:
        ds = sorted(d for d in series[m] if d < today)
        print(f"  {m}: {len(ds)} days, {ds[:1]}..{ds[-1:]}, n total {sum(series[m][d][1] for d in ds)}")


if __name__ == "__main__":
    main()
