"""Phase 0b tests, tiers 1 to 3: a stable sample, the schema volume, nulls that say why, the tuple volume with
shared blocks, mappings recomputed, the absence question, answer status, depth of read, per-question needs,
chained questions, relation rules, sameness and obstruction records, the statistics view, the two-route check
and the leak check for everything new. Real lab volumes unless a record is labelled FIXTURE."""
import hashlib
import json
import os
import random
import shutil

from common import B, C, J, LAB, copy_lab, fixture_run, fixture_world, tmpdir
import colfile
import door as D
import extras as X
import projection as P
import schema as S
import tuples as T
import validate as V

HYP = "hyp:" + C.DANDELION_HYP
FORBIDDEN_KEYS = {"seq", "sum", "src", "via", "visibility", "off", "len", "total", "count", "hidden", "built_from",
                  "needs", "domain_size", "null_why"}


def _walk(v, strings, keys, dicts):
    if isinstance(v, dict):
        dicts.append(v)
        for k, x in v.items():
            keys.add(k)
            _walk(x, strings, keys, dicts)
    elif isinstance(v, list):
        for x in v:
            _walk(x, strings, keys, dicts)
    elif isinstance(v, str):
        strings.add(v)


def _hidden(view):
    declared = {rid for rid, r in view.current.items() if r.get("visibility") != "du"}
    hidden = set(declared)
    for rid, r in view.current.items():
        if view.kind[rid] == "rel" and (r["from"] in declared or r["to"] in declared):
            hidden.add(rid)
        if view.kind[rid] == "member" and r["br"] in declared:
            hidden.add(rid)
    return hidden


def _norm(rec):
    """A record as the journal line holds it: no reader bookkeeping, no defaulted revision number."""
    out = {k: v for k, v in rec.items() if not k.startswith("_")}
    if out.get("rev") == 1:
        out.pop("rev")
    return out


def _same(a, b):
    a, b = dict(a, args=None), dict(b, args=None)
    return a == b


FRESH = {}


