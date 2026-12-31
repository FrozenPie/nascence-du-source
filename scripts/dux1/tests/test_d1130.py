"""D-1130: the five additive spec changes from J-5179, each with its test, and the rule that volumes written
before the change still read and validate. Writes only to temp folders; the lab volumes are copied, never changed."""
import gc
import json
import os
import struct
import subprocess
import sys

from common import C, J, copy_lab, fixture_run, fixture_world, tmpdir
import embedding as E
import fieldids as F
import validate as V

VERIFY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "verify_sums.py")


class Crash(Exception):
    pass


def _extra(rid="fixture:late"):
    return {"k": "block", "id": rid, "t": "EXTERNAL/1", "by": "script", "via": "fixture", "visibility": "lab",
            "status": "candidate", "body": {"note": "FIXTURE record added by the second run"}}


def _ids(view):
    return sorted(view.current)


# ---------------------------------------------------------------- change 1
def change1_sync_order(t):
    world = fixture_world()
    recs, _ = C.world_records(world)
    log = []
    tmp = tmpdir()
    fixture_run(tmp, world, "r1")
    path = J.volume_path(tmp, "world")

    def hook(point):
        with open(path, "rb") as f:
            data = f.read()
        log.append((point, b'"id":"fixture:late"' in data, b'"id":"cp:r2:world"' in data))
    real_fsync = J._fsync
    J.FAULT = hook
    J._fsync = lambda fd: (log.append(("fsync", None, None)), real_fsync(fd))[1]
    try:
        fixture_run(tmp, world, "r2", extra=[_extra()])
    finally:
        J.FAULT, J._fsync = None, real_fsync
    pts = [x for x in log if x[0] != "fsync"]
    names = [p[0] for p in pts]
    order_ok = names == ["segment_synced", "checkpoint_synced", "dir_synced"]
    seg, cp, dr = pts[0], pts[1], pts[2]
    on_disk_ok = (seg[1] and not seg[2]) and (cp[1] and cp[2]) and (dr[1] and dr[2])
    i_seg, i_cp = log.index(seg), log.index(cp)
    fs_before = "fsync" in [x[0] for x in log[:i_seg]] and "fsync" in [x[0] for x in log[i_seg + 1:i_cp]]
    t.ok("d1130.1_sync_order_segment_checkpoint_directory", order_ok and on_disk_ok and fs_before,
         "per volume: fsync, segment_synced (new lines on disk, no checkpoint yet), fsync, checkpoint_synced (checkpoint "
         "on disk), directory sync, dir_synced; observed order %s" % names)

    # kill the writer at each of the three points: reload gives the previous complete run, nothing committed is lost
    results = []
    for point in ("segment_synced", "checkpoint_synced", "dir_synced"):
        d = tmpdir()
        fixture_run(d, world, "r1")
        before = J.load_view(d)
        ids_before = _ids(before)
        manifest_before = json.dumps(J.read_manifest(d), sort_keys=True)

        def kill(p, point=point):
            if p == point:
                raise Crash(p)
        J.FAULT = kill
        crashed = False
        try:
            fixture_run(d, world, "r2", extra=[_extra()])
        except Crash:
            crashed = True
        finally:
            J.FAULT = None
        gc.collect()
        after = J.load_view(d)
        orphan_listed = any(i["rule"] == "V09" for i in after.issues)
        same = _ids(after) == ids_before and json.dumps(J.read_manifest(d), sort_keys=True) == manifest_before
        no_late = "fixture:late" not in after.current
        # recovery: the next run quarantines the orphan range, then writes its own (differently named) record
        counts = fixture_run(d, world, "r3", extra=[_extra("fixture:after_recovery")])
        final = J.load_view(d)
        rep = V.validate_dir(d)
        kept = (set(ids_before) <= set(final.current) and "fixture:after_recovery" in final.current
                and "fixture:late" not in final.current)
        quarantined = counts["quarantined_tail"] > 0 and bool(final.quarantined)
        results.append((point, crashed and same and no_late and orphan_listed and kept and quarantined and rep.ok))
    t.ok("d1130.1_kill_at_each_point_reloads_previous_checkpoint", all(ok for _, ok in results),
         "writer killed after the segment sync, after the checkpoint sync, after the directory sync: each reloads to the "
         "previous complete run with the orphan range listed, the next run quarantines it, no committed record lost, "
         "folder validates: %s" % results)


