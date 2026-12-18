"""DuX1 query door, entity questions: six named, bounded questions about one recurring entity (the cat) over the
volumes cat_volumes.py writes. A thin module beside door.py, on the model of door_streams.py; the caller writes no
join. Adjacency, order in time and counts come from the projection (edge and rec tables); record text is read from
the journal, whole.

  first_seen(entity)      his earliest sighting on record, and his earliest record of her of any kind
  naming(entity)          every naming deed of his, in time order, with any dispute between them
  last_seen(entity)       his latest sighting; for reader lab also the world record it pins and her latest state
  unperceived(entity)     world events about her that no record of his is a percept of   (lab)
  contradictions(entity)  disputes between two records of his about her, and whether both are still kept   (lab)
  encounters(entity)      how many encounters, and which later records refer back into an earlier one   (lab)

Reader `du` is answered from his own records only: a link from one of them to the world's record is hidden from
him, so for him the questions go by record type and by the `refers_to` key of his own record, never through the
link. The lab-only three give him the answer an unknown id gets.

J-5404: the entity is a record, not a volume (D-1237). Reader lab goes through the base door's generic entity
questions (`_earliest`, `_unlinked`, `_across`; D-1236), so the same six questions answer for `cat:tom`. A record or
dispute that was withdrawn (status rejected, D-1244) is left out; `naming(withdrawn=True)` lists it on request.
"""
import time

import cat_volumes as CV
import door as D

DU_TYPES = tuple(n + "/1" for n, v in CV.BLOCKS.items() if v == CV.DU)
SEEN_TYPES = tuple(n + "/1" for n in CV.PERCEPTS)
EVENT_TYPES = tuple(n + "/1" for n in CV.WORLD_EVENTS)


def iso(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts)) if ts is not None else None


def _in(seq):
    return "(%s)" % ",".join("?" * len(seq))


