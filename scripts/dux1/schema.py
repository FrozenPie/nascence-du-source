"""DuX1 schema volume (Phase 0b): the format describes itself in ordinary records.

Payload types, relation types, the tuple type, spaces, mappings, relation rules, the projection catalogue and the
question catalogue are blocks (or `space` records) in the `schema` volume, with revisions and tombstones like any
other record. Facts copied from Du's code are cited by file and line; nothing here imports that code.
"""
import journal as J

VIA = "to_dux1/" + J.VERSION
READING = "converter's reading, not a ruling"


def _blk(rid, t, body, **extra):
    rec = {"k": "block", "id": rid, "t": t, "by": "script", "via": VIA, "visibility": "lab",
           "status": "established", "origin": "generated", "body": body}
    rec.update(extra)
    return rec


# ------------------------------------------------------------------ relation types
# name, inverse, chains, tier ceiling, basis
REL_TYPES = [
    ("SUPERSEDES", "SUPERSEDED_BY", True, "precedes", "amendments 5e item 6: SUPERSEDES chains"),
    ("SUPPORTS", "SUPPORTED_BY", False, "asserted", "amendments 5e item 6; plan sec 3.5: confidence does not pass along a chain"),
    ("OBSERVATION_OF", "OBSERVED_BY", False, "asserted", READING),
    ("HYPOTHESIS_ABOUT", "HAS_HYPOTHESIS", False, "asserted", READING),
    ("RESOLVES", "RESOLVED_BY", False, "asserted", READING),
    ("TRANSFORMED_INTO", "TRANSFORMED_FROM", True, "precedes", READING),
    ("DREAMT_FROM", "DREAMT_INTO", False, "asserted", READING),
    ("ANSWERS", "ANSWERED_BY", False, "asserted", READING),
    ("PART_OF", "HAS_PART", True, "asserted", READING),
    ("T4_CROSSING_EVIDENCE", "T4_CROSSING_EVIDENCE_OF", False, "asserted", READING),
    ("KEPT_FROM", "KEPT_AS", False, "asserted", READING),
    ("CO_RECALLED_DEVELOPING", "CO_RECALLED_DEVELOPING", False, "asserted", READING),
    ("CORRESPONDENCE_WITH", "CORRESPONDENCE_WITH", False, "asserted", READING),
    ("WROTE_TO", "WRITTEN_BY", False, "asserted", READING),
    ("RECEIVED_FROM", "SENT_TO", False, "asserted", READING),
    ("SAME_IN", "SAME_IN", False, "asserted", "amendments 5e item 1: sameness is always in a named respect"),
    ("DISPUTED", "DISPUTED", False, "asserted", "amendments 5f item 2: obstruction record"),
    ("UNSETTLED", "UNSETTLED", False, "asserted", "amendments 5e item 2: the overlap does not settle it"),
]


def rel_type_records():
    return [_blk("reltype:" + n, "REL_TYPE/1", {"name": n, "inverse": inv, "chains": ch, "tier_ceiling": ceil,
                                                "basis": basis})
            for n, inv, ch, ceil, basis in REL_TYPES]


def payload_type_records():
    return [_blk("type:" + n, "PAYLOAD_TYPE/1", {"name": n, "versions": sorted(J.TYPES[n])}) for n in sorted(J.TYPES)]


