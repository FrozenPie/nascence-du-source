"""DuX1 factories: the founder rulings of 2026-12-02 applied to the alias copy of the stream volumes (J-5405).
Lab only; nothing in Du reads this; no model call is made here.

  D-1227 A  function stations get their own id space, `fac:fn:` and the symbol as written. Existing records are
            re-keyed by revision: the record under the old id gets a `rev` line that names the new id (`rekeyed_to`),
            a FACTORY record is written under the new id (`rekeyed_from`), and one MAY_BE_SAME/1 claim (method
            `rekey_fn_v1`, status established) says the old id is the new one. Every link and alias claim that names
            the old id is left as written and resolves through that claim. Which records: a script factory with no
            census row whose name is exactly one code symbol, or that carries `source.symbol` (named_stations.py),
            and that no sameness claim calls a spelling of something else and no STANDS_FOR claim calls a composite.
  D-1234 A  the seven same-symbol claims that lump distant blocks of `_think` are withdrawn (status `rejected` on the
            claim and both its links, by revision). The 25 stations of the block map
            (docs/reviews/think_stations_2026-12-02.tsv) get a FACTORY record each, and each withdrawn spelling gets
            a replacement claim from the block map: MAY_BE_SAME/1 in the respect "station of _think" when its lines
            lie in one station, STANDS_FOR/1 (sequence) when they lie in two.
  D-1235 B  a PART_OF/1 link from a function station to the file-level census factory of its file, and from each
            station of `_think` to `_think`. The door never follows it when counting (door_streams.factories_by_impact);
            `parts_of` reads it.
  D-1233 D  the symbol-rule claims a later reader doubts and that still stand get a DOUBT/1 record and a DOUBTS/1
            link. A doubt does not reject the claim; the door reports both counts and names the doubted claims.

Everything is one run (`factory-rulings-1`), appended to docs/lab/dux1_alias_data/volumes. docs/lab/dux1_streams_data
is never written. No line already in the journal is changed; a second run writes nothing.
Run from a worktree against the tree that holds the lab volumes with DUX1_REPO=<that tree>.
"""
import csv
import difflib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import alias_claims as A         # noqa: E402
import journal as J              # noqa: E402
import native_streams as N       # noqa: E402
import stands_claims as SC       # noqa: E402

OUT = A.OUT
DATA = A.DATA
VIA = "factory_rulings/1"
SCHEMA_VIA = "factory_rulings_schema/1"
RUN = "factory-rulings-1"
S = A.S
ST = "fac:st:think."                 # a station of _think (block map): not a function, so not in `fac:fn:`
IMN = "nodes/inner_monologue_node.py"
THINK_OLD = S + "innermonologuenode_think"
THINK = N.fn_id("InnerMonologueNode._think")
STATIONS_TSV = os.path.join("docs", "reviews", "think_stations_2026-12-02.tsv")
BLOCKS_TSV = os.path.join("docs", "reviews", "think_blocks_2026-12-02.tsv")
MAP_DOC = "docs/reviews/think_block_map_2026-12-02.md"
MAP_TREE = "324f69cf"                # a commit whose nodes/inner_monologue_node.py is the tree the block map read
HOPS_AT = A.CHECKED_AT               # the commit the stream hops' line numbers belong to
REKEY_METHOD = "rekey_fn_v1"
REKEY_RATER = "script:factory_rulings"
BLOCK_METHOD = "block_map"
BLOCK_RATER = "agent:claude-J-5405-2026-12-02"
RESPECT_STATION = "station of _think"
RULINGS = {"rekey": "D-1227", "blocks": "D-1234", "part_of": "D-1235", "doubt": "D-1233"}

# the seven claims D-1234 withdraws: alias_claims.DOUBTED, the `_think` group
WITHDRAW_WHY = "blocks of the 3,598-line _think hundreds of lines apart; the one symbol is the giant function"
WITHDRAW = list(A.DOUBTED[WITHDRAW_WHY])

