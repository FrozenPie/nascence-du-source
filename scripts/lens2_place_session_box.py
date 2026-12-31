"""Lens 2 (tuples_in_a_new_light, D-0512): OFFLINE place-session BOX report. READ-ONLY.

Copies data/geometry_tuples.jsonl and data/recall_provenance_log.jsonl into a scratch dir
(default: system temp), reads only the copies, writes nothing under data/. No LLM calls.

Box = run of consecutive tuples (ts order) at one `place` with no in_transit tuple between.
Per coordinate: SOLID if all members agree (categorical: equal; numeric: range <= tolerance),
else BRANCH. Recall calls (recall_provenance_log rows) whose ts falls inside a box span
(+ optional slack) are 'inside'; the log records NO coordinates a recall cared about, so
answerability is reported per coordinate (inside a box SOLID on that coordinate) and for the
all-categorical set. Fails loudly if a source file/column is missing.
Usage: python scripts/lens2_place_session_box.py [--scratch DIR] [--slack 300] [--json OUT]
"""
import argparse, json, os, shutil, sys, tempfile, bisect, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "data", "geometry_tuples.jsonl")
REC = os.path.join(ROOT, "data", "recall_provenance_log.jsonl")
CAT = ["weather", "fire", "tide", "sun", "moon", "light_band", "cat_at", "warmth"]
CORE = ["weather", "fire", "tide", "sun", "light_band", "cat_at", "warmth"]  # categorical coords a recall plausibly uses
NUM = {"fire_fuel": 0.05, "tide_level": 0.1, "sun_az": 15.0, "moon_illum": 0.1, "level": 0.1,
       "valence": 0.1, "arousal": 0.1, "energy": 0.1, "fatigue": 0.1, "tension": 0.1}
REQ_GEO = ["ts", "place", "weather", "fire", "affect", "body", "at_study", "at_garden", "at_shore",
           "in_transit", "tide", "sun", "moon"]
REQ_REC = ["cycle_id", "ts", "trigger", "fragment_count", "recall_confidence"]


def die(msg):
    print("FAIL: " + msg); sys.exit(2)


