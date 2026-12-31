"""Phase 0b batch 2 (J-4734): the fragment-to-tuple join, object sections and the two-order narrowing chain.
FIXTURE rows for the builders; the commute test reads the lab volumes through a copy in a temp folder."""
import common as K
import convert as C
import door as D
import phase0b_batch2 as B2
import place_overlap as PO
import projection as P


def _row(ts, thought, source="idle", stamp=True):
    return {"ts": ts, "thought": thought, "source": source, "stamp": stamp}


def _join(t):
    text = "x" * 90
    located = [(0, 1, _row(100.0, text[:70])), (1, 1, _row(101.0, text[:70])), (2, 1, _row(100.1, text[:70], "reply")),
               (3, 1, _row(200.0, "y", stamp=False)), (4, 1, _row(310.0, "z"))]
    stamps = [{"fragment_id": "a", "tuple_ts": 100.2, "source": "experienced:idle", "content": text},
              {"fragment_id": "b", "tuple_ts": 200.0, "source": "idle", "content": "y"},
              {"fragment_id": "c", "tuple_ts": 300.0, "source": "idle", "content": "z"}]
    rels, info = B2.join_records(stamps, located)
    t.ok("batch2.join_key", len(rels) == 1 and rels[0]["to"] == "tup:0" and rels[0]["body"]["candidates"] == 2
         and rels[0]["body"]["ambiguous"] and info == {"fragments": 3, "joined": 1, "ambiguous": 1, "unmatched": 2},
         "FIXTURE: nearest of two (marked ambiguous); other source, no stamp flag and 10 s away do not join: %s" % info)


def _exact(t):
    located = [(0, 1, _row(100.0, "other", stamp=False)), (1, 1, _row(101.0, "mine"))]
    base = {"source": "idle", "content": "mine", "tuple_ts": 101.0}
    rels, info = B2.join_records([dict(base, fragment_id="a", census_ts=100.0),
                                  dict(base, fragment_id="b", census_ts=101.0),
                                  dict(base, fragment_id="c", census_ts=55.0)], located)
    got = [(r["to"], r["body"]["method"], r["body"]["head_match"]) for r in rels]
    t.ok("batch2.exact_key", got == [("tup:0", "census_ts", False), ("tup:1", "census_ts", True)]
         and info["unmatched"] == 1,
         "FIXTURE: census_ts names the row even when a nearer head match exists; a missing row stays unmatched: %s" % got)
    rows = [{"ts": 0.0, "place": "study"}, {"ts": 300.0, "place": "study"}, {"ts": 600.0, "place": "shore"},
            {"ts": 5000.0, "place": "shore"}]
    res = PO.overlap([(100.0, "study"), (200.0, "shore"), (400.0, "study"), (900.0, "shore")], rows)
    t.ok("batch2.place_overlap", (res["compared"], res["agree"], res["skipped"]) == (2, 1, 2),
         "FIXTURE: a move between samples and a long gap are skipped, a wrong place disagrees: %s" % res)


def _sections(t):
    world = {"o": {"object_id": "o", "object_class": "plant", "name": "n", "location": "l", "observations": [],
                   "causal_history": [], "physical_state": {"vigour": 1, "wood_type": "ash"},
                   "causal_state": {"kind": "k"}}}
    s = [r for r in B2.schema_records(world) if r["t"] == "OBJECT_SECTIONS/1"][0]["body"]["sections"]
    t.ok("batch2.object_sections", s["identity"] == ["object_class", "object_id"]
         and s["dynamic"] == ["location", "name", "physical_state.vigour"]
         and s["semi_fixed"] == ["causal_state.kind", "physical_state.wood_type"]
         and s["perceived_identity"] == ["observations"], "FIXTURE: %s" % s)