# spelling -> [(first line, last line at HOPS_AT, block of the block map, its station)], in line order.
# Each range was mapped line by line from HOPS_AT to MAP_TREE (difflib over the two file versions) and looked up in
# think_blocks_2026-12-02.tsv; `verify_blocks` redoes that. `think_trigger` was the canonical side of three of the
# withdrawn claims and is itself a block, so it gets a claim too.
BLOCKS = [
    ("innermonologuenode_think_seed_assembly", [(3439, 3459, "think.seed.scene_presence", "seed_place_senses"),
                                                (4475, 4479, "think.prompt.user_join", "prompt_build")]),
    ("innermonologuenode_think_resolved_thought_block",
     [(6346, 6359, "think.post.tension_resolution", "valence_bridge")]),
    ("innermonologuenode_think_commitment_scan_block", [(6611, 6620, "think.post.commitment_scan", "observers")]),
    ("innermonologuenode_think_pursuits_block", [(6702, 6706, "think.post.pursuits_observe", "observers")]),
    ("seed_part_in_think", [(4289, 4295, "think.seed.external_shock", "seed_invitations")]),
    ("caller_in_think", [(5260, 5263, "think.letter.peer_reply", "correspondence"),
                         (5342, 5347, "think.letter.write_first", "correspondence")]),
    ("think_replace_store", [(5912, 5916, "think.post.deliberation", "deliberation"),
                             (6244, 6256, "think.store.fragment", "store_thought")]),
    ("think_trigger", [(6214, 6220, "think.post.self_interrogation", "observers")]),
]

# the doubted symbol-rule claims that still stand after D-1234 (alias_claims.DOUBTED, the other two groups):
# alias slug -> (confidence of the doubt, reason). The doubting reader is the alias pass (A.RATER, A.METHOD).
DOUBTS = {a: (A.FAIRLY if "different files" in why else A.SOMEWHAT, why)
          for why, ids in A.DOUBTED.items() if why != WITHDRAW_WHY for a in ids}


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def station_rows(repo=N.REPO):
    return read_tsv(os.path.join(repo, STATIONS_TSV))


def _plain(rec):
    """A current record as it would be written again: no reader-side keys, no line bookkeeping."""
    out = {k: v for k, v in J.public(rec).items() if k not in ("seq", "sum", "rev", "replaces", "of_kind")}
    if rec.get("k") == "rev":
        out["k"] = rec.get("of_kind")
    return out


def _rel(t, a, b, evidence, by="script", status="candidate", to_vol=N.MAP, ordn=None, body=None, rid=None):
    r = {"k": "rel", "id": rid or "%s:%s>%s" % (t.lower(), a, b), "t": t + "/1", "by": by, "via": VIA,
         "visibility": "lab", "status": status, "origin": "inferred", "tier": "asserted", "from": a, "to": b,
         "evidence": evidence, "body": dict(body or {})}
    if to_vol is not None:
        r["to_vol"] = to_vol
    if ordn is not None:
        r["ord"] = ordn
    return r


def _same(aid, alias, canonical, body, by, status, evidence):
    out = [{"k": "assess", "id": aid, "t": "MAY_BE_SAME/1", "by": by, "via": VIA, "visibility": "lab",
            "status": status, "origin": "inferred",
            "body": dict({"target": alias, "target_vol": N.MAP, "same_as": canonical, "number_kind": "categorical",
                          "calibrated": False}, **body)}]
    for t, to in (("ALIAS", alias), ("CANONICAL", canonical)):
        out.append(_rel(t, aid, to, evidence, by=by, status=status))
    return out