def flat(r):
    d = {k: r.get(k) for k in CAT}
    for k in ("fire_fuel", "tide_level", "sun_az", "moon_illum", "level"):
        d[k] = r.get(k)
    a, b = r.get("affect") or {}, r.get("body") or {}
    d["valence"], d["arousal"] = a.get("valence"), a.get("arousal")
    for k in ("energy", "fatigue", "tension"):
        d[k] = b.get(k)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    ap.add_argument("--slack", type=float, default=300.0)
    ap.add_argument("--json")
    a = ap.parse_args()
    for p in (GEO, REC):
        if not os.path.isfile(p): die("missing source " + p)
    g, rc = os.path.join(a.scratch, "J-5297_geo_copy.jsonl"), os.path.join(a.scratch, "J-5297_rec_copy.jsonl")
    shutil.copyfile(GEO, g); shutil.copyfile(REC, rc)
    rows, bad, colseen = [], 0, collections.Counter()
    for l in open(g, encoding="utf-8", errors="replace"):
        try: r = json.loads(l)
        except Exception: bad += 1; continue
        colseen.update(r.keys()); rows.append(r)
    n = len(rows)
    for c in REQ_GEO:
        if colseen[c] < 0.9 * n: die("geometry column %s present on %d of %d rows (<90%%)" % (c, colseen[c], n))
    recs = []
    for l in open(rc, encoding="utf-8", errors="replace"):
        try: recs.append(json.loads(l))
        except Exception: pass
    if not recs: die("no recall rows")
    for c in REQ_REC:
        if any(c not in r for r in recs): die("recall column missing: " + c)
    # place-flag reliability (D-0512 defeater)
    fl = {"study": "at_study", "garden": "at_garden", "shore": "at_shore"}
    chk = dis = 0
    for r in rows:
        f = fl.get(r["place"])
        if f and f in r:
            chk += 1
            on = [k for k in fl.values() if r.get(k)]
            if on != [f]: dis += 1
    transit = sum(1 for r in rows if r.get("in_transit"))
    flag_dis = dis / chk if chk else 1.0
    print("geometry rows %d (unparsable %d), cols ok; place-flag vs place disagreement %d/%d = %.3f%%; in_transit rows %d"
          % (n, bad, dis, chk, 100 * flag_dis, transit))
    if flag_dis > 0.05:
        print("DEFEATER HOLDS: place flags unreliable (>5% disagree). Stop."); sys.exit(3)
    rows = [r for r in rows if isinstance(r.get("ts"), (int, float))]
    rows.sort(key=lambda r: r["ts"])
    boxes, cur = [], None
    for r in rows:
        if r.get("in_transit"):
            cur = None; continue
        if cur is None or cur["place"] != r["place"]:
            cur = {"place": r["place"], "m": []}; boxes.append(cur)
        cur["m"].append(r)
    coords = CAT + list(NUM)
    for b in boxes:
        b["t0"], b["t1"] = b["m"][0]["ts"], b["m"][-1]["ts"]
        fl_ = [flat(r) for r in b["m"]]; sol = {}
        for c in coords:
            v = [x[c] for x in fl_]
            if c in NUM:
                nv = [x for x in v if isinstance(x, (int, float))]
                if len(nv) < len(v): sol[c] = "ABSENT" if not nv else "BRANCH"
                else: sol[c] = "SOLID" if max(nv) - min(nv) <= NUM[c] else "BRANCH"
            else:
                if all(x is None for x in v): sol[c] = "ABSENT"
                else: sol[c] = "SOLID" if len({json.dumps(x) for x in v}) == 1 else "BRANCH"
        b["sol"] = sol
    multi = [b for b in boxes if len(b["m"]) >= 2]
    sizes = sorted(len(b["m"]) for b in boxes)
    out = {"geo_rows": n, "boxes": len(boxes), "boxes_ge2": len(multi),
           "size_median": sizes[len(sizes) // 2], "size_p90": sizes[int(len(sizes) * .9)], "size_max": sizes[-1],
           "by_place": dict(collections.Counter(b["place"] for b in boxes)), "coord": {}}
    for c in coords:
        cnt = collections.Counter(b["sol"][c] for b in multi)
        wm = sum(len(b["m"]) for b in multi if b["sol"][c] == "SOLID")
        out["coord"][c] = {"SOLID": cnt["SOLID"], "BRANCH": cnt["BRANCH"], "ABSENT": cnt["ABSENT"],
                           "solid_box_share": round(cnt["SOLID"] / max(1, len(multi)), 3),
                           "solid_member_share": round(wm / max(1, sum(len(b["m"]) for b in multi)), 3)}
    t0s = [b["t0"] for b in boxes]
    ins = collections.Counter(); per = collections.Counter(); allcat = 0; tot = len(recs); inside = 0; in_span_m = 0
    gt0, gt1 = rows[0]["ts"], rows[-1]["ts"]
    covered = [r for r in recs if gt0 <= r["ts"] <= gt1]
    for slack, key in ((0.0, "strict"), (a.slack, "slack")):
        n_in = n_ok = 0; pc = collections.Counter()
        for r in covered:
            i = bisect.bisect_right(t0s, r["ts"] + slack) - 1
            hit = None
            # check nearest few boxes backwards for span containment
            for j in range(i, max(-1, i - 3), -1):
                b = boxes[j]
                if b["t0"] - slack <= r["ts"] <= b["t1"] + slack: hit = b; break
            if hit and len(hit["m"]) >= 2:
                n_in += 1
                for c in coords:
                    if hit["sol"][c] == "SOLID": pc[c] += 1
                if all(hit["sol"][c] == "SOLID" for c in CORE): n_ok += 1
        out[key] = {"recalls_total": tot, "recalls_in_geo_time_range": len(covered), "inside_box_ge2": n_in,
                    "inside_share_of_covered": round(n_in / max(1, len(covered)), 3),
                    "all_categorical_solid": n_ok, "all_cat_solid_share_of_covered": round(n_ok / max(1, len(covered)), 3),
                    "per_coord_answerable_share_of_covered": {c: round(pc[c] / max(1, len(covered)), 3) for c in coords}}
    print(json.dumps(out, indent=1))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