# ------------------------------------------------------------------ spaces
_SP_PLACE = {   # core/locomotion.py:70-85 (_SP_PLACE); at_the_door is valid in study and garden (line 85)
    "study": ["in_the_chair", "at_the_hearth", "at_the_desk", "at_the_window", "at_the_door", "by_the_shelf",
              "on_the_bed", "mid_room"],
    "garden": ["at_the_door", "at_the_bed", "by_the_fence", "at_the_gate", "under_the_tree", "mid_garden",
               "at_the_lean_to", "at_the_barrel"],
    "wood": ["on_the_path", "by_the_oak", "gathering", "at_the_gap", "at_the_spring"],
    "shore": ["at_the_path_foot", "on_the_shingle", "at_the_tideline", "at_the_pools", "on_the_rocks",
              "by_the_driftwood", "in_the_windbreak", "on_the_sand", "in_the_cave", "on_the_ledge", "by_the_fire",
              "in_the_shallows", "at_the_mussel_shelf", "at_the_stream_mouth"],
}
ROSTER_SRC = "core/mapping_census.py:45-46"
# name -> (tuple field path, domain, domain basis, parent, how the region is read)
DISCRETE = {
    "place": ("place", ["study", "garden", "wood", "shore"], "core/locomotion.py:41 (CHAIN)", None,
              "row.place (core/mapping_census.py:136)"),
    "weather": ("weather", ["clear", "high cloud", "overcast", "drizzle", "steady rain", "wind and rain",
                            "thunderstorm"], "core/sensorium.py:43 (_WEATHERS); core/light.py:30 also names snow",
                None, "row.weather (core/mapping_census.py:137)"),
    "fire": ("fire", ["burning", "embers", "out"],
             "collected from core/sensorium.py:324,329,4280; no single list is declared", None,
             "row.fire (core/mapping_census.py:138)"),
    "cat_mood": ("objects.cat.mood", None, "open set: no declared list", None, "core/mapping_census.py:139"),
    "cat_activity": ("objects.cat.activity", None, "open set: no declared list", None, "core/mapping_census.py:140"),
    "cat_location": ("objects.cat.location", None, "open set: values assigned across core/cat.py", None,
                     "core/mapping_census.py:141"),
    "book": ("objects.book", None, "open set", None, "core/mapping_census.py:142"),
    "garden_bed": ("objects.garden_bed", None, "open set: sorted tuple of what grows in the bed",
                   {"space": "space:place", "region": "garden"}, "core/mapping_census.py:143"),
    "listening_piece": ("objects.listening.piece", None, "open set", None, "core/mapping_census.py:144"),
    "tension_bin": (None, ["low", "mid", "high"], "core/mapping_census.py:110-117 (_bin3)", None,
                    "binned from body.tension (core/mapping_census.py:145)"),
    "affect_quadrant": (None, ["V+A+", "V+A-", "V-A+", "V-A-"], "core/mapping_census.py:133", None,
                        "binned from affect.valence and affect.arousal (core/mapping_census.py:130-133)"),
    "sound_sig": (None, None, "open set: sorted tuple of the sounds present", None, "core/mapping_census.py:147"),
}
SOUND_AXES = ("brightness", "energy", "onset", "periodicity", "roughness", "continuity")   # core/sound_string_shadow.py:43


def _axis_range(rows, group, key):
    vals = [r[group][key] for r in rows if isinstance(r.get(group), dict)
            and isinstance(r[group].get(key), (int, float)) and not isinstance(r[group].get(key), bool)]
    return {"id": "axis:%s.%s" % (group, key), "key": "%s.%s" % (group, key), "meaning": None, "unit": None,
            "measured_how": None, "range_observed": [min(vals), max(vals)] if vals else None, "n": len(vals)}