# ---------------------------------------------------------------- D-1227: function stations
def function_stations(cur):
    """-> [(old id, name, new id)] for every function station still under a `fac:s:` id, by the rule in the module
    docstring. Claims this writer made are not counted, so the answer is the same before and after its run."""
    live = [r for r in cur.values() if r.get("status") != "rejected" and r.get("via") != VIA]
    spelling = {r["body"]["target"] for r in live if r.get("t") == "MAY_BE_SAME/1"}
    composite = {r["body"]["target"] for r in live if r.get("t") == "STANDS_FOR/1"}
    out = []
    for rid in sorted(cur):
        r = cur[rid]
        b = r.get("body") or {}
        if r.get("t") != "FACTORY/1" or not rid.startswith(S) or b.get("kind") != "script" or b.get("census"):
            continue
        if not ((b.get("source") or {}).get("symbol") or N.is_function_name(b.get("name") or "")):
            continue
        if rid in spelling or rid in composite:
            continue
        out.append((rid, b["name"], N.fn_id(b["name"])))
    return out


def rekey_records(cur):
    """-> ({volume: [records]}, {old id: new id}). Refuses two stations that would share a `fac:fn:` id, or a new id
    that is already a record of another writer (the defeater of D-1227)."""
    fns = function_stations(cur)
    bad, seen = [], {}
    for old, name, new in fns:
        if new in seen:
            bad.append("two function stations give %s: %s and %s" % (new, seen[new], old))
        seen[new] = old
        if new in cur and cur[new].get("via") != VIA:
            bad.append("the new id is already a record of another writer: %s" % new)
    if bad:
        raise ValueError("re-key refused:\n  " + "\n  ".join(sorted(bad)))
    mp, rv = [], []
    for old, name, new in fns:
        rec = _plain(cur[old])
        mp.append(dict(rec, body=dict(rec["body"], rekeyed_to=new, rekeyed_by=RULINGS["rekey"])))
        mp.append({"k": "block", "id": new, "t": "FACTORY/1", "by": "script", "via": VIA, "visibility": "lab",
                   "status": rec.get("status", "candidate"), "origin": rec.get("origin", "imported"),
                   "body": dict(rec["body"], rekeyed_from=old, rekeyed_by=RULINGS["rekey"], id_space="function")})
        why = "re-keyed by rule %s (%s): the function station %s moves from the shared id space to %s" % (
            REKEY_METHOD, RULINGS["rekey"], name, N.FN)
        rv += _same("same:rekey:%s" % old, old, new,
                    {"respect": "one station under two ids (re-keyed)", "rater": REKEY_RATER, "method": REKEY_METHOD,
                     "outcome": "rekeyed", "confidence": "by rule", "reason": why, "ruling": RULINGS["rekey"],
                     "names": [name, name]}, "script", "established", why)
    return {N.MAP: mp, N.REVIEW: rv}, {old: new for old, _n, new in fns}


# ---------------------------------------------------------------- D-1234: withdraw, stations, block claims
def withdraw_records(cur, aliases=WITHDRAW):
    """The claim and its two links for each alias, each as the record it is now with status `rejected`."""
    out, bad = [], []
    for a in aliases:
        aid = "same:%s" % (S + a)
        claim = cur.get(aid)
        if claim is None or claim.get("t") != "MAY_BE_SAME/1" or claim["body"].get("method") != N.SAME_METHOD:
            bad.append("not a symbol-rule claim: %s" % aid)
            continue
        ids = [aid, "alias:%s>%s" % (aid, S + a), "canonical:%s>%s" % (aid, claim["body"]["same_as"])]
        for rid in ids:
            if rid not in cur:
                bad.append("the claim has no such record: %s" % rid)
                continue
            rec = _plain(cur[rid])
            out.append(dict(rec, status="rejected", body=dict(rec.get("body") or {}, withdrawn_by=RULINGS["blocks"],
                                                              withdrawn_why=WITHDRAW_WHY, replaced_by=MAP_DOC)))
    if bad:
        raise ValueError("withdrawal refused:\n  " + "\n  ".join(sorted(bad)))
    return out


