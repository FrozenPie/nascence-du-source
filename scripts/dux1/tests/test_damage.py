"""Damage: a cut last record, a repeated record, a duplicate id, a corrupted checksum, a missing or empty
volume and an interrupted run must each be detected and reported with line number, id and rule."""
import os

from common import B, J, copy_lab, restore, tmpdir
import projection as P
import validate as V


def _lines(path):
    with open(path, "rb") as f:
        return f.readlines()


def run(t):
    tmp = copy_lab(tmpdir())
    qdir = os.path.join(tmp, "quarantine")
    world = os.path.join(tmp, "world.dux1")
    memory = os.path.join(tmp, "memory.dux1")
    t.ok("damage.baseline_copy_is_clean", V.validate_dir(tmp).ok, "copy of the lab volumes validates")

    # 1. cut the last record
    n = len(_lines(world))
    with open(world, "r+b") as f:
        f.truncate(os.path.getsize(world) - 40)
    rep = V.validate_dir(tmp, qdir)
    hit = [e for e in rep.errors if e["rule"] == "V02" and e["volume"] == "world"]
    view = J.load_view(tmp)
    refused = False
    try:
        P.build(tmp, os.path.join(tmp, "p.sqlite"))
    except RuntimeError:
        refused = True
    t.ok("damage.cut_last_record", bool(hit) and hit[0]["line"] == n and rep.has("V10", "world")
         and any(i["rule"] == "V02" for i in view.issues) and refused
         and os.path.exists(os.path.join(qdir, "world.bad.jsonl")),
         "V02 at line %s of %d, V10 manifest mismatch, loader lists it, projection refused, line quarantined"
         % (hit[0]["line"] if hit else None, n))
    restore(tmp, "world.dux1")

    # 2. the same record twice
    ls = _lines(world)
    with open(world, "wb") as f:
        f.writelines(ls[:100] + [ls[99]] + ls[100:])
    rep = V.validate_dir(tmp, qdir)
    hit = [e for e in rep.errors if e["rule"] == "V04"]
    t.ok("damage.repeated_record", bool(hit) and hit[0]["line"] == 101 and hit[0]["id"]
         and (("world", 101) in rep.quarantined),
         "V04 at line %s id %s (%s)" % ((hit[0]["line"], hit[0]["id"], hit[0]["msg"]) if hit else (None, None, None)))
    restore(tmp, "world.dux1")

    # 2b. a second record with an id that already exists
    w = J.VolumeWriter(tmp, "world")
    first = J.scan(world)
    next(first)
    rec = dict(next(first)["rec"])
    first.close()
    rec.pop("seq")
    rec.pop("sum")
    w.append(rec)
    w.close()
    rep = V.validate_dir(tmp)
    hit = [e for e in rep.errors if e["rule"] == "V05"]
    t.ok("damage.duplicate_id", bool(hit) and hit[0]["id"] == rec["id"],
         "V05 id %s line %s" % ((hit[0]["id"], hit[0]["line"]) if hit else (None, None)))
    restore(tmp, "world.dux1")

    # 3. corrupted checksum
    ls = _lines(memory)
    ok_line = b'"by":"du"' in ls[49]
    ls[49] = ls[49].replace(b'"by":"du"', b'"by":"dx"', 1)
    with open(memory, "wb") as f:
        f.writelines(ls)
    rep = V.validate_dir(tmp, qdir)
    hit = [e for e in rep.errors if e["rule"] == "V03"]
    view = J.load_view(tmp)
    t.ok("damage.corrupted_checksum", ok_line and bool(hit) and hit[0]["line"] == 50 and hit[0]["id"]
         and hit[0]["id"] not in view.current and any(i["rule"] == "V03" and i["line"] == 50 for i in view.issues),
         "V03 at memory line %s id %s; loader set it aside and listed it"
         % ((hit[0]["line"], hit[0]["id"]) if hit else (None, None)))
    restore(tmp, "memory.dux1")

    # 4. missing volume, then an empty one (the F-5128 case: blank files read with no warning)
    os.remove(os.path.join(tmp, "links.dux1"))
    rep = V.validate_dir(tmp)
    view = J.load_view(tmp)
    a = rep.has("V08", "links") and any(i["rule"] == "V08" for i in view.issues)
    open(os.path.join(tmp, "links.dux1"), "wb").close()
    rep = V.validate_dir(tmp)
    b = rep.has("V08", "links")
    t.ok("damage.missing_or_empty_volume", a and b,
         "V08 for a deleted volume: %s; for a zero-byte volume: %s" % (a, b))
    restore(tmp, "links.dux1")

    # 5. interrupted run: lines written, no completed marker
    fixture = {"k": "bracket", "id": "br:fixture:interrupted", "t": "EPISODE/1", "by": "script", "via": "fixture",
               "visibility": "lab", "status": "candidate", "evidence": "FIXTURE record for the interrupted-run test"}
    before = len(_lines(os.path.join(tmp, "links.dux1")))
    J.run_conversion(tmp, "fixture-crash", {"links": [fixture]}, {}, list(B.VOLUMES), stop_before_complete=True)
    rep = V.validate_dir(tmp)
    view = J.load_view(tmp)
    seen = rep.has("V09") and rep.has("V09", "links") and "br:fixture:interrupted" not in view.current \
        and any(i["rule"] == "V09" and i["id"] == "br:fixture:interrupted" for i in view.issues)
    counts = J.run_conversion(tmp, "fixture-recover", {}, {}, list(B.VOLUMES))
    rep2 = V.validate_dir(tmp)
    view2 = J.load_view(tmp)
    after = len(_lines(os.path.join(tmp, "links.dux1")))
    t.ok("damage.interrupted_run", seen and counts["quarantined_tail"] == 2 and rep2.ok
         and "br:fixture:interrupted" not in view2.current and after == before + 4,
         "V09 reported, uncommitted lines not read; next run quarantined %d lines and kept them in the file "
         "(%d -> %d lines); folder validates again: %s" % (counts["quarantined_tail"], before, after, rep2.ok))