# ---------------------------------------------------------------- change 2
def _rewrite_header(path, **changes):
    with open(path, "rb") as f:
        lines = f.read().split(b"\n", 1)
    head = json.loads(lines[0])
    head.update(changes)
    with open(path, "wb") as f:
        f.write(json.dumps(head, separators=(",", ":")).encode("utf-8") + b"\n" + lines[1])


def change2_header_features(t):
    world = fixture_world()
    recs, _ = C.world_records(world)
    new_hdr = J.read_header(J.volume_path(_one_volume(recs), "world"))
    t.ok("d1130.2_new_volume_header_carries_version_and_requires",
         new_hdr.get("format_version") == 1 and new_hdr.get("requires") == ["canon_jcs"] and new_hdr.get("dux1") == 1,
         "header of a volume written now: %s" % json.dumps(new_hdr, sort_keys=True))
    results = {}
    for label, change in (("unknown feature", {"requires": ["canon_jcs", "x9"]}),
                          ("newer format_version", {"format_version": 2})):
        d = tmpdir()
        J.run_conversion(d, "r1", {"world": recs, "extra": [_extra()]}, {}, ["world", "extra"])
        _rewrite_header(J.volume_path(d, "extra"), **change)
        view = J.load_view(d)
        rep = V.validate_dir(d)
        refused_loader = ("extra" in view.refused and any(i["rule"] == "V14" and i["volume"] == "extra" for i in view.issues)
                          and "fixture:late" not in view.current and len(view.by_type("OBJECT")) > 0)
        try:
            J.VolumeWriter(d, "extra")
            writer_refused = False
        except IOError as e:
            writer_refused = "refused" in str(e)
        results[label] = refused_loader and rep.has("V14", "extra") and writer_refused
    t.ok("d1130.2_unknown_feature_refused_with_named_error", all(results.values()),
         "a volume whose header requires ['x9'] or names format_version 2 is refused by the loader (V14, none of its records "
         "returned, the other volume still read), by the validator (V14) and by the writer: %s" % results)
    # v1 volumes written before the change: no format_version, no requires
    tmp = copy_lab(tmpdir())
    heads = [J.read_header(J.volume_path(tmp, n)) for n in J.volume_names(tmp)]
    old = all("format_version" not in h and "requires" not in h for h in heads)
    view = J.load_view(tmp)
    rep = V.validate_dir(tmp)
    t.ok("d1130.2_v1_volumes_without_the_fields_still_load", old and not view.issues and not view.refused and rep.ok
         and len(view.by_type("OBJECT")) > 0,
         "%d lab volumes with the old header: %d view issues, validator %d error(s), %d OBJECT records"
         % (len(heads), len(view.issues), len(rep.errors), len(view.by_type("OBJECT"))))


def _one_volume(recs):
    d = tmpdir()
    J.run_conversion(d, "r1", {"world": recs}, {}, ["world"])
    return d