def station_records(rows):
    """One FACTORY record per station of the block map, and its PART_OF link to `_think`."""
    facs, links = [], []
    for row in rows:
        short = row["name"].split(".", 1)[1]
        sid = ST + short
        name = "_think station: " + short
        ranges = [x for x in row["ranges"].split(";") if x]
        facs.append({"k": "block", "id": sid, "t": "FACTORY/1", "by": "agent", "via": VIA, "visibility": "lab",
                     "status": "candidate", "origin": "inferred",
                     "body": {"key": name, "kind": "script", "name": name, "names": [name], "census": None,
                              "census_file": None, "id_space": "station", "station_of": THINK,
                              "source": {"file": IMN, "symbol": "InnerMonologueNode._think", "ranges": ranges,
                                         "contiguous": row["contiguous"] == "yes", "lines_checked_at": MAP_TREE,
                                         "blocks": [x for x in row["station"].split(";") if x]},
                              "calls_model": row["calls_model"], "prompt_ids": N.PID.findall(row["prompt_id"]),
                              "what": row["what"], "read_from": STATIONS_TSV.replace("\\", "/"),
                              "rater": BLOCK_RATER, "method": BLOCK_METHOD, "written_for": RULINGS["blocks"]}})
        links.append(_rel("PART_OF", sid, THINK, "%s: a station of _think is part of _think (%s)"
                          % (RULINGS["part_of"], MAP_DOC), by="agent", to_vol=None))
    return facs, links


def block_records(cur, stations, blocks=BLOCKS):
    """The replacement claims. `stations`: the station ids that will exist."""
    out, bad = [], []
    for slug_, spans in blocks:
        target = S + slug_
        if (cur.get(target) or {}).get("t") != "FACTORY/1":
            bad.append("not a FACTORY record: %s" % target)
            continue
        ids = list(dict.fromkeys(ST + st for _a, _b, _blk, st in spans))
        for sid in ids:
            if sid not in stations:
                bad.append("no such station: %s (for %s)" % (sid, target))
        lines = "; ".join("%s:%d-%d at %s is block %s (station %s)" % (IMN, a, b, HOPS_AT, blk, st)
                          for a, b, blk, st in spans)
        reason = "%s: %s. Block map: %s, lines mapped from %s to %s" % (RULINGS["blocks"], lines, MAP_DOC, HOPS_AT,
                                                                        MAP_TREE)
        name = cur[target]["body"].get("name")
        extra = {"rater": BLOCK_RATER, "method": BLOCK_METHOD, "confidence": A.FAIRLY, "reason": reason,
                 "ruling": RULINGS["blocks"], "lines_checked_at": HOPS_AT, "blocks": [blk for _a, _b, blk, _s in spans]}
        ev = "%s by %s (%s): %s" % (BLOCK_METHOD, BLOCK_RATER, A.FAIRLY, reason)
        if len(ids) == 1:
            out += _same("same:%s:%s" % (BLOCK_METHOD, target), target, ids[0],
                         dict(extra, respect=RESPECT_STATION, outcome="may_be_same", names=[name, None]),
                         "agent", "candidate", ev)
        else:
            parts = list(enumerate(ids, 1))
            recs = SC._records(target, SC.SEQ, parts, [], A.FAIRLY, reason, dict(cur, **{i: {} for i in ids}),
                               BLOCK_RATER, BLOCK_METHOD)
            for r in recs:
                r["via"] = VIA
                if r["t"] == "STANDS_FOR/1":
                    r["body"].update(ruling=RULINGS["blocks"], blocks=extra["blocks"], respect=RESPECT_STATION)
            out += recs
    if bad:
        raise ValueError("block claims refused:\n  " + "\n  ".join(sorted(bad)))
    return out


