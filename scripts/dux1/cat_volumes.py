"""DuX1 native writer #3: the cat, as two accounts in two volumes (lab only; nothing in Du reads this; no model calls).

Plan: cat_dux1_subject sec 3 and 4, jsondu sec 3.4b (D-1192). Sources are plain rows from cat_sources.extract()
(live files read-only) or a fixture. `build` is pure.

  schema       PAYLOAD_TYPE, KIND_OWNER, REL_TYPE and QUESTION records, only for types that have rows
  cat_world    the cat as the world holds her. Every record `by: world`, hidden from Du, confidence 0.99:
                 CAT_IDENTITY `cat:self`, CAT_STATE (one per change of place or activity), CAT_HUNT, CAT_HARM,
                 CAT_CALL_RESPONSE (what she did with a call of his), CAT_FIRST (the world's stamp of a first)
  du_cat       Du's own records of her. Every block `by: du`, readable by Du, with `source` and a `confidence`
               below 1 (rule cat_conf_v1 is the writer's, a candidate: no source holds a confidence of his):
                 SIGHTING (the cat line that rode into his scene, whole), LOOK, GO, CALL, REACH (deeds toward her),
                 NAMING (the deed fragment), THOUGHT (a memory fragment of his that names her), MENTION (a thought
                 the referent ledger counted as about her; the ledger keeps only the start of the text),
                 EARLY (his earliest fragments that say "cat"), FIRST_NOTED (his activity record of a first)
               links, all hidden from Du because they point at the world's record: ABOUT (his record -> cat:self),
               PERCEPT_OF (his record -> the world record it is a percept of, pinned at revision 1), NAMED.
               What he perceived is the block; what the world knew at that moment is only behind PERCEPT_OF.
  cat_observer what a script says about his records. Nothing here changes one of them:
                 WORLD_CHECK  kind `assess`: the world's account beside one LOOK of his (where she was when he
                              looked), and beside each NAMING (the name the world holds now)
                 DISPUTED     a link between two records of his that cannot both hold (two namings, two names)
                 REFERS_BACK  a later record of his that speaks of an earlier one (rule refers_naming_v1)
                 ENCOUNTER    a bracket: one stretch of her being in his sight (rule encounter_v1), whose members
                              are his records in that stretch

Du's volume is written BEFORE the cat's, so each of his links is first "not yet written" (rule 5).

J-5404 (founder rulings of 2026-12-02):
  entity key   D-1237: an entity is a record, not a volume. Every world record carries an OF_ENTITY link to the cat
               it is an event of (two links when it is an event of both cats). The second cat, the tom, is
               `cat:tom` with his own TOM_EVENT records. The world holds no name for him; the founder's word
               "Cinder" is a NAME_CLAIM assessment by the founder, beside the record, not in it.
  his side     a link from his record to the world's record is hidden from him, so each record of his also says
               which cat it refers to in a body key he can read (`refers_to`: grey or tom), taken from the source
               ledger's own label. That is the writer's reading of his words, not a world fact.
  pin          D-1240: a PERCEPT_OF link says how its pin was made (`pin_basis`: inferred, with the rule, or stored).
  confidence   D-1239: no record of his carries a confidence a script wrote. Rule cat_conf_v1 is one WRITER_RULE
               record on the observer side. A confidence of his own is an OWN_CONFIDENCE assessment, written only
               from an act of his; no source holds one yet, so none is written.
  corrections  D-1244: a record that was not his act (written by a test) is kept and marked: status rejected,
               visibility lab, `by: script`, the withdrawal in its body, a NOT_HIS assessment by the founder beside
               it, and its links and any dispute it took part in rejected. Nothing is deleted.
"""
import bisect
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J          # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "docs", "lab", "dux1_cat_data")
SCHEMA, WORLD, DU, OBS = "schema", "cat_world", "du_cat", "cat_observer"
VIA = {SCHEMA: "cat_schema/1", WORLD: "cat_world_writer/1", DU: "du_cat_writer/1", OBS: "cat_observer_writer/1"}
ENTITY, TOM = "cat:self", "cat:tom"
REFERS = {ENTITY: "grey", TOM: "tom"}        # the source ledgers' own word for which cat a record of his means
BOTH = re.compile(r"\bthe tom\b")            # a state of hers that is also an event of his (facing, fighting, ...)
PIN_STATE = {"pin_basis": "inferred", "pin_rule": "nearest_earlier_state_v1: the latest state change of hers at or "
             "before the time of his record; an inference by time, not a stored fact"}
