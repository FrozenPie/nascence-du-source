"""J-5361 / D-1178: fixed cue battery replayed against a frozen memory snapshot (component_swap_identity row 2).

  snapshot --out DIR/snap.db               copy the live DB through a read-only connection (sqlite backup)
  run      --db DIR/snap.db --out R.json   replay every cue with core.memory.store.retrieve; LOADS THE EMBEDDER
  compare  A1.json B.json [A2.json]        mean Jaccard of recalled fragment ids

`run` refuses the live DB and redirects every data/ path global of the store into the output folder.
Nothing here is shown to Du.
"""
import argparse, hashlib, json, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE_DB = Path(r"C:\Nascence\data\memory\nascence.db")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def snapshot(out, source=LIVE_DB):
    out = Path(out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite a frozen snapshot: {out}")
    src = sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True)
    dst = sqlite3.connect(out)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return sha(out)


def isolate_store(store, db, scratch):
    """Point DB_PATH at the snapshot and every other data/ path global into scratch."""
    db = Path(db).resolve()
    if db == LIVE_DB.resolve():
        raise SystemExit("refusing to replay against the live DB; take a snapshot first")
    if not db.is_file():
        raise SystemExit(f"no such snapshot: {db}")
    for name, val in list(vars(store).items()):
        if isinstance(val, Path) and "data" in val.parts:
            setattr(store, name, Path(scratch) / val.name)
    store.DB_PATH = db


def replay(retrieve, battery):
    return {c: [f.fragment_id for f in retrieve([], [], time_bias=battery["time_bias"],
                                                limit=battery["limit"], query_text=c)]
            for c in battery["cues"]}


def run(db, out, battery_path=HERE / "cue_battery.json"):
    sys.path.insert(0, str(HERE.parents[2]))
    from core.memory import store
    battery = json.loads(Path(battery_path).read_text(encoding="utf-8"))
    out = Path(out).resolve()
    scratch = out.parent / (out.stem + "_scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    isolate_store(store, db, scratch)
    before = sha(db)
    results = replay(store.retrieve, battery)
    rec = {"battery_sha": sha(battery_path), "snapshot_sha": before, "embed_model": str(getattr(store, "EMBED_MODEL", "")),
           "store_sha": sha(store.__file__), "results": results}
    out.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    empty = sum(1 for v in results.values() if not v)
    print(f"{len(results)} cues, {empty} empty -> {out}")
    return rec


def mean_jaccard(a, b):
    if set(a) != set(b):
        raise SystemExit("the two replays used different cues")
    vals = [len(set(a[c]) & set(b[c])) / len(set(a[c]) | set(b[c])) for c in a if set(a[c]) | set(b[c])]
    if not vals:
        raise SystemExit("both replays are empty: nothing to compare")
    return sum(vals) / len(vals)


def compare(a1, b, a2=None):
    """Pre-registered bar: held if J(B,A1) >= J(A1,A2) - 0.05 (0.05 is a placeholder, D-1178)."""
    recs = [r for r in (a1, b, a2) if r]
    out = {k: len({r[k] for r in recs}) == 1 for k in ("battery_sha", "store_sha", "embed_model", "snapshot_sha")}
    out = {"same_" + k: v for k, v in out.items()}
    if not (out["same_battery_sha"] and out["same_store_sha"] and out["same_embed_model"]):
        out["verdict"] = "disqualified: battery, recall code or embedding model changed between replays"
        return out
    out["j_b_a1"] = mean_jaccard(a1["results"], b["results"])
    if a2:
        out["j_a1_a2"] = mean_jaccard(a1["results"], a2["results"])
        out["verdict"] = "held" if out["j_b_a1"] >= out["j_a1_a2"] - 0.05 else "moved"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("snapshot").add_argument("--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("--db", required=True)
    r.add_argument("--out", required=True)
    sub.add_parser("compare").add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        print(snapshot(a.out))
    elif a.cmd == "run":
        run(a.db, a.out)
    else:
        if len(a.files) not in (2, 3):
            ap.error("compare takes A1 B [A2]")
        print(json.dumps(compare(*[json.loads(Path(f).read_text(encoding="utf-8")) for f in a.files]), indent=1))


if __name__ == "__main__":
    main()
