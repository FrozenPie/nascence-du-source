"""DuX1 query door (layer 4): named, bounded questions over the projections.

Every question takes its reader from the Door (`du` or `lab`) and applies visibility BEFORE it looks anything
up or follows any edge: for reader `du` every SQL statement carries vis='du', so a hidden record is never
fetched, counted, ranked against or walked through. A hidden id and an id that does not exist give the same
answer. Du-side answers carry no sequence numbers, byte offsets, source rows or totals.

Phase 0b:
  status   every answer says what kind of answer it is: unique, multiple, partial (names what is missing),
           inconsistent (returns the contradiction), insufficient (nothing stored settles it). For reader `du`
           a hidden record and a nonexistent one both give `insufficient`.
  depth    id, envelope, body, full. `id` and `envelope` are answered from the projection alone.
  needs    the catalogue (records in the schema volume, copied into the projection) lists what each question
           kind needs. The door opens only the volumes its result rows live in; a missing or damaged volume or
           projection makes the answer `partial` and is named.
  rules    relations given by a rule (tuple in scene, same in scene, within N seconds) are evaluated here from
           `rel_rule` records, not stored pair by pair.

Links across volumes (plan sec 3.4b, D-1192):
  pin      a relation may pin a revision of its target (`to_rev`); `follow` and `evidence_for` then return that
           revision, not the current one.
  reasons  a target that cannot be reached has a stated reason for reader `lab` (REASONS). Reader `du` gets one
           answer for all of them, the same as for an id that never existed. In `get`, `evidence_for` and
           `situation` a missing or damaged volume is likewise never named to `du` (`_hush`).

J-5385:
  order    a relation may carry `ord`, its place among its siblings; `in_order` reads them from the edge table.
  indexed  body keys a PAYLOAD_TYPE record declares `indexed` are counted by `count_by` without opening a record.
  same     a MAY_BE_SAME/1 assessment says two records may be one thing (ALIAS link to the spelling, CANONICAL
           link to the record it may be). Nothing is merged in the journal; `same_as` and `canonical_of` resolve
           through the claims that are not rejected, and every answer that did so says so.
  du       a missing or damaged volume is never named to reader `du` in ANY question (`_answer`); a question the
           catalogue does not know gets the not-found answer instead of an exception.

Stands for (2026-12-02, J-5385 follow-up):
  several  a STANDS_FOR/1 assessment says one record stands for several others: a COMPOSITE link to the record and
           a PART link to each one, in a `mode` (sequence: all run, in `ord` order; alternatives: one of them, by
           branch; contains: the part with `ord` 0 holds or calls the rest). Nothing is merged or split in the
           journal. `members_of` and `stands_in` read the claims that are not rejected; `stations_of` is the list
           a record resolves to. A part may itself have a canonical (MAY_BE_SAME) or be a composite. A record
           that stands for several is not one station, so sameness is not followed INTO it while splitting.

Questions: get, around, evidence_for, what_changed, find_word, related, tuples_at, absent, stats, chain, follow,
situation, in_order, count_by, same_as, members_of, stands_in.
"""
import json
import os
import sqlite3

import journal as J
import projection as P
import schema as S
import tuples as T

MAX_ROWS = 200
MAX_HOPS = 3
MAX_RADIUS = 86400.0
MAX_STEPS = 4
MAX_CARRY = 20
DEPTHS = ("id", "envelope", "body", "full")
DU_FIELDS = ("k", "id", "t", "rev", "by", "status", "origin", "obs_status", "claim_status", "tier", "from", "to",
             "br", "add", "remove", "times", "scale", "evidence", "body", "ord")
NOT_FOUND = ["not found"]
# why a link's target cannot be reached (lab reader only). `withdrawn` (tombstoned) is a fifth case the four
# ruled ones did not name.
REASONS = ("never_existed", "hidden", "volume_unavailable", "quarantined", "withdrawn")
ALIAS_REL, CANON_REL = "ALIAS", "CANONICAL"      # the two links of a MAY_BE_SAME/1 assessment
STANDS_TYPE = "STANDS_FOR/1"                     # an assessment that one record stands for several
WHOLE_REL, PART_REL = "COMPOSITE", "PART"        # its links: to the record that stands for several, to each one
STANDS_MODES = ("sequence", "alternatives", "contains")
DOUBT_REL = "DOUBTS"                             # link from a DOUBT/1 assessment to the claim a later rater doubts
PARTOF_REL = "PART_OF"                           # a station is part of a larger one (function -> file-level factory)
# questions the door itself brings (J-5385); a schema volume may restate them, and then its record wins
BUILTIN = {
    "in_order": {"name": "in_order", "reader": "any", "projections": ["proj:graph"], "volumes": "result"},
    "count_by": {"name": "count_by", "reader": "lab", "projections": [], "volumes": []},
    "same_as": {"name": "same_as", "reader": "lab", "projections": ["proj:graph"], "volumes": []},
    "members_of": {"name": "members_of", "reader": "lab", "projections": ["proj:graph"], "volumes": "result"},
    "stands_in": {"name": "stands_in", "reader": "lab", "projections": ["proj:graph"], "volumes": "result"},
    # generic entity questions (D-1236, J-5404): an entity is a record; its records carry an OF_ENTITY link to it
    "earliest_by": {"name": "earliest_by", "reader": "any", "projections": ["proj:graph", "proj:by_time"],
                    "volumes": "result"},
    "without_link": {"name": "without_link", "reader": "lab", "projections": ["proj:graph"], "volumes": "result"},
    "across_brackets": {"name": "across_brackets", "reader": "lab", "projections": ["proj:graph"], "volumes": []},
    "entities_of": {"name": "entities_of", "reader": "lab", "projections": ["proj:graph"], "volumes": []},
    "own_confidence": {"name": "own_confidence", "reader": "any", "projections": ["proj:by_id"], "volumes": "result"},
}
ENTITY_REL = J.ENTITY_REL
LIVE = "COALESCE(%s.status, '') != 'rejected'"       # a withdrawn claim, link or record is left out of claim reads


