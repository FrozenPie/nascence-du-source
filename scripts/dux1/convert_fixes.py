"""DuX1 converter fixes 1 to 3 (founder rulings D-1126, D-1127, D-1128, 2026-11-30; lab only, nothing in Du reads this).

Fix 1  memory_links      -> `link_records`: one relation per row, its own family, direction/type/weight/created kept,
                            provenance stated as "none recorded" (the table has no provenance column).
Fix 2  part_of backfill   -> `part_of_rule_records`: scene text '[Dream <id>, scene n/m]' gives the dream id (rule:prefix);
                            scenes with no prefix take the dream_log row whose narrative text equals theirs exactly
                            (rule:text) and the id that row was minted. Candidates, lab-visible, never merged into the
                            source's own part_of rows.
Fix 3  dream_log.jsonl    -> `dream_records`: one DREAM block per row, the row kept whole. A row with no dream_id is
                            minted `dream:legacy_<ts>` from its own ts (`_<line>` added on a ts collision).
`memory_records(..., skip_stub_ids=...)` in convert.py leaves out the id-only dream stub for an id that now has a block.
Types are registered by `register()` and removed by `unregister()` so a process that only runs the Phase 0 tests does not
see them. Sources are read-only. No core import.
"""
import hashlib
import json
import os
import re

import convert as C
import journal as J

DREAM_LOG_SRC = os.path.join(C.REPO, "data", "dream_log.jsonl")
DREAM_LOG_STORE = "data/dream_log.jsonl"
NEW_TYPES = ("DISTILLED_FROM", "DUPLICATE_OF", "RELATES_TO", "DREAM")
# The converter's reading, not a ruling: distilled_from and relates_to are Du's own memory structure; duplicate_of is the
# 2026-10-16 dedup script's housekeeping mark, kept lab-only like `resolves`.
LINK_DU_TYPES = {"distilled_from", "relates_to"}
PREFIX = re.compile(r"^\[Dream (\S+?), scene (\d+)/(\d+)\]")


def register():
    for n in NEW_TYPES:
        J.register_type(n, 1)


def unregister():
    for n in NEW_TYPES:
        J.TYPES.pop(n, None)


def norm(s):
    return " ".join((s or "").split())


# ---------------------------------------------------------------- fix 1: memory_links
def select_links(conn, ids=None):
    """Rows of memory_links as dicts. With `ids` (a fixed fragment set): rows with both ends in the set; without: all."""
    cols = ("parent_id", "child_id", "link_type", "weight", "created")
    if ids is None:
        return [dict(zip(cols, r)) for r in conn.execute("SELECT %s FROM memory_links ORDER BY parent_id, child_id, link_type" % ",".join(cols))]
    have = set(ids)
    out = []
    for i in range(0, len(have), 400):
        part = list(have)[i:i + 400]
        for r in conn.execute("SELECT %s FROM memory_links WHERE parent_id IN (%s)" % (",".join(cols), ",".join("?" * len(part))), part):
            d = dict(zip(cols, r))
            if d["child_id"] in have:
                out.append(d)
    return sorted(out, key=lambda d: (d["parent_id"], d["child_id"], d["link_type"]))


def link_id(row):
    return "link:%s:%s:%s" % (row["parent_id"], row["child_id"], row["link_type"])


def link_records(links, have, hidden=frozenset()):
    """memory_links rows -> (records, issues). `have`: fragment ids that are converted blocks; an endpoint outside it
    becomes an EXTERNAL stub (lab) so no relation dangles and none is dropped. `hidden`: converted fragment ids Du may not read."""
    recs, issues, stubs = [], [], {}
    for r in links:
        ends = (("frag:" + r["parent_id"], r["parent_id"]), ("frag:" + r["child_id"], r["child_id"]))
        stubbed = False
        for rid, fid in ends:
            if fid not in have:
                stubs[rid] = fid
                stubbed = True
        lab = stubbed or any(fid in hidden for _, fid in ends) or r["link_type"] not in LINK_DU_TYPES
        t = r["link_type"].upper() + "/1"
        rec = {"k": "rel", "id": link_id(r), "t": t, "by": "instrument", "via": C.VIA,
               "visibility": "lab" if lab else "du", "origin": "imported", "tier": "asserted",
               "from": ends[0][0], "to": ends[1][0], "times": {"recorded": r["created"]},
               "src": {"store": C.DB_STORE, "table": "memory_links", "pk": [r["parent_id"], r["child_id"], r["link_type"]]},
               "evidence": "memory_links has no provenance column: none recorded", "body": dict(r)}
        if J.split_type(t)[1] not in J.TYPES.get(t.split("/")[0], ()):
            rec["status"] = "candidate"
            rec["visibility"] = "lab"
            issues.append({"what": "link type not in registry, written as candidate", "type": r["link_type"]})
        recs.append(rec)
    stub_recs = [{"k": "block", "id": rid, "t": "EXTERNAL/1", "by": "script", "via": C.VIA, "visibility": "lab",
                  "status": "stub", "origin": "imported",
                  "src": {"store": C.DB_STORE, "table": "memory_links", "note": "named by a link; fragment row absent"},
                  "body": {"kind": "fragment", "source_id": stubs[rid]}} for rid in sorted(stubs)]
    recs = stub_recs + recs
    if stubs:
        issues.append({"what": "link endpoint has no fragment row, stubbed", "n": len(stubs)})
    return recs, issues


def links_to_json(view):
    out = {}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("store") == C.DB_STORE and src.get("table") == "memory_links" and view.kind.get(rec["id"]) == "rel":
            out[tuple(src["pk"])] = dict(rec["body"])
    return out


