"""DuX1 Phase 0b, tier 4: the remaining record kinds, from real rows only.

  concept   symbol_centroids (one CONCEPT per symbol), symbol_tablets (its manifestations), memory_themes
            (THEME blocks carrying a scale and what they were built from). Memory database, read-only.
  geom      sound strings: the path one sound traces through the six-axis sound space, from the pinned tail of
            data/sound_strings_shadow.jsonl. The F-2017 ribbon itself was never persisted and is not built.
  measure   the eight UDMS capability trials and the geometric perturbation sweep, parsed from their documents
            at build time, each with its method, its bar or null, and its verdict, null results included.
  pattern   the world engine's own event rows (data/world_substrate_events.jsonl), with the roles the source
            names. Hidden world truth.

Everything here is visibility `lab`. Nothing is invented: a field the source does not state is not written.
"""
import glob
import hashlib
import json
import os
import re

import convert as C
import journal as J
import schema as S

VIA = "to_dux1/" + J.VERSION
STRINGS_SRC = os.path.join(C.REPO, "data", "sound_strings_shadow.jsonl")
STRINGS_STORE = "data/sound_strings_shadow.jsonl"
EVENTS_SRC = os.path.join(C.REPO, "data", "world_substrate_events.jsonl")
EVENTS_STORE = "data/world_substrate_events.jsonl"
TRIALS_DOC = "docs/completed/udms_du_capability_trials.md"
SWEEP_DOC = "docs/lab/geometric_perturbation_sweep_2026-10-31.md"
CONCEPT_TABLES = {"symbol_tablets": "tablet_id", "symbol_centroids": "symbol", "memory_themes": "theme_id"}
# the plan's verdict words are holds, null, failed, withdrawn. This is the converter's reading of the documents'
# own words; the words themselves are kept beside it.
VERDICT_READING = {"NOT HELPFUL": "null", "BAR MET": "holds", "label": "null"}


# ------------------------------------------------------------------ concepts

def read_concept_tables(conn):
    out = {}
    for table in CONCEPT_TABLES:
        cur = conn.execute("SELECT * FROM %s" % table)
        cols = [d[0] for d in cur.description]
        out[table] = [dict(zip(cols, row)) for row in cur]
    return out


def concept_records(tables):
    recs, issues = [], []
    src = lambda table, pk: {"store": C.DB_STORE, "table": table, "pk": pk}
    by_symbol = {}
    for row in sorted(tables["symbol_tablets"], key=lambda r: str(r["tablet_id"])):
        rid = "tablet:%s" % row["tablet_id"]
        rec = {"k": "block", "id": rid, "t": "TABLET/1", "by": "du", "via": VIA, "visibility": "lab",
               "origin": "imported", "src": src("symbol_tablets", row["tablet_id"]),
               "body": {k: C._enc(v) for k, v in row.items()}}
        if row.get("created") is not None:
            rec["times"] = {"recorded": row["created"]}
        recs.append(rec)
        by_symbol.setdefault(row["symbol"], []).append(rid)
    have = set()
    for row in sorted(tables["symbol_centroids"], key=lambda r: str(r["symbol"])):
        sym = row["symbol"]
        have.add(sym)
        cid = "concept:symbol:%s" % sym
        rec = {"k": "block", "id": cid, "t": "CONCEPT/1", "by": "instrument", "via": VIA, "visibility": "lab",
               "origin": "imported", "labels": [sym],
               "footprint": {"kind": "centroid", "held_in": "body.centroid",
                             "note": "one point per symbol; the table states neither the embedding model nor a "
                                     "region, so no region is written"},
               "src": src("symbol_centroids", sym), "body": {k: C._enc(v) for k, v in row.items()}}
        if row.get("updated") is not None:
            rec["times"] = {"recorded": row["updated"]}
        recs.append(rec)
        bid = "br:concept:%s" % sym
        recs.append({"k": "bracket", "id": bid, "t": "MANIFESTATIONS/1", "by": "instrument", "via": VIA,
                     "visibility": "lab", "status": "established", "origin": "imported",
                     "evidence": "symbol_tablets rows whose symbol column holds this word"})
        recs.append({"k": "member", "id": "mem:" + bid, "br": bid, "by": "instrument", "via": VIA,
                     "visibility": "lab", "add": [cid] + by_symbol.get(sym, [])})
        if row.get("sample_count") != len(by_symbol.get(sym, [])):
            issues.append({"what": "symbol_centroids.sample_count differs from the symbol_tablets rows present",
                           "symbol": sym, "sample_count": row.get("sample_count"),
                           "tablet_rows": len(by_symbol.get(sym, []))})
    for sym in sorted(set(by_symbol) - have):
        issues.append({"what": "tablets for a symbol with no centroid row", "symbol": sym,
                       "tablet_rows": len(by_symbol[sym])})
    for row in sorted(tables["memory_themes"], key=lambda r: str(r["theme_id"])):
        try:
            members = json.loads(row["member_epoch_ids"]) if row.get("member_epoch_ids") else None
        except (TypeError, ValueError):
            members = None
            issues.append({"what": "member_epoch_ids is not JSON", "theme": row["theme_id"]})
        rec = {"k": "block", "id": "theme:%s" % row["theme_id"], "t": "THEME/1", "by": "instrument", "via": VIA,
               "visibility": "lab", "origin": "imported", "scale": "theme",
               "built_from": {"kind": "epoch", "ids": members, "contract": "many_to_one",
                              "converted": False, "stated_in": "memory_themes.member_epoch_ids"},
               "src": src("memory_themes", row["theme_id"]), "body": {k: C._enc(v) for k, v in row.items()}}
        if row.get("last_updated") is not None:
            rec["times"] = {"recorded": row["last_updated"]}
        recs.append(rec)
    return recs, issues