def tier1(t, view):
    # ---- a second run on unchanged sources writes nothing
    tmp = tmpdir()
    d1, s1, _, _ = B.gather(4000, 10000, tmp)
    d2, s2, _, p2 = B.gather(4000, 10000, tmp)
    J.run_conversion(tmp, "stable-1", d1, s1, list(B.VOLUMES), owner_prefix="to_dux1/")
    c2 = J.run_conversion(tmp, "stable-2", d2, s2, list(B.VOLUMES), owner_prefix="to_dux1/")
    FRESH["rt"] = B.round_trip(J.load_view(tmp), p2)
    same = all(s1[k]["sha256"] == s2[k]["sha256"] for k in s1)
    if same:
        t.ok("stability.second_run_writes_no_tombstone_or_rev",
             c2["tombstone"] == 0 and c2["rev"] == 0 and c2["new"] == 0,
             "two reads of unchanged sources (fingerprints equal); second run wrote %s" % c2)
    else:
        changed = [k for k in s1 if s1[k]["sha256"] != s2[k]["sha256"]]
        t.ok("stability.second_run_writes_no_tombstone_or_rev", c2["tombstone"] == 0,
             "the live system changed %s between the two reads, so revisions are real changes (%d rev, %d new); "
             "tombstones: %d" % (changed, c2["rev"], c2["new"], c2["tombstone"]))
    pin = B.load_pin()
    t.ok("stability.sample_is_pinned", len(pin["fragment_ids"]) == len(set(pin["fragment_ids"])) > 0
         and len([r for r in d1["memory"] if r.get("t") == "EXPERIENCE/1"]) <= len(pin["fragment_ids"])
         and len(d1["tuples"]) == len(d2["tuples"]),
         "%d fragment ids and tuple bytes %d-%d fixed in sample_pin.json"
         % (len(pin["fragment_ids"]), pin["tuples"]["byte_start"], pin["tuples"]["byte_end"]))

    # ---- the schema volume
    sch = [r for r in view.current.values() if r["_volume"] == "schema"]
    by_t = {}
    for r in sch:
        by_t.setdefault(r.get("t"), []).append(r)
    used = {r["t"].split("/")[0] for r in view.current.values() if "t" in r}
    typed = {r["body"]["name"] for r in by_t.get("PAYLOAD_TYPE/1", [])}
    sp = {r["id"]: r for r in by_t.get("SPACE/1", [])}
    roster = ["place", "weather", "fire", "cat_mood", "cat_activity", "cat_location", "book", "garden_bed",
              "listening_piece", "tension_bin", "affect_quadrant", "sound_sig"]
    ok = (used <= typed and len(by_t.get("REL_TYPE/1", [])) >= 15 and len(by_t.get("TUPLE_TYPE/1", [])) == 1
          and all("space:" + n in sp for n in roster + ["standpoint", "sound", "affect", "body"])
          and sp["space:place"]["domain"] == ["study", "garden", "wood", "shore"]
          and sp["space:standpoint"]["parent"]["space"] == "space:place"
          and sp["space:garden_bed"]["parent"]["space"] == "space:place"
          and len(sp["space:sound"]["axes"]) == 6 and len(by_t.get("MAPPING/1", [])) >= 8
          and len(by_t.get("PROJECTION/1", [])) >= 7 and len(by_t.get("QUESTION/1", [])) >= 9
          and len(by_t.get("REL_RULE/1", [])) >= 3
          and all(r["visibility"] == "lab" for r in sch))
    rt = {r["body"]["name"]: r["body"] for r in by_t.get("REL_TYPE/1", [])}
    ok = ok and rt["SUPERSEDES"]["chains"] is True and rt["SUPPORTS"]["chains"] is False
    t.ok("schema.volume_holds_the_vocabulary", ok,
         "%d ordinary records: %s; every payload type in use has a record: %s"
         % (len(sch), {k: len(v) for k, v in sorted(by_t.items())}, used <= typed))

    # ---- a new type is a record appended to the schema volume (FIXTURE)
    tmp = tmpdir()
    world = fixture_world()
    recs, _ = C.world_records(world)
    newrec = {"k": "block", "id": "fixture:new_type_1", "t": "FIXTURE_NEW/1", "by": "script", "via": "fixture",
              "visibility": "lab", "body": {"note": "FIXTURE record of a type the code does not know"}}
    J.run_conversion(tmp, "f1", {"world": recs + [newrec], "schema": []}, {}, ["world", "schema"])
    refused = V.validate_dir(tmp).has("V12")
    decl = {"k": "block", "id": "type:FIXTURE_NEW", "t": "PAYLOAD_TYPE/1", "by": "script", "via": "fixture",
            "visibility": "lab", "body": {"name": "FIXTURE_NEW", "versions": [1]}}
    J.run_conversion(tmp, "f2", {"world": recs + [newrec], "schema": [decl]}, {}, ["world", "schema"])
    rep = V.validate_dir(tmp)
    t.ok("schema.new_type_is_a_record", refused and rep.ok and "FIXTURE_NEW" not in J.TYPES,
         "FIXTURE type refused (V12) until a PAYLOAD_TYPE record for it was appended to the schema volume; "
         "then the folder validates: %s; the code's own registry was not touched" % rep.ok)

    # ---- the validator refuses a chain its rel_type forbids (FIXTURE), and accepts the real one
    def chain_case(rels, extra):
        d = tmpdir()
        J.run_conversion(d, "f1", {"world": recs + rels + [extra]}, {}, ["world"])
        return V.validate_dir(d)
    obs = sorted(r["id"] for r in recs if r["t"] == "OBSERVATION/1")[:3]
    base = {"k": "rel", "by": "script", "via": "fixture", "visibility": "lab", "status": "candidate",
            "tier": "asserted"}
    sup = [dict(base, id="rel:fixture:s1", t="SUPPORTS/1", **{"from": obs[0], "to": obs[1]}),
           dict(base, id="rel:fixture:s2", t="SUPPORTS/1", **{"from": obs[1], "to": obs[2]})]
    bad = chain_case(sup, dict(base, id="rel:fixture:s_chain", t="SUPPORTS/1", chain=["rel:fixture:s1", "rel:fixture:s2"],
                               **{"from": obs[0], "to": obs[2]}))
    ss = [dict(r, t="SUPERSEDES/1", id=r["id"].replace(":s", ":x")) for r in sup]
    good = chain_case(ss, dict(base, id="rel:fixture:x_chain", t="SUPERSEDES/1",
                               chain=["rel:fixture:x1", "rel:fixture:x2"], **{"from": obs[0], "to": obs[2]}))
    broken = chain_case(ss, dict(base, id="rel:fixture:x_chain", t="SUPERSEDES/1",
                                 chain=["rel:fixture:x2", "rel:fixture:x1"], **{"from": obs[0], "to": obs[2]}))
    high = chain_case(sup, dict(base, id="rel:fixture:s3", t="SUPPORTS/1", tier="causes",
                                **{"from": obs[0], "to": obs[2]}))
    real = [r for r in view.current.values() if r.get("chain")]
    t.ok("schema.forbidden_chain_refused", bad.has("V13") and good.ok and broken.has("V13") and high.has("V13")
         and len(real) >= 1 and all(len(r["chain"]) >= 2 for r in real) and V.validate_dir(LAB).ok,
         "FIXTURE: a SUPPORTS chain refused (V13), a SUPERSEDES chain accepted, an out-of-order chain refused, "
         "a tier above the ceiling refused; real: %d derived SUPERSEDES chain (%d links) validates"
         % (len(real), len(real[0]["chain"]) if real else 0))

    # ---- an empty value says why
    tups = [r for r in view.current.values() if r.get("t") == "TUPLE/1"]
    sun_null = [r for r in tups if "sun" in r["body"]["own"] and r["body"]["own"]["sun"] is None]
    sun_ok = all(r.get("null_why", {}).get("sun") == "does_not_apply" for r in sun_null)
    wrong = [r for r in tups if "sun" in r.get("null_why", {}) and r["body"]["own"].get("sun") is not None]
    catnull = [r for r in tups if view.current[r["body"]["scene"]]["body"].get("cat_at", 0) is None]
    cat_ok = all(r.get("null_why", {}).get("cat_at") == "does_not_apply" for r in catnull)
    unknown = [r for r in tups if r["body"]["own"].get("cat_ref", 0) is None]
    unk_ok = all("cat_ref" not in r.get("null_why", {}) for r in unknown)
    t.ok("nulls.say_why_where_the_source_tells", len(sun_null) > 0 and sun_ok and not wrong and cat_ok and unk_ok,
         "%d tuples with sun null are marked does_not_apply (the sun is down); %d with cat_at null likewise (the "
         "cat is not kept); %d null cat_ref values carry no reason, which reads as unknown"
         % (len(sun_null), len(catnull), len(unknown)))

    # ---- a record that moved between volumes (D-1134: the full test, tombstone clause included)
    moved = ["space:affect", "space:body", "space:place", "space:weather"]
    dyn_tombs = sum(1 for seq, rid, k, off, ln, counted in view.lines["dynamics"] if k == "tombstone")
    # The lab was rebuilt in ONE run (DuX1 rename, J-5175), so the real move across the 2026-11-20 runs is not in
    # its history: that clause applies to the lab only when it has more than one run. The move itself is proved
    # for real on a fixture folder below, in two real runs, whatever the lab holds.
    nruns = len((J.read_manifest(LAB) or {}).get("runs", []))
    held = any(rid in moved for seq, rid, *_ in view.lines["dynamics"])   # J-5711: later runs of a post-rename lab never had them
    history_ok = dyn_tombs >= 4 or nruns <= 1 or not held
    fx = _moved_fixture()
    t.ok("history.record_moved_between_volumes", all(view.current[m]["_volume"] == "schema" for m in moved)
         and history_ok and fx["ok"],
         "the four Phase 0 spaces are current in `schema`; lab `dynamics` holds %d tombstones over %d run(s)%s; "
         "FIXTURE: %s" % (dyn_tombs, nruns, "" if nruns > 1 else " (lab history clause not applicable)", fx["detail"]))


