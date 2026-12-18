"""DuX1 validator: structural and referential checks over a folder of volumes.

Every finding carries rule, volume, line number and id. Bad lines are quarantined (copied to a side file when a
quarantine folder is given) and are never silently skipped.

Rules
  V01 header line missing or wrong            V07 missing required field / unknown kind / bad value
  V02 line is not JSON, or last line is cut   V08 expected volume missing or empty
  V03 checksum does not match                 V09 no completed manifest, run left in progress, or lines past it
  V04 sequence gap, repeat or disorder        V10 manifest disagrees with the file (count, last seq, digest)
  V05 duplicate id                            V11 visibility lint (world truth or script candidate readable by Du)
  V06 dangling reference                      V12 unknown payload type or version not marked candidate
  V13 a relation chain its rel_type forbids, a broken chain, or a tier above the type's ceiling
  V14 header names a format_version newer than this reader, or a `requires` feature it does not know (refused)
  V15 an embedding record (EMBEDDING/1) is missing a field or holds a bad value
  V16 field ids in a PAYLOAD_TYPE record: not an integer, duplicated, reissued after being dropped, removed
      instead of tombstoned, or not above the type's earlier `max_field_id`
  V17 a volume writes a record kind (payload type) that a KIND_OWNER record in the schema volume gives to another
      volume (sec 3.4b rule 2, D-1192). A type with no KIND_OWNER record is not checked.
  V18 an `assess` record names no rater, method or target, or its target (and, for MAY_BE_SAME/1, its `same_as`)
      is an id that does not exist. A target in another volume (`target_vol`) that is not written yet is listed
      in Report.unresolved instead, like a link (J-5385).
  V19 a STANDS_FOR/1 assessment (one record stands for several) is not well formed: a `mode` outside sequence /
      alternatives / contains; a confidence that is a number or claims certainty; not exactly one COMPOSITE link,
      or one that does not point at its `target`; fewer than two PART links; a part that is the record itself;
      in mode sequence a part with no `ord` or two parts with one `ord`; in the other modes the same part twice;
      in mode contains not exactly one part with `ord` 0 (the holder); a COMPOSITE or PART link that does not
      start at a STANDS_FOR assessment; a cycle (a record that stands for itself through other claims). A
      rejected or tombstoned claim or link is not counted. A part that is not written yet is V06 inside one
      volume and listed in Report.unresolved when `to_vol` names another, like any link.
Also J-5385 (under V07): a relation's `ord` is a whole number; a PAYLOAD_TYPE's `indexed` is a list of key names.

Links across volumes (sec 3.4b): a relation may name the volume its target lives in (`to_vol`) and pin a revision
(`to_rev`). A target or pinned revision that is not written yet is an error (V06) inside one volume and is listed
in Report.unresolved, not refused, when `to_vol` names another volume (rule 5).

Payload types and relation types are read from the `schema` volume when the folder has one (the format
describes itself); the registry in journal.py and the table in schema.py are the fallback for folders without.
Derived values are recomputed by mapping_findings(); a mismatch is a finding, not an error, and is never repaired.
"""
import os

import embedding as E
import fieldids as F
import journal as J
import schema as S


ASSESS_NEEDS = ("rater", "method", "target")     # V18: who rated, how, and the id of what was rated
SAME_TYPE = "MAY_BE_SAME/1"                      # an assessment that `target` and `same_as` may be one thing
SAME_NEEDS = ("same_as", "respect")              # sameness is always in a named respect (amendments 5e)
STANDS_TYPE = "STANDS_FOR/1"                     # an assessment that `target` stands for several records
STANDS_MODES = ("sequence", "alternatives", "contains")
WHOLE_REL, PART_REL = "COMPOSITE", "PART"        # its links: to the record that stands for several, to each one
CERTAIN_WORDS = ("certain", "sure", "definite", "proven", "100%")      # a claim is never certain