def concepts_to_json(view):
    out = {t: {} for t in CONCEPT_TABLES}
    for rec in view.current.values():
        src = rec.get("src") or {}
        if src.get("store") == C.DB_STORE and src.get("table") in out and view.kind.get(rec["id"]) == "block":
            out[src["table"]][src["pk"]] = {k: C._dec(v) for k, v in rec["body"].items()}
    return out


def concept_fingerprint(tables):
    h = hashlib.sha256()
    for table in sorted(tables):
        for row in sorted(tables[table], key=lambda r: str(r[CONCEPT_TABLES[table]])):
            for k in sorted(row):
                v = row[k]
                h.update(k.encode("utf-8") + b"=" + (bytes(v) if isinstance(v, (bytes, memoryview))
                                                    else repr(v).encode("utf-8")) + b";")
    return {"store": C.DB_STORE, "rows": {t: len(r) for t, r in tables.items()}, "sha256": h.hexdigest(),
            "write_mode": "rows inserted and updated"}


# ------------------------------------------------------------------ geom: sound strings

def read_lines(path, start, end):
    out, off = [], start
    for line in C.read_range(path, start, end).split(b"\n")[:-1]:
        out.append((off, json.loads(line)))
        off += len(line) + 1
    return out


def sound_string_records(located, start, end, keep=5):
    """Group the pinned rows by sound key; a new path starts where elapsed_s falls. The `keep` longest paths
    become `geom` records of shape `path` in space:sound."""
    paths, open_path = [], {}
    for off, row in located:
        key, el, pt = row.get("key"), row.get("elapsed_s"), row.get("point")
        if key is None or not isinstance(el, (int, float)) or not isinstance(pt, dict):
            continue
        cur = open_path.get(key)
        if cur is None or el < cur["rows"][-1][1]["elapsed_s"]:
            cur = open_path[key] = {"key": key, "rows": []}
            paths.append(cur)
        cur["rows"].append((off, row))
    paths = sorted((p for p in paths if len(p["rows"]) >= 3), key=lambda p: (-len(p["rows"]), p["rows"][0][0]))[:keep]
    recs = []
    for p in sorted(paths, key=lambda p: p["rows"][0][0]):
        rows = p["rows"]
        first = rows[0][1]
        recs.append({"k": "geom", "id": "geom:sound_string:%s:%d" % (p["key"], rows[0][0]), "t": "SOUND_STRING/1",
                     "by": "instrument", "via": VIA, "visibility": "lab", "origin": "measured",
                     "times": {"valid_from": first["ts"], "valid_to": rows[-1][1]["ts"]},
                     "src": {"store": STRINGS_STORE, "byte_start": start, "byte_end": end,
                             "row_offsets": [o for o, _ in rows]},
                     "body": {"shape": "path", "space": "space:sound", "parameter": "elapsed_s",
                              "axes": list(S.SOUND_AXES), "sound": p["key"], "archetype": first.get("archetype"),
                              "points": [[r["elapsed_s"]] + [r["point"].get(a) for a in S.SOUND_AXES]
                                         for _, r in rows],
                              "constructed": {"how": "rows of one sound key in log order; a new path starts "
                                                     "where elapsed_s falls",
                                              "preserves": "selected dimensions: elapsed_s and the six axis "
                                                           "values of every row, exactly",
                                              "not_carried": sorted(set(first) - {"key", "elapsed_s", "point",
                                                                                  "archetype", "ts"})}}})
    return recs