# ---------------------------------------------------------------- change 3
def change3_embeddings(t):
    world = fixture_world()
    recs, _ = C.world_records(world)
    block = sorted(r["id"] for r in recs if r["k"] == "block")[0]
    d = tmpdir()
    vecs = [(0.5, -1.25, 3.0, 0.0), (1.0, 2.0, 3.0, 4.0)]
    raws_a = E.write_array(os.path.join(d, "arr_text_meaning" + E.EXT), "float32", 4, vecs)
    raws_b = E.write_array(os.path.join(d, "arr_felt_state" + E.EXT), "float32", 4, [vecs[1], vecs[0]])
    mk = lambda space, model, ver, file, row, raw, gen: E.embedding_record(
        block, 7, space, model, ver, 4, "float32", "L2", "cosine", gen, file, row, raw)
    ra = mk("text_meaning", "mini-lm", 1, "arr_text_meaning" + E.EXT, 0, raws_a[0], 1700000000.5)
    rb = mk("felt_state", "emo-net", 2, "arr_felt_state" + E.EXT, 1, raws_b[1], 1700000100.0)
    J.run_conversion(d, "r1", {"world": recs + [ra, rb]}, {}, ["world"])
    rep = V.validate_dir(d)
    view = J.load_view(d)
    t.ok("d1130.3_two_models_of_one_block_both_load", rep.ok and len(view.by_type("EMBEDDING")) == 2,
         "two embeddings of block %s under models mini-lm/1 and emo-net/2 validate and load; %d error(s)"
         % (block, len(rep.errors)))
    ta = E.recall(view, block, "text_meaning")
    tb = E.recall(view, block, "felt_state")
    none = E.recall(view, block, "scene")
    va = E.vector(d, ta["items"][0])
    vb = E.vector(d, tb["items"][0])
    t.ok("d1130.3_recall_picks_by_named_space",
         ta["status"] == tb["status"] == "unique" and none["status"] == "insufficient"
         and ta["items"][0]["body"]["model"] == "mini-lm" and tb["items"][0]["body"]["model"] == "emo-net"
         and va == vecs[0] and vb == vecs[0],
         "text_meaning answers with mini-lm, felt_state with emo-net, scene has none; vectors read back exactly")
    missing = {}
    for f in E.BODY_FIELDS:
        bad = json.loads(json.dumps(ra))
        del bad["body"][f]
        bad["id"] += ":x"
        e = tmpdir()
        J.run_conversion(e, "r1", {"world": recs + [bad]}, {}, ["world"])
        missing[f] = V.validate_dir(e).has("V15")
    badval = {}
    for f, v in (("normalised", "L3"), ("dimension", 0), ("dtype", "bfloat16"), ("generated_at", "yesterday"), ("src", {"block": "x"})):
        bad = json.loads(json.dumps(ra))
        bad["body"][f] = v
        bad["id"] += ":y"
        e = tmpdir()
        J.run_conversion(e, "r1", {"world": recs + [bad]}, {}, ["world"])
        badval[f] = V.validate_dir(e).has("V15")
    t.ok("d1130.3_validator_rejects_a_record_missing_any_field", all(missing.values()) and all(badval.values()),
         "each of the %d body fields removed in turn gives V15; bad values (normalised, dimension, dtype, generated_at, "
         "src) give V15: %s" % (len(E.BODY_FIELDS), [k for k, v in {**missing, **badval}.items() if not v] or "all caught"))
    # array header: dtype, dimension, rows; a headerless old file still reads when told its shape
    arr = E.Array(os.path.join(d, "arr_text_meaning" + E.EXT))
    old = os.path.join(d, "old_headerless.f32")
    with open(old, "wb") as f:
        f.write(b"".join(raws_a))
    legacy = E.Array(old, legacy=("float32", 4))
    refuses = False
    try:
        E.Array(old)
    except ValueError:
        refuses = True
    with open(os.path.join(d, "cut" + E.EXT), "wb") as f:
        f.write(open(os.path.join(d, "arr_text_meaning" + E.EXT), "rb").read()[:-3])
    try:
        E.Array(os.path.join(d, "cut" + E.EXT))
        cut_caught = False
    except ValueError:
        cut_caught = True
    t.ok("d1130.3_array_file_header_and_old_headerless_files",
         (arr.dtype, arr.dimension, arr.rows, arr.legacy) == ("float32", 4, 2, False) and legacy.legacy
         and legacy.rows == 2 and legacy.row(1) == vecs[1] and refuses and cut_caught,
         "header says float32 x 4 x 2 rows; a headerless old .f32 file reads only when its shape is given (2 rows); a cut "
         "file is caught")
    # the old inline-reference embeddings (`emb` on a block, name emb384_v1) are untouched: still plain blocks
    old_ok = V.validate_dir(copy_lab(tmpdir())).ok
    t.ok("d1130.3_old_volumes_unaffected", old_ok, "lab volumes (no EMBEDDING records) still validate")


