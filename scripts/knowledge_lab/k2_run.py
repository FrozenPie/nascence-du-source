"""K2 compute: starting levels, two confidence versions, conviction and boxes for a set of claims and K1 proposals.

    python -m scripts.knowledge_lab.k2_run --data C:/Nascence/data --out <folder outside data> --stats <file>

Reads the stores read-only (through the K1 readers and join rules), writes JSONL readings under --out and a counts file.
No model call; nothing under core/ or nodes/ is imported; nothing is written under the data folder.
"""
import argparse
import collections
import hashlib
import json
import os
import sys
import time

from . import k2_boxes, k2_events, k2_rules as R, mirror, rules
from .stores import Stores


def collect(data_dir):
    """The K1 claims, proposals and memory (timestamp, origin) table, read-only."""
    st = Stores(data_dir)
    try:
        claims, dupes = mirror.all_claims(st)
        claims = [c for c in claims if rules.is_claim(c["text"])]     # D-1499
        cx = rules.Ctx(st, claims)
        props, rcounts = rules.run(cx)
        frags = dict(cx.frags)
    finally:
        st.close()
    for c in claims:
        c.pop("_row", None)
    return claims, props, frags, rcounts


def mirror_partners(claims, props):
    by_id = {c["id"]: c for c in claims}
    pairs = []
    for key in props:
        if key[0] == rules.MIRROR and key[2] == "claim" and key[1] in by_id and key[3] in by_id:
            pairs.append((key[1], key[3]))
    return by_id, pairs


def compute(claims, props, frags, now=None):
    now = float(now if now is not None else time.time())
    by_id, pairs = mirror_partners(claims, props)
    partner = {}
    for a, b in pairs:
        if by_id[a]["kind"] == "estate_node" and by_id[b]["kind"] != "estate_node":
            partner[a] = by_id[b]
        elif by_id[b]["kind"] == "estate_node" and by_id[a]["kind"] != "estate_node":
            partner[b] = by_id[a]
    ev = k2_events.build(claims, props, frags)
    marks = R.cohort_marks(claims)
    start = {c["id"]: R.start_reading(c, partner.get(c["id"]), marks) for c in claims}
    boxes = k2_boxes.make(claims, pairs)
    src_boxes = collections.defaultdict(list)
    for bid, b in boxes.items():
        if b["rule"].startswith("same_source"):
            for m in b["members"]:
                src_boxes[m].append(bid)
    neg = {c["id"]: ev[c["id"]]["neg"] for c in claims}
    fails = {}
    for cid, bl in src_boxes.items():
        seen = {m for bid in bl for m in boxes[bid]["members"]} - {cid}
        fails[cid] = sum(neg[m] for m in seen)
    out = {}
    for c in claims:
        i = c["id"]
        out[i] = {"kind": c["kind"], "start": start[i],
                  "v1": R.conf_reading(R.CONF_V1, start[i], ev[i], now),
                  "v2": R.conf_reading(R.CONF_V2, start[i], ev[i], now, fails.get(i, 0)),
                  "conv": R.conv_reading(c, now)}
    box_out = {}
    for bid, b in boxes.items():
        cf, cv = k2_boxes.readings(b, by_id, ev, start, now)
        box_out[bid] = {"rule": b["rule"], "members": b["members"], "conf": cf, "conv": cv}
    return {"now": now, "by_id": by_id, "ev": ev, "start": start, "claims": out, "boxes": box_out, "source_fails": fails}


def write_jsonl(res, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    for name, rows in (("k2_readings.jsonl", ({"id": i, **r} for i, r in sorted(res["claims"].items()))),
                       ("k2_boxes.jsonl", ({"id": i, **r} for i, r in sorted(res["boxes"].items())))):
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        paths[name] = {"bytes": os.path.getsize(p), "sha256": h}
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stats")
    ap.add_argument("--report")
    a = ap.parse_args(argv)
    data, out = os.path.abspath(a.data), os.path.abspath(a.out)
    for p in (out, os.path.abspath(a.stats) if a.stats else None, os.path.abspath(a.report) if a.report else None):
        if p and os.path.commonpath([data, p]) == data:
            sys.exit("refused: %s is under the data folder; this tool never writes there" % p)
    from . import k3_report
    t0 = time.time()
    claims, props, frags, rcounts = collect(data)
    res = compute(claims, props, frags)
    files = write_jsonl(res, out)
    stats = k3_report.stats(res, claims, props, frags)
    stats["k1_rule_counts"] = rcounts
    stats["files"] = files
    stats["seconds"] = round(time.time() - t0, 1)
    stats["built_at"] = res["now"]
    if a.stats:
        with open(a.stats, "w", encoding="utf-8", newline="\n") as f:
            json.dump(stats, f, indent=1, sort_keys=True, ensure_ascii=False)
    print(json.dumps({k: stats[k] for k in ("claims", "boxes", "seconds")}))
    return res, stats


if __name__ == "__main__":
    main()
