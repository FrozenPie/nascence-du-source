"""DuX1 cat tuple lab: run the label join over the live sources (read-only) and write the lab output.

  python scripts/dux1/cat_tuple_run.py [cache.json]

Writes docs/lab/dux1_cat_tuple_data/summary.json, brackets.tsv and hand_sample.tsv (the rows drawn for the hand
check: a fixed stride over the proposals, no model). If the pre-set bar is met it also writes the observer-only
volume through cat_tuple_volumes; if not, it writes none. An optional cache path (outside data/) keeps the extract
so a second run does not stream the 291 MB tuple file again.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cat_tuple_join as TJ          # noqa: E402
import cat_tuple_sources as TS       # noqa: E402

OUT = os.path.join(TS.CS.REPO, "docs", "lab", "dux1_cat_tuple_data")
SAMPLE_PER_CAT = 20


def stride(rows, n):
    """n rows at an even stride (deterministic, spread over the whole period)."""
    if len(rows) <= n:
        return list(rows)
    step = len(rows) / float(n)
    return [rows[int(i * step)] for i in range(n)]


def tsv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(header) + "\n")
        for r in rows:
            f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")


def main(cache=None, out=OUT):
    if cache and os.path.exists(cache):
        src = TS.load(cache)
    else:
        src = TS.extract()
        if cache:
            TS.save(src, cache)
    idx = TJ.Index(src)
    rows = TJ.assign(src, idx)
    unsaid = [r for r in rows if r["said"] is None]
    left_out = [r for r in rows if r["said"] != "grey"]
    tal, tal_left = TJ.tally(unsaid), TJ.tally(left_out)
    current, members = TS.cat_lab_records()
    brows, bcounts = TJ.check_brackets(current, members, idx)
    cross = TJ.cross_attachment(current, idx)
    agree = sum(1 for r in rows if r["source"] == "census" and r.get("tuple_cat_at") is not None)
    summary = {
        "rule": TJ.RULE, "referent_rows": len(rows),
        "said": {str(k): sum(1 for r in rows if r["said"] == k) for k in ("grey", "tom", None)},
        "unassigned_no_cat_said": tal, "left_out_of_cat_lab": tal_left,
        "by_source": {s: TJ.tally([r for r in unsaid if r["source"] == s])["counts"]
                      for s in sorted({r["source"] for r in unsaid})},
        "place_from": {str(k): sum(1 for r in unsaid if r["place_from"] == k) for k in ("record", "tuple", None)},
        "said_check": TJ.said_check(rows), "verdict": TJ.verdict(tal), "verdict_left_out": TJ.verdict(tal_left),
        "brackets": bcounts, "cross_attachment": {k: (v if not isinstance(v, list) or k in ("ember", "entities")
                                                     else len(v)) for k, v in cross.items()},
        "census_rows_with_tuple_label": agree, "tuples_read": len(src["tuples"]),
        "second_cat": {"state": src["tom_state"], "ledger": src["tom_ledger"], "visits": len(src["tom_visits"])},
        "grey": src["grey_state"], "skipped": src["skipped"]}
    os.makedirs(out, exist_ok=True)
    tsv(os.path.join(out, "brackets.tsv"), ("bracket", "start_utc", "end_utc", "members", "places", "why"),
        [(b["bracket"], TJ.time.strftime("%Y-%m-%dT%H:%M:%SZ", TJ.time.gmtime(b["start"])),
          TJ.time.strftime("%Y-%m-%dT%H:%M:%SZ", TJ.time.gmtime(b["end"])), b["members"], ",".join(b["places"]),
          json.dumps(b["why"], sort_keys=True)) for b in brows if not b["ok"]])
    sample = stride([r for r in unsaid if r["cat"] == TJ.GREY], SAMPLE_PER_CAT) + \
        stride([r for r in unsaid if r["cat"] == TJ.TOM], SAMPLE_PER_CAT)
    tsv(os.path.join(out, "hand_sample.tsv"),
        ("line", "ts_utc", "source", "place", "place_from", "proposed", "grey_at", "tom_why", "text"),
        [(r["line"], TJ.time.strftime("%Y-%m-%dT%H:%M:%SZ", TJ.time.gmtime(r["ts"])), r["source"], r["place"],
          r["place_from"], r["cat"], r["grey_at"], ",".join(r["tom"]), r["text"]) for r in sample])
    if summary["verdict"]["met"]:
        import cat_tuple_volumes as TV
        summary["volume"] = TV.main(unsaid, src, out)
    else:
        summary["volume"] = "not written: the bar was not met"
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False, sort_keys=True)
    return summary


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    s = main(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps({k: s[k] for k in ("referent_rows", "said", "unassigned_no_cat_said", "left_out_of_cat_lab",
                                        "by_source", "place_from", "said_check", "verdict", "verdict_left_out",
                                        "brackets", "cross_attachment", "tuples_read", "volume")},
                     indent=1, ensure_ascii=False))