def space_records(rows):
    """The roster of core/mapping_census.py:45-46 plus standpoint, sound, affect and body. Each discrete space
    declares its full domain where the code declares one, and its parent where it sits inside another space."""
    out = []

    def sp(name, kind, axes, **extra):
        rec = {"k": "space", "id": "space:" + name, "t": "SPACE/1", "by": "script", "via": VIA,
               "visibility": "lab", "status": "established", "origin": "generated", "kind": kind, "axes": axes,
               "metric": None}
        rec.update(extra)
        out.append(rec)
    for name, (field, domain, basis, parent, how) in DISCRETE.items():
        seen = {}
        if field and "." not in field:
            for r in rows:
                if isinstance(r.get(field), str):
                    seen[r[field]] = seen.get(r[field], 0) + 1
        ax = {"id": "axis:" + name, "key": field, "meaning": None, "measured_how": how,
              "regions_observed": sorted(seen) if seen else None}
        sp(name, "discrete", [ax], domain=domain, domain_basis=basis, parent=parent,
           evidence="roster " + ROSTER_SRC)
    pairs = [[p, s] for p in ("study", "garden", "wood", "shore") for s in _SP_PLACE[p]]
    sp("standpoint", "discrete",
       [{"id": "axis:standpoint", "key": "standpoint", "meaning": None, "measured_how": "row.standpoint",
         "regions_observed": sorted({r["standpoint"] for r in rows if isinstance(r.get("standpoint"), str)})}],
       domain=pairs, domain_basis="core/locomotion.py:70-85 (_SP_PLACE); each value is [place, standpoint]",
       parent={"space": "space:place", "region": "the first element of each domain value"},
       evidence="not in the 12-space roster; nested inside place by the source's own table")
    sp("sound", "continuous",
       [{"id": "axis:sound." + a, "key": "point." + a, "meaning": None, "unit": None,
         "measured_how": "core/sound_string_shadow.py:43 (_AXES); logged normalised", "range_observed": None}
        for a in SOUND_AXES], domain=None, domain_basis=None, parent=None,
       evidence="six axes named at core/sound_string_shadow.py:43")
    for group in ("affect", "body"):
        keys = []
        for r in rows:
            if isinstance(r.get(group), dict):
                for k in r[group]:
                    if k not in keys:
                        keys.append(k)
        sp(group, "continuous", [_axis_range(rows, group, k) for k in keys], domain=None, domain_basis=None,
           parent=None, evidence="axis names and observed ranges read from the pinned tuple sample")
    return out


# ------------------------------------------------------------------ mappings (derived fields are recipes)
UNDETERMINED = object()


def _get(row, path):
    cur = row
    for part in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def _r_equals_flag(row, p):
    return 1 if row.get(p["input"]) == p["value"] else 0


def _r_len(row, p):
    return len(row.get(p["input"]) or [])


def _r_count_not_null(row, p):
    return sum(1 for k in p["inputs"] if row.get(k) is not None)


def _r_path_if(row, p):
    return _get(row, p["path"]) if _get(row, p["if_path"]) in p["if_in"] else None


def _r_band_word(row, p):
    """Returns the set of allowed words, or UNDETERMINED when the input sits within the tolerance of a threshold."""
    x = row.get(p["input"])
    if not isinstance(x, (int, float)):
        return UNDETERMINED
    if abs(x - p["low"]) <= p["tolerance"] or abs(x - p["high"]) <= p["tolerance"]:
        return UNDETERMINED
    if x < p["low"]:
        return {p["low_word"]}
    if x > p["high"]:
        return {p["high_word"]}
    return set(p["between"])


def _r_bin3(row, p):
    x = _get(row, p["input"])
    return None if x is None else ("low" if x < 0.33 else ("mid" if x < 0.66 else "high"))


def _r_quadrant(row, p):
    v, a = _get(row, "affect.valence"), _get(row, "affect.arousal")
    if v is None or a is None:
        return None
    return ("V+" if v >= 0.5 else "V-") + ("A+" if a >= 0.5 else "A-")


def _r_sorted(row, p):
    v = _get(row, p["input"])
    return sorted(v) if v else None


RULES = {"equals_flag": _r_equals_flag, "length": _r_len, "count_not_null": _r_count_not_null,
         "path_if": _r_path_if, "band_word": _r_band_word, "bin3": _r_bin3, "affect_quadrant": _r_quadrant,
         "sorted_tuple": _r_sorted}

