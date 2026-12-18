"""What the cat mirror shows: linked accounts, who said what, history, disputes (J-5837). Lab reader.

  python scripts/dux1/cat_query.py [--full]     --full prints each answer's records whole, as JSON

Reads only the mirror (cat_mirror.py builds it). The projection is rebuilt inside the mirror when it is stale.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cat_door as CD         # noqa: E402
import cat_mirror as CM       # noqa: E402
import cat_volumes as CV      # noqa: E402
import journal as J           # noqa: E402
import projection as P        # noqa: E402
import validate as V          # noqa: E402


def body(item):
    return ((item or {}).get("record") or {}).get("body") or {}


def main(folder=CM.MIRROR, full=False, say=print):
    if J.last_run(folder) is None:
        raise SystemExit("no mirror at %s: run cat_mirror.py first" % folder)
    with J.folder_lock(folder):
        rep = V.validate_dir(folder)
        P.build(folder, allow_damaged=True)
    door = CD.CatDoor(folder, "lab")
    db = door.db
    say("integrity: %s" % ("ok" if rep.ok else "DAMAGE %s" % rep.rules()))
    say("\n== linked accounts")
    for vol, by, n in db.execute("SELECT volume, by, COUNT(*) FROM rec WHERE current=1 AND k IN ('block','bracket') "
                                 "AND volume != 'schema' GROUP BY 1, 2 ORDER BY 1, 2"):
        say("  %-13s said by %-7s %5d records" % (vol, by, n))
    for t, a, b, n in db.execute(
            "SELECT e.t, x.volume, y.volume, COUNT(*) FROM edge e JOIN rec x ON x.id=e.src AND x.current=1 "
            "JOIN rec y ON y.id=e.dst AND y.current=1 WHERE x.volume != y.volume GROUP BY 1,2,3 ORDER BY 1,2,3"):
        say("  link %-11s %s -> %s: %d" % (t, a, b, n))
    for cat in (CV.ENTITY, CV.TOM):
        say("\n== %s" % cat)
        names = door.naming(cat, withdrawn=True)
        for i in names["items"]:
            say("  named: %s  %r by %s" % (i["when"], body(i).get("name"), i["record"].get("by")))
        for i in names.get("withdrawn", []):
            say("  withdrawn naming: %s  %r (%s)" % (i["when"], body(i).get("name"),
                                                    body(i.get("finding")).get("reason") or i["what"]))
        for (rid,) in db.execute("SELECT id FROM rec WHERE current=1 AND t='NAME_CLAIM/1' AND id IN "
                                 "(SELECT id FROM body_ix WHERE key='target' AND value=?)", (cat,)):
            r = door._rec(rid)
            say("  name claim: %r by %s" % (body(r).get("name"), r["record"].get("by")))
        first, last = door.first_seen(cat), door.last_seen(cat)
        for i in first["items"]:
            say("  %s: %s" % (i["what"], i["when"]))
        if last["items"]:
            say("  his last sighting: %s; world records of this cat since: %s"
                % (last["items"][0]["when"], last.get("world_moves_after_his_last_sighting")))
            if last.get("he_saw_her_at"):
                say("  he saw her at %r; the world now has her at %r"
                    % (last["he_saw_her_at"], last.get("world_has_her_at")))
        enc, un, con = door.encounters(cat), door.unperceived(cat), door.contradictions(cat)
        if cat == CV.ENTITY:          # encounters and refer-backs are only built for her
            say("  encounters: %s (%s to %s); later records referring back: %s"
                % (enc.get("encounters"), enc.get("first"), enc.get("last"), enc.get("refer_backs")))
        say("  world events: %s, of which he has no record of perceiving: %s" % (un.get("world_events"),
                                                                              un.get("unperceived")))
        say("  disputes between his records: %d" % len(con["items"]))
        for d in con["items"]:
            say("    %r (%s) vs %r (%s); both kept: %s" % (body(d["a"]).get("name"), d["a"]["when"],
                                                      body(d["b"]).get("name"), d["b"]["when"], d["both_kept"]))
        if full:
            say(json.dumps([names, first, last, enc, un, con], indent=1, ensure_ascii=False))
    say("\n== history")
    runs = J.read_manifest(folder)["runs"]
    say("  %d write runs; superseded revisions kept: %d" % (
        len(runs), db.execute("SELECT COUNT(*) FROM rec WHERE current=0").fetchone()[0]))
    for vol in J.volume_names(folder):
        if J.damaged_lines(folder, vol):
            say("  %s: %d damaged line(s) set aside in %s" % (vol, len(J.damaged_lines(folder, vol)),
                                                          J.damaged_path(folder, vol)))
    db.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(full="--full" in sys.argv)