PIN_ROW = {"pin_basis": "stored", "pin_rule": "same_source_row: his record and the world's are one ledger row"}
PIN_FIRST = {"pin_basis": "inferred", "pin_rule": "first_name_match_v1: his note and the world's stamp name the same first"}
# D-1244: records in his memory that were not his acts. Kept, marked, never deleted.
CORRECTIONS = {"naming:ember": {
    "by": "founder", "decision": "D-1244", "finding": "F-6339", "report": "docs/reviews/ember_provenance_2026-12-02.md",
    "verdict": "not_his_act", "written_by": "the W2.0 end-to-end test, run on the live data folder on 2026-07-03",
    "reason": "the naming deed of 2026-07-03 was written by a test, not by Du: no thought, cat line or activity log "
              "line of his exists at that time and the name is in no world file"}}
WORLD_CONF = 0.99
# rule cat_conf_v1 (the writer's, a candidate): how sure a record of his is that it is about HER and happened
CONF = {"SIGHTING": 0.9, "LOOK": 0.9, "GO": 0.8, "CALL": 0.95, "REACH": 0.8, "NAMING": 0.95, "THOUGHT": 0.85,
        "MENTION": 0.6, "EARLY": 0.5, "FIRST_NOTED": 0.9}
CONF_RULE = "cat_conf_v1"
ENCOUNTER_RULE = {"name": "encounter_v1", "version": 1, "params": {"gap_s": 3600, "tail_s": 900},
                  "snapshot": "a sighting that arrives, or one more than gap_s after the last, opens an encounter; "
                              "his other records join the one whose span (plus tail_s) holds them"}
REFERS_RULE = "refers_naming_v1"
NAME_WORD = re.compile(r"\bnam(?:e|ed|ing)\b", re.I)
GAVE = re.compile(r"gave her a name today: (.+?)\. I chose")

BLOCKS = {"CAT_IDENTITY": WORLD, "CAT_STATE": WORLD, "CAT_HUNT": WORLD, "CAT_HARM": WORLD, "CAT_CALL_RESPONSE": WORLD,
          "CAT_FIRST": WORLD, "SIGHTING": DU, "LOOK": DU, "GO": DU, "CALL": DU, "REACH": DU, "NAMING": DU,
          "THOUGHT": DU, "MENTION": DU, "EARLY": DU, "FIRST_NOTED": DU, "WORLD_CHECK": OBS, "ENCOUNTER": OBS,
          "TOM_EVENT": WORLD, "NOT_HIS": OBS, "NAME_CLAIM": OBS, "WRITER_RULE": OBS}
RELS = {"ABOUT": ("SUBJECT_OF", DU), "PERCEPT_OF": ("PERCEIVED_AS", DU), "NAMED": ("NAMED_BY", DU),
        "DISPUTED": ("DISPUTED", OBS), "REFERS_BACK": ("REFERRED_TO_BY", OBS), J.ENTITY_REL: ("HAS_RECORD", WORLD)}
INDEXED = {"CAT_STATE": ["location", "activity"], "LOOK": ["found"], "THOUGHT": ["origin"], "CALL": ["by_name"],
           "WORLD_CHECK": ["outcome"], "NAMING": ["name"], "TOM_EVENT": ["kind"], "NOT_HIS": ["target", "verdict"],
           "NAME_CLAIM": ["target", "name"]}