# id, inputs, output (a stored tuple field, or None when the value is only computed), rule, params, contract, source
MAPPINGS = [
    ("map:at_study", ["place"], "at_study", "equals_flag", {"input": "place", "value": "study"}, "many_to_one",
     "core/geometry_census.py:118-121"),
    ("map:at_garden", ["place"], "at_garden", "equals_flag", {"input": "place", "value": "garden"}, "many_to_one",
     "core/geometry_census.py:118-121"),
    ("map:at_shore", ["place"], "at_shore", "equals_flag", {"input": "place", "value": "shore"}, "many_to_one",
     "core/geometry_census.py:118-121"),
    ("map:at_wood", ["place"], "at_wood", "equals_flag", {"input": "place", "value": "wood"}, "many_to_one",
     "core/geometry_census.py:118-121"),
    ("map:n_sounds", ["sounds"], "n_sounds", "length", {"input": "sounds"}, "many_to_one",
     "core/geometry_census.py:407"),
    ("map:n_spaces", ["place", "weather", "objects", "body", "affect"], "n_spaces", "count_not_null",
     {"inputs": ["place", "weather", "objects", "body", "affect"]}, "many_to_one", "core/geometry_census.py:406"),
    ("map:cat_at", ["objects.cat.location", "objects.cat.phase"], "cat_at", "path_if",
     {"path": "objects.cat.location", "if_path": "objects.cat.phase", "if_in": ["kept", "companion"]},
     "exact", "core/geometry_census.py:203-213"),
    ("map:tide_word", ["tide_level"], "tide", "band_word",
     {"input": "tide_level", "low": 0.25, "high": 0.75, "low_word": "out", "high_word": "full",
      "between": ["coming in", "going out"], "tolerance": 0.0005},
     "bounded_error", "core/world_clock.py:64-69; tide_level is stored rounded, so a value within 0.0005 of a "
                      "threshold does not settle the word"),
    ("map:tension_bin", ["body.tension"], None, "bin3", {"input": "body.tension"}, "many_to_one",
     "core/mapping_census.py:110-117,145"),
    ("map:affect_quadrant", ["affect.valence", "affect.arousal"], None, "affect_quadrant", {}, "many_to_one",
     "core/mapping_census.py:130-133"),
    ("map:sound_sig", ["sounds"], None, "sorted_tuple", {"input": "sounds"}, "many_to_one",
     "core/mapping_census.py:147 (order is dropped)"),
]
CONTRACT_RANK = {"exact": 0, "many_to_one": 1, "bounded_error": 2}      # a chain inherits the weakest


def mapping_records():
    out = []
    for mid, inputs, output, rule, params, contract, source in MAPPINGS:
        space = {"map:tension_bin": "space:tension_bin", "map:affect_quadrant": "space:affect_quadrant",
                 "map:sound_sig": "space:sound_sig"}.get(mid)
        out.append(_blk(mid, "MAPPING/1", {
            "inputs": inputs, "output": output, "output_space": space, "stored_in_tuple": output is not None,
            "rule": {"name": rule, "version": 1, "params": params}, "contract": contract,
            "domain_of_validity": "TUPLE/1 rows of data/geometry_tuples.jsonl", "source": source}))
    return out


def evaluate(mapping_body, row):
    """Recompute one derived value. Returns (outcome, computed): outcome is agree, contradict or unsettled."""
    rule = mapping_body["rule"]
    got = RULES[rule["name"]](row, rule["params"])
    out = mapping_body["output"]
    stored = row.get(out)
    if got is UNDETERMINED:
        return "unsettled", None
    if isinstance(got, set):
        return ("agree" if stored in got else "contradict"), sorted(got)
    return ("agree" if stored == got else "contradict"), got


# ------------------------------------------------------------------ the tuple type
SCENE_KEYS = ("place", "standpoint", "weather", "weather_dir", "tide", "light_band", "moon", "fire", "smells",
              "sounds", "cat_at")
_MEMBER_SPACE = {"place": "space:place", "standpoint": "space:standpoint", "weather": "space:weather",
                 "fire": "space:fire", "body": "space:body", "affect": "space:affect", "sounds": "space:sound_sig"}
_DERIVED = {m[2]: m[0] for m in MAPPINGS if m[2]}


