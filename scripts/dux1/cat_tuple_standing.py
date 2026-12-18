"""DuX1 cat tuple lab: the standing of every "which cat" proposal, and the withdrawal of the tom-only ones
(lab only; nothing in Du reads this; no model call).

The label join (cat_tuple_v1) wrote 9,103 candidate WHICH_CAT assessments. On 2026-12-02 the founder and an outside
reviewer did not accept the result as a pass: the hand check agreed with 0 of 20 tom proposals. This module

  1. withdraws every tom-only proposal by the format's own claim mechanism: a `rev` line on the WHICH_CAT
     assessment that sets `status: rejected` (the door and the validator leave rejected claims out), and a rejecting
     assessment by rater `founder-directed:2026-12-02` that says why. No line is deleted: revision 1 stays in the
     journal and is still listed in the projection's revision index. Du's own rows (`du_cat_refs`) are not written.
  2. gives every proposal exactly one WHICH_CAT_STANDING assessment in the observer-only volume
     `cat_tuple_standing`, with one of four standings the door can filter on:
        candidate        one cat proposed, nobody has checked it
        checked_agreed   one cat proposed, an independent reading of that row agreed
        rejected         withdrawn or rejected (the claim's own status is `rejected` too)
        unresolved       the rule gave no single cat (either / neither / unlabelled)

Only rows a hand check read are moved off `candidate`; a tom-only row is rejected whether or not it was read.
Everything here is visibility lab and uses hidden world state, so reader `du` gets "not found" for all of it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J                  # noqa: E402
import door as D                     # noqa: E402
import cat_tuple_join as TJ          # noqa: E402
import cat_tuple_volumes as TV       # noqa: E402

STAND = "cat_tuple_standing"
VIA = "cat_tuple_standing_writer/1"
CLAIM_T, STAND_T = "WHICH_CAT/1", "WHICH_CAT_STANDING/1"
STANDINGS = ("candidate", "checked_agreed", "rejected", "unresolved")
DIRECTED = "founder-directed:2026-12-02"
CHECKER = "agent:hand-check:2026-12-02"
MECHANICAL = "script:cat_tuple_standing_v1"
WITHDRAW_WHY = ("tom-only proposals withdrawn on founder direction 2026-12-02: the hand check agreed with 0 of 20 "
                "(11 disagree, 9 cannot tell); the rule reads the grey cat being out of reach plus a loose far-shape "
                "label as the tom being meant")
METHOD = {"rejected": "withdrawal of the tom-only proposals of cat_tuple_v1 after the hand check (checked_rows.tsv)",
          "checked_agreed": "one agent read the row's text against the proposal (checked_rows.tsv); not a ruling",
          "candidate": "no check made: the proposal stands as the script wrote it",
          "unresolved": "no check made: the rule gave no single cat"}
QUESTIONS = {
    "by_standing": {"name": "by_standing", "reader": "lab", "projections": ["proj:by_id"], "volumes": "result",
                    "bounds": "200 rows"},
    "standing_counts": {"name": "standing_counts", "reader": "lab", "projections": ["proj:by_id"], "volumes": []}}
CHECKED = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "lab", "dux1_cat_tuple_data", "checked_rows.tsv")


def read_checks(path=CHECKED):
    """{ledger line: (reading, why)} from the hand-check sheet (tab separated; a line starting with # is a note)."""
    out = {}
    with open(path, encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip() and not ln.startswith("#")]
    head = rows[0]
    li, ri, wi = head.index("ledger_line"), head.index("reading"), head.index("why")
    for r in rows[1:]:
        out[int(r[li])] = (r[ri].strip(), r[wi].strip())
    return out


def decide(body, check=None):
    """One proposal -> (standing, rater, reading, reason). Pure.
    A tom-only proposal is rejected whatever the check said (the whole tom half is withdrawn). A grey proposal
    moves only when a hand check read that very row: agree -> checked_agreed, disagree -> rejected."""
    reading, why = check or (None, None)
    if body.get("outcome") != "one" or not body.get("cat"):
        return "unresolved", MECHANICAL, None, "the rule gave no single cat: " + str(body.get("outcome"))
    if body["cat"] == TJ.TOM:
        if reading == "disagree":
            return "rejected", DIRECTED, reading, "hand check disagreed: %s. %s" % (why, WITHDRAW_WHY)
        return "rejected", DIRECTED, reading, WITHDRAW_WHY
    if reading == "agree":
        return "checked_agreed", CHECKER, reading, "hand check agreed: " + str(why)
    if reading == "disagree":
        return "rejected", CHECKER, reading, "hand check disagreed: " + str(why)
    return "candidate", MECHANICAL, reading, "not checked" if reading is None else "hand check could not tell: " + str(why)


def _line(rid):
    try:
        return int(str(rid).rsplit(":", 1)[1])
    except (IndexError, ValueError):
        return None


def plan(claims, checks):
    """Current WHICH_CAT records -> (standing records, revised claims). Pure. A claim is revised only when its
    standing is `rejected`: its status becomes `rejected` and its body says who withdrew it and why."""
    stand, revised = [], []
    for cur in sorted(claims, key=lambda r: r["id"]):
        body = dict(cur["body"])
        body.pop("withdrawn", None)
        standing, rater, reading, reason = decide(body, checks.get(_line(body.get("target"))))
        sid = "stand:" + cur["id"]
        mech = rater == MECHANICAL
        rec = {"k": "assess", "id": sid, "t": STAND_T, "by": "script" if mech else "agent", "via": VIA,
               "visibility": "lab", "status": "candidate" if standing == "checked_agreed" else "established",
               "origin": "generated" if mech else "inferred",
               "body": {"rater": rater, "method": METHOD[standing], "target": cur["id"], "target_vol": TV.OBS,
                        "about": body.get("target"), "standing": standing, "reading": reading, "reason": reason,
                        "cat": body.get("cat"), "outcome": body.get("outcome"), "observer_only": True,
                        "uses_hidden_world_state": True, "proposal_not_merge": True}}
        if cur.get("times"):
            rec["times"] = dict(cur["times"])
        stand.append(rec)
        if standing == "rejected":
            new = {k: v for k, v in J.public(cur).items() if k not in ("seq", "sum", "rev", "replaces", "of_kind")}
            new.update({"k": "assess", "status": "rejected",
                        "body": dict(body, withdrawn={"by": rater, "standing": sid, "reason": reason})})
            revised.append(new)
    return stand, revised


def schema_records():
    def sch(rid, t, body):
        return {"k": "block", "id": rid, "t": t + "/1", "by": "script", "via": "cat_tuple_standing_schema/1",
                "visibility": "lab", "status": "established", "origin": "generated", "body": body}
    name = STAND_T.split("/")[0]
    out = [sch("type:" + name, "PAYLOAD_TYPE", {"name": name, "versions": [1],
                                                "indexed": ["target", "about", "standing", "reading", "rater", "cat"]}),
           sch("owner:" + name, "KIND_OWNER", {"kind": name, "volume": STAND})]
    out += [sch("q:" + n, "QUESTION", body) for n, body in sorted(QUESTIONS.items())]
    return out


def apply(folder, checks, tag="cat-tuple-standing-1"):
    """Append the standings and the withdrawals to the lab folder. Nothing is rewritten or deleted; a second call
    with the same checks appends nothing but checkpoints. Returns the change counts per volume."""
    view = J.load_view(folder)
    claims = [r for r in view.current.values() if r.get("t") == CLAIM_T]
    stand, revised = plan(claims, checks)
    src = {"store": "cat_tuple_standing.plan over the current WHICH_CAT records"}
    out = {}
    for run, vol, recs in ((tag + "-schema", TV.SCHEMA, schema_records()), (tag + "-claims", TV.OBS, revised),
                           (tag + "-standing", STAND, stand)):
        out[vol] = J.run_conversion(folder, run, {vol: recs}, {vol: src}, [vol])
    return out


def tally(stand):
    out = {s: 0 for s in STANDINGS}
    for r in stand:
        out[r["body"]["standing"]] += 1
    return out


class StandingDoor(TV.TupleDoor):
    """The auditor's door over the standings. Reader `du` gets the answer an unknown id or question gets."""

    def _gate(self, q, args):
        if q in QUESTIONS:
            self.cat["questions"].setdefault(q, QUESTIONS[q])
        return super()._gate(q, args)

    def _standing(self, claim_id):
        row = self.db.execute("SELECT id FROM body_ix WHERE t=? AND key='target' AND value=?" + self.vis
                              + " ORDER BY id LIMIT 1", (STAND_T, claim_id)).fetchone()
        srow = self._row(row[0]) if row else None
        return self._item(row[0], srow, "body") if srow is not None else None

    def which_cat(self, rid):
        """The proposal about one record of his, with its standing (reader lab only)."""
        a = super().which_cat(rid)
        if "proposal" in a and a["items"]:
            s = self._standing(a["items"][0]["id"])
            b = (s or {}).get("body") or {}
            a["proposal"].update({"standing": b.get("standing"), "standing_by": b.get("rater"),
                                  "standing_reason": b.get("reason"),
                                  "withdrawn": a["items"][0].get("status") == "rejected"})
        return a

    def by_standing(self, standing, limit=20):
        """The proposals with one standing: [{id, about}] lowest id first, and the whole count."""
        args = {"standing": standing, "limit": limit}
        gate = self._gate("by_standing", args)
        if gate is not None:
            return gate
        limit = max(1, min(int(limit), 200))
        ids = [r[0] for r in self.db.execute(
            "SELECT id FROM body_ix WHERE t=? AND key='standing' AND value=?" + self.vis + " ORDER BY id LIMIT ?",
            (STAND_T, standing, limit + 1))]
        if not ids:
            return self._answer("by_standing", args, [], missing=D.NOT_FOUND)
        n = self.db.execute("SELECT COUNT(*) FROM body_ix WHERE t=? AND key='standing' AND value=?" + self.vis,
                            (STAND_T, standing)).fetchone()[0]
        items = [{"id": i[len("stand:"):], "about": i[len("stand:which:"):], "standing": standing} for i in ids[:limit]]
        return self._answer("by_standing", args, items, truncated=len(ids) > limit, extra={"count": n})

    def standing_counts(self):
        args = {}
        gate = self._gate("standing_counts", args)
        if gate is not None:
            return gate
        rows = self.db.execute("SELECT value, COUNT(*) FROM body_ix WHERE t=? AND key='standing'" + self.vis
                               + " GROUP BY value ORDER BY value", (STAND_T,)).fetchall()
        if not rows:
            return self._answer("standing_counts", args, [], missing=D.NOT_FOUND)
        return self._answer("standing_counts", args, [{"standing": s, "count": n} for s, n in rows],
                            extra={"counts": dict(rows)})


def main(folder=None):
    import json
    import projection as P
    import validate as V
    folder = folder or os.path.dirname(CHECKED)
    refs = J.volume_path(folder, TV.REFS)
    before = J.file_digest(refs)
    changes = apply(folder, read_checks())
    rep = V.validate_dir(folder)
    proj = P.build(folder)
    lab, du = StandingDoor(folder, "lab"), StandingDoor(folder, "du")
    try:
        counts = lab.standing_counts().get("counts")
        claims = [r[0] for r in lab.db.execute("SELECT value FROM body_ix WHERE t=? AND key='target'", (STAND_T,))]
        leaks = sum(1 for c in claims
                    if du.which_cat(c[len("which:"):])["items"] or du.get(c)["items"] or du.get("stand:" + c)["items"])
        own = sum(1 for c in claims if du.get(c[len("which:"):])["status"] == "unique")
        gate = {"proposals": len(claims), "du_reached_a_proposal_or_standing": leaks, "du_reads_his_own_row": own,
                "du_by_standing": du.by_standing("rejected")["missing"],
                "du_visible_records_outside_his_volume": du.db.execute(
                    "SELECT COUNT(*) FROM rec WHERE vis='du' AND volume<>?", (TV.REFS,)).fetchone()[0],
                "claims_with_status_rejected": lab.db.execute(
                    "SELECT COUNT(*) FROM rec WHERE t=? AND current=1 AND status='rejected'", (CLAIM_T,)).fetchone()[0],
                "first_revisions_still_in_the_journal": lab.db.execute(
                    "SELECT COUNT(*) FROM rev_ix WHERE id LIKE 'which:%' AND rev=1").fetchone()[0]}
    finally:
        lab.close()
        du.close()
    out = {"changes": changes, "validator_ok": rep.ok, "errors": rep.rules(), "unresolved": len(rep.unresolved),
           "standing_counts": counts, "reader_gate": gate, "du_cat_refs_untouched": J.file_digest(refs) == before,
           "projection": proj, "journal_bytes": {v: os.path.getsize(J.volume_path(folder, v))
                                                  for v in (TV.OBS, STAND, TV.REFS)}}
    with open(os.path.join(folder, "standing_summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, sort_keys=True)
    return out


if __name__ == "__main__":
    import json
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else None), indent=1, ensure_ascii=False))