# ------------------------------------------------------------------ measure: parsed from the documents

def _doc(rel):
    with open(os.path.join(C.REPO, rel), encoding="utf-8") as f:
        return f.read().split("\n")


def _measure(rid, body, src):
    return {"k": "measure", "id": rid, "t": "MEASURE/1", "by": "script", "via": VIA, "visibility": "lab",
            "status": "established", "origin": "imported", "src": src, "body": body}


def trial_records(lines=None):
    lines = lines if lines is not None else _doc(TRIALS_DOC)
    recs, issues = [], []
    start = next((i for i, l in enumerate(lines) if "pre-registered trials now have a verdict" in l), None)
    summary, verdicts = "", {}
    if start is not None:
        end = start
        while end < len(lines) and lines[end].strip():
            end += 1
        summary = " ".join(l.strip() for l in lines[start:end])
        for part in summary.split(";"):
            m = re.search(r"Trial (\d+)\s+(.*)", part.strip())
            if m:
                words = m.group(2).split(". Full per-trial")[0].strip()
                line = next((i + 1 for i in range(start, end) if "Trial %s" % m.group(1) in lines[i]), start + 1)
                verdicts[int(m.group(1))] = (words, line)
    else:
        issues.append({"what": "trial summary paragraph not found", "doc": TRIALS_DOC})
    for i, l in enumerate(lines):
        m = re.match(r"^## Trial (\d+) — (.*)$", l)
        if not m:
            continue
        n = int(m.group(1))
        j = i + 1
        bar, bar_line = [], None
        while j < len(lines) and not lines[j].startswith("## "):
            if "**Helpful =**" in lines[j]:
                bar_line = j + 1
                while j < len(lines) and lines[j].strip() and not lines[j].startswith("## "):
                    bar.append(lines[j].strip())
                    j += 1
                break
            j += 1
        words, vline = verdicts.get(n, (None, None))
        vm = re.match(r"^(NOT HELPFUL|BAR MET|DONE)\b", words or "")
        word = vm.group(1) if vm else None
        if word is None:
            issues.append({"what": "trial has no verdict word in the summary", "trial": n, "words": words})
        recs.append(_measure("measure:udms_trial:%d" % n, {
            "about": "UDMS capability trial %d" % n, "method": m.group(2).strip(),
            "bar": " ".join(bar) or None, "null": None,
            "verdict": VERDICT_READING.get(word), "verdict_word": word, "verdict_words": words,
            "numbers": [], "limitations": "the summary gives a verdict and no number; the pre-registered bar is "
                                          "quoted, the trial's own evidence section is not transcribed"},
            {"store": TRIALS_DOC, "heading_line": i + 1, "bar_line": bar_line, "verdict_line": vline}))
    return recs, issues


