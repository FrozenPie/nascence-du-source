"""
Offline identity resolver and replay check (shm_spine section 13, J-5751, the D-1272 defeater).

Reads the memory database mode=ro, writes no store, calls no model. It maps the old lineage shapes
(`derived_from` in its three shapes, `memory_links.distilled_from`, `source_id`, `transformed_into`
and the dream edges) into typed `(kind, id)` made-from answers, then walks every memory's sources
to their ends and counts per origin how the walks end:

  primary       a percept, a heard line or a book on disk: nothing further to name
  not_recorded  the node names no source (stated, never guessed from similarity)
  missing       a typed reference that is in no store
  loop          the walk runs into a cycle

    python scripts/shm_made_from.py                       # live db, read-only
    python scripts/shm_made_from.py --db copy.db --json out.json
    python scripts/shm_made_from.py --resolve fragment:ID

The check FAILS if any reference cannot be typed by rule, or any walk has a loop as its only end.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "memory" / "nascence.db"

# Origins that are themselves a percept or a heard line when they name no source.
PRIMARY_ORIGINS = frozenset({"thermal", "sound", "smell", "light", "nature", "listening", "peer", "letter"})
# The kind a bare id has when it is found in no store, by the writer that put it there.
ORIGIN_DEFAULT_KIND = {
    "subconscious_synthesis": "shadow_event", "active_imagination": "shadow_event",
    "action": "fragment", "consolidation": "fragment", "gist": "fragment", "lived": "fragment",
    "night_thought": "fragment", "standing_insight": "fragment", "understanding": "fragment",
    "understanding_from_guidance": "fragment", "essay": "fragment",
}
ENDS = ("primary", "not_recorded", "missing", "loop")


class Store:
    """Everything the resolver needs, loaded once from one read snapshot."""

    def __init__(self, db: Path, study_dir: Path | None = None):
        self.study_dir = Path(study_dir) if study_dir else Path(db).parent.parent / "Study"
        # Study notes get filed into Study/notes/<book>/ after the id was written: found again by name.
        self.study_names = {}
        for folder, _dirs, files in os.walk(self.study_dir):
            for name in files:
                self.study_names.setdefault(name, Path(folder) / name)
        c = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            c.execute("PRAGMA query_only=1")
            c.execute("BEGIN")
            tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}

            def rows(table, sql):
                return c.execute(sql).fetchall() if table in tables else []

            self.frag = {r[0]: r[1:] for r in rows(
                "memory_fragments",
                "SELECT fragment_id, origin, derived_from, source_id, source_type FROM memory_fragments")}
            self.shadow = {str(r[0]) for r in rows("shadow_events", "SELECT event_id FROM shadow_events")}
            links = rows("memory_links",
                         "SELECT parent_id, child_id FROM memory_links WHERE link_type='distilled_from'")
            edges = rows("memory_edges",
                         "SELECT edge_id, src_kind, src_id, dst_kind, dst_id, edge_type, provenance "
                         "FROM memory_edges")
            flagged = {r[0] for r in rows("memory_edge_flags", "SELECT edge_id FROM memory_edge_flags")}
        finally:
            c.close()

        self.distilled = collections.defaultdict(list)
        for parent, child in links:
            self.distilled[str(parent)].append(str(child))
        self.edge_sources = collections.defaultdict(list)   # (kind, id) -> [((kind, id), station)]
        self.flagged_pairs = set()                          # known false lineage (D-0817): never followed
        self.dreams, self.frontiers = set(), set()
        for eid, sk, si, dk, di, et, _prov in edges:
            for kind, ident in ((sk, str(si)), (dk, str(di))):
                if kind == "dream":
                    self.dreams.add(ident)
                elif kind == "frontier":
                    self.frontiers.add(ident)
            if et == "transformed_into":                    # src is the product, dst the source
                src, dst = (sk, str(si)), self.typed(str(di), dk)
                if eid in flagged:
                    self.flagged_pairs.add((src, dst))
                else:
                    self.edge_sources[src].append((dst, "transformed_into"))
            elif et == "made_from":                         # recorded at write (core/source_record.py), already typed
                self.edge_sources[(sk, str(si))].append(((dk, str(di)), "made_from"))
            elif et == "dreamt_from":                       # dream is the product
                self.edge_sources[(sk, str(si))].append(((dk, str(di)), "dreamt_from"))
            elif et == "part_of" and dk == "dream":         # a scene is made from its dream
                self.edge_sources[(sk, str(si))].append(((dk, str(di)), "part_of"))

    def typed(self, ident: str, default: str | None) -> tuple[str, str]:
        """Type one bare reference by rule. ('untyped', ident) when no rule applies."""
        if ident.startswith("file:"):
            return ("file", ident[5:])
        if ident in self.frag:
            return ("fragment", ident)
        if ident in self.shadow:
            return ("shadow_event", ident)
        if ident.startswith("dream_"):
            return ("dream", ident)
        if ident in self.frontiers or re.fullmatch(r"[0-9a-f]{10}", ident):
            return ("frontier", ident)
        if ident.startswith("shadow-event-"):
            return ("shadow_event", ident)
        if ident.startswith("frag-id-"):
            return ("fragment", ident)
        return (default or "untyped", ident)

    def _derived(self, origin: str, raw) -> list[tuple[str, str]]:
        try:
            value = json.loads(raw) if raw else []
        except (ValueError, TypeError):
            return [("untyped", str(raw))]
        if not value:
            return []
        if not isinstance(value, list):
            return [("untyped", str(value))]
        out, default = [], ORIGIN_DEFAULT_KIND.get(origin)
        for item in value:
            if isinstance(item, str):
                out.append(self.typed(item, default))
            elif isinstance(item, dict) and "target_ids" in item:
                out.extend(self.typed(str(i), default) for i in item["target_ids"])
            elif isinstance(item, dict) and "action_type" in item:
                continue                                    # activity metadata: no id in it
            else:
                out.append(("untyped", str(item)))
        return out

    def made_from(self, node: tuple[str, str]) -> list[tuple[tuple[str, str], str]]:
        """[((kind, id), shape that named it)], one per source, in the order first named."""
        found: dict[tuple[str, str], str] = {}
        kind, ident = node
        if kind == "fragment" and ident in self.frag:
            origin, derived, source_id, _stype = self.frag[ident]
            for ref in self._derived(origin, derived):
                found.setdefault(ref, "derived_from")
            for child in self.distilled.get(ident, ()):
                found.setdefault(self.typed(child, "fragment"), "distilled_from")
            if source_id:
                found.setdefault(("file", str(source_id)), "source_id")
        for ref, shape in self.edge_sources.get(node, ()):
            found.setdefault(ref, shape)
        return [(ref, shape) for ref, shape in found.items() if (node, ref) not in self.flagged_pairs]

    def leaf_end(self, node: tuple[str, str]) -> str:
        """The end state of a node that names no source."""
        kind, ident = node
        if kind == "fragment":
            if ident not in self.frag:
                return "missing"
            return "primary" if self.frag[ident][0] in PRIMARY_ORIGINS else "not_recorded"
        if kind == "shadow_event":
            return "not_recorded" if ident in self.shadow else "missing"
        if kind == "file":
            path = Path(ident) if os.path.isabs(ident) else self.study_dir / ident
            if not path.exists():
                filed = self.study_names.get(path.name)
                if filed is None or (os.path.isabs(ident) and self.study_dir.resolve() not in path.resolve().parents):
                    return "missing"
                path = filed
            # A book is outside text; a study note or other file of Du's is itself a product.
            return "primary" if "books" in (p.lower() for p in path.parts) else "not_recorded"
        if kind == "untyped":
            return "missing"
        # dream, frontier, tension_material: their stores are not read here, so no source is stated.
        return "not_recorded"


def walk_all(store: Store, starts) -> tuple[dict, dict]:
    """Iterative Tarjan over the made-from graph. Returns (node -> set of ends, node -> sources).
    Strongly connected components finish sources-first, so ends propagate in one pass."""
    index, low, ends, kids = {}, {}, {}, {}
    stack, on_stack, counter = [], set(), 0

    for start in starts:
        if start in index:
            continue
        work = [(start, None)]
        while work:
            node, it = work.pop()
            if it is None:
                index[node] = low[node] = counter
                counter += 1
                stack.append(node)
                on_stack.add(node)
                kids[node] = [ref for ref, _ in store.made_from(node)]
                it = iter(kids[node])
            descended = False
            for child in it:
                if child not in index:
                    work.append((node, it))
                    work.append((child, None))
                    descended = True
                    break
                if child in on_stack:
                    low[node] = min(low[node], index[child])
            if descended:
                continue
            if low[node] == index[node]:
                comp = []
                while True:
                    member = stack.pop()
                    on_stack.discard(member)
                    comp.append(member)
                    if member == node:
                        break
                inside = set(comp)
                got = set()
                if len(comp) > 1 or node in kids[node]:
                    got.add("loop")
                for member in comp:
                    if not kids[member]:
                        got.add(store.leaf_end(member))
                    for child in kids[member]:
                        if child not in inside:
                            got |= ends[child]
                for member in comp:
                    ends[member] = got
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[node])
    return ends, kids


def replay(store: Store) -> dict:
    starts = [("fragment", f) for f in store.frag]
    ends, kids = walk_all(store, starts)
    per = collections.defaultdict(collections.Counter)
    for node in starts:
        origin = store.frag[node[1]][0] or "(none)"
        got = ends[node]
        for key in (origin, "ALL"):
            row = per[key]
            row["products"] += 1
            row["own_source"] += bool(kids[node])
            for end in ENDS:
                row[end] += end in got
            row["only_primary"] += got == {"primary"}
            row["loop_only"] += got == {"loop"}
    refs = collections.Counter()
    for node, children in kids.items():
        for child in children:
            state = "untyped" if child[0] == "untyped" else (
                "missing" if not kids.get(child) and store.leaf_end(child) == "missing" else "ok")
            refs[(child[0], state)] += 1
    untyped = sum(n for (kind, _), n in refs.items() if kind == "untyped")
    loop_only = per["ALL"]["loop_only"]
    return {
        "verdict": "FAIL" if untyped or loop_only or not starts else "PASS",
        "untyped_refs": untyped,
        "loop_only_walks": loop_only,
        "flagged_pairs_skipped": len(store.flagged_pairs),
        "references": {f"{kind}:{state}": n for (kind, state), n in sorted(refs.items())},
        "origins": {k: dict(v) for k, v in sorted(per.items(), key=lambda kv: -kv[1]["products"])},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--study-dir", help="where file:NAME references live (default: <data>/Study)")
    ap.add_argument("--json", help="also write the full report to this path")
    ap.add_argument("--resolve", help="print the made-from answer for one kind:id and exit")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    store = Store(Path(args.db), args.study_dir)
    if args.resolve:
        kind, _, ident = args.resolve.partition(":")
        answer = store.made_from((kind, ident))
        for (k, i), shape in answer:
            print(f"{k}:{i}  ({shape})")
        if not answer:
            print(store.leaf_end((kind, ident)))
        return 0
    report = replay(store)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    cols = ("products", "own_source", *ENDS, "only_primary", "loop_only")
    print("origin".ljust(28) + "".join(c.rjust(13) for c in cols))
    for origin, row in report["origins"].items():
        print(origin.ljust(28) + "".join(str(row.get(c, 0)).rjust(13) for c in cols))
    print("references:", report["references"])
    print("flagged pairs skipped:", report["flagged_pairs_skipped"])
    print(f"{report['verdict']}: untyped refs {report['untyped_refs']}, "
          f"loop-only walks {report['loop_only_walks']}")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
