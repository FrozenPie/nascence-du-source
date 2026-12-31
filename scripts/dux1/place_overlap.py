"""J-5710 (D: the third record of place): overlap check for the fragment-to-tuple join. Lab only, reads only.

The third record is data/world_manifest_log.jsonl: a sample about every 5 minutes, written by the sensorium tick
and not by store_fragment. It is a separate row on a separate clock, NOT a separate sensor: its place comes from the
same room_state reader as the census. So it can catch a joined or stamped row that is wrong in time, and it cannot
catch a world whose place is itself wrong.

A joined tuple is compared only where the manifest is settled around the fragment: the sample before and the sample
after are each within MAX_GAP_S, name the same place and are not in transit. Everything else is skipped and counted.
The null is the same comparison with the places shuffled among the compared rows.

Usage: python place_overlap.py SINCE_TS OUT_JSON
"""
import bisect
import json
import random
import sys

MAX_GAP_S = 600.0


def settled_place(times, rows, t):
    """The manifest's place at time t, or None where it cannot say. times/rows are sorted by ts."""
    i = bisect.bisect_right(times, t)
    if i == 0 or i == len(times):
        return None
    a, b = rows[i - 1], rows[i]
    if t - a["ts"] > MAX_GAP_S or b["ts"] - t > MAX_GAP_S:
        return None
    if a.get("in_transit") or b.get("in_transit") or not a.get("place") or a.get("place") != b.get("place"):
        return None
    return a["place"]


def overlap(pairs, manifest, seed=5710):
    """pairs: [(fragment tuple_ts, joined tuple place)]. manifest: sample dicts with ts, place, in_transit."""
    rows = sorted((r for r in manifest if isinstance(r.get("ts"), (int, float))), key=lambda r: r["ts"])
    times = [r["ts"] for r in rows]
    seen = [(place, settled_place(times, rows, t)) for t, place in pairs]
    used = [(p, m) for p, m in seen if p and m]
    shuffled = [p for p, _ in used]
    random.Random(seed).shuffle(shuffled)
    return {"pairs": len(pairs), "compared": len(used), "skipped": len(pairs) - len(used),
            "agree": sum(p == m for p, m in used), "shuffled_agree": sum(p == m for p, (_, m) in zip(shuffled, used))}


def _lines(path):
    with open(path, "rb") as fh:
        off = 0
        for raw in fh:
            try:
                yield off, len(raw), json.loads(raw)
            except ValueError:
                pass
            off += len(raw)


def main(since, out):
    import os
    import convert as C
    import phase0b_batch2 as B2
    conn = C.open_db()
    try:
        frags = [{"fragment_id": f, "content": c} for f, c in conn.execute(
            "SELECT fragment_id, content FROM memory_fragments WHERE timestamp >= ? ORDER BY fragment_id", (since,))]
        stamps = B2.stamp_rows(conn, frags)
    finally:
        conn.close()
    located = [x for x in _lines(C.TUPLES_SRC) if x[2].get("ts", 0) >= since - 60]
    rels, info = B2.join_records(stamps, located)
    place = {"tup:%d" % off: row.get("place") for off, _, row in located}
    when = {"frag:" + s["fragment_id"]: s["tuple_ts"] for s in stamps}
    manifest = [r for _, _, r in _lines(os.path.join(C.REPO, "data", "world_manifest_log.jsonl"))]
    res = {"since": since, "join": info}
    for name, keep in (("all", lambda r: True), ("ambiguous", lambda r: r["body"]["ambiguous"])):
        res[name] = overlap([(when[r["from"]], place[r["to"]]) for r in rels if keep(r)], manifest)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res))


if __name__ == "__main__":
    main(float(sys.argv[1]), sys.argv[2])