def verify_blocks(blocks=BLOCKS, repo=N.REPO):
    """Redo the reading behind BLOCKS: -> [problem, ...] (empty = every line of every range maps into the block the
    table names). Reads `git show` of the two commits and the block tsv; writes nothing."""
    def show(rev):
        got = subprocess.run(["git", "show", "%s:%s" % (rev, IMN)], cwd=repo, capture_output=True)
        if got.returncode != 0:
            raise RuntimeError("git show %s:%s failed" % (rev, IMN))
        return got.stdout.decode("utf-8").splitlines()
    old, new = show(HOPS_AT), show(MAP_TREE)
    at = {}
    for a, b, n in difflib.SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks():
        for k in range(n):
            at[a + k + 1] = b + k + 1
    rows = read_tsv(os.path.join(repo, BLOCKS_TSV))
    bad = []
    for slug_, spans in blocks:
        for a, b, blk, st in spans:
            row = next((r for r in rows if r["name"] == blk), None)
            if row is None or row["station"] != st:
                bad.append("%s: block %s is not in station %s" % (slug_, blk, st))
                continue
            moved = [at[x] for x in range(a, b + 1) if x in at]
            if len(moved) < 0.8 * (b - a + 1):
                bad.append("%s: fewer than 8 in 10 lines of %d-%d survive to %s" % (slug_, a, b, MAP_TREE))
            if any(not int(row["start_line"]) <= x <= int(row["end_line"]) for x in moved):
                bad.append("%s: lines %d-%d do not all lie in block %s" % (slug_, a, b, blk))
    return bad


# ---------------------------------------------------------------- D-1235: part-of
def _files_of(cur):
    """factory id -> the files its hops cite (IN_FILE links of every hop that RUNS_AT it)."""
    hop_files, out = {}, {}
    for r in cur.values():
        if r.get("t") == "IN_FILE/1":
            hop_files.setdefault(r["from"], set()).add(r["to"][5:] if r["to"].startswith("file:") else r["to"])
    for r in cur.values():
        if r.get("t") == "RUNS_AT/1":
            out.setdefault(r["to"], set()).update(hop_files.get(r["from"], ()))
    return out


def file_of(rec, files):
    """The one file a function station lives in, or None when the records do not say. `source.file` when the
    record has one; else the file among its hops' files whose module name is in the symbol; else the only file."""
    b = rec["body"]
    if (b.get("source") or {}).get("file"):
        return b["source"]["file"]
    cand = sorted(files)
    mods = [m for m in str(b.get("name", "")).split(".")[:-1]]
    hit = [f for f in cand if os.path.splitext(os.path.basename(f))[0] in mods]
    if len(hit) == 1:
        return hit[0]
    return cand[0] if len(cand) == 1 else None


def census_files(text):
    """The files a census row's `file` field names. The field is free text: one path, or several joined by `+` or
    a comma, where a bare `hands.py` takes the folder of the path before it. A pattern (`*_shadow.py`) and a name
    with no `.py` are not files and are left out: the rule does not guess."""
    out, folder = [], ""
    for tok in re.split(r"[+,()]", str(text or "")):
        tok = tok.strip()
        if not re.fullmatch(r"[\w./-]+\.py", tok) or "*" in tok:
            continue
        if "/" in tok:
            folder = tok.rsplit("/", 1)[0] + "/"
        else:
            tok = folder + tok
        if tok not in out:
            out.append(tok)
    return out


def part_of_records(cur, rekeyed):
    """-> (links, unlinked). One PART_OF link from each function station (under its new id) to the file-level census
    factory of its file. `unlinked`: {old id: why} for a station whose file is not known or has no census factory."""
    census = {}
    for rid, r in cur.items():
        b = r.get("body") or {}
        if r.get("t") == "FACTORY/1" and b.get("kind") == "script" and b.get("census"):
            for path in census_files(b["census"].get("file")):
                census.setdefault(path, []).append(rid)
    files = _files_of(cur)
    links, unlinked = [], {}
    for old, new in sorted(rekeyed.items()):
        path = file_of(cur[old], files.get(old, ()))
        if path is None:
            unlinked[old] = "its hops cite %d files and the name does not say which" % len(files.get(old, ()))
            continue
        if not census.get(path):
            unlinked[old] = "no file-level census factory for %s" % path
            continue
        for whole in sorted(census[path]):
            links.append(_rel("PART_OF", new, whole, "%s: the function is in %s, the file of this census factory"
                              % (RULINGS["part_of"], path), to_vol=None, body={"file": path}))
    return links, unlinked