class Report:
    def __init__(self):
        self.errors = []
        self.records = {}
        self.quarantined = []
        self.findings = []
        self.unresolved = []     # cross-volume links whose target (or pinned revision) is not written yet

    @property
    def ok(self):
        return not self.errors

    def add(self, rule, volume, line, rid, msg):
        self.errors.append({"rule": rule, "volume": volume, "line": line, "id": rid, "msg": msg})

    def rules(self):
        out = {}
        for e in self.errors:
            out[e["rule"]] = out.get(e["rule"], 0) + 1
        return out

    def has(self, rule, volume=None):
        return any(e["rule"] == rule and (volume is None or e["volume"] == volume) for e in self.errors)

    def summary(self, limit=10):
        lines = ["records: " + ", ".join("%s=%d" % kv for kv in sorted(self.records.items())),
                 "errors: %d %s" % (len(self.errors), self.rules() or "")]
        for e in self.errors[:limit]:
            lines.append("  %(rule)s %(volume)s line %(line)s id %(id)s: %(msg)s" % e)
        if len(self.errors) > limit:
            lines.append("  ... %d more" % (len(self.errors) - limit))
        return "\n".join(lines)


def _refs(rec):
    k = rec.get("k")
    if k == "rel" or (k == "rev" and rec.get("of_kind") == "rel"):
        return [rec.get("from"), rec.get("to")]
    if k == "member" or (k == "rev" and rec.get("of_kind") == "member"):
        return [rec.get("br")] + list(rec.get("add", [])) + list(rec.get("remove", []))
    if k == "tombstone":
        return [rec.get("of")]
    if rec.get("t") == "TUPLE/1" and isinstance(rec.get("body"), dict):
        return [rec["body"].get(f) for f in ("scene", "objects_state", "body_state") if rec["body"].get(f)]
    return []


def _schema_scan(folder):
    """Types and relation types as the schema volume states them (last line for an id wins)."""
    types = {n: set(v) for n, v in J.TYPES.items()}
    rel_types = {n: {"chains": ch, "tier_ceiling": ceil} for n, _, ch, ceil, _ in S.REL_TYPES}
    path = J.volume_path(folder, "schema")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        for ln in J.scan(path):
            rec = ln["rec"]
            if ln["err"] or not rec or not isinstance(rec.get("body"), dict):
                continue
            if rec.get("t") == "PAYLOAD_TYPE/1":
                types.setdefault(rec["body"].get("name"), set()).update(rec["body"].get("versions", []))
            elif rec.get("t") == "REL_TYPE/1":
                rel_types[rec["body"].get("name")] = rec["body"]
    return types, rel_types


def kind_owners(folder):
    """Payload type name -> the one volume that may write it, as KIND_OWNER records in the schema volume state it
    (last line for a name wins). Empty when the folder has no schema volume or states no owner."""
    owners = {}
    path = J.volume_path(folder, "schema")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        for ln in J.scan(path):
            rec = ln["rec"]
            if ln["err"] or not rec or rec.get("t") != "KIND_OWNER/1" or not isinstance(rec.get("body"), dict):
                continue
            owners[rec["body"].get("kind")] = rec["body"].get("volume")
    return owners