def _numbers(text):
    out = []
    for m in re.finditer(r"z \+?(-?[\d.]+\d)", text):
        out.append({"value": float(m.group(1)), "kind": "raw score (z against the shuffle-null)", "text": m.group(0)})
    for m in re.finditer(r"(?:standalone(?: win-rate)?|win-rate) (\d\.\d+)", text):
        out.append({"value": float(m.group(1)), "kind": "raw score (win-rate; chance is 0.5)", "text": m.group(0)})
    return out


def sweep_records(lines=None):
    lines = lines if lines is not None else _doc(SWEEP_DOC)
    recs, issues = [], []

    def find(marker):
        return next((i for i, l in enumerate(lines) if marker in l), None)
    strict, incr, plain = find("**STRICT bar"), find("**INCREMENTAL bar"), find("## PLAIN VERDICT")

    def para(i):
        out = []
        while i is not None and i < len(lines) and lines[i].strip() and not (out and lines[i].startswith("* ")):
            out.append(lines[i].strip())
            i += 1
        return " ".join(out) or None
    bar = {"strict": para(strict), "incremental": para(incr)}
    head = find("| dim | verdict |")
    if head is None or plain is None:
        return recs, [{"what": "perturbation sweep verdict table not found", "doc": SWEEP_DOC}]
    overall = next((lines[i] for i in range(plain + 1, min(plain + 6, len(lines))) if lines[i].strip()), "")
    first_sentence = overall.split("** ")[0].strip("* ")
    pct = re.search(r"(\d+\.\d)% of the time", overall)
    recs.append(_measure("measure:perturbation_sweep:overall", {
        "about": "do Du's ten experienced coordinates behave as coordinates",
        "method": "geometric perturbation sweep, bars fixed in advance", "bar": bar,
        "null": "shuffle-null of each coordinate; MiniLM text distance alone as the strict comparison",
        "verdict": "null", "verdict_word": "LABELS", "verdict_words": first_sentence,
        "numbers": [{"value": float(pct.group(1)), "kind": "raw score (percent of pairs separated by MiniLM alone)",
                     "text": pct.group(0)}] if pct else [],
        "limitations": "one pre-registered design on one pool; the document's own caveats are not transcribed"},
        {"store": SWEEP_DOC, "verdict_line": plain + 3, "bar_lines": [strict + 1, incr + 1]}))
    i = head + 2
    while i < len(lines) and lines[i].startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if len(cells) >= 3:
            dim, verdict_cell, reason = cells[0], cells[1], "|".join(cells[2:]).strip()
            word = "label" if "label" in verdict_cell else None
            if word is None:
                issues.append({"what": "sweep row without a label verdict", "dim": dim})
            recs.append(_measure("measure:perturbation_sweep:%s" % dim, {
                "about": "does `%s` behave as a coordinate" % dim, "space_axis": dim,
                "method": "geometric perturbation sweep, bars fixed in advance", "bar": bar,
                "null": "shuffle-null of the same coordinate",
                "verdict": VERDICT_READING.get(word), "verdict_word": word, "verdict_words": verdict_cell,
                "reason": reason, "numbers": _numbers(reason),
                "limitations": "numbers are read from the one-line reason by pattern; each carries its kind"},
                {"store": SWEEP_DOC, "verdict_line": i + 1}))
        i += 1
    return recs, issues


# ------------------------------------------------------------------ pattern: world event rows

def world_event_records(located, world_ids):
    recs = []
    for off, row in located:
        ev = row.get("event") or {}
        oid = row.get("object_id")
        target = "obj:%s" % oid
        roles = {"event": {"literal": ev.get("event_type")},
                 "receiver": {"id": target} if target in world_ids else {"literal": oid, "resolved": False}}
        if "state_deltas" in ev:
            roles["outcome"] = {"literal": sorted(ev["state_deltas"]) if isinstance(ev["state_deltas"], dict)
                                else ev["state_deltas"], "held_in": "body.row.event.state_deltas"}
        rec = {"k": "pattern", "id": "pattern:world_event:%d" % off, "t": "ROLE_PATTERN/1", "by": "world",
               "via": VIA, "visibility": "lab", "origin": "generated",
               "src": {"store": EVENTS_STORE, "byte_start": off},
               "body": {"roles": roles, "roles_basis": "the source's own fields object_id, event.event_type and "
                                                       "event.state_deltas; it names no source, carrier or medium",
                        "row": row}}
        if isinstance(ev.get("timestamp"), (int, float)):
            rec["times"] = {"event": ev["timestamp"]}
        recs.append(rec)
    return recs