# ---------------------------------------------------------------- D-1233: doubts
def doubt_records(cur, doubts=None):
    out, bad = [], []
    for a, (conf, why) in sorted((doubts if doubts is not None else DOUBTS).items()):
        cid = "same:%s" % (S + a)
        claim = cur.get(cid)
        if claim is None or claim.get("t") != "MAY_BE_SAME/1" or claim.get("status") == "rejected":
            bad.append("no standing claim to doubt: %s" % cid)
            continue
        did = "doubt:%s:%s" % (A.METHOD, cid)
        out.append({"k": "assess", "id": did, "t": "DOUBT/1", "by": "agent", "via": VIA, "visibility": "lab",
                    "status": "candidate", "origin": "inferred",
                    "body": {"target": cid, "target_vol": N.REVIEW, "rater": A.RATER, "method": A.METHOD,
                             "outcome": "doubted", "confidence": conf, "number_kind": "categorical",
                             "calibrated": False, "reason": why, "ruling": RULINGS["doubt"],
                             "claim_says": [claim["body"]["target"], claim["body"]["same_as"]]}})
        out.append(_rel("DOUBTS", did, cid, "%s by %s (%s): %s" % (A.METHOD, A.RATER, conf, why), by="agent",
                        to_vol=None))
    if bad:
        raise ValueError("doubts refused:\n  " + "\n  ".join(sorted(bad)))
    return out


# ---------------------------------------------------------------- the run
def records(cur, repo=N.REPO, rows=None):
    """Everything this run writes, as {volume: [records]}, and what it found: (vols, info)."""
    rows = rows if rows is not None else station_rows(repo)
    rk, rekeyed = rekey_records(cur)
    facs, st_links = station_records(rows)
    stations = {r["id"] for r in facs}
    po, unlinked = part_of_records(cur, rekeyed)
    review = rk[N.REVIEW] + withdraw_records(cur) + block_records(cur, stations) + doubt_records(cur)
    vols = {N.MAP: rk[N.MAP] + facs + st_links + po, N.REVIEW: review}
    info = {"rekeyed": len(rekeyed), "stations": len(facs), "part_of_links": len(po) + len(st_links),
            "functions_linked_to_a_census_factory": len({r["from"] for r in po}), "functions_unlinked": unlinked,
            "claims_withdrawn": len(WITHDRAW), "block_claims": len(BLOCKS), "doubts": len(DOUBTS)}
    return vols, info


def schema_additions(cur, vols):
    """The schema records the new kinds need, made by the stream writer's own function, and the sixth question."""
    import door_streams as DS
    flat = {N.REVIEW: [r for recs in vols.values() for r in recs]}
    out = [dict(r, via=SCHEMA_VIA) for r in N.schema_records(flat) if r["id"] not in cur]
    for name, body in sorted(DS.EXTRA_QUESTIONS.items()):
        if "q:" + name not in cur:
            out.append(dict(N._blk(N.SCHEMA, "q:" + name, "QUESTION", body, origin="generated"), status="established",
                            via=SCHEMA_VIA))
    return out


def append(folder, vols, run_id=RUN):
    cur = J.load_view(folder).current
    order = list(J.last_run(folder)["volumes"])
    desired = dict(vols)
    desired[N.SCHEMA] = schema_additions(cur, vols)
    src = {"store": "scripts/dux1/factory_rulings.py"}
    return J.run_conversion(folder, run_id, {k: v for k, v in desired.items() if v},
                            {N.MAP: src, N.REVIEW: src, N.SCHEMA: src}, order,
                            stats={"rulings": sorted(RULINGS.values())})