# ---------------------------------------------------------------- change 4
def _jcs_vectors():
    # RFC 8785 appendix B number cases (IEEE 754 bits -> text), plus the cases that differ from Python's own repr
    bits = {"0000000000000000": "0", "8000000000000000": "0", "0000000000000001": "5e-324",
            "8000000000000001": "-5e-324", "7fefffffffffffff": "1.7976931348623157e+308",
            "ffefffffffffffff": "-1.7976931348623157e+308", "4340000000000000": "9007199254740992",
            "c340000000000000": "-9007199254740992", "4430000000000000": "295147905179352830000",
            "44b52d02c7e14af5": "9.999999999999997e+22", "44b52d02c7e14af6": "1e+23",
            "44b52d02c7e14af7": "1.0000000000000001e+23", "444b1ae4d6e2ef4e": "999999999999999700000",
            "444b1ae4d6e2ef4f": "999999999999999900000", "444b1ae4d6e2ef50": "1e+21",
            "3eb0c6f7a0b5ed8c": "9.999999999999997e-7", "3eb0c6f7a0b5ed8d": "0.000001",
            "41b3de4355555553": "333333333.3333332", "41b3de4355555554": "333333333.33333325",
            "41b3de4355555555": "333333333.3333333", "41b3de4355555556": "333333333.3333334",
            "41b3de4355555557": "333333333.33333343", "becbf647612f3696": "-0.0000033333333333333333",
            "43143ff3c1cb0959": "1424953923781206.2"}
    return [(struct.unpack(">d", bytes.fromhex(h))[0], text) for h, text in bits.items()]