for _t, _v in BLOCKS.items():                # every record of his can be asked for by which cat it refers to
    if _v == DU:
        INDEXED[_t] = INDEXED.get(_t, []) + ["refers_to"]
WORLD_EVENTS = ("CAT_STATE", "CAT_HUNT", "CAT_HARM", "CAT_CALL_RESPONSE", "CAT_FIRST", "TOM_EVENT")
STATE_TYPE = {ENTITY: "CAT_STATE", TOM: "TOM_EVENT"}      # the record type that says where each cat is
PERCEPTS = ("SIGHTING", "LOOK")          # record types that are a sighting when they carry a PERCEPT_OF link
QUESTIONS = {n: {"name": n, "reader": r, "projections": ["proj:graph", "proj:by_id", "proj:by_time"],
                 "volumes": "result", "bounds": "200 rows", "walks": w} for n, r, w in (
    ("first_seen", "any", ["PERCEPT_OF", "ABOUT"]), ("naming", "any", ["NAMED", "DISPUTED"]),
    ("last_seen", "any", ["PERCEPT_OF"]), ("unperceived", "lab", ["PERCEPT_OF"]),
    ("contradictions", "lab", ["ABOUT", "DISPUTED"]), ("encounters", "lab", ["MEMBER_OF", "REFERS_BACK"]))}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).casefold()).strip("_") or "x"


def tkey(ts):
    return "%d" % round(float(ts) * 10)


def _blk(vol, rid, t, body, ts=None, src=None, k="block"):
    """One record in the voice of its volume: the world's is hidden, Du's is his to read."""
    du = vol == DU
    r = {"k": k, "id": rid, "t": t + "/1", "by": {WORLD: "world", DU: "du"}.get(vol, "script"), "via": VIA[vol],
         "visibility": "du" if du else "lab", "status": "candidate" if vol == OBS else "established",
         "origin": {WORLD: "imported", DU: "experienced"}.get(vol, "inferred"), "body": body}
    if ts is not None:
        r["times"] = {"experienced" if du else "event": float(ts)}
    if src:
        r["src"] = src
    return r


def _rel(vol, t, a, b, to_vol=None, to_rev=None, evidence=None, ord=None, body=None, from_vol=None, status=None):
    """A link, in the volume that asserts it. Hidden: it points at the world or judges his records. A link in the
    world's volume is the world's own (which cat an event is of); every other is a script's candidate."""
    w = vol == WORLD
    r = {"k": "rel", "id": "%s:%s>%s" % (t.lower(), a, b), "t": t + "/1", "by": "world" if w else "script",
         "via": VIA[vol], "visibility": "lab", "status": status or ("established" if w else "candidate"),
         "origin": "imported" if w else "inferred", "tier": "observed" if w else "asserted", "from": a, "to": b,
         "body": dict(body or {})}
    for key, val in (("to_vol", to_vol), ("to_rev", to_rev), ("evidence", evidence), ("ord", ord),
                     ("from_vol", from_vol)):
        if val is not None:
            r[key] = val
    return r