def measure(folder, top=5):
    """What the door says about `folder`: both identity counts, the doubted claims, the top factories, split and
    not. Read-only."""
    import door_streams as DS
    d = DS.StreamDoor(folder, "lab")
    try:
        keys = ("factory", "name", "streams", "hops", "losses")
        out = {}
        for label, split in (("closed", False), ("split", True)):
            a = d.factories_by_impact(200, same=True, split=split)
            out[label] = {"identities": a["identities"], "identities_without_disputed": a.get("identities_without_disputed"),
                          "disputed_claims": [x["claim"] for x in a.get("disputed_claims", [])],
                          "top": [{k: x[k] for k in keys} for x in a["items"][:top]]}
        out["as_written"] = d.factories_by_impact(200, same=False)["identities"]
        out["changes_no_factory"] = d.db.execute(
            "SELECT COUNT(*) FROM rec WHERE t='CHANGE/1' AND current=1 AND id NOT IN "
            "(SELECT src FROM edge WHERE t='CHANGES')").fetchone()[0]
        return out
    finally:
        d.close()


def main(out=OUT, data=None):
    import projection as PR
    import validate as V
    data = data or os.path.dirname(out)
    path = os.path.join(data, "rulings_measure.json")
    cur = J.load_view(out).current
    done = any(r.get("via") == VIA for r in cur.values())
    PR.build(out)
    if done:
        before = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                before = json.load(f).get("before")
        counts = {"new": 0, "note": "already written by an earlier run; no run added"}
        info = None
    else:
        before = dict(measure(out), unresolved_links=len(V.validate_dir(out).unresolved))
        vols, info = records(cur)
        counts = append(out, vols)
    rep = V.validate_dir(out)
    PR.build(out)
    after = dict(measure(out), unresolved_links=len(rep.unresolved))
    result = {"written": counts, "validator_ok": rep.ok, "errors": rep.rules(), "rulings": RULINGS, "info": info,
              "before": before, "after": after,
              "top_five_unchanged_by_name": None if before is None else
              [x["name"] for x in before["split"]["top"]] == [x["name"] for x in after["split"]["top"]]}
    if not done:
        os.makedirs(data, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, indent=1, ensure_ascii=False)
        cur = J.load_view(out).current
        with open(os.path.join(data, "rulings.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("kind\tsubject\tobject\tnote\n")
            for r in sorted(cur.values(), key=lambda x: x["id"]):
                if r.get("via") != VIA:
                    continue
                b = r.get("body") or {}
                if r.get("t") == "FACTORY/1" and b.get("rekeyed_from"):
                    f.write("rekeyed\t%s\t%s\t%s\n" % (b["rekeyed_from"], r["id"], b.get("name")))
                elif r.get("t") == "FACTORY/1":
                    f.write("station\t%s\t%s\t%s\n" % (r["id"], "; ".join(b["source"]["ranges"]), b.get("what")))
                elif r.get("t") == "PART_OF/1":
                    f.write("part_of\t%s\t%s\t%s\n" % (r["from"], r["to"], b.get("file", "")))
                elif r.get("t") == "MAY_BE_SAME/1" and b.get("method") == BLOCK_METHOD:
                    f.write("block_claim\t%s\t%s\t%s\n" % (b["target"], b["same_as"], b["reason"]))
                elif r.get("t") == "STANDS_FOR/1":
                    f.write("block_claim_sequence\t%s\t%s\t%s\n" % (b["target"], " | ".join(
                        x["to"] for x in sorted((y for y in cur.values() if y.get("t") == "PART/1"
                                                 and y.get("from") == r["id"]), key=lambda y: y.get("ord") or 0)),
                        b["reason"]))
                elif r.get("t") == "DOUBT/1":
                    f.write("doubt\t%s\t%s\t%s: %s\n" % (b["target"], " -> ".join(b["claim_says"]), b["confidence"],
                                                         b["reason"]))
            for a in WITHDRAW:
                f.write("withdrawn\tsame:%s\t\t%s (%s)\n" % (S + a, WITHDRAW_WHY, RULINGS["blocks"]))
            for old, why in sorted(((info or {}).get("functions_unlinked") or {}).items()):
                f.write("part_of_not_linked\t%s\t\t%s\n" % (old, why))
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(*sys.argv[1:3]), indent=1, ensure_ascii=False))