class Door:
    def __init__(self, folder, reader, db_path=None):
        if reader not in ("du", "lab"):
            raise ValueError("reader must be 'du' or 'lab'")
        self.folder = folder
        self.reader = reader
        self.db = sqlite3.connect("file:%s?mode=ro" % (db_path or os.path.join(folder, P.NAME)).replace("\\", "/"),
                                  uri=True)
        self.built = P.built_from(self.db)
        if not self.built or self.built.get("projection_version") != P.PVERSION:
            self.db.close()
            raise RuntimeError("projection is version %r, this door needs %r: rebuild it"
                               % ((self.built or {}).get("projection_version"), P.PVERSION))
        self.stale = P.is_stale(folder, self.built)
        self.files = {}
        self.rules = {}                  # volume -> checksum rule its header declares
        self.opened = []                 # every volume file this door has opened, in order (for tests)
        self.unavailable = {}            # volume -> why it cannot be read
        self._parts = set()              # what the question in hand could not reach
        self._blocks = {}                # shared blocks already read by this door
        self.vis = " AND vis='du'" if reader == "du" else ""
        self.fts = "fts_du" if reader == "du" else "fts_lab"
        self.tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master")}
        # a projection built before sec 3.4b has no pin columns: links then mean the current revision
        cols = {r[1] for r in self.db.execute("PRAGMA table_info(edge)")}
        self.pins = "to_rev" in cols
        self.ords = "ord" in cols        # a projection built before J-5385 has no link order
        row = self.db.execute("SELECT value FROM meta WHERE key='catalogue'").fetchone()
        self.cat = json.loads(row[0]) if row else S.default_catalogue()

    def close(self):
        self.db.close()
        for f in self.files.values():
            f.close()

    # ---- internals
    def _read(self, volume, off, length):
        """One journal line, checksum-verified. A volume that cannot be read is named and the answer is partial."""
        if volume not in self.unavailable:
            try:
                f = self.files.get(volume)
                if f is None:
                    f = self.files[volume] = open(J.volume_path(self.folder, volume), "rb")
                    self.opened.append(volume)
                    head = J.read_header(J.volume_path(self.folder, volume))
                    if J.header_refusal(head):
                        raise ValueError("refused")
                    self.rules[volume] = J.sum_rule(head)
                f.seek(off)
                rec = json.loads(f.read(length).decode("utf-8"))
                if rec.get("sum") != J.checksum(rec, self.rules.get(volume, "py1")):
                    raise ValueError("checksum")
                return rec
            except OSError:
                self.unavailable[volume] = "missing"
            except ValueError:
                self.unavailable[volume] = "damaged"
        self._parts.add("volume %s is %s" % (volume, self.unavailable[volume]))
        return None

    def _visible(self, rid):
        return self.db.execute("SELECT 1 FROM rec WHERE id=? AND current=1 AND vis='du'", (rid,)).fetchone() is not None

    def _present(self, rec):
        if self.reader == "lab":
            return rec
        out = {k: rec[k] for k in DU_FIELDS if k in rec}
        if out.get("k") == "rev":
            out["k"] = rec.get("of_kind")
        for lst in ("add", "remove"):
            if lst in out:
                out[lst] = [m for m in out[lst] if self._visible(m)]
        return out

    def _row(self, rid):
        return self.db.execute("SELECT volume, off, len, env FROM rec WHERE id=? AND current=1" + self.vis,
                               (rid,)).fetchone()

    def _item(self, rid, row, depth):
        """A record at the asked depth. `id` and `envelope` come from the projection; `body` and `full` read the
        journal. Returns None when the journal line cannot be read (the answer then says which volume)."""
        if depth == "id":
            return {"id": rid}
        if depth == "envelope" and row[3] is not None:
            return json.loads(row[3])
        rec = self._read(row[0], row[1], row[2])
        if depth == "envelope":                   # a pinned, superseded revision: its envelope is not indexed
            if rec is None:
                return None
            env = {x: rec[x] for x in P.ENV_KEYS if x in rec}
            return dict(env, k=rec.get("of_kind")) if env.get("k") == "rev" else env
        if rec is None:
            return None
        out = self._present(rec)
        if depth == "full" and rec.get("t") == "TUPLE/1":
            def lookup(bid):                      # a shared block is immutable: its id is its content hash
                if bid not in self._blocks:
                    r = self._row(bid)
                    blk = self._read(r[0], r[1], r[2]) if r else None
                    if blk is None:
                        return None
                    self._blocks[bid] = blk
                return self._blocks[bid]
            try:
                out = dict(out, expanded=T.expand(rec, lookup))
            except (KeyError, TypeError):
                self._parts.add("a shared block of %s" % rid)
        return out

    def _vol_gone(self, volume):
        return (volume in self.unavailable or volume not in (self.built or {}).get("volumes", {})
                or not os.path.exists(J.volume_path(self.folder, volume)))

    def _resolve(self, rid, to_rev=None, to_vol=None, reader=None):
        """Where a link's target stands for `reader`: (row, None) when it can be reached, (None, reason) when it
        cannot. `row` is (volume, off, len, env) as _item takes it; env is None for a pinned older revision.
        A pinned revision is readable by `du` only if that revision AND the current record are both `du`
        (rule 7: a link is never more visible than either end)."""
        reader = reader or self.reader
        row = self.db.execute("SELECT volume, off, len, env, vis FROM rec WHERE id=? AND current=1", (rid,)).fetchone()
        has_rev = "rev_ix" in self.tables
        if to_rev is not None and has_rev:
            revs = self.db.execute("SELECT volume, off, len, vis, state FROM rev_ix WHERE id=? AND rev=? "
                                   "ORDER BY seq DESC", (rid, to_rev)).fetchall()
            live = [r for r in revs if r[4] != "quarantined"]
            if not live:
                if revs:
                    return None, "quarantined"
                row = None
            elif live[0][4] != "current":
                r = live[0]
                row = (r[0], r[1], r[2], None, r[3] if row is not None and row[4] == "du" else "lab")
        if row is None:
            if to_rev is None and has_rev:
                states = {s for (s,) in self.db.execute("SELECT state FROM rev_ix WHERE id=?", (rid,))}
                if states:
                    return None, "quarantined" if states == {"quarantined"} else "withdrawn"
            if to_vol and self._vol_gone(to_vol):
                return None, "volume_unavailable"
            return None, "never_existed"
        if reader == "du" and row[4] != "du":
            return None, "hidden"
        if self._vol_gone(row[0]):
            return None, "volume_unavailable"
        return row[:4], None

    def _hush(self):
        """Reader `du` is never told that a volume is missing or damaged (sec 3.4b rule 4): what he cannot reach
        for that reason reads the same as what is hidden from him or was never written. Reader `lab` keeps the
        named part."""
        if self.reader == "du":
            self._parts = {p for p in self._parts if not p.startswith("volume ")}

    def _depth(self, depth):
        if depth not in DEPTHS:
            raise ValueError("depth must be one of %s" % (DEPTHS,))
        return depth

    def _gate(self, q, args):
        """Visibility first, then what the question needs. Returns an answer to give at once, or None."""
        need = self.cat["questions"].get(q) or S.default_catalogue()["questions"].get(q) or BUILTIN.get(q)
        if need is None:                 # a question nobody declared: the answer an unknown id gets, no exception
            return self._answer(q, args, [], missing=NOT_FOUND)
        if self.reader == "du" and need.get("reader") == "lab":
            return self._answer(q, args, [], missing=NOT_FOUND)
        for pid in need.get("projections", []):
            tables = (self.cat["projections"].get(pid) or {}).get("tables", S.PROJ_TABLES.get(pid, []))
            gone = [t for t in tables if t not in self.tables]
            if gone:
                self._parts.add("projection %s (%s)" % (pid, ", ".join(gone)))
        vols = need.get("volumes")
        if isinstance(vols, list):
            for v in vols:
                if not os.path.exists(J.volume_path(self.folder, v)):
                    self.unavailable[v] = "missing"
                    self._parts.add("volume %s is missing" % v)
        if any(p.startswith("projection") for p in self._parts):
            return self._answer(q, args, [])
        return None

    def _answer(self, q, args, items, truncated=False, missing=None, contradictions=None, status=None, extra=None):
        proj = {"complete": bool(self.built and self.built["complete"]), "stale": self.stale}
        if self.reader == "lab" and self.built:
            proj["built_from"] = {"run_id": self.built["run_id"],
                                  "last_seq": {n: v["last_seq"] for n, v in self.built["volumes"].items()}}
        self._hush()                     # reader `du`: no question names a volume that cannot be read
        parts, self._parts = sorted(self._parts), set()
        missing = list(missing or [])
        if parts:
            status = "partial"
            missing = ([m for m in missing if m not in parts] if items else []) + parts
        elif status is None:
            if contradictions:
                status = "inconsistent"
            elif not items:
                status = "insufficient"
            else:
                status = "unique" if len(items) == 1 and not truncated else "multiple"
        out = {"q": q, "args": args, "reader": self.reader, "status": status, "items": items,
               "truncated": truncated, "missing": missing, "projection": proj}
        if contradictions:
            out["contradictions"] = contradictions
        if extra:
            out.update(extra)
        return out

    def _disputes(self, rid):
        """Stored DISPUTED relations touching a record, as the reader may see them (none for `du`: they are
        script findings)."""
        out = []
        for (rel_id,) in self.db.execute("SELECT DISTINCT rel_id FROM edge WHERE (src=? OR dst=?) AND t='DISPUTED' "
                                         "AND COALESCE(status, '') != 'rejected'" + self.vis + " ORDER BY rel_id", (rid, rid)):
            row = self._row(rel_id)
            if row is not None:
                item = self._item(rel_id, row, "body")
                if item is not None:
                    out.append(item)
        return out

    def _items(self, rows, depth):
        """rows of (id, volume, off, len, env) -> items, dropping the ones whose volume cannot be read."""
        out = []
        for r in rows:
            item = self._item(r[0], r[1:5], depth)
            if item is not None:
                out.append(item)
        return out

    # ---- named questions
    def get(self, rid, depth="body"):
        """One record by id. Status `inconsistent` when a stored DISPUTED relation touches it (lab reader)."""
        args = {"id": rid, "depth": self._depth(depth)}
        gate = self._gate("get", args)
        if gate is not None:
            return gate
        row = self._row(rid)
        if row is None:
            return self._answer("get", args, [], missing=NOT_FOUND)
        gone = self._vol_gone(row[0])
        if gone and self.reader == "du":              # D-1232: the volume file is gone, so not found at EVERY depth
            return self._answer("get", args, [], missing=NOT_FOUND)
        item = self._item(rid, row, depth)
        disputes = self._disputes(rid)
        self._hush()
        if item is None and self.reader == "du":      # his record, in a volume that cannot be read: one answer
            return self._answer("get", args, [], missing=NOT_FOUND)
        extra = None
        if gone and item is not None:                 # D-1232: the lab reader keeps the projection's answer, with a note
            self._parts.add("volume %s is %s" % (row[0], self.unavailable.get(row[0], "missing")))
            extra = {"note": "answered from the projection only: the volume file that holds this record could not "
                             "be read, so the id and envelope are what the index held when it was built"}
        return self._answer("get", args, [item] if item is not None else [], contradictions=disputes, extra=extra)

    def around(self, t, radius, limit=50, depth="body"):
        """Records whose time is within `radius` seconds of `t`, oldest first."""
        radius = min(float(radius), MAX_RADIUS)
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"time": t, "radius": radius, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("around", args)
        if gate is not None:
            return gate
        rows = self.db.execute(
            "SELECT id, volume, off, len, env FROM rec WHERE current=1 AND ts IS NOT NULL AND ts BETWEEN ? AND ?"
            + self.vis + " ORDER BY ts, id LIMIT ?", (t - radius, t + radius, limit + 1)).fetchall()
        items = self._items(rows[:limit], depth)
        return self._answer("around", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["nothing in that window"])

    def evidence_for(self, rid, max_hops=1, limit=100, depth="body"):
        """What is joined to a record by explicit relations or bracket membership, within max_hops steps.
        Each item says which relation led to it, its type, tier, author and status, so a candidate link is
        never read as an established one. A relation walked against its direction is named by the inverse its
        `rel_type` record states; no second edge is stored. Confidence does not pass along a chain: `hop` is
        distance only."""
        max_hops = max(1, min(int(max_hops), MAX_HOPS))
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"id": rid, "max_hops": max_hops, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("evidence_for", args)
        if gate is not None:
            return gate
        if self._row(rid) is None:
            return self._answer("evidence_for", args, [], missing=NOT_FOUND)
        seen = {rid}
        frontier = [rid]
        items = []
        unreachable = []                 # lab reader only (sec 3.4b rule 4); reader `du` is told nothing
        truncated = False
        pin = ", to_rev, to_vol" if self.pins else ", NULL, NULL"
        for hop in range(1, max_hops + 1):
            nxt = []
            for node in frontier:
                found = self.db.execute(
                    "SELECT dst, rel_id, t, status, by, tier, 'out'" + pin + " FROM edge WHERE src=?" + self.vis +
                    " UNION ALL SELECT src, rel_id, t, status, by, tier, 'in', NULL, NULL FROM edge WHERE dst=?"
                    + self.vis + " ORDER BY 1, 2", (node, node)).fetchall()
                for other, rel_id, t, status, by, tier, direction, to_rev, to_vol in found:
                    if other in seen:
                        continue
                    if len(items) >= limit:
                        truncated = True
                        break
                    why = None
                    if to_rev is not None:           # the link pins a revision: that one, not the current one
                        row, why = self._resolve(other, to_rev, to_vol)
                    else:
                        row = self._row(other)
                    if row is None:
                        if self.reader == "lab":
                            unreachable.append({"id": other, "rel": rel_id, "to_rev": to_rev, "to_vol": to_vol,
                                                "reason": why or self._resolve(other, to_rev, to_vol)[1]})
                        continue
                    seen.add(other)
                    nxt.append(other)
                    record = self._item(other, row, depth)
                    if record is None:
                        continue
                    rt = self.cat["rel_types"].get(t) or {}
                    link = {"rel": rel_id, "t": t, "dir": direction,
                            "read_as": rt.get("inverse", t) if direction == "in" else t,
                            "status": status or "established", "by": by, "tier": tier}
                    if to_rev is not None:
                        link["to_rev"] = to_rev
                    items.append({"id": other, "hop": hop, "from": node, "link": link, "record": record})
                if truncated:
                    break
            frontier = nxt
            if truncated or not frontier:
                break
        self._hush()
        return self._answer("evidence_for", args, items, truncated=truncated,
                            missing=[] if items else ["no relation or membership recorded"],
                            extra={"unreachable": unreachable} if unreachable else None)

    def follow(self, rel_id, depth="body", as_reader=None):
        """The record one relation points at, at the revision the link pins (`to_rev`), or the current one when
        it pins none. A lab door may ask `as_reader='du'` to learn what Du would get and why. When the target
        cannot be reached: reader `lab` is told the reason (REASONS); reader `du` gets the same answer for every
        reason, the one an unknown link gets, so a hidden record cannot be told from an absent one."""
        args = {"rel": rel_id, "depth": self._depth(depth)}
        if as_reader is not None:
            if self.reader != "lab" or as_reader not in ("du", "lab"):
                raise ValueError("as_reader is for a lab door, and must be 'du' or 'lab'")
            args["as_reader"] = as_reader
        reader = as_reader or self.reader
        cols = "dst, vis, to_rev, to_vol" if self.pins else "dst, vis, NULL, NULL"
        e = self.db.execute("SELECT " + cols + " FROM edge WHERE rel_id=? AND t!='MEMBER_OF'", (rel_id,)).fetchone()
        target, to_rev, to_vol, item = None, None, None, None
        if e is None:
            what, reason = "link", "never_existed"
        else:
            what, (target, to_rev, to_vol) = "target", (e[0], e[2], e[3])
            row, reason = self._resolve(target, to_rev, to_vol, reader)
            if row is not None and reader == "du" and e[1] != "du":
                what, row, reason = "link", None, "hidden"       # the target is his to read, the link is not
            if row is not None:
                item = self._item(target, row, depth)
                if item is None:
                    reason = "volume_unavailable"
        if reason is None:
            return self._answer("follow", args, [item],
                                extra={"to_rev": to_rev} if (to_rev is not None and self.reader == "lab") else None)
        if self.reader == "du":
            self._parts = set()           # not even "a volume is missing": one answer for every reason
            return self._answer("follow", args, [], missing=NOT_FOUND)
        self._parts = set()
        return self._answer("follow", args, [], missing=["unreachable: " + reason], status="insufficient",
                            extra={"unreachable": {"what": what, "id": target, "to_rev": to_rev, "to_vol": to_vol,
                                                   "reason": reason, "for_reader": reader}})

    def situation(self, rid, depth="body"):
        """Every bracket a record is a member of, each returned whole: the bracket and all its members, whatever
        volume each lives in (sec 3.4b; cat_dux1_subject sec 3: a situation is stored once and found from any
        member). Reader `du` gets only the brackets and members he may read; reader `lab` is also told which
        members could not be reached and why."""
        args = {"id": rid, "depth": self._depth(depth)}
        if self._row(rid) is None:
            return self._answer("situation", args, [], missing=NOT_FOUND)
        items = []
        for (bid,) in self.db.execute("SELECT DISTINCT dst FROM edge WHERE src=? AND t='MEMBER_OF'" + self.vis
                                      + " ORDER BY dst LIMIT ?", (rid, MAX_ROWS)).fetchall():
            brow = self._row(bid)
            if brow is None:
                continue
            members, unreachable = [], []
            for (mid,) in self.db.execute("SELECT DISTINCT src FROM edge WHERE dst=? AND t='MEMBER_OF'" + self.vis
                                          + " ORDER BY src LIMIT ?", (bid, MAX_ROWS)).fetchall():
                row = self._row(mid)
                rec = self._item(mid, row, depth) if row is not None else None
                if rec is not None:
                    members.append({"id": mid, "volume": row[0], "record": rec} if self.reader == "lab"
                                   else {"id": mid, "record": rec})
                elif self.reader == "lab":
                    unreachable.append({"id": mid, "reason": self._resolve(mid)[1] or "volume_unavailable"})
            item = {"bracket": bid, "record": self._item(bid, brow, depth), "members": members}
            if item["record"] is None and self.reader == "du":
                continue                  # the bracket's own volume cannot be read: for him, no such bracket
            if unreachable:
                item["unreachable"] = unreachable
            items.append(item)
        self._hush()
        return self._answer("situation", args, items, missing=[] if items else ["in no bracket"])

    def in_order(self, rid, rel_type, limit=100, depth="id"):
        """The records linked INTO a record by one relation type, in the order the links state (`ord`), then by
        id. Read from the edge table: at depth `id` no record is opened. A link with no `ord` sorts last."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"id": rid, "rel_type": rel_type, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("in_order", args)
        if gate is not None:
            return gate
        if self._row(rid) is None:
            return self._answer("in_order", args, [], missing=NOT_FOUND)
        if not self.ords:
            self._parts.add("projection proj:graph (edge.ord)")
            return self._answer("in_order", args, [])
        rows = self.db.execute("SELECT src, ord FROM edge WHERE dst=? AND t=?" + self.vis +
                               " ORDER BY ord IS NULL, ord, src LIMIT ?", (rid, rel_type, limit + 1)).fetchall()
        items = []
        for src, ordn in rows[:limit]:
            row = self._row(src)
            record = self._item(src, row, depth) if row is not None else None
            if record is not None:
                items.append({"ord": ordn, "record": record})
        return self._answer("in_order", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["no such link into it"])

    def count_by(self, type_name, key, limit=50):
        """How many current records of one payload type hold each value of an indexed body key. Lab only: a count
        over records is a readout. Answers only for a key the type's PAYLOAD_TYPE record declares `indexed`."""
        limit = max(1, min(int(limit), MAX_ROWS))
        t = type_name if "/" in str(type_name) else "%s/1" % type_name
        args = {"type": t, "key": key, "limit": limit}
        gate = self._gate("count_by", args)
        if gate is not None:
            return gate
        if "body_ix" not in self.tables:
            self._parts.add("projection body_ix")
            return self._answer("count_by", args, [])
        row = self.db.execute("SELECT value FROM meta WHERE key='indexed'").fetchone()
        decl = json.loads(row[0]).get(t, []) if row else []
        if key not in decl:
            return self._answer("count_by", args, [], missing=["that key is not declared indexed for that type"])
        rows = self.db.execute("SELECT value, COUNT(*) FROM body_ix WHERE t=? AND key=? GROUP BY value "
                               "ORDER BY 2 DESC, 1 LIMIT ?", (t, key, limit + 1)).fetchall()
        items = [{"value": v, "count": n} for v, n in rows[:limit]]
        total = self.db.execute("SELECT COUNT(*) FROM rec WHERE t=? AND current=1", (t,)).fetchone()[0]
        return self._answer("count_by", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["no record of that type holds the key"],
                            extra={"records_of_type": total, "with_key": sum(n for _v, n in rows)})

    def _alias_map(self):
        """spelling id -> [(canonical id, claim id, author, status)] from the MAY_BE_SAME claims not rejected.
        While `self._undisputed` is set (D-1233, the second count) a claim that a later rater doubts is left out."""
        if getattr(self, "_aliases", None) is None:
            self._aliases = {}
            for a, c, claim, by, status in self.db.execute(
                    "SELECT a.dst, c.dst, a.src, a.by, a.status FROM edge a JOIN edge c ON c.src=a.src AND c.t=? "
                    "WHERE a.t=? AND COALESCE(a.status, '') != 'rejected' AND a.dst != c.dst ORDER BY 2, 3",
                    (CANON_REL, ALIAS_REL)):
                self._aliases.setdefault(a, []).append((c, claim, by, status))
        if not getattr(self, "_undisputed", False):
            return self._aliases
        if getattr(self, "_aliases_undisputed", None) is None:
            doubted = self._doubt_map()
            self._aliases_undisputed = {}
            for a, claims in self._aliases.items():
                kept = [x for x in claims if x[1] not in doubted]
                if kept:
                    self._aliases_undisputed[a] = kept
        return self._aliases_undisputed

    def _doubt_map(self):
        """claim id -> [doubt id, ...]: the DOUBT/1 assessments (not rejected) whose DOUBTS link names the claim.
        A doubt is a later rater's recorded disagreement; it does not reject the claim (D-1233)."""
        if getattr(self, "_doubts", None) is None:
            self._doubts = {}
            for claim, doubt in self.db.execute(
                    "SELECT e.dst, e.src FROM edge e JOIN rec r ON r.id=e.src AND r.current=1 WHERE e.t=? "
                    "AND COALESCE(e.status, '') != 'rejected' AND COALESCE(r.status, '') != 'rejected' ORDER BY 1, 2",
                    (DOUBT_REL,)):
                self._doubts.setdefault(claim, []).append(doubt)
        return self._doubts

    def disputed_claims(self):
        """The sameness claims that stand (not rejected) and that a later rater doubts, each with what it says and
        every doubt on it: [{"claim", "alias", "canonical", "by", "doubts": [{"doubt", "rater", "reason"}]}]."""
        doubted, out = self._doubt_map(), []
        was, self._undisputed = getattr(self, "_undisputed", False), False
        try:
            amap = self._alias_map()
        finally:
            self._undisputed = was
        for a in sorted(amap):
            for c, claim, by, _status in amap[a]:
                if claim in doubted:
                    ds = []
                    for did in doubted[claim]:
                        row = self._row(did)
                        b = ((self._item(did, row, "body") if row is not None else None) or {}).get("body") or {}
                        ds.append({"doubt": did, "rater": b.get("rater"), "reason": b.get("reason")})
                    out.append({"claim": claim, "alias": a, "canonical": c, "by": by, "doubts": ds})
        return out

    def canonical_of(self, rid):
        """The record `rid` may be the same as, following claims at most MAX_HOPS steps (the lowest id when several
        claims disagree); `rid` itself when no claim names it. Lab side only: the claims are candidates."""
        amap, seen = self._alias_map(), {rid}
        for _ in range(MAX_HOPS):
            nxt = amap.get(rid)
            if not nxt or nxt[0][0] in seen:
                break
            rid = nxt[0][0]
            seen.add(rid)
        return rid

    def same_as(self, rid):
        """The one record `rid` resolves to and every spelling that resolves to the same one, each with the claim
        that says so, its author and status. Nothing was merged: these are assessments, and a rejected one is not
        followed. `disagree` lists a spelling that claims point at more than one record."""
        args = {"id": rid}
        gate = self._gate("same_as", args)
        if gate is not None:
            return gate
        if self._row(rid) is None:
            return self._answer("same_as", args, [], missing=NOT_FOUND)
        amap = self._alias_map()
        root = self.canonical_of(rid)
        items = [{"id": root, "canonical": True}]
        for a in sorted(amap):
            if a != root and self.canonical_of(a) == root and len(items) < MAX_ROWS:
                c, claim, by, status = amap[a][0]
                items.append({"id": a, "canonical": False, "claim": claim, "by": by, "status": status or "established",
                              "disputed": claim in self._doubt_map()})
        disagree = sorted(a for a in amap if len({x[0] for x in amap[a]}) > 1 and self.canonical_of(a) == root)
        return self._answer("same_as", args, items, extra={
            "canonical": root, "disagree": disagree,
            "disputed_claims": [d for d in self.disputed_claims() if self.canonical_of(d["alias"]) == root],
            "basis": "MAY_BE_SAME claims, not rejected; a doubted claim is followed and marked `disputed`; "
                     "no merge stored"})

    # ---- one record that stands for several (STANDS_FOR/1). Lab side only: the claims are candidates.
    def _stands_map(self):
        """composite id -> its claims that are not rejected, lowest claim id first. Each claim is
        {"claim", "by", "status", "parts": [(ord, part id, to_vol)]}; parts in `ord` order, a part with no `ord`
        last, a rejected PART link left out. A claim is rejected when the assessment or its COMPOSITE link is."""
        if getattr(self, "_stands", None) is None:
            self._stands = {}
            for whole, claim, by, status in self.db.execute(
                    "SELECT w.dst, w.src, w.by, w.status FROM edge w JOIN rec r ON r.id=w.src AND r.current=1 "
                    "WHERE w.t=? AND r.t=? AND COALESCE(w.status, '') != 'rejected' "
                    "AND COALESCE(r.status, '') != 'rejected' ORDER BY 1, 2", (WHOLE_REL, STANDS_TYPE)):
                parts = self.db.execute(
                    "SELECT %s, dst, to_vol FROM edge WHERE src=? AND t=? AND COALESCE(status, '') != 'rejected' "
                    "ORDER BY 1 IS NULL, 1, 2" % ("ord" if self.ords else "NULL"), (claim, PART_REL)).fetchall()
                if parts:
                    self._stands.setdefault(whole, []).append({"claim": claim, "by": by, "status": status,
                                                               "parts": parts})
        return self._stands

    def _part_root(self, rid, same):
        """The record a part resolves to through MAY_BE_SAME claims, stopping before a record that stands for
        several (a spelling is not the same thing as a composite). `rid` itself when `same` is off."""
        if not same:
            return rid
        amap, smap, seen = self._alias_map(), self._stands_map(), {rid}
        for _ in range(MAX_HOPS):
            nxt = amap.get(rid)
            if not nxt or nxt[0][0] in seen or nxt[0][0] in smap:
                break
            rid = nxt[0][0]
            seen.add(rid)
        return rid

    def stations_of(self, rid, same=True):
        """The records `rid` stands for, in the order its claim states: its parts when a STANDS_FOR claim names it
        (a part that is itself a composite is opened too, at most MAX_HOPS deep; a record already on the path is
        not opened again), else the one record it resolves to. No duplicates. The lowest claim id is followed when
        several claims name the same record."""
        smap, out = self._stands_map(), []

        def walk(x, depth, path):
            if x in smap and x not in path and depth <= MAX_HOPS:
                for _ord, part, _vol in smap[x][0]["parts"]:
                    walk(part, depth + 1, path | {x})
                return
            root = self._part_root(x, same)
            if root in smap and root != x and root not in path and depth <= MAX_HOPS:
                walk(root, depth, path)
            elif root not in out:
                out.append(root)
        walk(rid, 0, frozenset())
        return out

    def members_of(self, rid, same=True):
        """The records one record stands for, by the STANDS_FOR claim on it that is not rejected: each part in the
        stated order with its `ord`, the record it resolves to (`same`), whether it is written yet, and whether it
        is itself a composite. Nothing was merged or split. `mode` says how the parts relate; `disagree` lists
        other claims on the same record, and a MAY_BE_SAME claim that calls the composite one station."""
        args = {"id": rid, "same": bool(same)}
        gate = self._gate("members_of", args)
        if gate is not None:
            return gate
        if self._row(rid) is None:
            return self._answer("members_of", args, [], missing=NOT_FOUND)
        claims = self._stands_map().get(rid)
        if not claims:
            return self._answer("members_of", args, [], missing=["no claim says it stands for several"])
        c = claims[0]
        row = self._row(c["claim"])
        body = ((self._item(c["claim"], row, "body") if row is not None else None) or {}).get("body") or {}
        items = []
        for ordn, part, to_vol in c["parts"][:MAX_ROWS]:
            item = {"ord": ordn, "id": part, "resolves_to": self._part_root(part, same),
                    "written": self._row(part) is not None, "composite": part in self._stands_map()}
            if to_vol is not None:
                item["to_vol"] = to_vol
            items.append(item)
        disagree = [x["claim"] for x in claims[1:]] + [x[1] for x in self._alias_map().get(rid, [])]
        return self._answer("members_of", args, items, truncated=len(c["parts"]) > MAX_ROWS, extra={
            "claim": c["claim"], "by": c["by"], "claim_status": c["status"] or "established", "mode": body.get("mode"),
            "confidence": body.get("confidence"), "stations": self.stations_of(rid, same), "disagree": disagree,
            "basis": "STANDS_FOR claims, not rejected; no merge or split stored"})

    def stands_in(self, rid, same=True):
        """The composite records a station appears in: every record a STANDS_FOR claim (not rejected) says stands
        for it, with the claim, its mode and the station's `ord` there. With `same` a part counts when it resolves
        to the same record as `rid`. One level: a composite inside a composite is found by asking about it."""
        args = {"id": rid, "same": bool(same)}
        gate = self._gate("stands_in", args)
        if gate is not None:
            return gate
        smap = self._stands_map()
        mine = self._part_root(rid, same)
        items = []
        for whole in sorted(smap):
            for c in smap[whole]:
                for ordn, part, _vol in c["parts"]:
                    if (part == rid or (same and self._part_root(part, same) == mine)) and len(items) < MAX_ROWS:
                        row = self._row(c["claim"])
                        body = ((self._item(c["claim"], row, "body") if row is not None else None) or {}).get("body")
                        items.append({"composite": whole, "claim": c["claim"], "mode": (body or {}).get("mode"),
                                      "ord": ordn, "as": part, "by": c["by"], "status": c["status"] or "established"})
        return self._answer("stands_in", args, items, missing=[] if items else ["in no composite record"],
                            extra={"basis": "STANDS_FOR claims, not rejected; no merge or split stored"})

    # ---- generic entity questions (D-1236). An entity is a record; a record belongs to it by an OF_ENTITY link.
    def _v(self, alias):
        return " AND %s.vis='du'" % alias if self.reader == "du" else ""

    def _of(self, alias="x"):
        """SQL for 'ids of the records of one entity' (one ? for the entity id), as the reader may see them."""
        return ("SELECT %s.src FROM edge %s WHERE %s.t='%s' AND %s.dst=? AND %s%s"
                % (alias, alias, alias, ENTITY_REL, alias, LIVE % alias, self._v(alias)))

    def _types(self, types):
        types = tuple(t if "/" in t else t + "/1" for t in (types or ()))
        return types, (" AND r.t IN (%s)" % ",".join("?" * len(types)) if types else "")

    def _earliest(self, target, rel_type, last=False, types=None, through=False, also=None):
        """(id, ts) of the earliest (or latest) record with a time from which a live `rel_type` link arrives at
        `target`, or with `through` at any record of the entity `target`. With `also`, the record must itself
        carry a live `also` link to `target` (an event of two entities is a record of both; his percept of it is
        about the one he meant). None when there is none."""
        types, tsql = self._types(types)
        hit, args = "e.dst=?", [rel_type, target]
        if through:
            hit, args = "(e.dst=? OR e.dst IN (%s))" % self._of(), args + [target]
        if also:
            hit += (" AND EXISTS (SELECT 1 FROM edge a WHERE a.src=r.id AND a.t=? AND a.dst=? AND " + LIVE % "a"
                    + self._v("a") + ")")
            args += [also, target]
        return self.db.execute(
            "SELECT r.id, r.ts FROM edge e JOIN rec r ON r.id=e.src AND r.current=1 AND r.ts IS NOT NULL AND "
            + LIVE % "r" + self._v("r") + " WHERE e.t=? AND " + LIVE % "e" + self._v("e") + " AND " + hit + tsql
            + " ORDER BY r.ts %s, r.id LIMIT 1" % ("DESC" if last else "ASC"), tuple(args) + types).fetchone()

    def earliest_by(self, target, rel_type, last=False, types=None, through=False, also=None, depth="body"):
        """The earliest (`last`: the latest) record by time that a `rel_type` link joins to `target`. With
        `through`, links arriving at any record of the entity `target` count as well (his percept of one of her
        states is a record 'of her'). Reader `du` is answered from links and records he may read, nothing else."""
        args = {"target": target, "rel_type": rel_type, "last": bool(last), "types": list(types or []),
                "through": bool(through), "also": also, "depth": self._depth(depth)}
        gate = self._gate("earliest_by", args)
        if gate is not None:
            return gate
        hit = self._earliest(target, rel_type, last, types, through, also)
        row = self._row(hit[0]) if hit else None
        item = self._item(hit[0], row, depth) if row is not None else None
        if item is None:
            return self._answer("earliest_by", args, [], missing=NOT_FOUND)
        return self._answer("earliest_by", args, [item], extra={"when": hit[1]})

    def _unlinked(self, entity, rel_type, types=None):
        """(SQL tail, args) for the records of `entity` at which no live `rel_type` link arrives (an anti-join)."""
        types, tsql = self._types(types)
        tail = ("FROM rec r WHERE r.current=1 AND " + LIVE % "r" + " AND r.id IN (" + self._of() + ")" + tsql
                + " AND NOT EXISTS (SELECT 1 FROM edge e WHERE e.dst=r.id AND e.t=? AND " + LIVE % "e" + ")")
        return tail, (entity,) + types + (rel_type,)

    def without_link(self, entity, rel_type, types=None, limit=20, depth="id"):
        """Records of an entity that no `rel_type` link arrives at, newest first, with the count by record type
        beside the count of all its records (e.g. world events about her that no record of his is a percept of).
        Lab only: it reads the hidden side."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"entity": entity, "rel_type": rel_type, "types": list(types or []), "limit": limit,
                "depth": self._depth(depth)}
        gate = self._gate("without_link", args)
        if gate is not None:
            return gate
        if self._row(entity) is None:
            return self._answer("without_link", args, [], missing=NOT_FOUND)
        tail, targs = self._unlinked(entity, rel_type, types)
        by_type = dict(self.db.execute("SELECT r.t, COUNT(*) " + tail + " GROUP BY r.t", targs))
        tt, tsql = self._types(types)
        total = dict(self.db.execute("SELECT r.t, COUNT(*) FROM rec r WHERE r.current=1 AND " + LIVE % "r"
                                     + " AND r.id IN (" + self._of() + ")" + tsql + " GROUP BY r.t", (entity,) + tt))
        rows = self.db.execute("SELECT r.id, r.volume, r.off, r.len, r.env " + tail + " ORDER BY r.ts DESC, r.id LIMIT ?",
                               targs + (limit + 1,)).fetchall()
        return self._answer("without_link", args, self._items(rows[:limit], depth), truncated=len(rows) > limit,
                            extra={"unlinked_by_type": by_type, "records_by_type": total,
                                   "unlinked": sum(by_type.values()), "records": sum(total.values()),
                                   "basis": "no live %s link arrives at the record" % rel_type})

    def _across(self, rel_type):
        """[(rel id, from, to, bracket of from, bracket of to)] for every live `rel_type` link."""
        br = "(SELECT m.dst FROM edge m WHERE m.src=%s AND m.t='MEMBER_OF' ORDER BY m.dst LIMIT 1)"
        return self.db.execute("SELECT r.rel_id, r.src, r.dst, %s, %s FROM edge r WHERE r.t=? AND %s ORDER BY r.src, "
                               "r.rel_id" % (br % "r.src", br % "r.dst", LIVE % "r"), (rel_type,)).fetchall()

    def across_brackets(self, rel_type, limit=20):
        """For every `rel_type` link, the bracket its source sits in against the bracket its target sits in: the
        same one, two different ones, or one end in none. Items are the links that cross. Lab only."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"rel_type": rel_type, "limit": limit}
        gate = self._gate("across_brackets", args)
        if gate is not None:
            return gate
        rows = self._across(rel_type)
        cross = [x for x in rows if x[3] and x[4] and x[3] != x[4]]
        loose = [x for x in rows if x[3] and not x[4]]
        items = [{"rel": r, "from": a, "from_bracket": ba, "to": b, "to_bracket": bb}
                 for r, a, b, ba, bb in (cross + loose)[:limit]]
        return self._answer("across_brackets", args, items, truncated=len(cross) + len(loose) > limit,
                            status="multiple" if rows else None, missing=[] if rows else NOT_FOUND,
                            extra={"links": len(rows), "across_two_brackets": len(cross),
                                   "within_one_bracket": sum(1 for x in rows if x[3] and x[3] == x[4]),
                                   "from_a_bracket_to_none": len(loose),
                                   "from_outside_any_bracket": sum(1 for x in rows if not x[3])})

    def entities_of(self, rid):
        """The entity records one record is linked to (more than one when an event is of two entities). Lab only."""
        args = {"id": rid}
        gate = self._gate("entities_of", args)
        if gate is not None:
            return gate
        rows = self.db.execute("SELECT DISTINCT e.dst FROM edge e WHERE e.src=? AND e.t=? AND " + LIVE % "e"
                               + " ORDER BY e.dst LIMIT ?", (rid, ENTITY_REL, MAX_ROWS)).fetchall()
        return self._answer("entities_of", args, [{"id": r[0]} for r in rows], missing=[] if rows else NOT_FOUND)

    def own_confidence(self, rid, depth="body"):
        """Du's own stated confidence about one record of his (OWN_CONFIDENCE, D-1239): written by him, from an act
        of his, in words. Readable by him. Nothing a script or judge rated is ever returned here."""
        args = {"id": rid, "depth": self._depth(depth)}
        gate = self._gate("own_confidence", args)
        if gate is not None:
            return gate
        ids = [r[0] for r in self.db.execute(
            "SELECT b.id FROM body_ix b JOIN rec r ON r.id=b.id AND r.current=1 AND r.by='du' AND " + LIVE % "r"
            + self._v("r") + " WHERE b.t=? AND b.key='target' AND b.value=? ORDER BY r.ts, b.id LIMIT ?",
            (J.OWN_TYPE, rid, MAX_ROWS))]
        items = [i for i in (self._item(x, self._row(x), depth) for x in ids if self._row(x) is not None) if i]
        return self._answer("own_confidence", args, items, missing=[] if items else NOT_FOUND)

    def what_changed(self, volume, since, limit=100, depth="body"):
        """Records after a position in one volume, in order. For `lab` the position is the volume's sequence
        number and superseded lines are included. For `du` it is a count of the records Du may read (dense, so
        gaps cannot show how many hidden records lie between)."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"volume": volume, "since": since, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("what_changed", args)
        if gate is not None:
            return gate
        if self.reader == "du":
            rows = self.db.execute("SELECT id, volume, off, len, env, du_ord, 1 FROM rec WHERE volume=? AND "
                                   "du_ord>? ORDER BY du_ord LIMIT ?", (volume, since, limit + 1)).fetchall()
        else:
            rows = self.db.execute("SELECT id, volume, off, len, env, seq, current FROM rec WHERE volume=? AND "
                                   "seq>? ORDER BY seq LIMIT ?", (volume, since, limit + 1)).fetchall()
        items = []
        for r in rows[:limit]:
            if depth == "envelope" and r[4] is None:          # a superseded line has no envelope in the index
                record = {"id": r[0]}
            else:
                record = self._item(r[0], r[1:5], depth)
            if record is None:
                continue
            item = {"pos": r[5], "record": record}
            if self.reader == "lab":
                item["current"] = bool(r[6])
            items.append(item)
        return self._answer("what_changed", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["nothing after that position"])

    def find_word(self, word, limit=20, depth="body"):
        """Records whose text holds a word. Du-side search runs on its own index, built only from what Du may read."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"word": word, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("find_word", args)
        if gate is not None:
            return gate
        if self.built and self.built.get("fts5"):
            term = '"' + str(word).replace('"', '""') + '"'
            ids = [r[0] for r in self.db.execute("SELECT id FROM %s WHERE %s MATCH ? ORDER BY id LIMIT ?"
                                                 % (self.fts, self.fts), (term, limit + 1))]
        else:
            ids = [r[0] for r in self.db.execute("SELECT id FROM %s WHERE body LIKE ? ORDER BY id LIMIT ?"
                                                 % self.fts, ("%" + str(word) + "%", limit + 1))]
        items = []
        for rid in ids[:limit]:
            row = self._row(rid)
            if row is not None:
                item = self._item(rid, row, depth)
                if item is not None:
                    items.append(item)
        return self._answer("find_word", args, items, truncated=len(ids) > limit,
                            missing=[] if items else ["no record holds that word"])

    def related(self, rid, rule, limit=50, depth="body"):
        """Records related to `rid` by a `rel_rule` record. The relation is computed here from the rule; no
        relation line is stored for the pair. Each item's link says so, with the rule and its version."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"id": rid, "rule": rule, "limit": limit, "depth": self._depth(depth)}
        gate = self._gate("related", args)
        if gate is not None:
            return gate
        rr = self.cat["rel_rules"].get(rule)
        row = self._row(rid)
        if rr is None or row is None or (self.reader == "du" and rr.get("reader") == "lab"):
            return self._answer("related", args, [], missing=NOT_FOUND)
        # for `du` the link names the rule by its plain name: the rule's record id is a lab record
        link = {"rule": rule if self.reader == "lab" else rr["name"], "version": rr["version"], "stored": False,
                "contract": rr.get("contract")}
        if rr["name"] == "within_seconds":
            me = self.db.execute("SELECT ts FROM rec WHERE id=? AND current=1" + self.vis, (rid,)).fetchone()
            rows = []
            if me and me[0] is not None:
                rows = self.db.execute(
                    "SELECT id, volume, off, len, env, ts FROM rec WHERE current=1 AND ts IS NOT NULL AND ts "
                    "BETWEEN ? AND ? AND id<>?" + self.vis + " ORDER BY ts, id LIMIT ?",
                    (me[0] - rr["params"]["seconds"], me[0] + rr["params"]["seconds"], rid, limit + 1)).fetchall()
            extra = [{"seconds_apart": round(r[5] - me[0], 3)} for r in rows]
        else:
            mine = self.db.execute("SELECT scene FROM tuple_ix WHERE id=?", (rid,)).fetchone()
            if rr["name"] == "tuple_in_scene":
                ids = [mine[0]] if mine else [r[0] for r in self.db.execute(
                    "SELECT id FROM tuple_ix WHERE scene=? ORDER BY ts, id LIMIT ?", (rid, limit + 1))]
            else:
                link.update({"rel_type": "SAME_IN", "respect": rr["respect"], "exact": rr["exact"]})
                ids = [r[0] for r in self.db.execute(
                    "SELECT id FROM tuple_ix WHERE scene=? AND id<>? ORDER BY ts, id LIMIT ?",
                    (mine[0], rid, limit + 1))] if mine else []
            rows = []
            for i in ids:
                r = self._row(i)
                if r is not None:
                    rows.append((i,) + tuple(r))
            extra = [{} for _ in rows]
        items = []
        for r, ex in list(zip(rows, extra))[:limit]:
            record = self._item(r[0], r[1:5], depth)
            if record is not None:
                items.append({"id": r[0], "link": dict(link, **ex), "record": record})
        return self._answer("related", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["nothing related by that rule"])

    def tuples_at(self, place=None, standpoint=None, scene=None, limit=50, depth="body"):
        """Tuples by scene, or by place and standpoint, oldest first. Lab reader only."""
        limit = max(1, min(int(limit), MAX_ROWS))
        args = {"place": place, "standpoint": standpoint, "scene": scene, "limit": limit,
                "depth": self._depth(depth)}
        gate = self._gate("tuples_at", args)
        if gate is not None:
            return gate
        where, vals = [], []
        for col, v in (("scene", scene), ("place", place), ("standpoint", standpoint)):
            if v is not None:
                where.append(col + "=?")
                vals.append(v)
        if not where:
            return self._answer("tuples_at", args, [], missing=["name a scene, a place or a standpoint"])
        ids = [r[0] for r in self.db.execute("SELECT id FROM tuple_ix WHERE %s ORDER BY ts, id LIMIT ?"
                                             % " AND ".join(where), vals + [limit + 1])]
        rows = []
        for i in ids[:limit]:
            r = self._row(i)
            if r is not None:
                rows.append((i,) + tuple(r))
        items = self._items(rows, depth)
        return self._answer("tuples_at", args, items, truncated=len(ids) > limit,
                            missing=[] if items else ["no tuple there"])

    def absent(self, space):
        """Values in a space's declared domain that no tuple has. Lab reader only. Answerable only because the
        `space` record declares its whole domain; a space with an open domain gives `insufficient`."""
        args = {"space": space}
        gate = self._gate("absent", args)
        if gate is not None:
            return gate
        sp = self.cat["spaces"].get(space)
        if sp is None:
            return self._answer("absent", args, [], missing=NOT_FOUND)
        if not sp.get("domain"):
            return self._answer("absent", args, [], missing=["the space declares no closed domain"])
        field = sp.get("field")
        if space == "space:standpoint":
            have = {(p, s) for p, s in self.db.execute("SELECT DISTINCT place, standpoint FROM tuple_ix")}
            gone = [v for v in sp["domain"] if tuple(v) not in have]
            outside = sorted(h for h in have if list(h) not in sp["domain"])
        elif field and "." not in field:
            have = {v for (v,) in self.db.execute(
                "SELECT DISTINCT s.value FROM scene_ix s JOIN tuple_ix t ON t.scene = s.scene WHERE s.key=?",
                (field,))}
            gone = [v for v in sp["domain"] if v not in have]
            outside = sorted(h for h in have if h not in sp["domain"])
        else:
            return self._answer("absent", args, [], missing=["no index holds this space's values per tuple"])
        items = [{"value": v, "tuples": 0} for v in gone]
        extra = {"domain_size": len(sp["domain"]), "outside_declared_domain": [list(o) if isinstance(o, tuple) else o
                                                                              for o in outside]}
        return self._answer("absent", args, items, extra=extra,
                            status=None if items else "unique",
                            missing=[] if items else ["nothing absent: every declared value has a tuple"])

    def stats(self, volume):
        """The statistics view of one volume: counts, distinct values, ranges, counts per scene. Lab reader only;
        a statistic about Du's own records is a readout (D-0434)."""
        args = {"volume": volume}
        gate = self._gate("stats", args)
        if gate is not None:
            return gate
        row = self.db.execute("SELECT body FROM stats WHERE volume=?", (volume,)).fetchone()
        if row is None:
            return self._answer("stats", args, [], missing=NOT_FOUND)
        return self._answer("stats", args, [json.loads(row[0])])

    def _match_set(self, q, kw):
        """Every id that satisfies a restriction question, with no page limit. None: not a restriction, or bad
        arguments. Only for chain's narrowing step."""
        try:
            if q == "around" and set(kw) == {"t", "radius"}:
                t, radius = float(kw["t"]), min(float(kw["radius"]), MAX_RADIUS)
                sql = "SELECT id FROM rec WHERE current=1 AND ts IS NOT NULL AND ts BETWEEN ? AND ?" + self.vis
                vals = (t - radius, t + radius)
            elif q == "tuples_at" and kw and set(kw) <= {"scene", "place", "standpoint"}:
                sql = "SELECT id FROM tuple_ix WHERE " + " AND ".join(c + "=?" for c in sorted(kw))
                vals = tuple(kw[c] for c in sorted(kw))
            elif q == "find_word" and set(kw) == {"word"}:
                if self.built and self.built.get("fts5"):
                    sql = "SELECT id FROM %s WHERE %s MATCH ?" % (self.fts, self.fts)
                    vals = ('"' + str(kw["word"]).replace('"', '""') + '"',)
                else:
                    sql = "SELECT id FROM %s WHERE body LIKE ?" % self.fts
                    vals = ("%" + str(kw["word"]) + "%",)
            else:
                return None
            return {r[0] for r in self.db.execute(sql, vals)}
        except (TypeError, ValueError, sqlite3.Error):
            return None

    def chain(self, steps):
        """A chained question: a list of steps, each a named question with its own bounds. An argument given as
        "$prev" is filled with each id the step before returned (at most 20). Visibility is applied inside every
        step, because every step is an ordinary door question. The plan (what each step needs) is read from
        the catalogue. A step with "narrow": True (lab reader only, J-4734) does not walk: it keeps the previous
        ids that also satisfy its question, tested against the whole match set, not a limited page. Two such
        restrictions commute; two walks do not."""
        args = {"steps": steps}
        allowed = ("get", "around", "evidence_for", "what_changed", "find_word", "related", "tuples_at")
        if not isinstance(steps, list) or not steps or len(steps) > MAX_STEPS \
                or any(not isinstance(s, dict) or s.get("q") not in allowed for s in steps):
            return self._answer("chain", args, [], missing=NOT_FOUND)
        prev, items, trail, parts, truncated = None, [], [], set(), False
        for step in steps:
            kw = dict(step.get("args") or {})
            if step.get("narrow"):
                keep = self._match_set(step["q"], kw) if self.reader == "lab" and prev is not None else None
                if keep is None:
                    return self._answer("chain", args, [], missing=NOT_FOUND)
                items = [it for it in items if (it.get("id") or (it.get("record") or {}).get("id")) in keep]
                prev = [i for i in prev if i in keep]
                trail.append({"q": step["q"], "narrow": True, "status": "insufficient" if not items else
                              ("unique" if len(items) == 1 else "multiple")})
                if not items:
                    break
                continue
            if "id" in kw:
                kw["rid"] = kw.pop("id")
            slot = [k for k, v in kw.items() if v == "$prev"]
            runs = [dict(kw, **{k: p for k in slot}) for p in (prev or [])[:MAX_CARRY]] if slot else [kw]
            got, seen, order, statuses = [], set(), [], set()
            for one in runs:
                try:
                    a = getattr(self, step["q"])(**one)
                except (TypeError, ValueError):
                    return self._answer("chain", args, [], missing=NOT_FOUND)
                statuses.add(a["status"])
                truncated = truncated or a["truncated"]
                if a["status"] == "partial":
                    parts.update(m for m in a["missing"] if m.startswith(("volume", "projection", "a shared")))
                for it in a["items"]:
                    iid = it.get("id") or (it.get("record") or {}).get("id")
                    if iid not in seen:
                        seen.add(iid)
                        order.append(iid)
                        got.append(it)
            entry = {"q": step["q"], "status": "partial" if "partial" in statuses else
                     ("insufficient" if not got else ("unique" if len(got) == 1 else "multiple"))}
            if self.reader == "lab":
                need = self.cat["questions"].get(step["q"], {})
                entry["needs"] = {"projections": need.get("projections"), "volumes": need.get("volumes")}
            trail.append(entry)
            items, prev = got, [i for i in order if i]
            if not got:
                break
        self._parts = parts
        return self._answer("chain", args, items if len(trail) == len(steps) else [], truncated=truncated,
                            missing=[] if items and len(trail) == len(steps) else ["the chain ended with nothing"],
                            extra={"steps": trail})

    QUESTIONS = ("get", "around", "evidence_for", "what_changed", "find_word")
    QUESTIONS_0B = ("related", "tuples_at", "absent", "stats", "chain")
