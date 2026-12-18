"""DuX1 cat tuple lab: the "which cat" proposals as candidate assessments in an observer-only volume, and the door
question that reads them (lab only; nothing in Du reads this; no model call).

  schema              PAYLOAD_TYPE, KIND_OWNER and QUESTION records for the types below
  du_cat_refs         Du's own rows from the cat referent ledger that say no cat (REFERENT_ROW, `by: du`, readable
                      by him: it is his text, cut at source by the ledger)
  cat_two_world       the two cats as the world holds them (CAT_IDENTITY `cat:self` and `cat:tom`), hidden
  cat_tuple_observer  OBSERVER ONLY. One WHICH_CAT assessment per row, kind `assess`, visibility lab, status
                      candidate, rater `script:cat_tuple_v1`, confidence in words. It uses hidden world state (where
                      each cat really was), so no part of it may reach reader `du`. A proposal, never a merge: no
                      record of his is changed and no ABOUT link is written.

`TupleDoor.which_cat(id)` answers "which cat" for reader lab (the auditor) and gives reader `du` the answer an
unknown id gets.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J                  # noqa: E402
import door as D                     # noqa: E402
import cat_tuple_join as TJ          # noqa: E402

SCHEMA, REFS, WORLD, OBS = "schema", "du_cat_refs", "cat_two_world", "cat_tuple_observer"
VIA = {SCHEMA: "cat_tuple_schema/1", REFS: "du_cat_refs_writer/1", WORLD: "cat_two_world_writer/1",
       OBS: "cat_tuple_observer_writer/1"}
RATER = "script:" + TJ.RULE["name"]
METHOD = ("label join, not distance: his place label against each cat's world record in the 900 s up to the row "
          "(cat_loop_ledger, cat_tom_ledger, geometry tuple labels); rule " + TJ.RULE["name"])
OWNERS = {"REFERENT_ROW": REFS, "CAT_IDENTITY": WORLD, "WHICH_CAT": OBS}
INDEXED = {"WHICH_CAT": ["target", "outcome", "cat"]}
QUESTIONS = {"which_cat": {"name": "which_cat", "reader": "lab", "projections": ["proj:by_id"], "volumes": "result",
                           "bounds": "20 rows"}}
ORDER = (("cat-tuple-schema-1", SCHEMA), ("cat-tuple-refs-1", REFS), ("cat-tuple-world-1", WORLD),
         ("cat-tuple-observer-1", OBS))


def words(row):
    """Confidence in words. Set from the check against the rows where Du himself said which cat and from the hand
    check; never a claim of certainty."""
    if row["verdict"] != "one":
        return "none: no single candidate"
    if row["cat"] == TJ.GREY:
        return "moderate"
    return "very low" if row["tom"] == ["distant_cat_recent"] else "low"


def _rec(vol, k, rid, t, body, ts=None, src=None):
    du = vol == REFS
    r = {"k": k, "id": rid, "t": t + "/1", "by": {REFS: "du", WORLD: "world"}.get(vol, "script"), "via": VIA[vol],
         "visibility": "du" if du else "lab", "status": "candidate" if vol == OBS else "established",
         "origin": {REFS: "experienced", WORLD: "imported", SCHEMA: "generated"}.get(vol, "inferred"), "body": body}
    if ts is not None:
        r["times"] = {"experienced" if du else "event": float(ts)}
    if src:
        r["src"] = src
    return r


def build(rows, src):
    """Judged rows (cat_tuple_join.assign) and the source facts -> {volume: [records]}. Pure."""
    refs, obs = [], []
    for r in rows:
        rid = "ref:%d" % r["line"]
        refs.append(_rec(REFS, "block", rid, "REFERENT_ROW", {
            "content": r["text"], "place": r["place"] if r["place_from"] == "record" else None, "reader": r["source"],
            "text_cut_at_source": True, "source": "cat_referent_ledger.jsonl", "confidence": 0.6,
            "confidence_rule": "cat_conf_v1"}, r["ts"], {"store": "data/cat_referent_ledger.jsonl", "line": r["line"]}))
        obs.append(_rec(OBS, "assess", "which:" + rid, "WHICH_CAT", {
            "rater": RATER, "method": METHOD, "target": rid, "target_vol": REFS, "outcome": r["verdict"],
            "cat": r["cat"], "confidence": words(r), "observer_only": True, "uses_hidden_world_state": True,
            "proposal_not_merge": True,
            "labels": {"his_place": r["place"], "place_from": r["place_from"], "standpoint": r["standpoint"],
                       "grey_in_reach": r["grey"], "grey_at": r["grey_at"], "tom_in_reach": r["tom"]}}, r["ts"]))
    grey, tom = src.get("grey_state") or {}, src.get("tom_state") or {}
    world = [_rec(WORLD, "block", TJ.GREY, "CAT_IDENTITY", {
                "name": grey.get("name"), "phase": grey.get("phase"), "born_ts": grey.get("born_ts"),
                "appeared_ts": grey.get("appeared_ts"), "module": "core/cat.py", "confidence": 0.99},
                grey.get("appeared_ts"), {"store": "data/cat_state.json"}),
             _rec(WORLD, "block", TJ.TOM, "CAT_IDENTITY", {
                 "name": None, "key": "tom", "born_ts": tom.get("born_ts"), "scars": tom.get("scars"),
                 "first_ledger_ts": (src.get("tom_ledger") or {}).get("first_ts"), "module": "core/cat_tom.py",
                 "name_note": "the world holds no name for him; 'Cinder' is the founder's word and is in no file",
                 "confidence": 0.99}, (src.get("tom_ledger") or {}).get("first_ts"), {"store": "data/cat_tom_state.json"})]

    def sch(rid, t, body):
        return _rec(SCHEMA, "block", rid, t, body)
    owners = dict({"PAYLOAD_TYPE": SCHEMA, "KIND_OWNER": SCHEMA, "QUESTION": SCHEMA}, **OWNERS)
    schema = [sch("type:" + n, "PAYLOAD_TYPE", dict({"name": n, "versions": [1]},
                                                    **({"indexed": INDEXED[n]} if n in INDEXED else {})))
              for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    schema += [sch("owner:" + n, "KIND_OWNER", {"kind": n, "volume": v}) for n, v in sorted(owners.items())]
    schema += [sch("q:" + n, "QUESTION", body) for n, body in sorted(QUESTIONS.items())]
    return {SCHEMA: schema, REFS: refs, WORLD: world, OBS: obs}


def write_all(folder, vols):
    os.makedirs(folder, exist_ok=True)
    for run_id, vol in ORDER:
        J.run_conversion(folder, run_id, {vol: vols[vol]}, {vol: {"store": "cat_tuple_sources.extract (read-only)"}},
                         [vol], owner_prefix=VIA[vol].split("/")[0])


class TupleDoor(D.Door):
    def _gate(self, q, args):
        if q in QUESTIONS:
            self.cat["questions"].setdefault(q, QUESTIONS[q])
        return super()._gate(q, args)

    def which_cat(self, rid):
        """The script proposals about which cat one record of his refers to. Reader lab only: reader `du` gets
        the answer an unknown id gets, whether or not a proposal exists."""
        args = {"id": rid}
        gate = self._gate("which_cat", args)
        if gate is not None:
            return gate
        rows = self.db.execute("SELECT id FROM body_ix WHERE t='WHICH_CAT/1' AND key='target' AND value=?" + self.vis
                               + " ORDER BY id LIMIT 20", (rid,)).fetchall()
        items = []
        for (aid,) in rows:
            row = self._row(aid)
            item = self._item(aid, row, "body") if row is not None else None
            if item is not None:
                items.append(item)
        if not items:
            return self._answer("which_cat", args, [], missing=D.NOT_FOUND)
        body = items[0]["body"]
        return self._answer("which_cat", args, items,
                            extra={"proposal": {"outcome": body.get("outcome"), "cat": body.get("cat"),
                                                "confidence": body.get("confidence"), "rater": body.get("rater"),
                                                "is_a_merge": False}})


def main(rows, src, out):
    import projection as P
    import validate as V
    vols = build(rows, src)
    for name in os.listdir(out) if os.path.isdir(out) else []:
        if name.endswith((J.EXT, ".sqlite")) or name == "manifest.json":
            os.remove(os.path.join(out, name))       # only the files this writer owns; the lab's tsv/json stay
    write_all(out, vols)
    rep = V.validate_dir(out)
    proj = P.build(out)
    one = next((r for r in rows if r["verdict"] == "one"), rows[0])
    rid = "ref:%d" % one["line"]
    lab, du = TupleDoor(out, "lab"), TupleDoor(out, "du")
    try:
        a, b = lab.which_cat(rid), du.which_cat(rid)
        gate = {"asked": rid, "lab": {"status": a["status"], "proposal": a.get("proposal")},
                "du": {"status": b["status"], "items": len(b["items"]), "missing": b["missing"]},
                "du_reads_his_own_row": du.get(rid)["status"],
                "du_get_of_the_assessment": du.get("which:" + rid)["status"],
                "du_visible_records_outside_his_volume": du.db.execute(
                    "SELECT COUNT(*) FROM rec WHERE vis='du' AND volume<>?", (REFS,)).fetchone()[0]}
    finally:
        lab.close()
        du.close()
    return {"records": {v: len(r) for v, r in vols.items()}, "validator_ok": rep.ok, "errors": rep.rules(),
            "unresolved": len(rep.unresolved), "projection": proj, "reader_gate": gate,
            "journal_bytes": {v: os.path.getsize(J.volume_path(out, v)) for v in vols}}
