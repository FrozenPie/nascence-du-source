"""J-5298: R1 census (tuples_in_a_new_light Lens 1, D-0510 defeater). Read-only; imports nothing from core.

Origin is derived from the WRITER PATH, never from the value:
  M = read from the live object / world state / computed by the world's own rule
  I = filled from the mood / somatic scalar cache (store_fragment has no live CognitiveState)
  G = hardcoded default stood in (place 'study' when the census had no place)
  - = absent (null; includes 'not rendered to him' on fragment_context)
Share reported = (I+G) / non-null values, over the last N calendar days that have rows.

usage: python J-5298_r1_census.py --data C:/Nascence/data --out OUT.json [--days 30]
"""
import argparse
import collections
import json
import sqlite3
import statistics
import time
from pathlib import Path

STATE_SOURCES = {"idle", "monologue", "cycle"}          # snapshot() callers that pass a live state
SYNC_SOURCES = {"idle", "monologue", "monologue_train"}  # world_context rows joined from the census
AFFECT = ("valence", "arousal", "joy", "fear", "anger", "trust", "surprise", "disgust")
BODY = ("energy", "fatigue", "tension")
FLAT = ("place", "standpoint", "weather", "weather_dir", "fire", "tide_level", "sun_az", "moon_illum",
        "level", "warmth", "cat_at", "wet", "light_band", "smells", "sounds")
CTX = ("place", "standpoint", "weather", "weather_dir", "fire", "tide_level", "sun_az", "moon_illum",
       "level", "valence", "arousal", "warmth", "cat_at", "wet", "light_band", "smells", "held", "sounds",
       "tod", "season", "daylight")


def day(ts):
    return time.strftime("%Y-%m-%d", time.localtime(ts))


def table(counts):
    out = {}
    for coord, c in counts.items():
        present = c["M"] + c["I"] + c["G"]
        out[coord] = {**{k: c[k] for k in "MIG-"},
                      "ig_share": round((c["I"] + c["G"]) / present, 4) if present else None}
    return out


def census_jsonl(path, days):
    # first pass: which calendar days have rows
    seen = set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith('{"ts": '):
                seen.add(day(float(line[7:line.index(",")])))
    keep = set(sorted(seen)[-days:])
    counts = collections.defaultdict(collections.Counter)
    sources, bad, n = collections.Counter(), 0, 0
    last_idle, ages, gaps = None, [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
                ts = float(r["ts"])
            except (ValueError, KeyError, TypeError):
                bad += 1
                continue
            if day(ts) not in keep:
                continue
            n += 1
            live = r.get("source") in STATE_SOURCES and not r.get("stamp")
            sources[(r.get("source"), "state" if live else "cache")] += 1
            for group, keys in (("affect", AFFECT), ("body", BODY)):
                d = r.get(group) or {}
                for k in keys:
                    code = "-" if d.get(k) is None else ("M" if live else "I")
                    counts[f"{group}.{k}"][code] += 1
            for k in FLAT:
                counts[k]["-" if r.get(k) is None else "M"] += 1
            aff = r.get("affect")
            if aff:
                if live and r.get("source") == "idle":
                    last_idle = (ts, aff)
                elif not live and last_idle:
                    ages.append(ts - last_idle[0])
                    gaps.append(abs(aff.get("valence", 0.0) - last_idle[1].get("valence", 0.0)))
    return {
        "days": [min(keep), max(keep), len(keep)], "rows": n, "unparsable": bad,
        "sources": {f"{s}|{p}": c for (s, p), c in sources.most_common()},
        "coords": table(counts),
        "cache_vs_last_idle_state_row": {
            "rows_compared": len(ages),
            "median_seconds_apart": round(statistics.median(ages), 1) if ages else None,
            "median_abs_valence_gap": round(statistics.median(gaps), 3) if gaps else None,
            "share_valence_gap_over_0.1": round(sum(g > 0.1 for g in gaps) / len(gaps), 4) if gaps else None,
        },
    }


def census_db(path, days):
    conn = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    out = {}
    for tbl in ("fragment_context", "world_context"):
        keep = [r[0] for r in conn.execute(
            f"SELECT DISTINCT date(tuple_ts,'unixepoch','localtime') d FROM {tbl} ORDER BY d DESC LIMIT ?", (days,))]
        where = f"date(f.tuple_ts,'unixepoch','localtime') >= '{min(keep)}'"
        join = " LEFT JOIN world_context w ON w.fragment_id = f.fragment_id"
        counts, n, paths = collections.defaultdict(collections.Counter), 0, collections.Counter()
        for r in conn.execute(f"SELECT f.*, w.fragment_id AS w_id, w.place AS w_place FROM {tbl} f{join} WHERE {where}"):
            n += 1
            src = r["source"] or ""
            if tbl == "fragment_context":
                cache = src.startswith("experienced:")           # store_fragment: never a live state
                no_place = r["w_id"] is not None and r["w_place"] is None
            else:
                cache = src not in SYNC_SOURCES
                no_place = False
            paths["cache" if cache else "state_or_join"] += 1
            for k in CTX:
                v = r[k]
                if v is None or v == "[]":
                    code = "-"
                elif k in ("valence", "arousal") and cache:
                    code = "I"
                elif k == "place" and no_place:
                    code = "G"
                else:
                    code = "M"
                counts[k][code] += 1
        out[tbl] = {"days": [min(keep), max(keep), len(keep)], "rows": n, "writer_paths": dict(paths),
                    "coords": table(counts)}
    conn.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args()
    res = {"geometry_tuples": census_jsonl(Path(a.data) / "geometry_tuples.jsonl", a.days),
           **census_db(Path(a.data) / "memory" / "nascence.db", a.days)}
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    for fam, v in res.items():
        over = {k: c["ig_share"] for k, c in v["coords"].items() if (c["ig_share"] or 0) >= 0.05}
        print(fam, v["days"], "rows", v["rows"], "coords>=5% I+G:", over)
    print(res["geometry_tuples"]["cache_vs_last_idle_state_row"])


if __name__ == "__main__":
    main()