def build(src, corrections=None):
    """Source rows -> ({volume: [records]}, info). Pure: no file is read or written. `corrections` is
    {record id: who withdrew it and why} for records of his that were not his acts (D-1244)."""
    world, du, obs = {}, {}, {}
    corrections = corrections or {}

    def put(store, rec):
        if rec["id"] in store:
            raise ValueError("id produced twice: " + rec["id"])
        store[rec["id"]] = rec
        return rec["id"]

    def wput(rid, t, body, ts, store, line=None, of=(ENTITY,)):
        """A world record and the link to each cat it is an event of (D-1237: the entity is a record)."""
        put(world, _blk(WORLD, rid, t, dict(body, confidence=WORLD_CONF), ts,
                        {"store": "data/" + store, **({"line": line} if line else {})}))
        for ent in of:
            put(world, _rel(WORLD, J.ENTITY_REL, rid, ent))
        return rid

    def dput(rid, t, body, ts, store, line=None, percept_of=None, about=ENTITY, pin=PIN_STATE):
        """A record of his, its ABOUT link, and (when it is a percept) the pinned link to the world's record.
        A record named in `corrections` was not his act: it is kept, marked, and hidden from him."""
        gone = corrections.get(rid)
        b = dict(body, source=store, refers_to=REFERS[about])
        rec = _blk(DU, rid, t, b, ts, {"store": store, **({"line": line} if line else {})})
        if gone:
            rec.update(by="script", visibility="lab", status="rejected", origin="imported",
                       body=dict(b, withdrawn=dict(gone, standing="nothis:" + rid)))
        put(du, rec)
        put(du, _rel(DU, "ABOUT", rid, about, to_vol=WORLD, status="rejected" if gone else None))
        if percept_of:
            put(du, _rel(DU, "PERCEPT_OF", rid, percept_of, to_vol=WORLD, to_rev=1, body=pin))
        return rid

    # ---- the world's account
    st = src["state"]
    put(world, _blk(WORLD, ENTITY, "CAT_IDENTITY", {
        "name": st.get("name"), "phase": st.get("phase"), "born_ts": st.get("born_ts"),
        "appeared_ts": st.get("appeared_ts"), "quirks": st.get("quirks"), "confidence": WORLD_CONF,
        "name_history": "not kept: the state file holds one name field and no time for it"},
        st.get("appeared_ts"), {"store": "data/cat_state.json"}))
    tom_rows, tom_state = src.get("tom") or [], src.get("tom_state") or {}
    states = []                                  # (ts, id), in time order: her state at any moment
    for line, r in sorted(src["changes"], key=lambda x: x[1]["ts"]):
        tup, frm = r["tuple"], r.get("from") or {}
        rid = "catst:" + tkey(r["ts"])
        if rid in world:
            continue
        wput(rid, "CAT_STATE", {"location": tup.get("location"), "activity": tup.get("activity"),
                                "mood": tup.get("mood"), "hunger": tup.get("hunger"), "energy": tup.get("energy"),
                                "in_transit": tup.get("in_transit"), "from": frm or None,
                                "moved": frm.get("location") != tup.get("location")},
             r["ts"], "cat_loop_ledger.jsonl", line,
             of=(ENTITY, TOM) if tom_rows and BOTH.search(str(tup.get("activity"))) else (ENTITY,))
        states.append((r["ts"], rid))
    stamps = [s[0] for s in states]

    def state_at(ts):
        i = bisect.bisect_right(stamps, ts) - 1
        return states[i][1] if i >= 0 else None
    for line, r in src["hunts"]:
        wput("cathunt:%d" % line, "CAT_HUNT", {k: v for k, v in r.items() if k != "ts"}, r["ts"],
             "cat_hunt_ledger.jsonl", line)
    for line, r in src["harm"]:
        wput("catharm:%d" % line, "CAT_HARM", {k: v for k, v in r.items() if k != "ts"}, r["ts"],
             "cat_harm_ledger.jsonl", line)
    for key, ts in sorted((st.get("firsts") or {}).items()):
        wput("catfirst:" + key, "CAT_FIRST", {"first": key}, ts, "cat_state.json")

    # ---- the second cat, as the world holds him (the world holds no name for him)
    if tom_rows:
        first = min(r["ts"] for _n, r in tom_rows)
        put(world, _blk(WORLD, TOM, "CAT_IDENTITY", {
            "name": None, "key": "tom", "born_ts": tom_state.get("born_ts"), "scars": tom_state.get("scars"),
            "seen_close": tom_state.get("seen_close"), "first_ledger_ts": first, "module": "core/cat_tom.py",
            "name_history": "the world holds no name for him", "confidence": WORLD_CONF},
            first, {"store": "data/cat_tom_state.json"}))
        put(obs, dict(_blk(OBS, "nameclaim:" + TOM, "NAME_CLAIM", {
            "rater": "founder", "method": "the founder's own statement in chat, 2026-12-02; the name is in no world "
            "or cat file", "target": TOM, "target_vol": WORLD, "name": "Cinder", "said_to_du": "not established",
            "confidence": "the founder's own word for the cat; not a name the world or Du holds"},
            k="assess"), by="founder", status="established", origin="asserted"))
        for line, r in tom_rows:
            both = any(k in r for k in ("her", "she", "her_act", "her_from"))
            wput("tomev:%d" % line, "TOM_EVENT", {k: v for k, v in r.items() if k != "ts"}, r["ts"],
                 "cat_tom_ledger.jsonl", line, of=(TOM, ENTITY) if both else (TOM,))

    # ---- his account
    sightings = []                               # (ts, id, arriving): what opens and fills an encounter
    for line, r in sorted(src["rides"], key=lambda x: x[1]["ts"]):
        rid = "sight:" + tkey(r["ts"])
        if rid in du:
            continue
        dput(rid, "SIGHTING", {"content": r["text"], "seen_from": r.get("his_place")}, r["ts"],
             "cat_loop_ledger.jsonl (ride)", line, percept_of=state_at(r["ts"]))
        sightings.append((r["ts"], rid, bool(r.get("arriving"))))
    for line, r in src["seek"]:
        if r.get("kind") == "look":
            rid = "look:%d" % line
            found = bool(r.get("found"))
            dput(rid, "LOOK", {"looked_in": r.get("looked_in"), "named": r.get("named"), "found": found,
                               "seen_from": r.get("his_place")}, r["ts"], "cat_seek_ledger.jsonl", line,
                 percept_of=state_at(r["ts"]) if found else None)
            if found:
                sightings.append((r["ts"], rid, False))
            else:                                # the world's side of a look that found nothing: an assessment
                put(obs, _blk(OBS, "check:" + rid, "WORLD_CHECK", {
                    "rater": "cat_world", "method": "her place at the moment of the look (cat_seek_ledger)",
                    "target": rid, "target_vol": DU, "outcome": "she_was_elsewhere" if not r.get("in_his_place")
                    else "she_was_there_unseen", "her_loc": r.get("her_loc"), "her_act": r.get("her_act"),
                    "hidden": r.get("hidden"), "confidence": WORLD_CONF, "world_record": state_at(r["ts"])},
                    r["ts"], {"store": "data/cat_seek_ledger.jsonl", "line": line}, k="assess"))
        elif r.get("kind") == "go":
            dput("go:%d" % line, "GO", {"went_to": r.get("his_place"), "went_from": r.get("from"),
                                        "heard_sound": r.get("heard_key"), "heard_age_s": r.get("heard_age_s")},
                 r["ts"], "cat_seek_ledger.jsonl", line)
    for line, r in src["calls"]:
        resp = wput("catcall:%d" % line, "CAT_CALL_RESPONSE", {k: r.get(k) for k in (
            "heard", "answered", "came", "decision", "why", "hearing", "her", "dist_m", "recognition")},
            r["ts"], "cat_call_ledger.jsonl", line)
        got = bool(r.get("answered") or r.get("came"))       # he perceives her response only if there was one
        body = {"what": r.get("what"), "by_name": bool(r.get("by_name")), "called_from": (r.get("his") or {}).get("place")}
        if got:
            body.update(answered=bool(r.get("answered")), came=bool(r.get("came")))
        dput("call:%d" % line, "CALL", body, r["ts"], "cat_call_ledger.jsonl", line, percept_of=resp if got else None,
             pin=PIN_ROW)
    for line, r in tom_rows:                     # the tom shown to him: the ledger keeps that he was shown, not the line
        if r.get("kind") == "seen":
            dput("tomsight:%d" % line, "SIGHTING", {
                "content": None, "content_note": "the line he was shown is not kept in the tom ledger",
                "seen_from": r.get("his_place"), "shown_by": r.get("how")}, r["ts"], "cat_tom_ledger.jsonl (seen)",
                line, percept_of="tomev:%d" % line, about=TOM, pin=PIN_ROW)
    for line, r in list(src["referents"]) + list(src.get("referents_tom") or []):
        kind = {"react": "REACH", "census": "MENTION"}.get(r.get("source"))
        if kind:
            dput("%s:%d" % (kind.lower(), line), kind, {"content": r.get("text"), "place": r.get("place"),
                                                         "text_cut_at_source": True},
                 r["ts"], "cat_referent_ledger.jsonl", line,
                 about=TOM if r.get("which") == "tom" and tom_rows else ENTITY)
    ledger_naming = [(line, r) for line, r in src["referents"] if r.get("source") == "naming"]
    namings = []
    for f in src["frag_naming"]:
        m = GAVE.search(f["content"])
        name = m.group(1) if m else None
        rid = "naming:" + slug(name or f["fragment_id"])
        also = [{"store": "data/cat_referent_ledger.jsonl", "line": line, "ts": r["ts"], "place": r.get("place")}
                for line, r in ledger_naming if abs(r["ts"] - f["ts"]) < 5]
        dput(rid, "NAMING", {"content": f["content"], "name": name, "fragment_id": f["fragment_id"],
                             "place": also[0]["place"] if also else None, "also_in": also}, f["ts"],
             "memory_fragments (origin action)")
        gone = corrections.get(rid)
        put(du, _rel(DU, "NAMED", rid, ENTITY, to_vol=WORLD, status="rejected" if gone else None))
        if gone:                                 # the founder's finding beside the record: it was not his act
            put(obs, dict(_blk(OBS, "nothis:" + rid, "NOT_HIS", dict(
                {"rater": gone.get("by", "founder"), "method": "founder ruling %s on the provenance trace %s (%s)"
                 % (gone.get("decision"), gone.get("finding"), gone.get("report")), "target": rid, "target_vol": DU,
                 "confidence": "high, not certain: the writing script itself was not recovered"},
                **{k: gone[k] for k in ("verdict", "written_by", "reason", "decision", "finding") if k in gone}),
                f["ts"], k="assess"), by="founder", status="established", origin="asserted"))
        namings.append((f["ts"], rid, name))
    seen_frag = {f["fragment_id"] for f in src["frag_naming"]}
    for t, rows in (("FIRST_NOTED", src["frag_firsts"]), ("THOUGHT", src["frag_name"]), ("EARLY", src["frag_early"])):
        for f in rows:
            if f["fragment_id"] in seen_frag:
                continue
            seen_frag.add(f["fragment_id"])
            first = "catfirst:first_" + slug(f["content"].split("—")[0].replace("cat_first first", "")) \
                if t == "FIRST_NOTED" else None
            dput("frag:" + f["fragment_id"], t, {"content": f["content"], "origin": f["origin"], "layer": f["layer"]},
                 f["ts"], "memory_fragments", percept_of=first if first in world else None, pin=PIN_FIRST)

    # ---- what a script says about his records
    namings.sort()
    for i, (ts_a, a, name_a) in enumerate(namings):
        put(obs, _blk(OBS, "check:" + a, "WORLD_CHECK", {
            "rater": "cat_world", "method": "the name field of cat_state.json as it stands now", "target": a,
            "target_vol": DU, "outcome": "matches_world_now" if name_a == st.get("name") else "differs_from_world_now",
            "world_name": st.get("name"), "confidence": WORLD_CONF}, ts_a, {"store": "data/cat_state.json"}, k="assess"))
        for ts_b, b, name_b in namings[i + 1:]:
            if name_a != name_b:
                out = [x for x in (a, b) if x in corrections]
                put(obs, _rel(OBS, "DISPUTED", a, b, to_vol=DU, from_vol=DU, status="rejected" if out else None,
                              evidence="two naming deeds of his give her two names (%s, %s); both are kept, neither is "
                              "marked wrong" % (name_a, name_b) if not out else "two naming records give her two "
                              "names (%s, %s); withdrawn as a dispute: %s was not his act (%s), so his own acts do "
                              "not contradict each other. Both records are kept"
                              % (name_a, name_b, out[0], corrections[out[0]].get("decision"))))
    put(obs, _blk(OBS, "rule:" + CONF_RULE, "WRITER_RULE", {
        "name": CONF_RULE, "by_record_type": CONF, "means": "how sure the WRITER is that a record of that type is "
        "about the cat and happened. It is the writer's rule, not a confidence of Du's, and is in no record of his "
        "(D-1239)"}))
    for rid, rec in list(du.items()):            # rule refers_naming_v1: a later thought of his that speaks of naming
        if rec["k"] == "block" and rec["body"].get("refers_to") == REFERS[ENTITY]                 and rec["t"] in ("THOUGHT/1", "MENTION/1") and NAME_WORD.search(rec["body"].get("content") or ""):
            earlier = [n for n in namings if n[0] < rec["times"]["experienced"]]
            if earlier:
                put(obs, _rel(OBS, "REFERS_BACK", rid, earlier[-1][1], to_vol=DU, from_vol=DU,
                              evidence=REFERS_RULE + ": his text speaks of naming after the deed"
                              + ("; the earlier record was not his act (kept, withdrawn)"
                                 if earlier[-1][1] in corrections else "")))
    sightings.sort()
    spans = []                                   # [start, end, [member ids]]
    for ts, rid, arriving in sightings:
        if not spans or arriving or ts - spans[-1][1] > ENCOUNTER_RULE["params"]["gap_s"]:
            spans.append([ts, ts, []])
        spans[-1][1] = ts
        spans[-1][2].append(rid)
    starts = [s[0] for s in spans]
    for rid, rec in du.items():                  # his other records join the encounter whose span holds them
        if rec["k"] != "block" or rec["t"].split("/")[0] in PERCEPTS and rid in {m for s in spans for m in s[2]}:
            continue
        if rec["body"].get("refers_to") != REFERS[ENTITY]:      # an encounter is with her: his records of the tom stay out
            continue
        ts = (rec.get("times") or {}).get("experienced")
        i = bisect.bisect_right(starts, ts) - 1 if ts is not None else -1
        if i >= 0 and ts <= spans[i][1] + ENCOUNTER_RULE["params"]["tail_s"]:
            spans[i][2].append(rid)
    for n, (a, b, members) in enumerate(spans, 1):
        bid = "enc:%04d" % n
        put(obs, {"k": "bracket", "id": bid, "t": "ENCOUNTER/1", "by": "script", "via": VIA[OBS], "visibility": "lab",
                  "status": "candidate", "origin": "inferred", "rule": ENCOUNTER_RULE, "times": {"event": a},
                  "body": {"n": n, "start": a, "end": b}})
        put(obs, {"k": "member", "id": bid + ":m", "br": bid, "by": "script", "via": VIA[OBS], "visibility": "lab",
                  "add": members})
    vols = {WORLD: list(world.values()), DU: list(du.values()), OBS: list(obs.values())}
    vols[SCHEMA] = schema_records(vols)
    counts = {}
    for recs in vols.values():
        for r in recs:
            key = r["t"].split("/")[0] if "t" in r else r["k"]
            counts[key] = counts.get(key, 0) + 1
    return vols, {"counts": counts, "records": {v: len(r) for v, r in vols.items()}, "encounters": len(spans),
                  "namings": [n[2] for n in namings], "withdrawn": sorted(r for r in corrections if r in du)}