def _moved_fixture():
    """FIXTURE: one space record is converted into `dynamics` in run 1, then produced by `schema` in run 2. The
    old copy must be tombstoned in `dynamics`, the record current in `schema`, the old line kept, and the
    folder must validate. Two runs, really performed in a temp folder."""
    tmp = tmpdir()
    sp = {"k": "space", "id": "space:fixture_moved", "t": "SPACE/1", "by": "script", "via": "to_dux1/fixture",
          "visibility": "lab", "status": "established", "kind": "discrete", "axes": ["x"], "domain": ["a", "b"]}
    stay = dict(sp, id="space:fixture_stays")
    vols = ["dynamics", "schema"]
    J.run_conversion(tmp, "mv-1", {"dynamics": [sp, stay], "schema": []}, {}, vols, owner_prefix="to_dux1/")
    v1 = J.load_view(tmp)
    before = v1.current.get(sp["id"], {}).get("_volume")
    c2 = J.run_conversion(tmp, "mv-2", {"dynamics": [stay], "schema": [sp]}, {}, vols, owner_prefix="to_dux1/")
    v2 = J.load_view(tmp)
    tombs = [r for seq, rid, k, off, ln, counted in v2.lines["dynamics"] if k == "tombstone"
             for r in [rid]]
    tomb_of = [ln["rec"]["of"] for ln in J.scan(J.volume_path(tmp, "dynamics")) if ln["rec"] and ln["rec"].get("k") == "tombstone"]
    kept_line = any(ln["rec"] and ln["rec"].get("id") == sp["id"] and ln["rec"].get("k") == "space"
                    for ln in J.scan(J.volume_path(tmp, "dynamics")))
    nr = len(J.read_manifest(tmp)["runs"])
    rep = V.validate_dir(tmp)
    checks = {"two runs": nr == 2, "was in dynamics after run 1": before == "dynamics",
              "current in schema after run 2": v2.current.get(sp["id"], {}).get("_volume") == "schema",
              "tombstone of it in dynamics": tomb_of == [sp["id"]] and len(tombs) == 1,
              "old line kept": kept_line, "the other record stayed": v2.current[stay["id"]]["_volume"] == "dynamics",
              "run 2 wrote one new and one tombstone": c2["new"] == 1 and c2["tombstone"] == 1,
              "validates": rep.ok}
    bad = [k for k, v in checks.items() if not v]
    return {"ok": not bad, "detail": ("moved across 2 runs: tombstone in dynamics, record current in schema, old line kept, "
                                      "validates" if not bad else "FAILED: " + ", ".join(bad))}