def change4_canonical_checksum(t):
    bad = [(h, J.canon_jcs(x), want) for x, want in _jcs_vectors() for h in [x.hex()] if J.canon_jcs(x) != want]
    py_differs = [x for x, want in _jcs_vectors() if J.canon(x) != want]
    t.ok("d1130.4_rfc8785_number_vectors", not bad,
         "%d RFC 8785 appendix B number cases match; %d of them print differently under the older Python rule (so the rule "
         "matters)" % (len(_jcs_vectors()), len(py_differs)))
    obj = {"b": 1, "\U00010000": 2, "￿": 3, "a": ["é", "日本", "\U0001f600", "\u0001\t\"\\", None, True, 100.0, 1e-7]}
    want = ('{"a":["é","日本","\U0001f600","\\u0001\\t\\"\\\\",null,true,100,1e-7],"b":1,"\U00010000":2,"￿":3}')
    t.ok("d1130.4_key_order_by_utf16_and_string_escapes", J.canon_jcs(obj) == want,
         "astral key sorts before U+FFFF (UTF-16 order, not code point), control characters as \\u00xx, non-ASCII kept")
    # a fixture volume with floats and non-ASCII, recomputed by a stdlib-only script with no repo imports
    d = tmpdir()
    w = J.VolumeWriter(d, "world")
    floats = [0.1, 100.0, 1e-7, 1e21, 1.5e300, -0.0, 5e-324, 333333333.33333325, 123456789012345680000.0, 2.5e-5]
    w.append({"k": "block", "id": "fx:floats", "t": "OBJECT/1", "by": "script", "via": "fixture", "visibility": "lab",
              "body": {"floats": floats, "text": "naïve 日本語 \U0001f600   \x7f", "\U00010000": 1, "￿": 2,
                       "nested": {"z": [1, 2.0, {"é": 3e10}], "a": None}}})
    w.close()
    p = J.volume_path(d, "world")
    r = subprocess.run([sys.executable, "-I", VERIFY, p], capture_output=True, text=True)
    t.ok("d1130.4_stdlib_script_recomputes_every_sum", r.returncode == 0 and r.stdout.strip() == "ok 1",
         "fixture volume with floats, astral and non-ASCII text: independent stdlib-only script (no repo imports) says %r" % r.stdout.strip())
    with open(p, "rb") as f:
        raw = f.read()
    with open(p, "wb") as f:
        f.write(raw.replace(b"0.1,", b"0.2,", 1))
    r2 = subprocess.run([sys.executable, "-I", VERIFY, p], capture_output=True, text=True)
    t.ok("d1130.4_script_catches_a_changed_value", r2.returncode == 1 and r2.stdout.startswith("bad 2"), r2.stdout.strip())
    # old volumes: checksummed under the older rule, still verified, and appending keeps that rule
    tmp = copy_lab(tmpdir())
    name = "concepts"
    path = J.volume_path(tmp, name)
    head = J.read_header(path)
    r3 = subprocess.run([sys.executable, "-I", VERIFY, path], capture_output=True, text=True)
    scan_ok = all(not ln["err"] for ln in J.scan(path))
    w = J.VolumeWriter(tmp, name)
    rule_kept = w.rule == "py1"
    w.append(_extra("fixture:old_volume_append"))
    w.close()
    appended = [ln for ln in J.scan(path)][-1]
    t.ok("d1130.4_old_volumes_keep_their_rule", J.sum_rule(head) == "py1" and r3.returncode == 0 and scan_ok and rule_kept
         and not appended["err"] and appended["rec"]["sum"] == J.checksum(appended["rec"], "py1"),
         "lab volume `%s` (no canon_jcs in its header): the stdlib script (%s) and the loader verify it under the older rule; a "
         "line appended to it is written under that rule and reads back clean" % (name, r3.stdout.strip()))


# ---------------------------------------------------------------- change 5
def _type_rec(body, rid="type:WIDGET"):
    return {"k": "block", "id": rid, "t": "PAYLOAD_TYPE/1", "by": "script", "via": "to_dux1/fixture", "visibility": "lab",
            "status": "established", "body": body}


def _schema_folder(bodies):
    """One schema volume, one run per body, the same PAYLOAD_TYPE record revised each time."""
    d = tmpdir()
    for i, b in enumerate(bodies, 1):
        J.run_conversion(d, "s%d" % i, {"schema": [_type_rec(b)]}, {}, ["schema"], owner_prefix="to_dux1/")
    return d


V1 = {"name": "WIDGET", "versions": [1],
      "fields": [{"id": 1, "names": {"1": "color"}, "dropped_in": None},
                 {"id": 2, "names": {"1": "size"}, "dropped_in": None}], "max_field_id": 2}
V2 = {"name": "WIDGET", "versions": [1, 2],
      "fields": [{"id": 1, "names": {"1": "color", "2": "colour"}, "dropped_in": None},
                 {"id": 2, "names": {"1": "size"}, "dropped_in": 2},
                 {"id": 3, "names": {"2": "weight"}, "dropped_in": None}], "max_field_id": 3}