def _check_fields(rec, rep, vol, line, types=None):
    types = types if types is not None else J.TYPES
    k = rec.get("k")
    rid = rec.get("id")
    if k not in J.KINDS:
        rep.add("V07", vol, line, rid, "unknown kind %r" % (k,))
        return
    shape = rec.get("of_kind") if k == "rev" else k
    need = list(J.REQUIRED.get(k, ("id",)))
    if k == "rev":
        need += [f for f in J.REQUIRED.get(shape, ()) if f not in need]
    for f in need:
        if f not in rec or rec[f] is None or rec[f] == "":
            rep.add("V07", vol, line, rid, "missing required field %r" % f)
    if "by" in rec and rec["by"] not in J.AUTHORS:
        rep.add("V07", vol, line, rid, "unknown author %r" % (rec["by"],))
    if "visibility" in rec and rec["visibility"] not in J.VISIBILITY:
        rep.add("V07", vol, line, rid, "unknown visibility %r" % (rec["visibility"],))
    if shape == "member" and not (rec.get("add") or rec.get("remove")):
        rep.add("V07", vol, line, rid, "member record adds and removes nothing")
    if shape == "bracket" and "rule" in rec:
        for f in ("name", "version", "params", "snapshot"):
            if f not in rec["rule"]:
                rep.add("V07", vol, line, rid, "bracket.rule must pin %r" % f)
    t = rec.get("t")
    if t is not None:
        if not isinstance(t, str) or not J.TYPE_RE.match(t):
            rep.add("V07", vol, line, rid, "type %r is not NAME/version" % (t,))
        else:
            name, ver = J.split_type(t)
            if ver not in types.get(name, ()) and rec.get("status") != "candidate":
                rep.add("V12", vol, line, rid, "type %s is not registered and the record is not a candidate" % t)
    if rec.get("by") == "world" and rec.get("visibility") != "lab":
        rep.add("V11", vol, line, rid, "world-authored record must have visibility lab")
    if rec.get("by") in ("script", "agent") and rec.get("status") == "candidate" and rec.get("visibility") != "lab":
        rep.add("V11", vol, line, rid, "%s candidate must have visibility lab" % rec["by"])
    own = shape == "assess" and t == J.OWN_TYPE and rec.get("by") == "du"
    if shape in ("measure", "assess") and rec.get("visibility") != "lab" and not own:
        rep.add("V11", vol, line, rid, "a measure or assessment must have visibility lab (the one exception is "
                                       "%s written by Du about a record of his own)" % J.OWN_TYPE)
    if shape == "rel" and "from_vol" in rec and not (isinstance(rec["from_vol"], str) and rec["from_vol"]):
        rep.add("V07", vol, line, rid, "from_vol must name a volume")
    if shape == "rel" and rec.get("tier") is not None and rec.get("tier") not in J.TIERS:
        rep.add("V07", vol, line, rid, "unknown tier %r" % (rec.get("tier"),))
    if shape == "rel" and "to_rev" in rec and not (isinstance(rec["to_rev"], int) and rec["to_rev"] >= 1):
        rep.add("V07", vol, line, rid, "to_rev must be a revision number (integer, 1 or more)")
    if shape == "rel" and "ord" in rec and not (isinstance(rec["ord"], int) and not isinstance(rec["ord"], bool)
                                                and rec["ord"] >= 0):
        rep.add("V07", vol, line, rid, "ord must be a whole number, 0 or more (the link's place among its siblings)")
    body = rec.get("body")
    if t == "PAYLOAD_TYPE/1" and isinstance(body, dict) and "indexed" in body:
        ix = body["indexed"]
        if not (isinstance(ix, list) and all(isinstance(x, str) and x for x in ix) and len(set(ix)) == len(ix)):
            rep.add("V07", vol, line, rid, "indexed must be a list of distinct body key names")
    if shape == "assess" and isinstance(body, dict):
        for f in ASSESS_NEEDS + (SAME_NEEDS if t == SAME_TYPE else ()):
            if not (isinstance(body.get(f), str) and body[f].strip()):
                rep.add("V18", vol, line, rid, "an assessment must name its %s" % f)
        if "target_vol" in body and not (isinstance(body["target_vol"], str) and body["target_vol"]):
            rep.add("V18", vol, line, rid, "target_vol must name a volume")
        if t == J.OWN_TYPE:                     # D-1239: a confidence Du can read is his own, from his own act
            if rec.get("by") != "du" or body.get("rater") != "du":
                rep.add("V21", vol, line, rid, "%s must be written by Du with Du as its rater" % J.OWN_TYPE)
            if not (isinstance(body.get("from_act"), str) and body["from_act"].strip()):
                rep.add("V21", vol, line, rid, "%s must name the act of his it was written from (from_act)" % J.OWN_TYPE)
            conf = body.get("confidence")
            if not (isinstance(conf, str) and conf.strip()) or conf.strip().casefold() in CERTAIN_WORDS:
                rep.add("V21", vol, line, rid, "confidence must be stated in his words and may not claim certainty")
        if t == STANDS_TYPE:
            if body.get("mode") not in STANDS_MODES:
                rep.add("V19", vol, line, rid, "mode must be one of %s" % (STANDS_MODES,))
            conf = body.get("confidence")
            if not (isinstance(conf, str) and conf.strip()) or conf.strip().casefold() in CERTAIN_WORDS:
                rep.add("V19", vol, line, rid, "confidence must be stated in words and may not claim certainty")


def _quarantined_ranges(folder, names):
    """Active quarantine ranges (volume, from_seq, to_seq) read from the quarantine records of every named volume.
    A record inside a later active range is itself void, the same rule load_view applies (J._active_quarantines)."""
    quar = []
    for name in names:
        path = J.volume_path(folder, name)
        if not os.path.exists(path) or os.path.getsize(path) == 0 or J.header_refusal(J.read_header(path)):
            continue
        for ln in J.scan(path):
            rec = ln["rec"]
            if (ln["lineno"] > 1 and not ln["err"] and isinstance(rec, dict) and rec.get("k") == "quarantine"
                    and isinstance(rec.get("seq"), int)):
                quar.append((name, rec))
    return [(q[0], q[1], q[2]) for q in J._active_quarantines(quar)]