def tier2(t, view):
    pin = B.load_pin()
    located, sha, nbytes = T.read_rows(C.TUPLES_SRC, pin["tuples"]["byte_start"], pin["tuples"]["byte_end"])
    back = T.tuples_to_json(view)
    bad = sum(1 for off, n, row in located if back.get(off) != row) + abs(len(back) - len(located))
    ttype = view.current["tupletype:experienced"]["body"]
    cols = T.read_column_tuples(LAB, ttype["column_file"])
    bad_c = sum(1 for off, n, row in located if cols.get("tup:%d" % off) != row) + abs(len(cols) - len(located))
    t.ok("tuples.roundtrip_journal_and_column_files", bad == 0 and bad_c == 0 and len(located) > 0,
         "%d source rows re-read from the live log: %d differ from the journal export, %d from the column files "
         "(derived fields and nulls included)" % (len(located), bad, bad_c))

    blocks = [r for r in view.current.values() if r.get("t") in ("SCENE/1", "OBJECTS_STATE/1", "BODY_STATE/1")]
    by_type = {}
    for r in blocks:
        by_type[r["t"]] = by_type.get(r["t"], 0) + 1
    hashed = all(r["id"].split(":")[1] == hashlib.sha256(J.canon(
        r["body"] if r["t"] == "SCENE/1" else list(r["body"].values())[0]).encode("utf-8")).hexdigest()[:16]
        for r in blocks)
    alone = all(not any(isinstance(v, str) and v.split(":")[0] in ("scene", "ostate", "bstate", "tup")
                        for v in r["body"].values()) for r in blocks)
    tups = [r for r in view.current.values() if r.get("t") == "TUPLE/1"]
    resolve = all(view.current.get(r["body"]["scene"], {}).get("t") == "SCENE/1" for r in tups)
    stored = [r for r in view.current.values() if view.kind[r["id"]] == "rel"
              and (r["from"].startswith("tup:") and r["to"].startswith("scene:")) and r["t"] not in
              ("UNSETTLED/1", "DISPUTED/1")]
    t.ok("tuples.shared_blocks_stand_alone", hashed and alone and resolve and not stored and len(blocks) > 0,
         "%s for %d tuples; every block id is the hash of its own content, no block points at another record, "
         "every tuple's scene resolves, and no tuple-in-scene relation line is stored (%d)"
         % (by_type, len(tups), len(stored)))

    with open(os.path.join(LAB, ttype["column_file"]["file"]), "rb") as f:
        names = colfile.column_names(f.read())
    top = []
    for n in names:
        if n.split(".")[0] not in top:
            top.append(n.split(".")[0])
    want = ttype["column_file"]["columns"]
    own = [m["name"] for m in ttype["members"] if m["stored_in"] == "own"]
    t.ok("tuples.column_layout_from_tuple_type", top == want
         and want[4:] == own + ttype["column_file"]["inline_when_not_a_block"],
         "column file columns equal the TUPLE_TYPE record's layout: %d columns, %d of them the tuple's own members"
         % (len(top), len(own)))

    counts, findings = V.mapping_findings(LAB, view)
    exact = all(counts[m]["contradict"] == 0 and counts[m]["unsettled"] == 0
                for m in ("map:at_study", "map:at_garden", "map:at_shore", "map:at_wood", "map:n_sounds"))
    rels = {r["id"] for r in view.current.values() if r.get("t") in ("UNSETTLED/1", "DISPUTED/1")
            and "obstruction" in r["body"] and "mapping" in r["body"]["obstruction"]}
    want_rels = {"rel:%s:%s:%s" % ("disputed" if f["outcome"] == "contradict" else "unsettled",
                                   f["mapping"].split(":")[1], f["id"]) for f in findings}
    maps = {rid: r["body"] for rid, r in view.current.items() if r.get("t") == "MAPPING/1"}
    frow = {"ts": 1.0, "place": "study", "at_study": 0, "sounds": ["FIXTURE"], "n_sounds": 1, "thought": "FIXTURE row"}
    fc, ff = T.check_mappings([(0, 10, frow)], maps)
    tmp = tmpdir()
    J.run_conversion(tmp, "f1", {"tuples": T.tuple_records([(0, 10, frow)])}, {}, ["tuples"])
    kept = T.tuples_to_json(J.load_view(tmp)).get(0) == frow
    t.ok("mappings.recomputed_and_reported", exact and rels == want_rels
         and [f["mapping"] for f in ff if f["outcome"] == "contradict"] == ["map:at_study"] and kept
         and all(m["contract"] in S.CONTRACT_RANK for m in maps.values()),
         "%d mappings, each with a conservation contract; %d stored values recomputed; %d findings, all written "
         "as relations by script (%s); FIXTURE row with a wrong at_study is reported and still exported unchanged"
         % (len(maps), sum(sum(c.values()) for c in counts.values()), len(findings),
            {m: {k: v for k, v in c.items() if v and k != "agree"} for m, c in counts.items()
             if c["contradict"] or c["unsettled"]}))

    lab = D.Door(LAB, "lab")
    a = lab.absent("space:standpoint")
    have = {(view.current[r["body"]["scene"]]["body"]["place"], view.current[r["body"]["scene"]]["body"]["standpoint"])
            for r in tups}
    dom = view.current["space:standpoint"]["domain"]
    slow = [v for v in dom if tuple(v) not in have]
    b = lab.absent("space:weather")
    c = lab.absent("space:book")
    t.ok("tuples.absence_question", [i["value"] for i in a["items"]] == slow and len(slow) > 0
         and a["status"] == "multiple" and b["status"] in ("multiple", "unique") and c["status"] == "insufficient",
         "%d of %d declared (place, standpoint) pairs have no tuple in the sample, equal to a slow scan; %d of %d "
         "declared weathers have none; values seen outside the declared domain: %s; an open space (book) answers "
         "insufficient" % (len(slow), len(dom), len(b["items"]), b["domain_size"],
                           a["outside_declared_domain"] + b["outside_declared_domain"]))
    lab.close()

    # ---- damage in the new volumes
    tmp = tmpdir()
    orphan = {"k": "block", "id": "tup:0", "t": "TUPLE/1", "by": "instrument", "via": "fixture", "visibility": "lab",
              "body": {"scene": "scene:fixture_missing", "objects_state": None, "body_state": None,
                       "own": {"thought": "FIXTURE tuple whose scene block is missing"}}}
    J.run_conversion(tmp, "f1", {"tuples": [orphan]}, {}, ["tuples"])
    dangling = V.validate_dir(tmp).has("V06", "tuples")
    tmp = copy_lab(tmpdir())
    path = os.path.join(tmp, "tuples.dux1")
    with open(path, "r+b") as f:
        f.truncate(os.path.getsize(path) - 30)
    cut = V.validate_dir(tmp).has("V02", "tuples")
    shutil.copy2(os.path.join(LAB, "tuples.dux1"), path)
    os.remove(os.path.join(tmp, "schema.dux1"))
    rep = V.validate_dir(tmp)
    refused = False
    try:
        P.build(tmp, os.path.join(tmp, "p.sqlite"))
    except RuntimeError:
        refused = True
    t.ok("damage.new_volumes", dangling and cut and rep.has("V08", "schema") and refused,
         "FIXTURE tuple naming a missing scene: V06 %s; cut tuple volume: V02 %s; deleted schema volume: V08 %s "
         "and the projection is refused %s" % (dangling, cut, rep.has("V08", "schema"), refused))