def tuple_type_record(rows):
    """Members in first-seen order, each with its role, the space it lives in, where it is stored (a shared block
    or the tuple itself) and the mapping that derives it. The column file layout is generated from this."""
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    members = []
    for k in keys:
        if k in SCENE_KEYS:
            stored, role = "scene", "surroundings"
        elif k == "objects":
            stored, role = "objects_state", "state of things"
        elif k == "body":
            stored, role = "body_state", "state of the body"
        else:
            stored = "own"
            role = {"ts": "time", "thought": "content", "affect": "feeling"}.get(k, "own")
        members.append({"name": k, "role": role, "space": _MEMBER_SPACE.get(k), "stored_in": stored,
                        "derived_by": _DERIVED.get(k),
                        "points_at": {"scene": "SCENE/1", "objects_state": "OBJECTS_STATE/1",
                                      "body_state": "BODY_STATE/1"}.get(stored)})
    inline = [k for k in ("objects", "body") if any(k in r and not isinstance(r[k], dict) for r in rows)]
    return _blk("tupletype:experienced", "TUPLE_TYPE/1", {
        "name": "experienced", "members": members,
        "shared_blocks": {"scene": list(SCENE_KEYS), "objects_state": ["objects"], "body_state": ["body"]},
        "column_file": {"file": "tuples.dux1col",
                        "columns": ["id", "scene", "objects_state", "body_state"]
                        + [m["name"] for m in members if m["stored_in"] == "own"] + inline,
                        "inline_when_not_a_block": inline,
                        "block_files": {"scene": "tuples_scene.dux1col", "objects_state": "tuples_objects.dux1col",
                                        "body_state": "tuples_body.dux1col"}},
        "note": "no member points at a world object: no record for the cat or the book exists in the converted "
                "world file under an id the tuple names"})


# ------------------------------------------------------------------ relation rules (evaluated by the door)
REL_RULES = [
    ("relrule:tuple_in_scene", {"name": "tuple_in_scene", "version": 1, "rel_type": None, "reader": "lab",
                                "rule": "a TUPLE is in the SCENE its body.scene names", "params": {},
                                "exceptions": [], "contract": "exact", "evaluated_from": ["proj:tuple_ix"]}),
    ("relrule:same_in_scene", {"name": "same_in_scene", "version": 1, "rel_type": "SAME_IN", "reader": "lab",
                               "respect": "scene", "mapping": "body.scene (content hash of the eleven scene fields)",
                               "exact": True, "rule": "two TUPLEs naming the same SCENE are the same in respect "
                                                      "of scene, and in no other respect", "params": {},
                               "exceptions": [], "contract": "exact", "evaluated_from": ["proj:tuple_ix"]}),
    ("relrule:within_seconds", {"name": "within_seconds", "version": 1, "rel_type": None, "reader": "any",
                                "rule": "two records whose indexed times differ by at most params.seconds",
                                "params": {"seconds": 600.0}, "exceptions": ["records with no time"],
                                "contract": "exact", "evaluated_from": ["proj:by_time"]}),
]