def validate_dir(folder, quarantine_dir=None):
    """Validate every volume the manifest expects. Returns a Report."""
    rep = Report()
    m = J.read_manifest(folder)
    run = J.last_run(folder)
    if os.path.exists(os.path.join(folder, J.INPROGRESS)):
        rep.add("V09", None, None, None, "a run was started and never completed (run.inprogress.json present)")
    if m is None:
        rep.add("V09", None, None, None, "no manifest.json: no completed run")
    elif run is None:
        rep.add("V09", None, None, None, "last manifest run has no completed marker")
    on_disk = J.volume_names(folder)
    names = list(run["volumes"]) if run else on_disk
    types, rel_types = _schema_scan(folder)
    owners = kind_owners(folder)
    rev_vis = {}                 # (id, rev) -> visibility that revision declared (for pinned links)
    rels = {}                    # id -> (volume, line, record) for every relation, latest revision
    defined = {}                 # id -> (volume, line, visibility)
    authors = {}                 # id -> (by, kind) as the latest line states them
    own_refs = []                # (volume, line, id, record) of every OWN_CONFIDENCE assessment
    dead = set()
    refs = []
    assess_refs = []             # (volume, line, id, body key, target id, target_vol) of every assessment
    stands = {}                  # id -> (volume, line, record) for every STANDS_FOR assessment, latest revision
    field_state = {}           # payload type name -> field-id history (change 5)
    qranges = _quarantined_ranges(folder, names)
    for name in names:
        path = J.volume_path(folder, name)
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            rep.add("V08", name, None, None, "expected volume is missing or empty")
            continue
        expect = run["volumes"][name] if run else None
        why = J.header_refusal(J.read_header(path))
        if why:
            rep.add("V14", name, 1, None, "refused: " + why)
            continue
        prev_seq = 0
        count = 0
        bad = []
        for ln in J.scan(path):
            rec, line = ln["rec"], ln["lineno"]
            if line == 1:
                if not J.header_ok(rec, name):
                    rep.add("V01", name, 1, None, "header missing or does not name this volume")
                continue
            if ln["err"] in ("bad_json", "truncated", "not_object"):
                msg = "last line is cut short (no newline)" if ln["err"] == "truncated" else "line is not a JSON object"
                rep.add("V02", name, line, (rec or {}).get("id"), msg)
                bad.append(ln)
                continue
            if ln["err"] == "bad_checksum":
                rep.add("V03", name, line, rec.get("id"), "checksum does not match the line")
                bad.append(ln)
                continue
            seq = rec.get("seq")
            if not isinstance(seq, int) or seq != prev_seq + 1:
                why = "repeated" if isinstance(seq, int) and seq <= prev_seq else "gap or disorder"
                rep.add("V04", name, line, rec.get("id"), "seq %r after %d (%s)" % (seq, prev_seq, why))
                if isinstance(seq, int) and seq <= prev_seq:
                    bad.append(ln)
                    continue
            if isinstance(seq, int):
                prev_seq = max(prev_seq, seq)
            count += 1
            rep.records[rec.get("k")] = rep.records.get(rec.get("k"), 0) + 1
            _check_fields(rec, rep, name, line, types)
            tname = rec["t"].split("/")[0] if isinstance(rec.get("t"), str) else None
            if tname in owners and owners[tname] != name:
                rep.add("V17", name, line, rec.get("id"), "kind %s is owned by volume %r, not %r"
                        % (tname, owners[tname], name))
            if rec.get("t") == E.TYPE and rec.get("k") in ("block", "rev"):
                for msg in E.problems(rec):
                    rep.add("V15", name, line, rec.get("id"), msg)
            if rec.get("t") == F.TYPE and isinstance(rec.get("body"), dict) and "fields" in rec["body"]:
                for msg in F.history_problems(field_state, rec["body"]):
                    rep.add("V16", name, line, rec.get("id"), msg)
            if rec.get("k") == "rel" or (rec.get("k") == "rev" and rec.get("of_kind") == "rel"):
                rels[rec.get("id")] = (name, line, rec)
            k, rid = rec.get("k"), rec.get("id")
            if isinstance(seq, int) and any(q[0] == name and q[1] <= seq <= q[2] for q in qranges):
                # set aside by a quarantine record: not defined, so a later rewrite of the same id is not V05
                # (a quarantine record's own range never covers itself; load_view reads it the same way)
                continue
            if k in J.DEFINING or k == "rev":
                rev_vis[(rid, rec.get("rev", 1))] = rec.get("visibility")
            if k in J.DEFINING:
                if rid in defined and rid not in dead:
                    rep.add("V05", name, line, rid, "id already defined at %s line %s" % defined[rid][:2])
                defined[rid] = (name, line, rec.get("visibility"))
                authors[rid] = (rec.get("by"), k)
                dead.discard(rid)
            elif k == "rev":
                if rid not in defined:
                    rep.add("V06", name, line, rid, "revision of an id that was never defined")
                else:
                    defined[rid] = (name, line, rec.get("visibility"))
                    authors[rid] = (rec.get("by"), rec.get("of_kind"))
            elif k == "tombstone":
                dead.add(rec.get("of"))
            for r in _refs(rec):
                refs.append((name, line, rid, r, rec))
            if (k == "assess" or (k == "rev" and rec.get("of_kind") == "assess")) and isinstance(rec.get("body"), dict):
                if rec.get("t") == STANDS_TYPE:
                    stands[rid] = (name, line, rec)
                if rec.get("t") == J.OWN_TYPE:
                    own_refs.append((name, line, rid, rec))
                for f in ("target", "same_as") if rec.get("t") == SAME_TYPE else ("target",):
                    if isinstance(rec["body"].get(f), str) and rec["body"][f].strip():
                        assess_refs.append((name, line, rid, f, rec["body"][f], rec["body"].get("target_vol")))
        if expect is not None:
            if prev_seq > expect["last_seq"]:
                rep.add("V09", name, None, None, "%d lines past the last completed run (seq %d > %d)"
                        % (prev_seq - expect["last_seq"], prev_seq, expect["last_seq"]))
            elif prev_seq < expect["last_seq"] or count < expect["records"]:
                rep.add("V10", name, None, None, "manifest says %d records to seq %d, file has %d to seq %d"
                        % (expect["records"], expect["last_seq"], count, prev_seq))
            size = os.path.getsize(path)
            if size < expect["end_offset"]:
                rep.add("V10", name, None, None, "file is shorter than the manifest's end offset")
            elif J.file_digest(path, expect["end_offset"]) != expect["sha256"]:
                rep.add("V10", name, None, None, "digest of the committed part differs from the manifest")
        if bad and quarantine_dir:
            os.makedirs(quarantine_dir, exist_ok=True)
            with open(os.path.join(quarantine_dir, name + ".bad.jsonl"), "wb") as f:
                for ln in bad:
                    f.write(ln["raw"] if ln["raw"].endswith(b"\n") else ln["raw"] + b"\n")
        rep.quarantined += [(name, ln["lineno"]) for ln in bad]
    for extra in on_disk:
        if extra not in names:
            rep.add("V08", extra, None, None, "volume on disk is not named by the manifest")
    for name, line, rid, ref, rec in refs:
        if ref is None:
            continue
        is_rel = rec.get("k") == "rel" or (rec.get("k") == "rev" and rec.get("of_kind") == "rel")
        is_to = is_rel and ref == rec.get("to")
        is_from = is_rel and ref == rec.get("from") and not is_to
        across = is_to and rec.get("to_vol") not in (None, name)       # the writer says the target lives elsewhere
        pin = rec.get("to_rev") if is_to else None
        if is_from and rec.get("from_vol") is not None:               # D-1238: the source may live elsewhere too
            if ref not in defined:
                if rec["from_vol"] != name:
                    rep.unresolved.append({"volume": name, "line": line, "id": rid, "to": ref,
                                           "to_vol": rec["from_vol"], "to_rev": None, "why": "source not written yet"})
                else:
                    rep.add("V06", name, line, rid, "reference to unknown id %r" % (ref,))
                continue
            if defined[ref][0] != rec["from_vol"]:
                rep.add("V06", name, line, rid, "link says its source %r lives in volume %r, it is in %r"
                        % (ref, rec["from_vol"], defined[ref][0]))
        if is_to and str(rec.get("t", "")).split("/")[0] == J.ENTITY_REL and ref in defined \
                and authors.get(ref, (None, "block"))[1] != "block":
            rep.add("V20", name, line, rid, "%s must point at an entity record (a block), %r is a %s"
                    % (J.ENTITY_REL, ref, authors[ref][1]))
        if ref not in defined:
            if across:
                rep.unresolved.append({"volume": name, "line": line, "id": rid, "to": ref, "to_vol": rec["to_vol"],
                                       "to_rev": pin, "why": "target not written yet"})
            else:
                rep.add("V06", name, line, rid, "reference to unknown id %r" % (ref,))
            continue
        if is_to and rec.get("to_vol") is not None and defined[ref][0] != rec["to_vol"]:
            rep.add("V06", name, line, rid, "link says %r lives in volume %r, it is in %r"
                    % (ref, rec["to_vol"], defined[ref][0]))
        if isinstance(pin, int) and (ref, pin) not in rev_vis:
            if across:
                rep.unresolved.append({"volume": name, "line": line, "id": rid, "to": ref, "to_vol": rec["to_vol"],
                                       "to_rev": pin, "why": "pinned revision not written, or set aside by an undo"})
            else:
                rep.add("V06", name, line, rid, "pins revision %d of %r, which does not exist" % (pin, ref))
        if rec.get("k") == "rel" and defined[ref][2] == "lab" and rec.get("visibility") != "lab":
            rep.add("V11", name, line, rid, "relation readable by Du points at a hidden record %r" % (ref,))
        elif is_rel and rec.get("visibility") != "lab" and isinstance(pin, int) and rev_vis.get((ref, pin)) == "lab":
            rep.add("V11", name, line, rid, "relation readable by Du pins a hidden revision %d of %r" % (pin, ref))
    for name, line, rid, key, ref, tvol in assess_refs:
        if rid in dead:
            continue
        if ref not in defined:
            if tvol not in (None, name):
                rep.unresolved.append({"volume": name, "line": line, "id": rid, "to": ref, "to_vol": tvol,
                                       "to_rev": None, "why": "assessed record not written yet"})
            else:
                rep.add("V18", name, line, rid, "%s names an id that does not exist: %r" % (key, ref))
        elif tvol is not None and defined[ref][0] != tvol:
            rep.add("V18", name, line, rid, "assessment says %r lives in volume %r, it is in %r"
                    % (ref, tvol, defined[ref][0]))
    for name, line, rid, rec in own_refs:        # D-1239: his own confidence, about his own record, from his own act
        if rid in dead:
            continue
        for key in ("target", "from_act"):
            ref = rec["body"].get(key)
            if not isinstance(ref, str) or ref not in defined:
                continue                         # an unknown target is already V18; a missing from_act already V21
            if authors.get(ref, (None,))[0] != "du":
                rep.add("V21", name, line, rid, "%s names %r, which is not a record of Du's own" % (key, ref))
            elif rec.get("visibility") == "du" and defined[ref][2] != "du":
                rep.add("V11", name, line, rid, "assessment readable by Du names a hidden record %r" % (ref,))
    _check_stands(rep, stands, rels, dead)
    for rid, (name, line, rec) in rels.items():
        if rid in dead or not isinstance(rec.get("t"), str) or "/" not in rec["t"]:
            continue
        tname = rec["t"].split("/")[0]
        rt = rel_types.get(tname)
        rank = J.TIER_RANK.get(rec.get("tier"), 0)
        if rt and rank > J.TIER_RANK.get(rt.get("tier_ceiling"), 0):
            rep.add("V13", name, line, rid, "tier %r is above the ceiling %r of %s"
                    % (rec.get("tier"), rt.get("tier_ceiling"), tname))
        chain = rec.get("chain")
        if chain is None:
            continue
        links = [rels.get(c) for c in chain]
        if not chain or any(x is None for x in links):
            rep.add("V13", name, line, rid, "chain names a relation that does not exist")
            continue
        links = [x[2] for x in links]
        if rt is None or not rt.get("chains"):
            rep.add("V13", name, line, rid, "relation type %s does not chain" % tname)
            continue
        if any(x["t"].split("/")[0] != tname for x in links):
            rep.add("V13", name, line, rid, "chain mixes relation types")
        elif any(a["to"] != b["from"] for a, b in zip(links, links[1:])) or links[0]["from"] != rec.get("from")                 or links[-1]["to"] != rec.get("to"):
            rep.add("V13", name, line, rid, "chain is not end to end from %r to %r" % (rec.get("from"), rec.get("to")))
        elif rank > min(J.TIER_RANK.get(x.get("tier"), 0) for x in links):
            rep.add("V13", name, line, rid, "chain claims a higher tier than its weakest link")
    return rep