def tier3(t, view):
    hidden = _hidden(view)
    lab = D.Door(LAB, "lab")
    du = D.Door(LAB, "du")
    dup = sorted(r["id"] for r in view.current.values() if r.get("t") == "SAME_IN/1"
                 and r["id"].startswith("rel:same_in:observation_id:"))   # same-text SAME_IN (D-1231) is another respect
    first = [view.current[d]["to"] for d in dup]

    # ---- sameness and obstruction records
    ok = len(dup) == 5
    n_fields = 0
    for d in dup:
        r = view.current[d]
        ok = ok and r["body"]["respect"] == "observation_id" and r["body"]["exact"] is True \
            and r["by"] == "script" and r["visibility"] == "lab"
        dis = view.current.get(d.replace("same_in", "disputed"))
        if not r["body"]["other_fields_agree"]:
            ob = (dis or {}).get("body", {}).get("obstruction", {})
            a_, b_ = ob.get("records", [None, None])
            ok = ok and dis is not None and dis["claim_status"] == "disputed" and all(
                f["says"][a_] == view.current[a_]["body"].get(f["field"])
                and f["says"][b_] == view.current[b_]["body"].get(f["field"]) for f in ob["fields"]) and ob["fields"]
            n_fields += len(ob.get("fields", []))
        else:
            ok = ok and dis is None
    scene_rule = view.current["relrule:same_in_scene"]["body"]
    t.ok("sameness.in_a_named_respect_with_obstruction", ok and scene_rule["respect"] == "scene"
         and scene_rule["exact"] is True,
         "%d SAME_IN relations for the duplicate observation ids, each naming its respect and exactness; %d "
         "disagreeing fields written into DISPUTED obstruction records, both rows left as the source wrote "
         "them; tuples sharing a scene are SAME_IN by rule (respect: scene), not stored" % (len(dup), n_fields))

    # ---- status
    a_unique = lab.get(HYP)
    a_multi = lab.around(view.current[HYP]["times"]["interpretation"], 600, 50)
    a_none = lab.get("nope:none")
    a_hid = du.get("tupletype:experienced")
    a_inc = lab.get(first[0]) if first else {"status": None}
    a_du = du.get(first[0]) if first else {"status": None}
    t.ok("door.every_answer_has_a_status", a_unique["status"] == "unique" and a_multi["status"] == "multiple"
         and a_none["status"] == "insufficient" and a_hid["status"] == "insufficient" and _same(
             a_hid, du.get("nope:none")) and a_inc["status"] == "inconsistent"
         and a_inc["contradictions"][0]["body"]["obstruction"]["fields"] and a_du["status"] == "unique"
         and "contradictions" not in a_du,
         "unique, multiple, insufficient (missing; and hidden, for du, identical), inconsistent (the duplicate "
         "observation id returns its obstruction to lab; du, who cannot read script findings, gets unique)")

    # ---- depth: id and envelope never open the journal
    bare = tmpdir()
    for f in (J.MANIFEST, P.NAME):
        shutil.copy2(os.path.join(LAB, f), os.path.join(bare, f))
    d0 = D.Door(bare, "lab")
    d1 = D.Door(bare, "du")
    e = d0.get(HYP, "envelope")
    i = d0.get(HYP, "id")
    ar = d0.around(view.current[HYP]["times"]["interpretation"], 600, 50, "envelope")
    e_du = d1.get(HYP, "envelope")
    body = d0.get(HYP, "body")
    env = e["items"][0] if e["items"] else {}
    # D-1232 (ruling C): with the volume file gone the lab reader keeps the projection's answer, with a note, and
    # reader du gets `not found` at every depth (the answer an unknown id gets)
    never_du = d1.get("hyp:no-such-id", "envelope")
    t.ok("door.depth_id_and_envelope_never_open_the_journal", e["status"] == "partial" and i["items"] == [{"id": HYP}]
         and e["missing"] == i["missing"] == ["volume world is missing"] and "projection" in e.get("note", "")
         and env.get("t") == "HYPOTHESIS/1" and env.get("by") == "du" and "body" not in env
         and ar["status"] == "multiple" and d0.opened == [] and d1.opened == []
         and e_du["items"] == [] and e_du["missing"] == D.NOT_FOUND and e_du["status"] == never_du["status"]
         and "volume" not in str(e_du) and d1.get(HYP, "id")["items"] == []
         and body["status"] == "partial" and body["items"] == [] and body["missing"] == ["volume world is missing"],
         "folder with the projection and no volume files: the lab reader gets depth id and envelope from the "
         "projection with a note (%d envelopes around the hypothesis), no file opened; reader du gets not found at "
         "every depth; depth body answers partial and names the part: %s" % (len(ar["items"]), body["missing"]))
    d0.close()
    d1.close()
    tup = sorted(r["id"] for r in view.current.values() if r.get("t") == "TUPLE/1")[5]
    full = lab.get(tup, "full")
    src = view.current[tup]["src"]
    raw = json.loads(C.read_range(C.TUPLES_SRC, src["byte_start"], src["byte_start"] + src["byte_len"]))
    t.ok("door.depth_full_expands_shared_blocks", full["items"][0].get("expanded") == raw
         and "expanded" not in lab.get(tup, "body")["items"][0],
         "depth full returns the tuple with its scene, object and body blocks expanded: equal to the source row")

    # ---- a question opens only what it needs; a missing or damaged volume gives partial
    tmp = copy_lab(tmpdir())
    shutil.copy2(os.path.join(LAB, P.NAME), os.path.join(tmp, P.NAME))
    os.remove(os.path.join(tmp, "tuples.dux1"))
    d = D.Door(tmp, "lab")
    g = d.get(HYP)
    only = list(d.opened)
    ta = d.tuples_at(place="study", limit=5)
    rl = d.related(tup, "relrule:tuple_in_scene", depth="id")
    st = d.stats("tuples")
    ev = d.evidence_for(HYP, 2, 200)
    links_path = os.path.join(tmp, "links.dux1")
    with open(links_path, "rb") as f:
        data = f.read()
    with open(links_path, "wb") as f:
        at = data.rfind(b"time window + word match")
        f.write(data[:at] + b"time window + word patch" + data[at + 24:])
    d.close()
    d = D.Door(tmp, "lab")
    dm = d.get("br:script:time_word:" + C.DANDELION_HYP)
    d.close()
    need = view.current["q:tuples_at"]["body"]
    t.ok("door.opens_only_what_the_question_needs", g["status"] == "unique" and only == ["world"]
         and ta["status"] == "partial" and "volume tuples is missing" in ta["missing"] and ta["items"] == []
         and rl["status"] == "unique" and st["status"] == "unique" and ev["status"] in ("multiple", "unique")
         and dm["status"] == "partial" and dm["missing"] == ["volume links is damaged"]
         and need["volumes"] == ["tuples"] and need["projections"] == ["proj:tuple_ix"],
         "tuple volume deleted: get(hypothesis) is unique and opened only %s; tuples_at is partial and names "
         "%s; tuple-in-scene at depth id and the statistics view still answer from the projection; a damaged "
         "line in `links` gives partial naming %s; the needs come from the catalogue record q:tuples_at"
         % (only, ta["missing"], dm["missing"]))

    # ---- relation rules are evaluated, not stored
    scene = view.current[tup]["body"]["scene"]
    r1 = lab.related(tup, "relrule:tuple_in_scene")
    r2 = lab.related(scene, "relrule:tuple_in_scene", limit=200, depth="id")
    r3 = lab.related(tup, "relrule:same_in_scene", limit=200, depth="id")
    tups = {r["id"]: r for r in view.current.values() if r.get("t") == "TUPLE/1"}
    slow = sorted((r["times"]["experienced"], rid) for rid, r in tups.items() if r["body"]["scene"] == scene)
    slow_ids = [rid for _, rid in slow][:200]
    t0 = view.current[HYP]["times"]["interpretation"]
    r4 = du.related(HYP, "relrule:within_seconds", limit=200, depth="id")
    slow4 = sorted((P._ts(r), rid) for rid, r in view.current.items() if rid not in hidden and rid != HYP
                   and P._ts(r) is not None and abs(P._ts(r) - t0) <= 600.0)
    t.ok("door.relation_rules_evaluated_not_stored", r1["items"][0]["id"] == scene
         and r1["items"][0]["link"]["stored"] is False and [i["id"] for i in r2["items"]] == slow_ids
         and [i["id"] for i in r3["items"]] == [x for x in slow_ids if x != tup][:200]
         and all(i["link"].get("respect") == "scene" for i in r3["items"])
         and [i["id"] for i in r4["items"]] == [rid for _, rid in slow4][:200],
         "tuple -> its scene by rule; scene -> its %d tuples and same-in-scene partners equal a slow scan of the "
         "journal; within-600-seconds for reader du returns %d visible records, equal to a slow scan; every link "
         "says stored: false with the rule id and version" % (len(r2["items"]), len(r4["items"])))

    # ---- chained question
    steps = [{"q": "find_word", "args": {"word": "dandelion", "limit": 50}},
             {"q": "evidence_for", "args": {"id": "$prev", "max_hops": 1, "limit": 20}}]
    cl, cd = lab.chain(steps), du.chain(steps)
    s2, k2, d2 = set(), set(), []
    _walk(dict(cd, args=None), s2, k2, d2)
    seed = [i["id"] for i in du.find_word("dandelion", 50)["items"]][:D.MAX_CARRY]
    slow_ids = set()
    for sid in seed:
        slow_ids |= {i["id"] for i in du.evidence_for(sid, 1, 20)["items"]}
    too_long = lab.chain(steps * 3)
    t.ok("door.chained_question", cl["status"] in ("multiple", "unique") and len(cl["steps"]) == 2
         and cl["steps"][0]["needs"]["projections"] == view.current["q:find_word"]["body"]["projections"]
         and {i["id"] for i in cd["items"]} == slow_ids and not (s2 & hidden) and "needs" not in k2
         and too_long["status"] == "insufficient" and 0 < len(cd["items"]) <= D.MAX_CARRY * 20,
         "find_word -> evidence_for: lab reaches %d records, du %d (equal to running the steps by hand); "
         "visibility applied in each step (0 hidden ids in the du answer); the plan is read from the catalogue; "
         "a chain of %d steps is refused" % (len(cl["items"]), len(cd["items"]), len(steps * 3)))

    # ---- statistics view
    st = lab.stats("tuples")["items"][0]
    slow_stats = P.volume_stats(view)
    per = {}
    for r in tups.values():
        per[r["body"]["scene"]] = per.get(r["body"]["scene"], 0) + 1
    t.ok("stats.view_is_derived_versioned_and_lab_only", st == slow_stats["tuples"]
         and st["tuples_per_scene"]["scenes"] == len(per) and st["stats_version"] == P.STATS_VERSION
         and all(lab.stats(v)["items"][0] == slow_stats[v] for v in slow_stats)
         and _same(du.stats("tuples"), du.stats("no_such_volume")) and du.stats("world")["status"] == "insufficient",
         "per-volume counts, distinct values, ranges and counts per scene (%d scenes, %d with one tuple, largest "
         "%d) equal a recomputation from the journal; reader du gets insufficient for any volume"
         % (len(per), st["tuples_per_scene"]["scenes_with_one_tuple"], st["tuples_per_scene"]["max"]))

    # ---- two routes: every projection answer equals a slow scan of the journal
    rng = random.Random(20261121)
    ids = sorted(view.current)
    sample = rng.sample(ids, 400)
    bad = 0
    for rid in sample:
        got = lab.get(rid)["items"]
        bad += got != [_norm(view.current[rid])]
        got = du.get(rid)["items"]
        if rid in hidden:
            bad += got != []
        else:
            rec = view.current[rid]
            want = {k: rec[k] for k in D.DU_FIELDS if k in rec}
            if want.get("rev") == 1 and "rev" not in _norm(rec):
                want.pop("rev")
            if want.get("k") == "rev":
                want["k"] = rec.get("of_kind")
            for lst in ("add", "remove"):
                if lst in want:
                    want[lst] = [m for m in want[lst] if m not in hidden]
            bad += got != [want]
        env = lab.get(rid, "envelope")["items"][0]
        want = {x: view.current[rid][x] for x in P.ENV_KEYS if x in view.current[rid]}
        if want.get("k") == "rev":
            want["k"] = view.current[rid].get("of_kind")
        bad += env != want
    edges_bad = 0
    anchors = [r for r in sample if view.kind[r] == "block"][:120]
    for rid in anchors:
        got = sorted((i["id"], i["link"]["rel"]) for i in lab.evidence_for(rid, 1, 200)["items"])
        want = set()
        for xid, r in view.current.items():
            if view.kind[xid] == "rel" and rid in (r["from"], r["to"]):
                other = r["to"] if r["from"] == rid else r["from"]
                if other != rid and other in view.current:
                    want.add((other, xid))
        for bid, members in view.members.items():
            if bid in view.current and rid in members:
                want.add((bid, bid))
        for m in view.members.get(rid, []):
            if m in view.current:
                want.add((m, rid))
        first_link = {}
        for other, rel in sorted(want):
            first_link.setdefault(other, rel)
        if len(want) <= 200:
            edges_bad += sorted(first_link.items()) != got
    t.ok("tworoute.projection_equals_journal_scan", bad == 0 and edges_bad == 0,
         "%d ids: get as lab, get as du and the envelope each compared with the record folded from a full scan "
         "of the journal (%d differences); one-hop evidence for %d of them compared with a scan of the relation "
         "and member records (%d differences)" % (len(sample), bad, len(anchors), edges_bad))

    # ---- leak: everything new, as reader du
    new_hidden = [rid for rid in sorted(hidden) if view.current[rid]["_volume"] in ("schema", "tuples", "links")
                  or view.kind[rid] in ("measure", "geom", "pattern", "space")
                  or view.current[rid]["_volume"] not in ("world", "memory")]
    probe = rng.sample(new_hidden, min(300, len(new_hidden)))
    kinds = sorted({view.current[r].get("t", view.kind[r]) for r in new_hidden})
    same = total = 0
    for rid in probe:
        for depth in D.DEPTHS:
            total += 1
            same += _same(du.get(rid, depth), du.get("nope:none", depth))
        for rule in ("relrule:tuple_in_scene", "relrule:same_in_scene", "relrule:within_seconds"):
            total += 1
            same += _same(du.related(rid, rule), du.related("nope:none", rule))
        total += 2
        same += _same(du.evidence_for(rid, 3, 200), du.evidence_for("nope:none", 3, 200))
        same += _same(du.chain([{"q": "get", "args": {"id": rid}}, {"q": "related", "args": {"id": "$prev",
                      "rule": "relrule:within_seconds"}}]),
                      du.chain([{"q": "get", "args": {"id": "nope:none"}}, {"q": "related", "args": {
                          "id": "$prev", "rule": "relrule:within_seconds"}}]))
    pairs = [(du.tuples_at(place="study"), du.tuples_at(place="no_such_place")),
             (du.tuples_at(scene=scene), du.tuples_at(scene="scene:none")),
             (du.absent("space:standpoint"), du.absent("space:none")),
             (du.stats("tuples"), du.stats("no_such_volume")),
             (du.related(HYP, "relrule:tuple_in_scene"), du.related(HYP, "relrule:no_such_rule")),
             (du.what_changed("tuples", 0, 200), du.what_changed("no_such_volume", 0, 200)),
             (du.what_changed("schema", 0, 200), du.what_changed("no_such_volume", 0, 200)),
             (du.chain([{"q": "tuples_at", "args": {"place": "study"}}]),
              du.chain([{"q": "tuples_at", "args": {"place": "no_such_place"}}]))]
    pair_ok = sum(_same(a, b) and a["status"] == "insufficient" for a, b in pairs)
    t.ok("leak.hidden_equals_nonexistent_for_everything_new", same == total and pair_ok == len(pairs) and probe,
         "%d hidden records of kinds %s: %d of %d du answers (four depths, three relation rules, evidence, a "
         "chain) are identical to the answer for an id that does not exist; %d of %d lab-only questions answer "
         "insufficient exactly as for a thing that does not exist" % (len(probe), kinds, same, total, pair_ok, len(pairs)))

    answers = [cd, r4, du.related(HYP, "relrule:within_seconds", 200), du.get(HYP, "envelope"), du.get(HYP, "full"),
               du.around(t0, 3600, 200, "envelope"), du.around(t0, 86400, 200, "full"),
               du.find_word("dandelion", 50, "envelope"), du.evidence_for(HYP, 3, 200, "envelope")]
    for f in first:
        answers += [du.get(f), du.evidence_for(f, 2, 200), du.related(f, "relrule:within_seconds", 200)]
    for vol in ("world", "memory"):
        answers.append(du.what_changed(vol, 0, 200, "envelope"))
    strings, keys, dicts = set(), set(), []
    _walk([dict(a, args=None) for a in answers], strings, keys, dicts)
    leaked = strings & hidden
    if leaked:
        print("   leaked:", sorted(leaked)[:5])
    bad_auth = [x for x in dicts if x.get("by") == "world" or (x.get("by") == "script" and x.get("status") == "candidate")]
    bad_t = [x for x in dicts if isinstance(x.get("t"), str) and x["t"].split("/")[0] in
             ("MEASURE", "TUPLE", "SCENE", "MAPPING", "SAME_IN", "DISPUTED", "UNSETTLED", "CONCEPT", "ROLE_PATTERN",
              "TABLET", "THEME", "SOUND_STRING")]
    statuses = {a["status"] for a in answers}
    t.ok("leak.no_hidden_content_in_new_answers", sum(len(a["items"]) for a in answers) > 0 and not leaked
         and not bad_auth and not bad_t and not (keys & FORBIDDEN_KEYS) and "inconsistent" not in statuses
         and "partial" not in statuses,
         "%d du answers through the new depths, rules and chains, %d items: %d hidden ids, %d world or candidate "
         "records, %d lab-only record types, forbidden keys %s; statuses seen %s"
         % (len(answers), sum(len(a["items"]) for a in answers), len(leaked), len(bad_auth), len(bad_t),
            sorted(keys & FORBIDDEN_KEYS), sorted(statuses)))
    lab.close()
    du.close()