def _commute(t):
    folder = K.copy_lab(K.tmpdir())
    P.build(folder)
    lab, du = D.Door(folder, reader="lab"), D.Door(folder, reader="du")
    ids = lambda a: {i.get("id") or i["record"]["id"] for i in a["items"]}
    try:
        db = lab.db
        pairs, skipped, bad, nonempty = 0, 0, [], 0
        picks = db.execute("SELECT t.place, r.ts FROM tuple_ix t JOIN rec r ON r.id=t.id AND r.current=1 "
                           "WHERE t.place IS NOT NULL AND r.ts IS NOT NULL GROUP BY t.place ORDER BY t.place").fetchall()
        for place, ts in picks:
            a = {"q": "tuples_at", "args": {"place": place}}
            b = {"q": "around", "args": {"t": ts, "radius": 5.0}}
            lim = lambda s: {"q": s["q"], "args": dict(s["args"], limit=D.MAX_ROWS)}
            sa, sb = getattr(lab, a["q"])(**lim(a)["args"]), getattr(lab, b["q"])(**lim(b)["args"])
            if sa["truncated"] and sb["truncated"]:
                skipped += 1
                continue
            # run the order(s) whose walking side is whole; both must equal the intersection of the full sets
            hand = lab._match_set(a["q"], a["args"]) & lab._match_set(b["q"], b["args"])
            for first, second, ans in ((a, b, sa), (b, a, sb)):
                if ans["truncated"]:
                    skipped += 1
                    continue
                got = ids(lab.chain([lim(first), dict(second, narrow=True)]))
                pairs += 1
                nonempty += bool(got)
                if got != hand:
                    bad.append((place, first["q"], len(got), len(hand)))
            if not sa["truncated"] and not sb["truncated"] and ids(sa) & ids(sb) != hand:
                bad.append((place, "pages", 0, len(hand)))
        t.ok("batch2.two_order_narrow", pairs and nonempty and not bad,
             "%d orders run (%d non-empty), %d skipped as truncated, mismatches %s" % (pairs, nonempty, skipped, bad[:3]))
        rid = db.execute("SELECT id FROM rec WHERE current=1 AND ts IS NOT NULL AND id LIKE 'tup:%' ORDER BY id").fetchone()[0]
        walk_a = {"q": "get", "args": {"id": rid}}
        near = {"q": "around", "args": {"t": db.execute("SELECT ts FROM rec WHERE id=?", (rid,)).fetchone()[0],
                                        "radius": 5.0}}
        hyp = "hyp:" + C.DANDELION_HYP
        one = ids(lab.chain([{"q": "get", "args": {"id": hyp}}, {"q": "evidence_for", "args": {"id": "$prev"}}]))
        two = ids(lab.chain([{"q": "evidence_for", "args": {"id": hyp}}, {"q": "get", "args": {"id": hyp}}]))
        t.ok("batch2.walks_do_not_commute", one and two == {hyp} and one != two,
             "negative control: two walking steps give a different set by order (%d vs %d)" % (len(one), len(two)))
        thought = None
        for r in db.execute("SELECT id FROM tuple_ix ORDER BY id LIMIT 200").fetchall():
            own = lab.get(r[0])["items"][0]["body"]["own"]
            words = [w for w in str(own.get("thought") or "").split() if w.isalpha() and len(w) > 5]
            if words:
                thought = (r[0], words[0])
                break
        t.ok("batch2.tuple_thought_words", thought and thought[0] in lab._match_set("find_word", {"word": thought[1]})
             and thought[0] not in du._match_set("find_word", {"word": thought[1]}),
             "a word of a tuple's thought finds the tuple for the lab reader and never for du: %s" % (thought,))
        step = [{"q": "get", "args": {"id": rid}}, dict(near, narrow=True)]
        refused = (du.chain(step), lab.chain([dict(near, narrow=True)]), lab.chain([walk_a, dict(walk_a, narrow=True)]))
        t.ok("batch2.narrow_refused", all(not a["items"] for a in refused) and ids(lab.chain(step)) == {rid},
             "du reader, a first step and a walk question give nothing; lab keeps the id that matches")
    finally:
        lab.close()
        du.close()


def run(t):
    _join(t)
    _exact(t)
    _sections(t)
    _commute(t)
