"""Phase 0 lab build: convert the real sources (read-only) into docs/lab/dux1_phase0/volumes.

  python scripts/dux1/build_phase0.py [--limit 4000] [--tuples 10000] [--out DIR]

Writes only under docs/lab/dux1_phase0 (or --out). Never writes under data/. Prints a summary.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert as C          # noqa: E402
import extras as X           # noqa: E402
import journal as J          # noqa: E402
import phase0b_batch1 as B1  # noqa: E402
import phase0b_batch2 as B2
import projection as P       # noqa: E402
import schema as S           # noqa: E402
import tuples as T           # noqa: E402
import validate as V         # noqa: E402

OUT = os.path.join(C.REPO, "docs", "lab", "dux1_phase0")
# Order matters to the current view: a record that moves between volumes must move to a later one.
VOLUMES = ("world", "memory", "links", "dynamics", "schema", "tuples", "concepts", "results")
PIN = os.path.join(OUT, "sample_pin.json")


def load_pin(limit=4000, tuples=10000):
    """The fixed sample: which fragment ids and which byte range of the tuple log are converted. Written once
    and reused, so a re-run compares the same rows and a tombstone means the source really dropped a row.
    First use takes the ids from the existing lab volumes if there are any, else from the Phase 0 selection."""
    if os.path.exists(PIN):
        with open(PIN, encoding="utf-8") as f:
            return json.load(f)
    folder = os.path.join(OUT, "volumes")
    pin = {"note": "fixed sample for the lab build; delete this file to draw a new sample"}
    if J.last_run(folder):
        view = J.load_view(folder)
        pin["fragment_ids"] = sorted(r["src"]["pk"] for r in view.by_type("EXPERIENCE"))
        samp = view.by_type("TUPLE_SAMPLE")[0]["src"]
        pin["tuples"] = {"byte_start": samp["byte_start"], "byte_end": samp["byte_end"]}
        pin["basis"] = "the rows already in the lab volumes at run " + J.last_run(folder)["run_id"]
    else:
        conn = C.open_db()
        try:
            frags, _ = C.select_memory_sample(conn, limit)
        finally:
            conn.close()
        pin["fragment_ids"] = sorted(r["fragment_id"] for r in frags)
        _, start, end = C.read_tail_lines(C.TUPLES_SRC, tuples)
        pin["tuples"] = {"byte_start": start, "byte_end": end}
        pin["basis"] = "Phase 0 selection rule (dandelion window, newest dream groups, newest fragments)"
    return pin


def save_pin(pin):
    """Write the pin when it is new or when a later tier added a byte range to it. Existing keys never change."""
    old = None
    if os.path.exists(PIN):
        with open(PIN, encoding="utf-8") as f:
            old = json.load(f)
    if old != pin:
        with open(PIN, "w", encoding="utf-8") as f:
            json.dump(pin, f, indent=0)


def no_home(view):
    """Records that have no place in the source shapes (brackets, members, spaces, derived relations)."""
    out = []
    for rid, rec in view.current.items():
        src = rec.get("src") or {}
        kind = view.kind.get(rid)
        homed = (kind == "block" and rec["t"].split("/")[0] in ("OBJECT", "OBSERVATION", "HYPOTHESIS", "EXPERIENCE")) \
            or (kind == "rel" and src.get("table") == "memory_edges")
        if not homed:
            out.append(J.public(rec))
    return out


def gather(limit, tuples, folder, pin=None):
    """Read every source once and return the desired records per volume, the source fingerprints, and the
    parsed sources themselves (for the round-trip comparison). `limit` and `tuples` only matter when no pin
    exists yet."""
    pin = pin or load_pin(limit, tuples)
    X.pin_extras(pin)
    world, wsrc = C.read_world()
    wrecs, wiss = C.world_records(world)
    conn = C.open_db()
    try:
        frags, edges = C.select_memory_fixed(conn, pin["fragment_ids"])
        stamps = B2.stamp_rows(conn, frags)
        xrecs, xsrc, xiss, xparsed, skipped = X.gather(conn, pin, {r["id"] for r in wrecs})
    finally:
        conn.close()
    mrecs, miss = C.memory_records(frags, edges)
    msrc = C.rows_fingerprint(frags, edges)
    snapshot = {"sources": {C.WORLD_STORE: wsrc["sha256"], C.DB_STORE: msrc["sha256"]}}
    lrecs, liss = C.time_word_bracket(wrecs + mrecs, "hyp:" + C.DANDELION_HYP, 600.0, "dandelion", snapshot)
    lrecs += C.sameness_records(wrecs)
    os.makedirs(folder, exist_ok=True)
    rng = (pin["tuples"]["byte_start"], pin["tuples"]["byte_end"])
    drecs, tsrc, rows = C.convert_tuples(folder, tuples, byte_range=rng)
    located, tsha, _ = T.read_rows(C.TUPLES_SRC, *rng)
    B1.register()          # CHAPTER and RIBBON get their PAYLOAD_TYPE record in the schema volume (J-5833)
    B2.register()
    srecs = S.schema_records(rows) + B2.schema_records(world)
    trecs = T.tuple_records(located)
    ttype = [r for r in srecs if r["t"] == "TUPLE_TYPE/1"][0]["body"]
    col_sizes = T.write_column_files(folder, trecs, ttype)
    mappings = {r["id"]: r["body"] for r in srecs if r["t"] == "MAPPING/1"}
    map_counts, findings = T.check_mappings(located, mappings)
    lrecs += T.finding_records(findings, mappings)
    # D-1231 (ruling A): chapter scale and exact same-text SAME_IN are part of every full conversion run
    b1recs, b1info = B1.conversion_records(frags, {r["fragment_id"] for r in frags}, trecs)
    lrecs += b1recs
    # J-4734: fragment -> census tuple relations (a composite key, ambiguity marked; D-1322 lab adoption)
    b2recs, b2info = B2.join_records(stamps, located)
    lrecs += b2recs
    desired = {"world": wrecs, "memory": mrecs, "links": lrecs, "dynamics": drecs, "schema": srecs,
               "tuples": trecs, "concepts": xrecs["concepts"], "results": xrecs["results"]}
    sources = dict({"world_substrate": wsrc, "memory_db": msrc, "geometry_tuples": tsrc}, **xsrc)
    issues = wiss + miss + liss + xiss
    parsed = {"world": world, "frags": frags, "edges": edges, "tuples": rows, "located": located,
              "column_files": col_sizes, "mapping_counts": map_counts, "mapping_findings": findings,
              "tuple_type": ttype, "skipped": skipped, "batch1": b1info, "batch2": b2info}
    parsed.update(xparsed)
    return desired, sources, issues, parsed


def round_trip(view, parsed):
    """source -> DuX1 -> json, compared with the parsed source. Returns counts and mismatches."""
    res = {}
    back = C.world_to_json(view)
    w = parsed["world"]
    res["world"] = {"objects": len(w), "observations": sum(len(o.get("observations", [])) for o in w.values()),
                    "inferences": sum(len(o.get("inferences", [])) for o in w.values()),
                    "mismatch": sum(1 for k in set(w) | set(back) if w.get(k) != back.get(k))}
    mem = C.memory_to_json(view)
    bad_f = sum(1 for r in parsed["frags"] if mem["memory_fragments"].get(r["fragment_id"]) != r)
    bad_e = sum(1 for r in parsed["edges"] if mem["memory_edges"].get(r["edge_id"]) != r)
    res["memory"] = {"fragments": len(parsed["frags"]), "edges": len(parsed["edges"]),
                     "mismatch": bad_f + bad_e + abs(len(mem["memory_fragments"]) - len(parsed["frags"]))
                     + abs(len(mem["memory_edges"]) - len(parsed["edges"]))}
    back = T.tuples_to_json(view)
    res["tuples"] = {"tuples": len(parsed["located"]),
                     "mismatch": sum(1 for off, n, row in parsed["located"] if back.get(off) != row)
                     + abs(len(back) - len(parsed["located"]))}
    back = X.concepts_to_json(view)
    bad = 0
    for table, key in X.CONCEPT_TABLES.items():
        rows = parsed["concept_tables"][table]
        bad += sum(1 for r in rows if back[table].get(r[key]) != r) + abs(len(back[table]) - len(rows))
    res["concepts"] = {"rows": {t: len(r) for t, r in parsed["concept_tables"].items()}, "mismatch": bad}
    res["chapter_scale"] = B1.conversion_round_trip(view, parsed["frags"])
    ev = parsed.get("world_events", [])
    res["world_events"] = {"rows": len(ev), "mismatch": sum(
        1 for off, row in ev if (view.current.get("pattern:world_event:%d" % off) or {}).get("body", {}).get("row") != row)}
    return res


def build(folder, limit=4000, tuples=10000, run_id=None):
    run_id = run_id or time.strftime("run-%Y%m%dT%H%M%SZ", time.gmtime())
    desired, sources, issues, parsed = gather(limit, tuples, folder)
    counts = J.run_conversion(folder, run_id, desired, sources, list(VOLUMES), owner_prefix="to_dux1/",
                              stats={"converter_issues": issues})
    view = J.load_view(folder)
    rt = round_trip(view, parsed)
    proj = P.build(folder)
    rep = V.validate_dir(folder)
    blocks = {}
    for r in desired["tuples"]:
        blocks[r["t"]] = blocks.get(r["t"], 0) + 1
    summary = {"run_id": run_id, "changes": counts, "round_trip": rt, "projection": proj,
               "tuple_volume": {"records_by_type": blocks, "column_files": parsed["column_files"],
                                "journal_bytes_if_nothing_shared": T.inline_bytes(parsed["located"])},
               "mapping_checks": parsed["mapping_counts"], "skipped": parsed["skipped"], "batch1": parsed["batch1"],
               "results_by_kind": {k: sum(1 for r in desired["results"] if r["k"] == k)
                                   for k in ("geom", "measure", "pattern")},
               "mapping_findings": {"n": len(parsed["mapping_findings"]), "first": parsed["mapping_findings"][:10]},
               "validate": {"ok": rep.ok, "records": rep.records, "errors": rep.rules()},
               "converter_issues": issues, "view_issues": len(view.issues),
               "desired": {k: len(v) for k, v in desired.items()},
               "sizes": {f: os.path.getsize(os.path.join(folder, f)) for f in sorted(os.listdir(folder))}}
    return summary, view


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=4000)
    ap.add_argument("--tuples", type=int, default=10000)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if os.path.abspath(os.path.join(C.REPO, "data")) in out:
        raise SystemExit("refusing to write under data/")
    folder = os.path.join(out, "volumes")
    if out == os.path.abspath(OUT):
        pin = load_pin(a.limit, a.tuples)
        X.pin_extras(pin)
        save_pin(pin)
    summary, view = build(folder, a.limit, a.tuples)
    os.makedirs(os.path.join(out, "export"), exist_ok=True)
    with open(os.path.join(out, "export", "no_home_records.json"), "w", encoding="utf-8") as f:
        json.dump(no_home(view), f, ensure_ascii=False, indent=0)
    with open(os.path.join(out, "build_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print("run", summary["run_id"])
    print("changes", summary["changes"])
    print("desired records per volume", summary["desired"])
    print("round trip", summary["round_trip"])
    print("projection", summary["projection"])
    print("validate ok=%s records=%s errors=%s" % (summary["validate"]["ok"], summary["validate"]["records"],
                                                   summary["validate"]["errors"]))
    print("tuple volume", summary["tuple_volume"])
    print("mapping checks", summary["mapping_checks"], "| findings", summary["mapping_findings"]["n"])
    print("converter issues", len(summary["converter_issues"]), "| view issues", summary["view_issues"])
    print("sizes", summary["sizes"])
    return 0 if summary["validate"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
