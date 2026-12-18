"""DuX1 alias reading pass, step 1: dump every factory spelling for a reader (lab only, read-only on the source).

Reads the stream records in docs/lab/dux1_streams_data (never writes there) and writes two tab-separated lists:

  spellings.tsv           one row per FACTORY record: id, kind, the hops and streams that name it, every spelling,
                          the file:line strings of its hops, the code symbols in its name, the prompt ids in its hop
                          text, the census file hint, and the record the symbol rule already says it may be
  changes_unresolved.tsv  one row per CHANGE record with no CHANGES link: id, src, factory text, files, change text

Text is written whole (tabs and newlines inside a field become one space, nothing is cut).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import journal as J              # noqa: E402
import native_streams as N       # noqa: E402

SRC = N.OUT
OUT = os.path.join(N.REPO, "docs", "lab", "dux1_alias_data")


def flat(x):
    return " ".join(str(x).split())


def collect(folder=SRC):
    """-> (factory rows, unresolved change rows), both lists of dicts, from the current view of `folder`."""
    cur = J.load_view(folder).current
    rels = {}
    for r in cur.values():
        if r.get("k") == "rel":
            rels.setdefault(r["t"], []).append(r)
    hop_stream = {r["from"]: r["to"] for r in rels.get("HOP_OF/1", [])}
    hops = {}
    for r in rels.get("RUNS_AT/1", []):
        hops.setdefault(r["to"], []).append(r["from"])
    claims = {r["id"]: r for r in cur.values() if r.get("t") == "MAY_BE_SAME/1"}
    canon = {c["body"]["target"]: c["body"]["same_as"] for c in claims.values() if c.get("status") != "rejected"}
    rows = []
    for rid, r in sorted(cur.items()):
        if r.get("t") != "FACTORY/1":
            continue
        b = r["body"]
        hs = sorted(hops.get(rid, []))
        census = b.get("census") or {}
        hint = census.get("file_line") or census.get("file") or census.get("where") or ""
        rows.append({
            "id": rid, "kind": b.get("kind"), "hops": len(hs),
            "streams": sorted({hop_stream[h][7:] for h in hs if h in hop_stream}),
            "names": b.get("names") or [b.get("name")],
            "file_lines": list(dict.fromkeys(cur[h]["body"].get("file_line", "") for h in hs if h in cur)),
            "hop_kinds": sorted({str(cur[h]["body"].get("kind")) for h in hs if h in cur}),
            "symbols": list(dict.fromkeys(s for n in (b.get("names") or []) for s in N.SYMBOL.findall(n))),
            "census_hint": hint, "symbol_rule_canonical": canon.get(rid, "")})
    changed = {r["from"] for r in rels.get("CHANGES/1", [])}
    unresolved = []
    for rid, r in sorted(cur.items()):
        if r.get("t") == "CHANGE/1" and rid not in changed:
            b = r["body"]
            unresolved.append({"id": rid, "src": b.get("src"), "factory": b.get("factory"), "files": b.get("files"),
                               "change": b.get("change")})
    return rows, unresolved


def main(folder=SRC, out=OUT):
    rows, unresolved = collect(folder)
    os.makedirs(out, exist_ok=True)
    cols = ("id", "kind", "hops", "streams", "names", "file_lines", "hop_kinds", "symbols", "census_hint",
            "symbol_rule_canonical")
    with open(os.path.join(out, "spellings.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(flat(" | ".join(map(str, r[c])) if isinstance(r[c], list) else r[c]) for c in cols) + "\n")
    ccols = ("id", "src", "factory", "files", "change")
    with open(os.path.join(out, "changes_unresolved.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(ccols) + "\n")
        for r in unresolved:
            f.write("\t".join(flat(" | ".join(map(str, r[c])) if isinstance(r[c], list) else r[c]) for c in ccols) + "\n")
    names = {n for r in rows for n in r["names"] if n}
    return {"factory_records": len(rows), "on_a_stream": sum(1 for r in rows if r["hops"]),
            "distinct_spellings": len(names),
            "distinct_hop_spellings": len({n for r in rows if r["hops"] for n in r["names"] if n}),
            "symbol_rule_claims": sum(1 for r in rows if r["symbol_rule_canonical"]),
            "changes_unresolved": len(unresolved)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main(*sys.argv[1:3]))