# ------------------------------------------------------------------ one call for the build

def _first_line_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.readline()).hexdigest()


def strings_file(rng):
    """The file a pinned byte range points into. The shadow log rotates past its size cap (core/sound_string_shadow._rotate),
    so a pin made before a rotation belongs to a renamed sibling: matched by first line, else (older pins) the oldest
    rotated file long enough."""
    stem, ext = os.path.splitext(STRINGS_SRC)
    old = sorted(glob.glob(glob.escape(stem) + ".*" + ext))
    want = rng.get("first_line_sha256")
    for p in old + [STRINGS_SRC]:
        if os.path.exists(p) and os.path.getsize(p) >= rng["byte_end"] and want in (None, _first_line_sha(p)):
            return p
    return STRINGS_SRC


def pin_extras(pin):
    """Add the byte ranges this tier reads to the pin, once."""
    changed = False
    if "sound_strings" not in pin and os.path.exists(STRINGS_SRC):
        _, start, end = C.read_tail_lines(STRINGS_SRC, 4000)
        pin["sound_strings"] = {"byte_start": start, "byte_end": end, "first_line_sha256": _first_line_sha(STRINGS_SRC)}
        changed = True
    if "world_events" not in pin and os.path.exists(EVENTS_SRC):
        lines, start, end = C.read_tail_lines(EVENTS_SRC, 100000)
        pin["world_events"] = {"byte_start": start, "byte_end": end}
        changed = True
    return changed


def gather(conn, pin, world_ids):
    """Returns ({volume: records}, sources, issues, parsed, skipped)."""
    skipped = []
    tables = read_concept_tables(conn)
    crecs, issues = concept_records(tables)
    sources = {"concept_tables": concept_fingerprint(tables)}
    results = []
    parsed = {"concept_tables": tables}
    if "sound_strings" in pin:
        rng = pin["sound_strings"]
        src = strings_file(rng)
        located = read_lines(src, rng["byte_start"], rng["byte_end"])
        results += sound_string_records(located, rng["byte_start"], rng["byte_end"])
        sources["sound_strings"] = {"store": STRINGS_STORE, "rows": len(located), "write_mode": "appended",
                                    "byte_start": rng["byte_start"], "byte_end": rng["byte_end"],
                                    "sha256": hashlib.sha256(C.read_range(src, rng["byte_start"],
                                                                          rng["byte_end"])).hexdigest()}
    else:
        skipped.append("sound strings: data/sound_strings_shadow.jsonl not found")
    for name, fn, doc in (("trials", trial_records, TRIALS_DOC), ("sweep", sweep_records, SWEEP_DOC)):
        if os.path.exists(os.path.join(C.REPO, doc)):
            recs, iss = fn()
            results += recs
            issues += iss
            with open(os.path.join(C.REPO, doc), "rb") as f:
                sources[name + "_doc"] = {"store": doc, "sha256": hashlib.sha256(f.read()).hexdigest(),
                                          "write_mode": "rewritten"}
        else:
            skipped.append("measures: %s not found" % doc)
    if "world_events" in pin:
        rng = pin["world_events"]
        located = read_lines(EVENTS_SRC, rng["byte_start"], rng["byte_end"])
        results += world_event_records(located, world_ids)
        parsed["world_events"] = located
        sources["world_events"] = {"store": EVENTS_STORE, "rows": len(located),
                                   "write_mode": "not checked in the code that writes it",
                                   "sha256": hashlib.sha256(C.read_range(EVENTS_SRC, rng["byte_start"],
                                                                         rng["byte_end"])).hexdigest()}
    else:
        skipped.append("role pattern: data/world_substrate_events.jsonl not found")
    return {"concepts": crecs, "results": results}, sources, issues, parsed, skipped