class CatDoor(D.Door):
    def _gate(self, q, args):
        if q in CV.QUESTIONS:
            self.cat["questions"].setdefault(q, CV.QUESTIONS[q])
        return super()._gate(q, args)

    def _rec(self, rid, what=None):
        """One record the reader may read, with its time, or None."""
        row = self._row(rid)
        item = self._item(rid, row, "body") if row is not None else None
        if item is None:
            return None
        ts = self.db.execute("SELECT ts FROM rec WHERE id=? AND current=1", (rid,)).fetchone()[0]
        out = {"id": rid, "when": iso(ts), "record": item}
        return dict(out, what=what) if what else out

    MINE = " AND id IN (SELECT id FROM body_ix WHERE key='refers_to' AND value=? AND vis='du')"

    def _seen(self, entity, order):
        """His sightings of the entity, oldest or newest first, one id. Lab: a record of his that carries a
        PERCEPT_OF link to a record of the entity (the base door's earliest-by-link question). Du: his SIGHTING
        records and the LOOKs that found her, among the records of his that refer to that cat (the link is hidden)."""
        if self.reader == "lab":
            row = self._earliest(entity, "PERCEPT_OF", last=order == "DESC", types=SEEN_TYPES, through=True,
                                 also="ABOUT")
        else:
            row = self.db.execute(
                "SELECT id FROM rec WHERE current=1 AND vis='du' AND ts IS NOT NULL AND (t='SIGHTING/1' OR (t='LOOK/1' "
                "AND id IN (SELECT id FROM body_ix WHERE t='LOOK/1' AND key='found' AND value='true' AND vis='du')))"
                + self.MINE + " ORDER BY ts %s, id LIMIT 1" % order, (CV.REFERS.get(entity),)).fetchone()
        return row[0] if row else None

    def _start(self, q, entity, **more):
        args = dict({"entity": entity}, **more)
        gate = self._gate(q, args)
        if gate is None and self.reader == "lab" and self._row(entity) is None:
            gate = self._answer(q, args, [], missing=D.NOT_FOUND)
        return args, gate

    def first_seen(self, entity=CV.ENTITY):
        args, gate = self._start("first_seen", entity)
        if gate is not None:
            return gate
        items = []
        sid = self._seen(entity, "ASC")
        if sid:
            items.append(self._rec(sid, "first_sighting_on_record"))
        if self.reader == "lab":
            row = self._earliest(entity, "ABOUT")
        else:
            row = self.db.execute("SELECT id FROM rec WHERE current=1 AND vis='du' AND ts IS NOT NULL AND t IN "
                                  + _in(DU_TYPES) + self.MINE + " ORDER BY ts, id LIMIT 1",
                                  DU_TYPES + (CV.REFERS.get(entity),)).fetchone()
        if row and row[0] != sid:
            items.append(self._rec(row[0], "earliest_record_of_any_kind"))
        items = [i for i in items if i]
        return self._answer("first_seen", args, items, missing=[] if items else ["no sighting recorded"])

    def naming(self, entity=CV.ENTITY, withdrawn=False):
        """His naming deeds, in time order. A record that was withdrawn as not his act (D-1244) is left out; reader
        lab may ask for it with `withdrawn=True` and then gets it marked, with the finding beside it."""
        args, gate = self._start("naming", entity, **({"withdrawn": True} if withdrawn else {}))
        if gate is not None:
            return gate
        gone = []
        if self.reader == "lab":
            rows = self.db.execute("SELECT r.id, r.status FROM edge e JOIN rec r ON r.id=e.src AND r.current=1 WHERE "
                                   "e.t='NAMED' AND e.dst=? ORDER BY r.ts, r.id LIMIT ?", (entity, D.MAX_ROWS)).fetchall()
            gone = [r[0] for r in rows if r[1] == "rejected"]
            rows = [r for r in rows if r[1] != "rejected"]
        else:
            rows = self.db.execute("SELECT id FROM rec WHERE current=1 AND vis='du' AND t='NAMING/1'" + self.MINE
                                   + " ORDER BY ts, id LIMIT ?", (CV.REFERS.get(entity), D.MAX_ROWS)).fetchall()
        items = [i for i in (self._rec(r[0]) for r in rows) if i]
        extra = None
        if gone:
            extra = {"withdrawn_count": len(gone)}
            if withdrawn:
                extra["withdrawn"] = [dict(self._rec(g, "withdrawn: not his act"), finding=self._rec("nothis:" + g))
                                      for g in gone]
        disputes, seen = [], set()
        for i in items:
            for d in self._disputes(i["id"]):
                if d["id"] not in seen:
                    seen.add(d["id"])
                    disputes.append(d)
        return self._answer("naming", args, items, contradictions=disputes, extra=extra,
                            missing=[] if items else ["no naming recorded"])

    def last_seen(self, entity=CV.ENTITY):
        args, gate = self._start("last_seen", entity)
        if gate is not None:
            return gate
        sid = self._seen(entity, "DESC")
        his = self._rec(sid, "his_last_sighting") if sid else None
        if his is None:
            return self._answer("last_seen", args, [], missing=["no sighting recorded"])
        items, extra = [his], None
        if self.reader == "lab":
            mine = "r.current=1 AND r.t=? AND r.id IN (" + self._of() + ")"
            st = (CV.STATE_TYPE.get(entity, "CAT_STATE") + "/1", entity)
            e = self.db.execute("SELECT dst, to_rev, to_vol, rel_id FROM edge WHERE src=? AND t='PERCEPT_OF'", (sid,)).fetchone()
            row, why = self._resolve(e[0], e[1], e[2])
            at = self._item(e[0], row, "body") if row is not None else None
            last = self.db.execute("SELECT r.id FROM rec r WHERE " + mine + " ORDER BY r.ts DESC, r.id LIMIT 1", st).fetchone()
            if at is not None:
                pin = ((self._rec(e[3]) or {}).get("record") or {}).get("body") or {}
                items.append({"id": e[0], "what": "world_record_he_perceived", "pinned_rev": e[1], "record": at,
                              "when": iso((at.get("times") or {}).get("event")),
                              "pin_basis": pin.get("pin_basis"), "pin_rule": pin.get("pin_rule")})
            if last:
                items.append(self._rec(last[0], "world_last_state"))
            loc = lambda i: ((i.get("record") or {}).get("body") or {}).get("location")       # noqa: E731
            extra = {"he_saw_her_at": loc(items[1]) if at is not None else None, "unreachable": why,
                     "world_has_her_at": loc(items[-1]) if last else None,
                     "world_moves_after_his_last_sighting": self.db.execute(
                         "SELECT COUNT(*) FROM rec r WHERE " + mine + " AND r.ts > "
                         "(SELECT ts FROM rec WHERE id=? AND current=1)", st + (sid,)).fetchone()[0]}
        return self._answer("last_seen", args, [i for i in items if i], status="multiple", extra=extra)

    def unperceived(self, entity=CV.ENTITY, limit=20):
        limit = max(1, min(int(limit), D.MAX_ROWS))
        args, gate = self._start("unperceived", entity, limit=limit)
        if gate is not None:
            return gate
        base, bargs = self._unlinked(entity, "PERCEPT_OF", EVENT_TYPES)       # the base door's anti-join
        by_type = dict(self.db.execute("SELECT r.t, COUNT(*) " + base + " GROUP BY r.t", bargs))
        total = dict(self.db.execute("SELECT r.t, COUNT(*) FROM rec r WHERE r.current=1 AND r.t IN " + _in(EVENT_TYPES)
                                     + " AND r.id IN (" + self._of() + ") GROUP BY r.t", EVENT_TYPES + (entity,)))
        rows = self.db.execute("SELECT r.id " + base + " ORDER BY r.ts DESC, r.id LIMIT ?", bargs + (limit + 1,)).fetchall()
        items = [i for i in (self._rec(r[0]) for r in rows[:limit]) if i]
        return self._answer("unperceived", args, items, truncated=len(rows) > limit,
                            extra={"unperceived_by_type": by_type, "world_events_by_type": total,
                                   "unperceived": sum(by_type.values()), "world_events": sum(total.values()),
                                   "basis": "no PERCEPT_OF link from any record of his arrives at the world record"})

    def contradictions(self, entity=CV.ENTITY):
        args, gate = self._start("contradictions", entity)
        if gate is not None:
            return gate
        rows = self.db.execute(
            "SELECT d.rel_id, d.src, d.dst FROM edge d WHERE d.t='DISPUTED' AND COALESCE(d.status, '') != 'rejected' "
            "AND EXISTS (SELECT 1 FROM edge a WHERE a.src=d.src AND a.t='ABOUT' AND a.dst=?) "
            "AND EXISTS (SELECT 1 FROM edge a WHERE a.src=d.dst AND a.t='ABOUT' AND a.dst=?) ORDER BY 1 LIMIT ?",
            (entity, entity, D.MAX_ROWS)).fetchall()
        items = []
        for rel_id, a, b in rows:
            ra, rb = self._rec(a), self._rec(b)
            items.append({"dispute": self._rec(rel_id), "a": ra, "b": rb, "both_kept": ra is not None and rb is not None,
                          "checks": [c for c in (self._rec("check:" + x) for x in (a, b)) if c]})
        return self._answer("contradictions", args, items, contradictions=[i["dispute"]["record"] for i in items
                                                                           if i["dispute"]],
                            missing=[] if items else ["no dispute recorded between his records of it"])

    def encounters(self, entity=CV.ENTITY, limit=5):
        limit = max(1, min(int(limit), D.MAX_ROWS))
        args, gate = self._start("encounters", entity, limit=limit)
        if gate is not None:
            return gate
        mine = ("SELECT DISTINCT m.dst FROM edge m JOIN rec b ON b.id=m.dst AND b.current=1 AND b.t='ENCOUNTER/1' "
                "JOIN edge a ON a.src=m.src AND a.t='ABOUT' AND a.dst=? WHERE m.t='MEMBER_OF'")
        n, t0, t1 = self.db.execute("SELECT COUNT(*), MIN(ts), MAX(ts) FROM rec WHERE current=1 AND id IN (%s)" % mine,
                                    (entity,)).fetchone()
        back = [x[1:] for x in self._across("REFERS_BACK")]             # the base door's bracket comparison
        cross = [x for x in back if x[2] and x[3] and x[2] != x[3]]      # both ends in encounters, not the same one
        loose = [x for x in back if x[2] and not x[3]]                   # the earlier record sits in no encounter
        items = [{"later": self._rec(s), "later_encounter": es, "earlier": d, "earlier_encounter": ed}
                 for s, d, es, ed in (cross + loose)[:limit]]
        return self._answer("encounters", args, items, truncated=len(cross) + len(loose) > limit, status="multiple" if n else None,
                            extra={"encounters": n, "first": iso(t0), "last": iso(t1), "refer_backs": len(back),
                                   "refer_backs_from_a_later_encounter": len(cross),
                                   "refer_backs_from_an_encounter_to_a_record_in_none": len(loose),
                                   "refer_backs_from_outside_any_encounter": sum(1 for x in back if not x[2]),
                                   "rule": CV.ENCOUNTER_RULE["name"]})