# ------------------------------------------------------------------ the catalogue
PROJECTIONS = [
    ("proj:by_id", {"table": "rec", "answers": ["get"], "without_opening_records": ["existence", "envelope"],
                    "bounds": "one id", "contract": "exact"}),
    ("proj:by_time", {"table": "rec(ts)", "answers": ["around", "related"],
                      "without_opening_records": ["membership of a time window"], "bounds": "86400 s, 200 rows",
                      "contract": "exact"}),
    ("proj:by_sequence", {"table": "rec(volume, seq / du_ord)", "answers": ["what_changed"],
                          "without_opening_records": ["order"], "bounds": "200 rows", "contract": "exact"}),
    ("proj:graph", {"table": "edge", "answers": ["evidence_for"], "without_opening_records": ["adjacency"],
                    "bounds": "3 hops, 200 rows", "contract": "exact"}),
    ("proj:by_word", {"table": "fts_lab / fts_du", "answers": ["find_word"],
                      "without_opening_records": ["membership"], "bounds": "200 rows",
                      "contract": "many_to_one (tokenised text of seven body keys)"}),
    ("proj:tuple_ix", {"table": "tuple_ix, scene_ix", "answers": ["tuples_at", "related", "absent"],
                       "without_opening_records": ["count per scene", "membership of a scene or place"],
                       "bounds": "200 rows", "contract": "exact"}),
    ("proj:stats", {"table": "stats", "answers": ["stats"],
                    "without_opening_records": ["counts", "distinct values", "ranges", "counts per scene"],
                    "bounds": "one volume", "contract": "many_to_one", "reader": "lab"}),
    ("proj:column_file", {"table": "tuples.dux1col", "answers": [],
                          "without_opening_records": ["one column read without the others"],
                          "bounds": "whole column", "contract": "exact"}),
]
# question kind -> what it needs. volumes "result" means: only the volumes its result rows live in.
QUESTIONS = [
    ("q:get", {"name": "get", "reader": "any", "projections": ["proj:by_id"], "volumes": "result",
               "depths": ["id", "envelope", "body", "full"]}),
    ("q:around", {"name": "around", "reader": "any", "projections": ["proj:by_time"], "volumes": "result"}),
    ("q:evidence_for", {"name": "evidence_for", "reader": "any", "projections": ["proj:by_id", "proj:graph"],
                        "volumes": "result"}),
    ("q:what_changed", {"name": "what_changed", "reader": "any", "projections": ["proj:by_sequence"],
                        "volumes": "result"}),
    ("q:find_word", {"name": "find_word", "reader": "any", "projections": ["proj:by_word", "proj:by_id"],
                     "volumes": "result"}),
    ("q:related", {"name": "related", "reader": "any", "projections": ["proj:by_id", "proj:by_time",
                                                                     "proj:tuple_ix"], "volumes": "result"}),
    ("q:tuples_at", {"name": "tuples_at", "reader": "lab", "projections": ["proj:tuple_ix"],
                     "volumes": ["tuples"]}),
    ("q:absent", {"name": "absent", "reader": "lab", "projections": ["proj:tuple_ix"], "volumes": []}),
    ("q:stats", {"name": "stats", "reader": "lab", "projections": ["proj:stats"], "volumes": []}),
    ("q:chain", {"name": "chain", "reader": "any", "projections": [], "volumes": "result",
                 "note": "planned step by step from the rows above; at most 4 steps, 20 ids carried between steps"}),
]
PROJ_TABLES = {"proj:by_id": ["rec"], "proj:by_time": ["rec"], "proj:by_sequence": ["rec"], "proj:graph": ["edge"],
               "proj:by_word": ["fts_lab", "fts_du"], "proj:tuple_ix": ["tuple_ix", "scene_ix"],
               "proj:stats": ["stats"], "proj:column_file": []}


def catalogue_records():
    out = [_blk(rid, "PROJECTION/1", dict(body, tables=PROJ_TABLES[rid])) for rid, body in PROJECTIONS]
    out += [_blk(rid, "QUESTION/1", body) for rid, body in QUESTIONS]
    out += [_blk(rid, "REL_RULE/1", body) for rid, body in REL_RULES]
    return out


def schema_records(rows):
    """Everything the schema volume holds, given the pinned tuple sample rows."""
    return (payload_type_records() + rel_type_records() + space_records(rows) + mapping_records()
            + [tuple_type_record(rows)] + catalogue_records())


def default_catalogue():
    """The catalogue as plain data, used when a folder has no schema volume (fixtures)."""
    return catalogue_from(schema_records([]))


def catalogue_from(records):
    cat = {"questions": {}, "projections": {}, "rel_types": {}, "rel_rules": {}, "spaces": {}, "mappings": {}}
    for r in records:
        t = r.get("t", "")
        if r.get("k") == "space" or r.get("of_kind") == "space":
            cat["spaces"][r["id"]] = {"kind": r.get("kind"), "domain": r.get("domain"), "parent": r.get("parent"),
                                      "field": (r.get("axes") or [{}])[0].get("key")}
        elif t == "QUESTION/1":
            cat["questions"][r["body"]["name"]] = r["body"]
        elif t == "PROJECTION/1":
            cat["projections"][r["id"]] = r["body"]
        elif t == "REL_TYPE/1":
            cat["rel_types"][r["body"]["name"]] = r["body"]
        elif t == "REL_RULE/1":
            cat["rel_rules"][r["id"]] = r["body"]
        elif t == "MAPPING/1":
            cat["mappings"][r["id"]] = r["body"]
    return cat
