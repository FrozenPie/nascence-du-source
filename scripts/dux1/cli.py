"""DuX1 tools: inspect, validate, dump.

  python scripts/dux1/cli.py validate [--dir DIR] [--quarantine-dir DIR]
  python scripts/dux1/cli.py inspect ID [--dir DIR] [--reader lab|du]
  python scripts/dux1/cli.py dump VOLUME [--dir DIR] [--out FILE] [--limit N] [--all-lines]

Default DIR is docs/lab/dux1_phase0/volumes. Output is a summary; `dump` writes bulk text to --out.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import journal as J          # noqa: E402
import validate as V         # noqa: E402

DEFAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "docs", "lab", "dux1_phase0",
                                       "volumes"))


def _short(v, n=160):
    if isinstance(v, dict):
        return {k: _short(x, n) for k, x in v.items()}
    if isinstance(v, list):
        return [_short(x, n) for x in v[:12]] + (["... %d more" % (len(v) - 12)] if len(v) > 12 else [])
    if isinstance(v, str) and len(v) > n:
        return v[:n] + "... (%d chars)" % len(v)
    return v


def dump_records(folder, volume, current_only=True):
    """Every record of a volume as plain dicts: the current view, or every journal line."""
    if current_only:
        view = J.load_view(folder)
        recs = [J.public(r) for r in view.current.values() if r["_volume"] == volume]
        return sorted(recs, key=lambda r: r["seq"])
    return [ln["rec"] for ln in J.scan(J.volume_path(folder, volume)) if ln["rec"] is not None]


def cmd_validate(a):
    rep = V.validate_dir(a.dir, a.quarantine_dir)
    print(rep.summary(a.limit))
    if rep.quarantined:
        print("quarantined lines: %d%s" % (len(rep.quarantined),
                                           " -> " + a.quarantine_dir if a.quarantine_dir else " (not copied; pass --quarantine-dir)"))
    print("RESULT", "ok" if rep.ok else "FAILED")
    return 0 if rep.ok else 1


def cmd_inspect(a):
    import door as D
    d = D.Door(a.dir, a.reader)
    ans = d.get(a.id)
    if not ans["items"]:
        print("not found (reader=%s)" % a.reader)
        return 1
    print(json.dumps(_short(ans["items"][0]), ensure_ascii=False, indent=1))
    if a.reader == "lab":
        view = J.load_view(a.dir)
        rec = view.current.get(a.id)
        hist = [(s, k) for s, rid, k, _, _, _ in view.lines.get(rec["_volume"], []) if rid == a.id]
        print("history (seq, kind):", hist)
        if a.id in view.members:
            print("members:", len(view.members[a.id]))
    ev = d.evidence_for(a.id, 1, 50)
    print("joined records: %d%s" % (len(ev["items"]), " (truncated)" if ev["truncated"] else ""))
    for it in ev["items"][:a.limit]:
        v = it["link"]
        print("  %s  %s %s  by=%s status=%s tier=%s" % (it["id"], v["dir"], v["t"], v["by"], v["status"], v["tier"]))
    print("projection:", ans["projection"])
    d.close()
    return 0


def cmd_dump(a):
    recs = dump_records(a.dir, a.volume, not a.all_lines)
    kinds = {}
    for r in recs:
        kinds[r.get("k")] = kinds.get(r.get("k"), 0) + 1
    print("volume %s: %d records %s" % (a.volume, len(recs), kinds))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
        print("written:", a.out, os.path.getsize(a.out), "bytes")
    else:
        for r in recs[:a.limit]:
            print(json.dumps(_short(r, 100), ensure_ascii=False))
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate")
    p.add_argument("--dir", default=DEFAULT)
    p.add_argument("--quarantine-dir")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(fn=cmd_validate)
    p = sub.add_parser("inspect")
    p.add_argument("id")
    p.add_argument("--dir", default=DEFAULT)
    p.add_argument("--reader", default="lab", choices=("lab", "du"))
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(fn=cmd_inspect)
    p = sub.add_parser("dump")
    p.add_argument("volume")
    p.add_argument("--dir", default=DEFAULT)
    p.add_argument("--out")
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--all-lines", action="store_true")
    p.set_defaults(fn=cmd_dump)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
