"""K3 cross-check: confidence against conviction per claim and per box, spread, replay over time, disagreements.

Counts and ids only; no claim text (his text stays in the stores). `stats(res, ...)` returns a JSON-able dict and
`markdown(stats, ...)` renders the report body.
"""
import collections
import statistics

from . import k2_rules as R
from .k2_words import CONFIDENCE, CONVICTION

WEEK = 7 * 86400.0
KILL_ONE_RUNG = 0.80
KILL_LINKS = 2.0 / 3.0


def _cell(r):
    return r["state"] if r["state"] else r["rung"]


def _dist(rows, key):
    c = collections.Counter(str(_cell(r[key])) for r in rows)
    return dict(sorted(c.items()))


def cross(pairs):
    """pairs: (conf cell, conv cell) -> counts grid over the 5x4 rungs, with holes (empty cells) and edges."""
    grid = [[0] * 4 for _ in range(5)]
    for cf, cv in pairs:
        if isinstance(cf, int) and isinstance(cv, int):
            grid[cf][cv] += 1
    holes = [[i, j] for i in range(5) for j in range(4) if grid[i][j] == 0]
    return {"grid": grid, "n": sum(map(sum, grid)), "holes": holes}


def replay(res, claims, frags_unused=None, steps=None):
    """Weekly replay of conf_v2 for every claim with a time: mean rung, count alive, and rung reversals with and without
    the margin guard. Evidence is cut at each sample time; outcome counters are stepped in at their stored time."""
    now = res["now"]
    ts = [c["ts"] for c in claims if isinstance(c.get("ts"), (int, float)) and 1.5e9 < c["ts"] < now]
    if not ts:
        return {"weeks": []}
    t0 = min(ts)
    n = int((now - t0) // WEEK) + 1
    samples = [t0 + WEEK * (i + 1) for i in range(n)]
    samples = [s for s in samples if s <= now + WEEK]
    weeks = [{"t": s, "alive": 0, "sum": 0.0, "weighed": 0} for s in samples]
    rev = {"margin": 0, "none": 0}
    for c in claims:
        i = c["id"]
        st = res["start"][i]
        if st["state"] or not isinstance(c.get("ts"), (int, float)):
            continue
        fails = res["source_fails"].get(i, 0)
        prev = {"margin": st["rung"], "none": st["rung"]}
        hist = {"margin": [], "none": []}
        for k, s in enumerate(samples):
            if c["ts"] > s:
                continue
            val, _ = R.v2_value(st["rung"], res["ev"][i], res["now"], fails, upto=min(s, now))
            weeks[k]["alive"] += 1
            r_m = R.settle(prev["margin"], val)
            r_n = max(0, min(4, int(val // 1)))
            prev["margin"] = r_m
            weeks[k]["sum"] += r_m
            weeks[k]["weighed"] += 1
            hist["margin"].append(r_m)
            hist["none"].append(r_n)
        for mode, h in hist.items():
            d = [b - a for a, b in zip(h, h[1:]) if b != a]
            rev[mode] += sum(1 for a, b in zip(d, d[1:]) if (a > 0) != (b > 0))
    series = [{"t": w["t"], "alive": w["alive"], "mean": (w["sum"] / w["weighed"]) if w["weighed"] else None} for w in weeks]
    means = [w["mean"] for w in series if w["mean"] is not None]
    delta = [b - a for a, b in zip(means, means[1:])]
    sd = statistics.pstdev(delta) if len(delta) > 1 else 0.0
    mu = statistics.mean(delta) if delta else 0.0
    odd = []
    for k in range(1, len(series)):
        a, b = series[k - 1]["mean"], series[k]["mean"]
        if a is None or b is None or sd == 0:
            continue
        z = ((b - a) - mu) / sd
        if abs(z) >= 2.0:
            odd.append({"week_index": k, "t": series[k]["t"], "z": round(z, 2), "kind": "spike" if z > 0 else "trough",
                        "mean": round(b, 3), "alive": series[k]["alive"]})
    return {"weeks": [{"t": w["t"], "alive": w["alive"], "mean": None if w["mean"] is None else round(w["mean"], 3)} for w in series],
            "reversals_with_margin": rev["margin"], "reversals_without_margin": rev["none"], "odd_weeks": odd}


def disagreements(res, top=25):
    rows = []
    for i, r in res["claims"].items():
        cf, cv = r["v2"], r["conv"]
        if cf["rung"] is None or cv["rung"] is None:
            continue
        rows.append((abs(cf["rung"] / 4.0 - cv["rung"] / 3.0), i, r["kind"], cf["rung"], cv["rung"]))
    rows.sort(key=lambda x: (-x[0], x[1]))
    return [{"id": i, "kind": k, "conf_v2": a, "conv": b, "gap": round(g, 3)} for g, i, k, a, b in rows[:top]]


def stats(res, claims, props, frags):
    cl = list(res["claims"].values())
    n = len(cl)
    out = {"claims": n, "boxes": len(res["boxes"])}
    st_cells = collections.Counter(str(_cell(r["start"])) for r in cl)
    top = max(st_cells.values()) / n if n else 0
    weighed = [r for r in cl if r["start"]["rung"] is not None]
    wc = collections.Counter(r["start"]["rung"] for r in weighed)
    out["start"] = {"by_cell": dict(sorted(st_cells.items())), "top_share_of_all": round(top, 4),
                    "top_share_of_weighed": round(max(wc.values()) / len(weighed), 4) if weighed else None,
                    "weighed": len(weighed), "kill_line_one_rung_over": KILL_ONE_RUNG,
                    "one_rung_kill_tripped": (max(wc.values()) / len(weighed) > KILL_ONE_RUNG) if weighed else None,
                    "by_rule": dict(collections.Counter(r["start"]["rater"].split(":", 1)[1] for r in cl).most_common()),
                    "by_kind": {k: dict(sorted(collections.Counter(str(_cell(r["start"])) for r in cl if r["kind"] == k).items()))
                                for k in sorted({r["kind"] for r in cl})}}
    out["v1"] = {"by_cell": _dist(cl, "v1")}
    out["v2"] = {"by_cell": _dist(cl, "v2")}
    both = collections.Counter((str(_cell(r["v1"])), str(_cell(r["v2"]))) for r in cl)
    out["v1_vs_v2"] = {"%s|%s" % k: v for k, v in sorted(both.items())}
    wv = [r for r in cl if r["v1"]["rung"] is not None]
    out["v1_v2_same_rung_share"] = round(sum(1 for r in wv if r["v1"]["rung"] == r["v2"]["rung"]) / len(wv), 4) if wv else None
    out["moved_from_start"] = {"v1": sum(1 for r in wv if r["v1"]["rung"] != r["start"]["rung"]),
                               "v2": sum(1 for r in wv if r["v2"]["rung"] != r["start"]["rung"]), "weighed": len(wv)}
    out["conviction"] = {"by_cell": _dist(cl, "conv"),
                         "by_kind": {k: dict(sorted(collections.Counter(str(_cell(r["conv"])) for r in cl if r["kind"] == k).items()))
                                     for k in sorted({r["kind"] for r in cl}) if any(isinstance(r["conv"]["rung"], int) or r["conv"]["state"] == "released" for r in cl if r["kind"] == k)}}
    out["cross_claims_v1"] = cross([(r["v1"]["rung"], r["conv"]["rung"]) for r in cl])
    out["cross_claims_v2"] = cross([(r["v2"]["rung"], r["conv"]["rung"]) for r in cl])
    bx = list(res["boxes"].values())
    out["boxes_by_rule"] = dict(collections.Counter(b["rule"] for b in bx).most_common())
    sizes = sorted(len(b["members"]) for b in bx)
    out["box_sizes"] = {"min": sizes[0] if sizes else 0, "median": sizes[len(sizes) // 2] if sizes else 0,
                        "max": sizes[-1] if sizes else 0, "over_100": sum(1 for s in sizes if s > 100)}
    out["claims_in_a_box"] = len({m for b in bx for m in b["members"]})
    out["box_conf"] = _dist(bx, "conf")
    out["box_conv"] = _dist(bx, "conv")
    out["cross_boxes"] = cross([(b["conf"]["rung"], b["conv"]["rung"]) for b in bx])
    circ = [res["ev"][i]["circular_n"] for i in res["claims"]]
    out["circular"] = {"claims_with_circular_support": sum(1 for x in circ if x), "links_left_out": sum(circ)}
    ev = res["ev"]
    out["chain_links"] = sum(1 for e in ev.values() for x in e["ev"] if x.get("chain"))
    out["evidence"] = {"claims_with_any": sum(1 for e in ev.values() if e["ev"]), "claims_without": sum(1 for e in ev.values() if not e["ev"]),
                       "links_total": sum(len(e["ev"]) for e in ev.values())}
    out["replay_v2"] = replay(res, claims)
    out["disagreements"] = disagreements(res)
    return out


def _grid(g, rows, cols):
    head = "| " + " | ".join(["conf \\ conv"] + cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
    return head + "\n".join("| %s | %s |" % (rows[i], " | ".join(str(x) for x in g["grid"][i])) for i in range(len(rows))) + "\n"


def markdown_tables(s):
    parts = []
    conf = ["0 %s" % w for w in CONFIDENCE]
    conv = ["%d %s" % (i, w) for i, w in enumerate(CONVICTION)]
    parts.append("### Confidence (v2) against conviction, claims with both (n=%d)\n\n%s\nEmpty cells (conf rung, conv rung): %s\n" % (
        s["cross_claims_v2"]["n"], _grid(s["cross_claims_v2"], ["%d" % i for i in range(5)], ["%d" % i for i in range(4)]),
        s["cross_claims_v2"]["holes"]))
    parts.append("### Confidence (v1) against conviction (n=%d)\n\n%s" % (s["cross_claims_v1"]["n"],
                                                                         _grid(s["cross_claims_v1"], ["%d" % i for i in range(5)], ["%d" % i for i in range(4)])))
    parts.append("### Boxes: confidence against conviction (n=%d)\n\n%s\nEmpty cells: %s\n" % (
        s["cross_boxes"]["n"], _grid(s["cross_boxes"], ["%d" % i for i in range(5)], ["%d" % i for i in range(4)]), s["cross_boxes"]["holes"]))
    return "\n".join(parts)
