"""DuX1 query door, factory flow questions: named, bounded questions over the stream records that
native_streams.py writes. A thin module beside door.py; the caller writes no join.

  losses_on_path(destination)   every loss on every stream into a destination, in hop order
  unmet_needs(destination)      what the destination needs and does not get, with where it already exists
  factories_by_impact()         factories ranked by streams through them, then losses and breaches on them
  changes_for(file)             every proposed change touching a file, with its streams, destinations and factories
  breaches_by_principle()       breaches (and charters) grouped by the principle they cite
  parts_of(factory)             the stations a PART_OF link says are part of a factory, with their own hops (D-1235)
  rollup_beside_ranking(factory) the ranking, and beside it one factory rolled up with all its parts' hops (D-1254)

All are lab questions (the QUESTION records in the schema volume say so): reader `du` gets the answer an
unknown id gets, before anything is looked up. Every answer is bounded by MAX_ROWS and says when it was truncated.
Adjacency and counts come from the projection's edge table; record text is read from the journal, whole.
"""
import door as D
import native_streams as N


# a sixth question, added after the stream writer's five (D-1235). Kept here, not in native_streams.QUESTIONS, so the
# schema volume the stream writer produces is unchanged; factory_rulings.py writes its QUESTION record.
EXTRA_QUESTIONS = {
    "parts_of": {"name": "parts_of", "reader": "lab", "projections": ["proj:graph", "proj:by_id"],
                 "volumes": "result", "bounds": "200 rows", "walks": ["PART_OF", "RUNS_AT", "HOP_OF", "LOST_AT"]},
    "rollup_beside_ranking": {"name": "rollup_beside_ranking", "reader": "lab",
                              "projections": ["proj:graph", "proj:by_id"], "volumes": "result", "bounds": "200 rows",
                              "walks": ["PART_OF", "RUNS_AT", "HOP_OF", "LOST_AT", "BREACH_AT", "STANDS_FOR"]},
}