# ---------------------------------------------------------------- fix 3: dream_log
def read_dream_log(path=DREAM_LOG_SRC):
    """-> [(lineno, row)] for every non-empty line, plus the count of unparsable lines. Read-only."""
    rows, bad = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict):
                rows.append((n, row))
            else:
                bad += 1
    return rows, bad


def _ts_text(v):
    return repr(v) if isinstance(v, float) else str(v)


def dream_records(rows):
    """[(lineno, row)] -> (records, info). info: {"ids": {block id: lineno}, "minted": [ids], "issues": [...]}."""
    recs, ids, minted, issues = [], {}, [], []
    for n, row in rows:
        did = row.get("dream_id")
        note = None
        if did:
            bid = "dream:%s" % did
            if bid in ids:                        # the source id repeats: keep both rows, the later one gets the line
                issues.append({"what": "dream_id repeats", "id": bid, "line": n})
                bid = "%s~L%d" % (bid, n)
        else:
            bid = "dream:legacy_%s" % _ts_text(row.get("ts"))
            if bid in ids:
                issues.append({"what": "minted dream id collides, line added", "id": bid, "line": n})
                bid = "%s_L%d" % (bid, n)
            minted.append(bid)
            note = "id minted from the row's own ts: the dream_log row has no dream_id (D-1128)"
        ids[bid] = n
        try:
            exp = float(row.get("ts"))
        except (TypeError, ValueError):
            exp = None
            issues.append({"what": "row has no numeric ts", "line": n})
        rec = {"k": "block", "id": bid, "t": "DREAM/1", "by": "du", "via": C.VIA, "visibility": "du", "origin": "imported",
               "src": {"store": DREAM_LOG_STORE, "table": "dream_log", "pk": n}, "body": row}
        if exp is not None:
            rec["times"] = {"experienced": exp}
        if note:
            rec["note"] = note
        recs.append(rec)
    return recs, {"ids": ids, "minted": minted, "issues": issues}


def dream_log_to_json(view):
    out = {}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("store") == DREAM_LOG_STORE and view.kind.get(rec["id"]) == "block":
            out[src["pk"]] = rec["body"]
    return out


def dream_log_fingerprint(path=DREAM_LOG_SRC):
    with open(path, "rb") as f:
        raw = f.read()
    return {"store": DREAM_LOG_STORE, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "write_mode": "appended"}


# ---------------------------------------------------------------- fix 2: part_of backfill
def legacy_text_index(rows):
    """normalised dream text -> {block ids}; built from the id-less rows' narrative, final_narrative and scene narratives."""
    idx = {}
    for n, row in rows:
        if row.get("dream_id"):
            continue
        texts = [row.get("narrative"), row.get("final_narrative")]
        sd = row.get("scenes_detail")
        if isinstance(sd, list):
            texts += [s.get("narrative") for s in sd if isinstance(s, dict)]
        for t in texts:
            if t:
                idx.setdefault(norm(t), set()).add(n)
    return idx


def part_of_rule_records(scenes, have_part_of, dream_block_ids, ids_by_line, text_index, snapshot):
    """scenes: [(fragment_id, content)] of origin 'dream'. have_part_of: {fragment_id: dream id the source edge names}.
    dream_block_ids: set of 'dream:<id>' blocks that exist. ids_by_line: {lineno: block id}. -> (records, info)."""
    recs, info = [], {"prefix": 0, "text": 0, "conflict": [], "no_block": [], "no_text_match": 0, "ambiguous": 0, "already_edged": 0}
    for fid, content in scenes:
        m = PREFIX.match(content or "")
        src_dream = have_part_of.get(fid)
        if m:
            did = m.group(1)
            if src_dream is not None:
                if src_dream == did:
                    info["already_edged"] += 1
                else:
                    info["conflict"].append((fid, did, src_dream))
                continue
            to = "dream:" + did
            if to not in dream_block_ids:
                info["no_block"].append((fid, did))
                continue
            rule = {"name": "dream_scene_prefix", "version": 1,
                    "params": {"pattern": PREFIX.pattern, "scene": int(m.group(2)), "of": int(m.group(3))}, "snapshot": snapshot}
            ev, origin, kind = "rule:prefix: text starts '[Dream %s, scene %s/%s]'" % (did, m.group(2), m.group(3)), "rule:prefix", "prefix"
        else:
            if src_dream is not None:
                info["already_edged"] += 1
                continue
            lines = text_index.get(norm(content))
            if not lines:
                info["no_text_match"] += 1
                continue
            blocks = {ids_by_line[n] for n in lines if n in ids_by_line}
            if len(blocks) != 1:
                info["ambiguous"] += 1
                continue
            to = next(iter(blocks))
            rule = {"name": "dream_scene_exact_text", "version": 1, "params": {"match": "whitespace-normalised equality"}, "snapshot": snapshot}
            ev, origin, kind = "rule:text: scene text equals one dream_log row exactly; that row has no dream_id, id minted", "rule:text", "text"
        info[kind] += 1
        recs.append({"k": "rel", "id": "rule:part_of:%s:%s" % (kind, fid), "t": "PART_OF/1", "by": "script", "via": C.VIA,
                     "visibility": "lab", "status": "candidate", "origin": "inferred", "tier": "asserted",
                     "from": "frag:" + fid, "to": to, "rule": rule, "evidence": ev,
                     "body": {"edge_type": "part_of", "src_kind": "fragment", "src_id": fid, "dst_kind": "dream",
                              "dst_id": to[len("dream:"):], "origin": origin}})
    return recs, info