def _check_stands(rep, stands, rels, dead):
    """V19: every STANDS_FOR claim that is not rejected or tombstoned, with its COMPOSITE and PART links."""
    live = {sid: v for sid, v in stands.items() if sid not in dead and v[2].get("status") != "rejected"}
    links = {}                   # claim id -> {"COMPOSITE": [rel], "PART": [rel]}
    for rid, (name, line, rec) in rels.items():
        tname = rec["t"].split("/")[0] if isinstance(rec.get("t"), str) else None
        if rid in dead or tname not in (WHOLE_REL, PART_REL):
            continue
        if rec.get("from") not in stands:
            rep.add("V19", name, line, rid, "a %s link must start at a STANDS_FOR assessment" % tname)
        elif rec.get("status") != "rejected":
            links.setdefault(rec["from"], {}).setdefault(tname, []).append(rec)
    graph = {}                   # composite record -> the parts live claims give it
    for sid, (name, line, rec) in sorted(live.items()):
        body = rec.get("body") if isinstance(rec.get("body"), dict) else {}
        target, mode = body.get("target"), body.get("mode")
        whole = links.get(sid, {}).get(WHOLE_REL, [])
        parts = links.get(sid, {}).get(PART_REL, [])
        if len(whole) != 1 or whole[0].get("to") != target:
            rep.add("V19", name, line, sid, "needs exactly one COMPOSITE link, to its target %r" % (target,))
        if len(parts) < 2:
            rep.add("V19", name, line, sid, "stands for %d record(s): at least two PART links are needed" % len(parts))
        if any(p.get("to") == target for p in parts):
            rep.add("V19", name, line, sid, "a record cannot stand for itself")
        ords = [p.get("ord") for p in parts]
        tos = [p.get("to") for p in parts]
        if mode == "sequence":
            if any(o is None for o in ords):
                rep.add("V19", name, line, sid, "mode sequence: every PART link needs an ord")
            if len({o for o in ords if o is not None}) != len([o for o in ords if o is not None]):
                rep.add("V19", name, line, sid, "mode sequence: two PART links share one ord")
        elif len(set(tos)) != len(tos):
            rep.add("V19", name, line, sid, "mode %s: the same part is linked twice" % (mode,))
        if mode == "contains" and ords.count(0) != 1:
            rep.add("V19", name, line, sid, "mode contains: exactly one PART link has ord 0 (the holder)")
        graph.setdefault(target, set()).update(t for t in tos if t != target)
    def reaches_itself(start):
        stack, seen = list(graph.get(start, ())), set()
        while stack:
            n = stack.pop()
            if n == start:
                return True
            if n not in seen:
                seen.add(n)
                stack.extend(graph.get(n, ()))
        return False
    for sid, (name, line, rec) in sorted(live.items()):
        target = (rec.get("body") or {}).get("target") if isinstance(rec.get("body"), dict) else None
        if target in graph and reaches_itself(target):
            rep.add("V19", name, line, sid, "cycle: %r stands for itself through other STANDS_FOR claims" % (target,))


def mapping_findings(folder, view=None):
    """Recompute every stored derived value of every TUPLE from its `mapping` record. Returns (counts, findings)."""
    import tuples as T
    view = view or J.load_view(folder)
    mappings = {rid: r["body"] for rid, r in view.current.items() if r.get("t") == "MAPPING/1"}
    located = []
    for rec in view.current.values():
        if rec.get("t") == "TUPLE/1" and view.kind.get(rec["id"]) == "block":
            located.append((rec["src"]["byte_start"], rec["src"]["byte_len"], T.expand(rec, view.current.get)))
    located.sort(key=lambda x: x[0])
    return T.check_mappings(located, mappings)