class StreamDoor(D.Door):
    def _gate(self, q, args):
        need = N.QUESTIONS.get(q) or EXTRA_QUESTIONS.get(q)
        if need is not None:
            self.cat["questions"].setdefault(q, need)               # a folder whose schema volume predates them
        return super()._gate(q, args)

    def _limit(self, limit):
        return max(1, min(int(limit), D.MAX_ROWS))

    def _body(self, rid):
        row = self._row(rid)
        item = self._item(rid, row, "body") if row is not None else None
        return (item or {}).get("body") or {}

    def _out(self, rid, t):
        return [r[0] for r in self.db.execute("SELECT dst FROM edge WHERE src=? AND t=? ORDER BY dst LIMIT ?",
                                              (rid, t, D.MAX_ROWS))]

    def losses_on_path(self, destination, limit=100):
        """Every loss on every stream into a destination: by stream, then hop order, then the loss's own order."""
        dest, limit = N.dest_id(destination), self._limit(limit)
        args = {"destination": dest, "limit": limit}
        gate = self._gate("losses_on_path", args)
        if gate is not None:
            return gate
        if self._row(dest) is None:
            return self._answer("losses_on_path", args, [], missing=D.NOT_FOUND)
        rows = self.db.execute(
            "SELECT s.src, h.src, l.src FROM edge s JOIN edge h ON h.dst=s.src AND h.t='HOP_OF' "
            "JOIN edge l ON l.dst=h.src AND l.t='LOST_AT' WHERE s.dst=? AND s.t='INTO' ORDER BY %s LIMIT ?"
            % ("1, h.ord, l.ord, 2, 3" if self.ords else "1, 2, 3"), (dest, limit + 1)).fetchall()
        items, hops = [], {}
        for stream, hop, loss in rows[:limit]:
            if hop not in hops:
                hops[hop] = (self._body(hop), self._out(hop, "RUNS_AT"))
            hb, at = hops[hop]
            lb = self._body(loss)
            items.append({"stream": stream, "hop": hop, "order": hb.get("order"), "factory": hb.get("factory"),
                          "at": at, "loss": loss, "n": lb.get("n"), "how": lb.get("how"), "what": lb.get("what"),
                          "file_line": lb.get("file_line")})
        items.sort(key=lambda x: (x["stream"], x["order"] or 0, x["n"] or 0))
        return self._answer("losses_on_path", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["no loss recorded on any stream into it"])

    def unmet_needs(self, destination, limit=100):
        """What does not arrive at a destination, per stream into it, with where the information already exists."""
        dest, limit = N.dest_id(destination), self._limit(limit)
        args = {"destination": dest, "limit": limit}
        gate = self._gate("unmet_needs", args)
        if gate is not None:
            return gate
        if self._row(dest) is None:
            return self._answer("unmet_needs", args, [], missing=D.NOT_FOUND)
        rows = self.db.execute(
            "SELECT s.src, m.src FROM edge s JOIN edge m ON m.dst=s.src AND m.t='MISSING_AT' "
            "WHERE s.dst=? AND s.t='INTO' ORDER BY 1, 2 LIMIT ?", (dest, limit + 1)).fetchall()
        items = []
        for stream, miss in rows[:limit]:
            b = self._body(miss)
            items.append({"stream": stream, "missing": miss, "n": b.get("n"), "info": b.get("info"),
                          "exists_where": b.get("exists_where"), "why_not_arriving": b.get("why_not_arriving")})
        items.sort(key=lambda x: (x["stream"], x["n"] or 0))
        return self._answer("unmet_needs", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["nothing recorded as missing"])

    def factories_by_impact(self, limit=20, same=True, split=False):
        """Factories with at least one hop, ranked by streams through them, then losses at their hops, then breaches
        sited at them. `breaches_at` counts inferred BREACH_AT links (file:line overlap); `charter_cites` counts
        principles a judge charter about the factory cites. A hop naming several prompts counts for each.
        With `same` (the default) a factory written under several spellings is counted once: every spelling a
        MAY_BE_SAME claim resolves to one record is added to that record and listed in `aliases`. The claims are
        candidates and nothing is merged in the journal; `same=False` counts each FACTORY record as written.
        With `split` (off by default: the numbers are then exactly those of before STANDS_FOR existed) a hop at a
        record that a STANDS_FOR claim says stands for several stations counts toward EACH of those stations and
        not toward the composite record; the composite is listed in the station's `via`. All three modes count
        the same way (for `alternatives` the hop runs at one of them; which one is not recorded). A station a
        claim names that has no record yet is still counted, with `written` false.
        Two counts, always (D-1233): `identities` follows every claim that is not rejected; `identities_without_
        disputed` leaves out the claims a later rater doubts (a DOUBT/1 record); `disputed_claims` names them.
        The ranked items follow every standing claim, and an item reached through a doubted claim says so.
        A PART_OF link is never followed here (D-1235): a hop counts at the function it runs at, not at the
        file-level factory the function is part of. Ask `parts_of` for that."""
        limit = self._limit(limit)
        args = {"limit": limit, "same": bool(same)}
        if split:
            args["split"] = True
        gate = self._gate("factories_by_impact", args)
        if gate is not None:
            return gate
        def tally():
            canon = self.canonical_of if same else (lambda x: x)
            smap = self._stands_map() if split else {}
            fac, opened = {}, set()

            def roots(fid):
                return self.stations_of(fid, same) if split else [canon(fid)]

            def at(fid, only=None):
                out = []
                for root in roots(fid):
                    if only is not None and root not in only:
                        continue
                    f = fac.setdefault(root, {"streams": set(), "hops": set(), "breaches": set(), "changes": set(),
                                              "charter_cites": 0, "aliases": set(), "via": set()})
                    if fid != root:
                        f["via" if fid in smap else "aliases"].add(fid)
                        if fid in smap:
                            opened.add(fid)
                    out.append(f)
                return out
            for fid, hop, stream in self.db.execute(
                    "SELECT f.dst, f.src, ho.dst FROM edge f JOIN edge ho ON ho.src=f.src AND ho.t='HOP_OF' "
                    "WHERE f.t='RUNS_AT'"):
                for f in at(fid):
                    f["streams"].add(stream)
                    f["hops"].add(hop)
            on_a_hop = set(fac)
            lost = dict(self.db.execute("SELECT dst, COUNT(*) FROM edge WHERE t='LOST_AT' GROUP BY dst"))
            for t, key in (("BREACH_AT", "breaches"), ("CHANGES", "changes")):
                for fid, src in self.db.execute("SELECT dst, src FROM edge WHERE t=?", (t,)):
                    for f in at(fid, on_a_hop):
                        f[key].add(src)
            for fid, n in self.db.execute("SELECT c.dst, COUNT(*) FROM edge c JOIN edge ci ON ci.src=c.src AND ci.t='CITES' "
                                          "WHERE c.t='CHARTER_OF' GROUP BY c.dst"):
                for f in at(fid, on_a_hop):
                    f["charter_cites"] += n
            rows = sorted(((fid, len(f["streams"]), len(f["hops"]), sum(lost.get(h, 0) for h in f["hops"]),
                            len(f["breaches"]), f["charter_cites"], len(f["changes"]), sorted(f["aliases"]),
                            sorted(f["via"])) for fid, f in fac.items()), key=lambda r: (-r[1], -r[3], -r[4], r[0]))
            return rows, opened

        rows, opened = tally()
        disputed, undisputed = [], None
        if same:
            disputed = self.disputed_claims()
            if disputed:
                self._undisputed = True
                try:
                    undisputed = len(tally()[0])
                finally:
                    self._undisputed = False
            else:
                undisputed = len(rows)
        shaky = {d["alias"] for d in disputed}
        items = [{"factory": r[0], "name": self._body(r[0]).get("name"), "streams": r[1], "hops": r[2], "losses": r[3],
                  "breaches_at": r[4], "charter_cites": r[5], "changes": r[6], "aliases": r[7]} for r in rows[:limit]]
        for item in items:
            if shaky & set(item["aliases"]):
                item["aliases_disputed"] = sorted(shaky & set(item["aliases"]))
        basis = "MAY_BE_SAME claims followed (candidates, nothing merged)" if same else "each FACTORY record as written"
        extra = {"identities": len(rows), "identity_basis": basis}
        if same:
            extra.update(identities_without_disputed=undisputed, disputed_claims=disputed,
                         disputed_note="`identities` follows every claim not rejected; `identities_without_disputed` "
                                       "leaves out the %d claim(s) a later rater doubts" % len(disputed))
        if split:
            for item, r in zip(items, rows):
                item.update(via=r[8], written=self._row(r[0]) is not None)
            extra.update(identity_basis=basis + "; STANDS_FOR claims opened (a composite's hop counts at each station)",
                         identities_written=sum(1 for r in rows if self._row(r[0]) is not None),
                         composites_opened=len(opened), stations_via_composites=sum(1 for r in rows if r[8]))
        return self._answer("factories_by_impact", args, items, truncated=len(rows) > limit, extra=extra)

    def parts_of(self, factory, limit=100):
        """The stations a PART_OF link (not rejected) says are part of `factory`, each with the hops that run at it,
        and the totals over all of them. This is how a question about a file-level census factory's activity is
        answered (D-1235): the hops are counted at the functions; nothing here is added to `factories_by_impact`.
        A part is resolved through the sameness claims, so a spelling and its record are one part."""
        limit = self._limit(limit)
        args = {"factory": factory, "limit": limit}
        gate = self._gate("parts_of", args)
        if gate is not None:
            return gate
        if self._row(factory) is None:
            return self._answer("parts_of", args, [], missing=D.NOT_FOUND)
        parts = [r[0] for r in self.db.execute(
            "SELECT DISTINCT src FROM edge WHERE dst=? AND t=? AND COALESCE(status, '') != 'rejected' ORDER BY src "
            "LIMIT ?", (factory, D.PARTOF_REL, D.MAX_ROWS + 1))]
        want = {self.canonical_of(p): p for p in parts}
        at = {root: (set(), set()) for root in want}
        me, own = self.canonical_of(factory), (set(), set())
        for fid, hop, stream in self.db.execute(
                "SELECT f.dst, f.src, ho.dst FROM edge f JOIN edge ho ON ho.src=f.src AND ho.t='HOP_OF' "
                "WHERE f.t='RUNS_AT'"):
            root = self.canonical_of(fid)
            if root in at:
                at[root][0].add(hop)
                at[root][1].add(stream)
            if root == me:                                   # the factory's own hops, under any of its spellings
                own[0].add(hop)
                own[1].add(stream)
        lost = dict(self.db.execute("SELECT dst, COUNT(*) FROM edge WHERE t='LOST_AT' GROUP BY dst"))
        rows = sorted(((root, len(h), len(st), sum(lost.get(x, 0) for x in h)) for root, (h, st) in at.items()),
                      key=lambda r: (-r[2], -r[1], r[0]))
        items = [{"part": r[0], "linked_as": want[r[0]], "name": self._body(r[0]).get("name"), "hops": r[1],
                  "streams": r[2], "losses": r[3]} for r in rows[:limit]]
        hops = set().union(*(h for h, _s in at.values())) if at else set()
        streams = set().union(*(st for _h, st in at.values())) if at else set()
        return self._answer("parts_of", args, items, truncated=len(rows) > limit or len(parts) > D.MAX_ROWS,
                            missing=[] if items else ["no PART_OF link names it"],
                            extra={"parts": len(rows), "hops_at_parts": len(hops), "streams_through_parts": len(streams),
                                   "losses_at_parts": sum(lost.get(x, 0) for x in hops),
                                   "hops_at_the_factory_itself": len(own[0]),
                                   "streams_through_the_factory_itself": len(own[1]),
                                   "basis": "PART_OF links, not rejected; a hop is counted at the part it runs at "
                                            "and never added to the factory's own count"})

    def rollup_beside_ranking(self, factory, limit=5, split=False):
        """The ranking exactly as `factories_by_impact` gives it, and beside it one factory rolled up with the hops of
        all its PART_OF parts (D-1254). The roll-up is never inside the ranking: `items` are untouched. Streams, hops,
        losses and breaches are unions over the factory and its parts. `place_if_ranked` is where that total would
        stand under the ranking's own order with the factory and its parts taken out (None: below MAX_ROWS), and
        `would_change_top` says whether it would be among the first `limit`."""
        limit = self._limit(limit)
        args = {"factory": factory, "limit": limit, "split": bool(split)}
        gate = self._gate("rollup_beside_ranking", args)
        if gate is not None:
            return gate
        if self._row(factory) is None:
            return self._answer("rollup_beside_ranking", args, [], missing=D.NOT_FOUND)
        ranked = self.factories_by_impact(D.MAX_ROWS, split=split)
        linked = [r[0] for r in self.db.execute(
            "SELECT DISTINCT src FROM edge WHERE dst=? AND t=? AND COALESCE(status, '') != 'rejected' ORDER BY src",
            (factory, D.PARTOF_REL))]
        me = self.canonical_of(factory)
        parts = {self.canonical_of(p) for p in linked} - {me}
        group = parts | {me}

        def inside(fid):
            return bool(group.intersection(self.stations_of(fid, True) if split else [self.canonical_of(fid)]))
        hops, streams, at_parts = set(), set(), set()
        for fid, hop, stream in self.db.execute(
                "SELECT f.dst, f.src, ho.dst FROM edge f JOIN edge ho ON ho.src=f.src AND ho.t='HOP_OF' "
                "WHERE f.t='RUNS_AT'"):
            if inside(fid):
                hops.add(hop)
                streams.add(stream)
                if self.canonical_of(fid) != me:
                    at_parts.add(hop)
        lost = dict(self.db.execute("SELECT dst, COUNT(*) FROM edge WHERE t='LOST_AT' GROUP BY dst"))
        losses = sum(lost.get(h, 0) for h in hops)
        breaches = {src for fid, src in self.db.execute("SELECT dst, src FROM edge WHERE t='BREACH_AT'")
                    if inside(fid)}
        others = [x for x in ranked["items"] if x["factory"] not in group]
        key = (-len(streams), -losses, -len(breaches), me)
        above = sum(1 for x in others if (-x["streams"], -x["losses"], -x["breaches_at"], x["factory"]) < key)
        place = above + 1 if streams and (above < len(others) or not ranked["truncated"]) else None
        rollup = {"factory": me, "name": self._body(me).get("name"), "parts_linked": len(parts), "hops": len(hops),
                  "hops_at_parts": len(at_parts), "streams": len(streams), "losses": losses,
                  "breaches_at": len(breaches), "place_if_ranked": place,
                  "would_change_top": place is not None and place <= limit}
        return self._answer("rollup_beside_ranking", args, ranked["items"][:limit],
                            truncated=len(ranked["items"]) > limit or ranked["truncated"],
                            missing=[] if parts else ["no PART_OF link names it"], extra={"rollup": rollup})

    def changes_for(self, file, limit=50):
        """Every proposed change that touches a file, with the streams it was proposed for, their destinations and
        the factories it changes. Answers also for a file no hop names (the link is then unresolved, not absent)."""
        fid, limit = N.file_id(file), self._limit(limit)
        args = {"file": fid, "limit": limit}
        gate = self._gate("changes_for", args)
        if gate is not None:
            return gate
        rows = self.db.execute("SELECT DISTINCT src FROM edge WHERE dst=? AND t='TOUCHES' ORDER BY src LIMIT ?",
                               (fid, limit + 1)).fetchall()
        items = []
        for (chg,) in rows[:limit]:
            b = self._body(chg)
            streams = self._out(chg, "PROPOSED_FOR")
            dests = sorted({d for s in streams for d in self._out(s, "INTO")})
            items.append({"change": chg, "kind": b.get("kind"), "size": b.get("size"),
                          "needs_founder": b.get("needs_founder"), "text": b.get("change"), "streams": streams,
                          "destinations": dests, "factories": self._out(chg, "CHANGES")})
        return self._answer("changes_for", args, items, truncated=len(rows) > limit,
                            missing=[] if items else ["no change recorded as touching it"],
                            extra={"file_traced": self._row(fid) is not None})

    def breaches_by_principle(self, limit=20):
        """Principles ranked by the breaches that cite them. One breach may cite several principles and is counted
        under each; nothing is merged. `charters` counts judge charters whose breach text cites the principle."""
        limit = self._limit(limit)
        args = {"limit": limit}
        gate = self._gate("breaches_by_principle", args)
        if gate is not None:
            return gate
        rows = self.db.execute(
            "SELECT c.dst, SUM(r.t='BREACH/1'), SUM(r.t='CHARTER/1'), COUNT(DISTINCT o.dst) FROM edge c "
            "JOIN rec r ON r.id=c.src AND r.current=1 LEFT JOIN edge o ON o.src=c.src AND o.t='BREACH_ON' "
            "WHERE c.t='CITES' GROUP BY c.dst ORDER BY 2 DESC, 3 DESC, 1 LIMIT ?", (limit + 1,)).fetchall()
        items = []
        for pid, breaches, charters, streams in rows[:limit]:
            ex = [r[0] for r in self.db.execute("SELECT src FROM edge WHERE dst=? AND t='CITES' ORDER BY src LIMIT 3",
                                                (pid,))]
            items.append({"principle": pid, "name": self._body(pid).get("name"), "breaches": breaches,
                          "charters": charters, "streams": streams, "examples": ex})
        return self._answer("breaches_by_principle", args, items, truncated=len(rows) > limit)