def tier4(t, view):
    hidden = _hidden(view)
    rt = FRESH.get("rt", {})
    con = [r for r in view.current.values() if r.get("t") == "CONCEPT/1"]
    ok = len(con) > 0
    n_tab = 0
    for c in con:
        sym = c["labels"][0]
        members = view.members.get("br:concept:" + sym, [])
        tabs = [m for m in members if m.startswith("tablet:")]
        n_tab += len(tabs)
        ok = (ok and members[:1] == [c["id"]] and c["footprint"]["held_in"] == "body.centroid"
              and "centroid" in c["body"] and all(view.current[m]["body"]["symbol"] == sym for m in tabs))
    t.ok("kinds.concept_from_symbol_tables", ok and rt.get("concepts", {}).get("mismatch") == 0,
         "%d concepts keyed by a word, each with labels, a footprint pointer and its manifestations (%d tablets "
         "in all); a fresh read-only conversion of %s exports with %s mismatches"
         % (len(con), n_tab, rt.get("concepts", {}).get("rows"), rt.get("concepts", {}).get("mismatch")))

    geoms = [r for r in view.current.values() if view.kind[r["id"]] == "geom"]
    bad = pts = 0
    for g in geoms:
        for off, point in zip(g["src"]["row_offsets"], g["body"]["points"]):
            with open(X.STRINGS_SRC, "rb") as f:
                f.seek(off)
                row = json.loads(f.readline())
            pts += 1
            bad += (point != [row["elapsed_s"]] + [row["point"].get(a) for a in g["body"]["axes"]]
                    or row["key"] != g["body"]["sound"])
    t.ok("kinds.geom_sound_string_paths", len(geoms) > 0 and bad == 0 and all(
        g["body"]["shape"] == "path" and g["body"]["space"] in view.current and len(g["body"]["axes"]) == 6
        and g["body"]["constructed"]["preserves"] for g in geoms),
        "%d paths in space:sound, %d points, each equal to its source row re-read from the live log (%d differ); "
        "each says how it was constructed and what it preserves" % (len(geoms), pts, bad))

    meas = [r for r in view.current.values() if view.kind[r["id"]] == "measure"]
    built = J.last_run(LAB)["sources"]
    moved = []
    for name, doc, fn in (("trials_doc", X.TRIALS_DOC, X.trial_records), ("sweep_doc", X.SWEEP_DOC, X.sweep_records)):
        with open(os.path.join(C.REPO, doc), "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != built.get(name, {}).get("sha256"):
                moved.append(doc)             # the document was edited since the lab build: check a fresh parse
                fresh = {r["id"]: r for r in fn()[0]}
                meas = [dict(m, src=fresh[m["id"]]["src"]) if m["id"] in fresh else m for m in meas]
    verdicts = {}
    cited = 0
    docs = {}
    for m in meas:
        b = m["body"]
        verdicts[b["verdict"]] = verdicts.get(b["verdict"], 0) + 1
        lines = docs.setdefault(m["src"]["store"], X._doc(m["src"]["store"]))
        line = lines[m["src"]["verdict_line"] - 1] if m["src"].get("verdict_line") else ""
        if "udms_trial" in m["id"]:
            key = "Trial %s" % m["id"].rsplit(":", 1)[1]
        elif m["id"].endswith("overall"):
            key = "LABELS"
        else:
            key = "| %s |" % b.get("space_axis")
        cited += key in line
    fx = tmpdir()
    J.run_conversion(fx, "f1", {"results": [dict(J.public(meas[0]), id="measure:fixture", visibility="du",
                                                 via="fixture")]}, {}, ["results"])
    t.ok("kinds.measure_with_method_bar_and_verdict", len(meas) >= 18 and cited == len(meas)
         and all(m["body"]["method"] and (m["body"]["bar"] or m["body"]["null"]) and m["body"]["verdict_words"]
                 and m["body"]["verdict"] in ("holds", "null", "failed", "withdrawn", None)
                 and m["visibility"] == "lab" for m in meas)
         and verdicts.get("null", 0) >= 4 and verdicts.get(None, 0) >= 1
         and all(n.get("kind") for m in meas for n in m["body"]["numbers"])
         and V.validate_dir(fx).has("V11"),
         ("INFO: %s edited since the lab build, line numbers taken from a fresh parse; " % moved if moved else "") +
         "%d measures parsed from the two documents, every verdict line re-read and found; verdicts %s (null "
         "results kept; None means the document gives no verdict word); every number carries its kind; a "
         "FIXTURE measure marked readable by du is refused (V11)"
         % (len(meas), {str(k): v for k, v in sorted(verdicts.items(), key=lambda kv: str(kv[0]))}))

    pats = [r for r in view.current.values() if view.kind[r["id"]] == "pattern"]
    t.ok("kinds.role_pattern_from_world_events", len(pats) > 0 and rt.get("world_events", {}).get("mismatch") == 0
         and all(p["by"] == "world" and p["visibility"] == "lab" and set(p["body"]["roles"]) >= {"event", "receiver"}
                 and (p["body"]["roles"]["receiver"].get("id") in view.current
                      or p["body"]["roles"]["receiver"].get("resolved") is False) for p in pats),
         "%d world event rows as patterns with named roles (event, receiver, outcome), %d receivers resolved "
         "to a world object record; rows export unchanged"
         % (len(pats), sum(1 for p in pats if p["body"]["roles"]["receiver"].get("id") in view.current)))

    eps = [r for r in view.current.values() if view.kind[r["id"]] == "bracket" and r["id"].startswith("br:part_of:")]
    themes = [r for r in view.current.values() if r.get("t") == "THEME/1"]
    t.ok("scales.brackets_and_summaries_carry_a_scale", len(eps) > 0 and all(e.get("scale") == "episode" for e in eps)
         and len(themes) > 0 and all(x.get("scale") == "theme" and x["built_from"]["contract"] == "many_to_one"
                                     and x["built_from"]["kind"] == "epoch" for x in themes),
         "%d part_of brackets carry scale episode; %d theme blocks carry scale theme and name what they were "
         "built from (%d epoch ids in all, a many-to-one reduction; the epochs themselves are not converted)"
         % (len(eps), len(themes), sum(len(x["built_from"]["ids"] or []) for x in themes)))

    du = D.Door(LAB, "du")
    ids = sorted(rid for rid, r in view.current.items() if r["_volume"] in ("concepts", "results"))
    nothing = du.get("nope:none")
    same = sum(_same(du.get(rid), nothing) and _same(du.evidence_for(rid, 2), du.evidence_for("nope:none", 2))
               for rid in ids)
    answers = []
    for r in (con + pats + geoms + themes)[:40]:
        ts = P._ts(r)
        if ts is not None:
            answers.append(du.around(ts, 3600, 200))
    for vol in ("concepts", "results"):
        answers.append(du.what_changed(vol, 0, 200))
    for w in ("knot", "stillness", "storm", "Koopman", "label"):
        answers.append(du.find_word(w, 200))
    strings, keys, dicts = set(), set(), []
    _walk([dict(a, args=None) for a in answers], strings, keys, dicts)
    du.close()
    t.ok("leak.concept_geom_measure_pattern_hidden_from_du", same == len(ids) and len(ids) > 0
         and not (strings & hidden) and not [x for x in dicts if x.get("by") == "world"],
         "%d of %d records in `concepts` and `results` answer du exactly like an id that does not exist; %d "
         "time, sequence and word questions near them return 0 hidden ids" % (same, len(ids), len(answers)))


def run(t):
    view = J.load_view(LAB)
    tier1(t, view)
    tier2(t, view)
    tier3(t, view)
    tier4(t, view)