def change5_field_ids(t):
    d = _schema_folder([V1, V2])
    rep = V.validate_dir(d)
    t.ok("d1130.5_rename_and_drop_validate", rep.ok, "WIDGET v1 then v2 (id 1 renamed color -> colour, id 2 dropped, id 3 "
         "added, max_field_id 3) validates; %d error(s) %s" % (len(rep.errors), rep.errors[:2]))
    r1 = {"k": "block", "id": "w:1", "t": "WIDGET/1", "body": {"color": "red", "size": 3}}
    r2 = {"k": "block", "id": "w:2", "t": "WIDGET/2", "body": {"colour": "blue", "weight": 4}}
    by1, un1 = F.read_by_id(r1, V2)
    by2, un2 = F.read_by_id(r2, V2)
    as2 = F.as_version(r1, V2, 2)
    as1 = F.as_version(r2, V2, 1)
    t.ok("d1130.5_old_records_read_by_id", by1 == {1: "red", 2: 3} and by2 == {1: "blue", 3: 4} and not un1 and not un2
         and as2 == {"colour": "red"} and as1 == {"color": "blue"},
         "a v1 record (color, size) and a v2 record (colour, weight) both read by id; the v1 record read as v2 gives "
         "{colour: red}, the dropped `size` is left in the record, not in the v2 view")
    cases = {
        "dropped id issued again": dict(V2, fields=[V2["fields"][0], dict(V2["fields"][1], dropped_in=None), V2["fields"][2]]),
        "dropped id removed": dict(V2, fields=[V2["fields"][0], V2["fields"][2]]),
        "new field reuses a dropped id": dict(V2, fields=V2["fields"] + [{"id": 2, "names": {"2": "again"}, "dropped_in": None}]),
        "new field id below the maximum": dict(V2, fields=V2["fields"] + [{"id": 3, "names": {"2": "dup"}, "dropped_in": None}]),
        "max_field_id lowered": dict(V2, max_field_id=2),
        "two fields share an id": dict(V2, fields=V2["fields"] + [dict(V2["fields"][0])]),
    }
    got = {}
    for label, body in cases.items():
        e = _schema_folder([V1, V2, body])
        got[label] = V.validate_dir(e).has("V16")
    # a legitimately new field above the maximum is accepted
    ok_new = V.validate_dir(_schema_folder([V1, V2, dict(V2, fields=V2["fields"] + [
        {"id": 4, "names": {"2": "weight_unit"}, "dropped_in": None}], max_field_id=4)])).ok
    t.ok("d1130.5_reissuing_a_dropped_id_fails_the_validator", all(got.values()) and ok_new,
         "V16 for each of: %s; a new field with id 4 (above the maximum) is accepted: %s" % (sorted(got), ok_new))
    old = V.validate_dir(copy_lab(tmpdir()))
    t.ok("d1130.5_types_without_field_ids_unaffected", old.ok, "the lab schema volume (PAYLOAD_TYPE records with no `fields`) validates")


# ---------------------------------------------------------------- J-5206 (F-6058)
def validator_quarantine_rewrite(t):
    """Kill the writer after the segment fsync, recover, rewrite the SAME id, validate clean (no V05)."""
    world = fixture_world()
    results = []
    for point in ("segment_synced", "checkpoint_synced"):
        d = tmpdir()
        fixture_run(d, world, "r1")

        def kill(p, point=point):
            if p == point:
                raise Crash(p)
        J.FAULT = kill
        try:
            fixture_run(d, world, "r2", extra=[_extra()])
        except Crash:
            pass
        finally:
            J.FAULT = None
        gc.collect()
        counts = fixture_run(d, world, "r3", extra=[_extra()])      # same id as the orphan line
        rep = V.validate_dir(d)
        final = J.load_view(d)
        results.append((point, counts["quarantined_tail"] > 0, "fixture:late" in final.current,
                        not rep.has("V05"), rep.ok))
    ok = all(a and b and c and e for _, a, b, c, e in results)
    t.ok("j5206_validator_ignores_quarantined_ids", ok,
         "writer killed, next run quarantines the orphan range and writes the same id again: validator reports no V05 and "
         "the folder validates clean (point, quarantined, id live, no V05, ok): %s" % results)


def run(t):
    for fn in (change1_sync_order, change2_header_features, change3_embeddings, change4_canonical_checksum,
               change5_field_ids, validator_quarantine_rewrite):
        fn(t)