def schema_records(vols):
    used = {r["t"].split("/")[0] for recs in vols.values() for r in recs if "t" in r}
    owners = {"PAYLOAD_TYPE": SCHEMA, "KIND_OWNER": SCHEMA, "REL_TYPE": SCHEMA, "QUESTION": SCHEMA}
    owners.update({n: v for n, v in BLOCKS.items() if n in used})
    owners.update({n: v[1] for n, v in RELS.items() if n in used})

    def blk(rid, t, body):
        return dict(_blk(OBS, rid, t, body), via=VIA[SCHEMA], status="established", origin="generated")
    owners.pop(J.ENTITY_REL, None)               # a base link type: any volume may say which entity its record is of
    out = [blk("type:" + n, "PAYLOAD_TYPE", dict({"name": n, "versions": [1]},
                                                **({"indexed": INDEXED[n]} if n in INDEXED else {})))
           for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    out += [blk("owner:" + n, "KIND_OWNER", {"kind": n, "volume": v}) for n, v in sorted(owners.items())]
    out += [blk("reltype:" + n, "REL_TYPE", {"name": n, "inverse": RELS[n][0], "chains": False,
                                              "tier_ceiling": "asserted", "basis": "the world's own ledgers"
                                              if n == J.ENTITY_REL else "cat_volumes writer's reading"})
            for n in sorted(RELS) if n in used]
    out += [blk("q:" + n, "QUESTION", body) for n, body in sorted(QUESTIONS.items())]
    return out


ORDER = (("cat-schema", SCHEMA), ("cat-du", DU), ("cat-world", WORLD), ("cat-observer", OBS))


def write_all(folder, vols, upto=4, gen=1):
    """One run per writer. Du writes before the cat, so his links are first to records not yet written. A later
    generation (`gen`) appends what changed to the same folder: a changed record is a new revision, the old
    revision stays in the journal."""
    os.makedirs(folder, exist_ok=True)
    changes = {}
    for name, vol in ORDER[:upto]:
        changes[vol] = J.run_conversion(folder, "%s-%d" % (name, gen), {vol: vols[vol]},
                                        {vol: {"store": "cat_sources.extract (live files, read-only)"}},
                                        [vol], owner_prefix=VIA[vol].split("/")[0])
    return changes


def main(out=OUT, src=None, fresh=False, corrections=CORRECTIONS, allow_damaged=False):
    """Bring the lab folder up to what `build` gives now. By default NOTHING is removed: changes are appended as
    revisions (D-1244: kept, not deleted). `fresh=True` rebuilds the folder whole and loses the revision history."""
    import cat_sources as CS
    import projection as P
    import validate as V
    if src is None:
        src = CS.load() if os.path.exists(CS.SRC_FILE) else CS.save_all(CS.extract())
        if "tom" not in src:
            src.update(CS.extract_tom())
            CS.save_tom(src)
    vols, info = build(src, corrections)
    m = J.read_manifest(out) if os.path.isdir(out) else None
    if fresh or m is None:
        for name in os.listdir(out) if os.path.isdir(out) else []:
            if name.endswith((J.EXT, ".sqlite", ".json")):
                os.remove(os.path.join(out, name))
        write_all(out, vols, upto=2)
        early = V.validate_dir(out)
        info["changes"] = write_all(out, vols)
    else:
        gen = 1 + max(int(r["run_id"].rsplit("-", 1)[1]) for r in m["runs"] if r["run_id"].startswith("cat-schema-"))
        early = V.validate_dir(out)
        info["changes"], info["generation"] = write_all(out, vols, gen=gen), gen
    rep = V.validate_dir(out)
    proj = P.build(out, allow_damaged=allow_damaged)
    info.update(validator_ok=rep.ok, errors=rep.rules(), unresolved_before_world=len(early.unresolved),
                unresolved_after=len(rep.unresolved), projection=proj,
                journal_bytes={v: os.path.getsize(J.volume_path(out, v)) for v in vols},
                source_rows={"publish_rows": src.get("publish_rows"), "referent_rows": src.get("referent_rows")})
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(), indent=1, ensure_ascii=False))
