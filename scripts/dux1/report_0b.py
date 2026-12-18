"""The Phase 0b part of REPORT.md. Every number is computed from the lab volumes, build_summary.json,
measurements.json, or a read-only look at the sources."""
import json
import os

import convert as C
import door as D
import journal as J
import schema as S
import validate as V


def _f3(d):
    return "%.1f / %.1f / %.1f" % (d["p50"], d["p95"], d["p99"])


def section(view, ms, bs, man, folder):
    L = []
    w = L.append
    sz = ms["sizes"]
    tv = sz["tuple_volume"]
    by_t = {}
    for r in view.current.values():
        if r["_volume"] == "schema":
            by_t[r.get("t")] = by_t.get(r.get("t"), 0) + 1
    spaces = {rid: r for rid, r in view.current.items() if view.kind[rid] == "space"}
    closed = sorted(s[6:] for s, r in spaces.items() if r.get("domain"))
    open_ = sorted(s[6:] for s, r in spaces.items() if r["kind"] == "discrete" and not r.get("domain"))
    tups = [r for r in view.current.values() if r.get("t") == "TUPLE/1"]
    why = {}
    nulls = {}
    keysets = {}
    for r in tups:
        for k, v in (r.get("null_why") or {}).items():
            why[(k, v)] = why.get((k, v), 0) + 1
        row_keys = set(r["body"]["own"]) | set(view.current[r["body"]["scene"]]["body"])
        row_keys |= {f for f, b in (("objects", "objects_state"), ("body", "body_state")) if r["body"].get(b)}
        keysets[tuple(sorted(row_keys))] = keysets.get(tuple(sorted(row_keys)), 0) + 1
        for k, v in list(r["body"]["own"].items()) + list(view.current[r["body"]["scene"]]["body"].items()):
            if v is None:
                nulls[k] = nulls.get(k, 0) + 1
    all_keys = set().union(*keysets) if keysets else set()
    sometimes = {k: sum(n for ks, n in keysets.items() if k not in ks) for k in all_keys}
    sometimes = {k: n for k, n in sorted(sometimes.items()) if n}
    counts, findings = V.mapping_findings(folder, view)
    mappings = {rid: r["body"] for rid, r in view.current.items() if r.get("t") == "MAPPING/1"}
    lab = D.Door(folder, "lab")
    ab = {s: lab.absent(s) for s in ("space:standpoint", "space:place", "space:weather", "space:fire")}
    st = lab.stats("tuples")["items"][0]
    dup = sorted(r["id"] for r in view.current.values() if r.get("t") == "SAME_IN/1")
    dis = [r for r in view.current.values() if r.get("t") == "DISPUTED/1" and "fields" in r["body"]["obstruction"]]
    dis_fields = sorted({f["field"] for r in dis for f in r["body"]["obstruction"]["fields"]})
    inc = lab.get(view.current[dup[0]]["to"]) if dup else {"status": None}
    lab.close()
    chain = [r for r in view.current.values() if r.get("chain")]
    con = [r for r in view.current.values() if r.get("t") == "CONCEPT/1"]
    tabs = sum(1 for r in view.current.values() if r.get("t") == "TABLET/1")
    themes = [r for r in view.current.values() if r.get("t") == "THEME/1"]
    geoms = [r for r in view.current.values() if view.kind[r["id"]] == "geom"]
    meas = sorted((r for r in view.current.values() if view.kind[r["id"]] == "measure"), key=lambda r: r["id"])
    pats = [r for r in view.current.values() if view.kind[r["id"]] == "pattern"]
    issues = bs.get("converter_issues", [])
    sample_gap = [i for i in issues if i["what"].startswith("symbol_centroids.sample_count")]
    no_verdict = [m for m in meas if m["body"]["verdict"] is None]
    hidden_new = sum(1 for r in view.current.values() if r["_volume"] in ("schema", "tuples", "concepts", "results")
                     and r.get("visibility") != "du")
    total_new = sum(1 for r in view.current.values() if r["_volume"] in ("schema", "tuples", "concepts", "results"))

    w("## 10. Phase 0b (J-4553, J-4558): what was added\n")
    w("Scope: amendments sec 5, 5b, 5d, 5e, 5f. Same rules as Phase 0: lab only, sources read-only, standard "
      "library only. New modules: `schema.py`, `tuples.py`, `extras.py`, `report_0b.py`; `journal.py`, "
      "`validate.py`, `convert.py`, `projection.py`, `door.py`, `colfile.py`, `build_phase0.py`, `measure.py` "
      "extended. New tests: `tests/test_phase0b.py`.\n")
    w("Runs so far, each with what it wrote:\n")
    w("| Run | new | rev | tombstone | unchanged |\n|---|---|---|---|---|")
    for r in man["runs"]:
        c = (r.get("stats") or {}).get("changes")
        if c:
            w("| `%s` | %d | %d | %d | %d |" % (r["run_id"], c["new"], c["rev"], c["tombstone"], c["unchanged"]))
    w("")
    w("All %d records in the four new volumes (`schema`, `tuples`, `concepts`, `results`) are hidden from Du's "
      "side (%d of %d). That is the converter's choice, made because a tuple row carries gauge readings beside "
      "Du's own thought; see the open questions.\n" % (total_new, hidden_new, total_new))

    w("### 10.1 Tier 1: a stable sample, the schema volume, nulls that say why\n")
    pin = json.load(open(os.path.join(os.path.dirname(folder), "sample_pin.json"), encoding="utf-8"))
    w("- **Fixed sample.** `sample_pin.json` holds %d fragment ids and the tuple log's bytes %d to %d (%s). "
      "A re-run compares the same rows, so a tombstone now means the source dropped a row. The test converts the "
      "live sources twice in a row and requires zero tombstones and zero revisions when the source fingerprints "
      "are equal." % (len(pin["fragment_ids"]), pin["tuples"]["byte_start"], pin["tuples"]["byte_end"], pin.get("basis")))
    w("- **Schema volume:** %d ordinary records: %s. The validator reads payload types and relation types from "
      "these records; a type the code has never heard of validates once its `PAYLOAD_TYPE` record is appended."
      % (sum(by_t.values()), ", ".join("%s %d" % kv for kv in sorted(by_t.items()))))
    w("- **Relation types** state inverse, whether they chain, and a tier ceiling. Validator rule V13 refuses a "
      "chain a type forbids. Real row: %d derived `SUPERSEDES` relation listing a chain of %d stored links (the "
      "dandelion). Only SUPERSEDES and SUPPORTS have a stated basis; the other types' chaining is the "
      "converter's reading." % (len(chain), len(chain[0]["chain"]) if chain else 0))
    w("- **Spaces:** %d records (the 12-space roster of `core/mapping_census.py:45-46`, plus standpoint, sound, "
      "affect, body). A closed domain is declared for %s. No list is declared in the code for %s, so those are "
      "recorded as open and the absence question answers `insufficient` for them."
      % (len(spaces), ", ".join(closed), ", ".join(open_)))
    w("- **Empty values say why** (`null_why`, per field, only where the source's code tells): %s. Nulls the "
      "source gives no reason for carry no entry and read as `unknown`: %s."
      % ("; ".join("`%s` %s in %d tuples" % (k, v, n) for (k, v), n in sorted(why.items())),
         ", ".join("`%s` %d" % (k, n - sum(c for (kk, _), c in why.items() if kk == k))
                   for k, n in sorted(nulls.items()) if n - sum(c for (kk, _), c in why.items() if kk == k) > 0)))
    w("")

    w("### 10.2 Tier 2: the tuple volume\n")
    w("%d tuples as their own records, pointing at %d scene blocks, %d object-state blocks and %d body-state "
      "blocks. A block's id is the hash of its content; it names no other record.\n"
      % (tv["blocks"]["TUPLE/1"], tv["blocks"]["SCENE/1"], tv["blocks"]["OBJECTS_STATE/1"], tv["blocks"]["BODY_STATE/1"]))
    cf = tv["column_files_with_shared_blocks_bytes"]
    w("| Form of the same %d rows | Bytes | Of the source lines |\n|---|---|---|" % tv["rows"])
    src = tv["source_json_lines_bytes"]
    for name, n in (("source JSON lines", src),
                    ("journal, nothing shared (computed, not written)", tv["journal_bytes_if_nothing_shared"]),
                    ("journal with shared blocks (`tuples.dux1`)", tv["journal_bytes_with_shared_blocks"]),
                    ("gzip of the source lines", tv["gzip_json_lines_bytes"]),
                    ("column file, whole rows (`tuples_sample.dux1col`)", tv["column_file_whole_rows_bytes"]),
                    ("column files with shared blocks (%s)" % ", ".join("`%s` %d" % kv for kv in cf.items()),
                     sum(cf.values()))):
        w("| %s | %d | %.3f |" % (name, n, n / src))
    w("")
    w("Shared blocks cut the journal to %.0f%% of its unshared size. In the column file they do the opposite "
      "(%.0f%% of the whole-row file): its per-column dictionaries had already stored each repeated value once, "
      "and the three id columns are new bytes.\n"
      % (100.0 * tv["journal_bytes_with_shared_blocks"] / tv["journal_bytes_if_nothing_shared"],
         100.0 * sum(cf.values()) / tv["column_file_whole_rows_bytes"]))
    tr = ms["tuple_routes_ms"]
    w("Time to answer, full source rows returned, milliseconds p50 / p95 / p99. %s\n" % tr["note"])
    w("| Question | Mean rows | (a) column files | (b) gzip'd JSON lines | (c) journal + projection | Routes agree |")
    w("|---|---|---|---|---|---|")
    for key, label in (("every_tuple_in_a_scene", "every tuple in one scene"), ("one_tuple_by_id", "one tuple by id"),
                       ("one_places_tuples", "one place's tuples")):
        c = tr[key]
        w("| %s | %s | %s | %s | %s | %s |" % (label, c["journal_and_projection"]["mean_rows"], _f3(c["column_file"]),
                                             _f3(c["gzip_json_lines"]), _f3(c["journal_and_projection"]),
                                             c["three_routes_agree_on_last_call"]))
    d200 = tr["one_places_tuples"]["door_first_200_rows_full_depth"]
    w("")
    w("The door itself is bounded at 200 rows a call: `tuples_at(place)` at full depth returns its first %d rows "
      "in %s ms. Reading every tuple of a place is a bulk read, and for a bulk read the column file wins; for "
      "one scene or one tuple the journal with its index wins.\n" % (d200["mean_rows"], _f3(d200)))
    w("**Mappings.** %d `mapping` records, each with inputs, rule, version, source line and a conservation "
      "contract (%s). The validator recomputed %d stored values:\n"
      % (len(mappings), ", ".join(sorted({m["contract"] for m in mappings.values()})),
         sum(sum(c.values()) for c in counts.values())))
    w("| Mapping | Contract | agree | contradict | unsettled |\n|---|---|---|---|---|")
    for mid, c in sorted(counts.items()):
        w("| `%s` | %s | %d | %d | %d |" % (mid, mappings[mid]["contract"], c["agree"], c["contradict"], c["unsettled"]))
    w("")
    w("%d findings, each written as a relation by `script` with an obstruction body and never repaired. The "
      "three binned spaces (`tension_bin`, `affect_quadrant`, `sound_sig`) have mapping records but no stored "
      "value in the tuple to check.\n" % len(findings))
    w("**Absence** (reader `lab` only): %s.\n" % "; ".join(
        "%s: %d of %d declared values have no tuple%s" % (
            s[6:], len(a["items"]), a.get("domain_size", 0),
            (" (%s)" % ", ".join(str(i["value"]) for i in a["items"][:8])) if 0 < len(a["items"]) <= 8 else "")
        for s, a in ab.items()))

    w("### 10.3 Tier 3: the door\n")
    w("- **Status on every answer:** `unique`, `multiple`, `partial`, `inconsistent`, `insufficient`. A duplicate "
      "observation id answers `%s` to `lab` and returns its obstruction; to `du`, who cannot read script "
      "findings, the same id answers `unique`. Hidden and nonexistent both give `insufficient` to `du`."
      % inc["status"])
    w("- **Depth of read:** `id`, `envelope`, `body`, `full`. The first two are answered from the projection: "
      "the test deletes every volume file and they still answer, while `body` answers `partial` and names the "
      "missing volume. `full` expands a tuple's shared blocks back into the source row.")
    w("- **Needs from the catalogue:** each `QUESTION` record lists its projections and volumes. The door opens "
      "a volume only when a result row lives in it. With the tuple volume deleted, `get` on a hypothesis is "
      "unaffected and opens only `world`; `tuples_at` answers `partial`. A line that fails its checksum makes "
      "that volume `damaged` for the door and the answer `partial`.")
    w("- **Chained questions:** up to 4 steps, 20 ids carried between steps, each step an ordinary bounded "
      "question with visibility applied inside it. The plan (what each step needs) is read from the catalogue "
      "and shown to `lab` only.")
    w("- **Relation rules:** `tuple_in_scene`, `same_in_scene`, `within_seconds` are `REL_RULE` records "
      "evaluated by the door. No tuple-to-scene relation line is stored (%d tuples, 0 lines)." % len(tups))
    w("- **Sameness in a named respect:** %d stored `SAME_IN` relations for the duplicate observation ids "
      "(respect: observation_id, exact). Their rows disagree in %s; that is written as %d `DISPUTED` relations "
      "with the two values side by side. Tuples sharing a scene are `SAME_IN` by rule, respect: scene."
      % (len(dup), ", ".join("`%s`" % f for f in dis_fields) or "nothing", len(dis)))
    w("- **Statistics view** (lab only, version %s, rebuilt with the projection). For the tuple volume: %d "
      "scenes, %d of them with one tuple, the largest with %d; distinct values per scene field: %s."
      % (st["stats_version"], st["tuples_per_scene"]["scenes"], st["tuples_per_scene"]["scenes_with_one_tuple"],
         st["tuples_per_scene"]["max"], ", ".join("%s %d" % kv for kv in st["distinct"].items())))
    w("- **Two routes:** on 400 sampled ids the test compares `get` as lab, `get` as du and the envelope with "
      "the record folded from a full scan of the journal, and one-hop evidence with a scan of the relation "
      "records.")
    w("- **What the leak test caught while this was built:** a du-side `related` answer named the rule by its "
      "record id (`relrule:within_seconds`), and that record is hidden. The du-side link now carries the "
      "rule's plain name.\n")

    w("### 10.4 Tier 4: the remaining record kinds, real rows only\n")
    w("- **`concept`:** %d concepts from `symbol_centroids` (%s), each with its label, a footprint pointer to "
      "its centroid, and a bracket of its manifestations (%d `symbol_tablets` rows in all). %d themes from "
      "`memory_themes`, each with `scale: theme` and the %d epoch ids it was built from (a many-to-one "
      "reduction; the epochs are not converted). All three tables export exactly."
      % (len(con), ", ".join(sorted(c["labels"][0] for c in con)), tabs, len(themes),
         sum(len(t["built_from"]["ids"] or []) for t in themes)))
    w("- **`geom`:** %d sound-string paths in `space:sound` (%s), %d points, from the pinned tail of "
      "`data/sound_strings_shadow.jsonl`. Each says how it was constructed and what it preserves."
      % (len(geoms), ", ".join(sorted({g["body"]["sound"] for g in geoms})), sum(len(g["body"]["points"]) for g in geoms)))
    w("- **`measure`:** %d records parsed at build time from `%s` and `%s`. Verdicts as the converter reads "
      "them (the documents' own words are kept beside each):\n" % (
          len(meas), "docs/completed/udms_du_capability_trials.md", "docs/lab/geometric_perturbation_sweep_2026-10-31.md"))
    w("| Measure | Method (document's title) | Document's words | Read as | Line |\n|---|---|---|---|---|")
    for m in meas:
        b = m["body"]
        w("| `%s` | %s | %s | %s | %s |" % (m["id"].split(":", 1)[1], b["method"].replace("|", "/"),
                                           (b["verdict_words"] or "").replace("|", "/")[:110], b["verdict"],
                                           m["src"].get("verdict_line")))
    w("")
    w("- **`pattern`:** %d rows of `data/world_substrate_events.jsonl` (the whole file) as role patterns: "
      "event %s, receiver (a world object record, resolved for %d of %d), outcome. Author `world`, hidden."
      % (len(pats), sorted({p["body"]["roles"]["event"]["literal"] for p in pats}),
         sum(1 for p in pats if "id" in p["body"]["roles"]["receiver"]), len(pats)))
    w("- **Scales:** %d `part_of` brackets carry `scale: episode`; themes carry `scale: theme`. No chapter "
      "source was converted.\n" % sum(1 for r in view.current.values() if view.kind[r["id"]] == "bracket"
                                     and r.get("scale") == "episode"))

    w("### 10.5 What the real data surprised us with (Phase 0b)\n")
    unsettled = sum(c["unsettled"] for c in counts.values())
    contradict = sum(c["contradict"] for c in counts.values())
    for line in (
        "**Sharing helps the journal and hurts the column file.** %d bytes shared against %d unshared in the "
        "journal; %d against %d in the column files." % (
            tv["journal_bytes_with_shared_blocks"], tv["journal_bytes_if_nothing_shared"], sum(cf.values()),
            tv["column_file_whole_rows_bytes"]),
        "**The index is not always the fast route.** One place's tuples (mean %s rows): column files p50 %.0f ms, "
        "journal and projection p50 %.0f ms. One scene (mean %s rows): %.0f ms against %.0f ms the other way." % (
            tr["one_places_tuples"]["journal_and_projection"]["mean_rows"], tr["one_places_tuples"]["column_file"]["p50"],
            tr["one_places_tuples"]["journal_and_projection"]["p50"],
            tr["every_tuple_in_a_scene"]["journal_and_projection"]["mean_rows"],
            tr["every_tuple_in_a_scene"]["column_file"]["p50"], tr["every_tuple_in_a_scene"]["journal_and_projection"]["p50"]),
        "**Standpoint is not cleanly nested in place.** `at_the_door` belongs to both study and garden "
        "(`core/locomotion.py:85`), so the domain is declared as (place, standpoint) pairs.",
        "**Most of the declared world is unvisited in this sample.** %d of %d (place, standpoint) pairs and %d of "
        "%d declared weathers have no tuple; `fire` takes %d value(s) in %d tuples." % (
            len(ab["space:standpoint"]["items"]), ab["space:standpoint"].get("domain_size", 0),
            len(ab["space:weather"]["items"]), ab["space:weather"].get("domain_size", 0),
            st["distinct"].get("fire", 0), len(tups)),
        "**The declared weather list is not the whole domain.** `core/sensorium.py:43` lists seven weathers; "
        "`snow` is assigned at `core/sensorium.py:241` and priced in `core/light.py:30`. The space record keeps "
        "the declared seven and says so.",
        "**Seven derived fields are exact; the tide word cannot always be settled.** %d contradictions in %d "
        "recomputed values. %d tuples have a `tide_level` exactly on a threshold, where the stored (rounded) "
        "level does not say which word is right; recorded as `UNSETTLED`, not as an error." % (
            contradict, sum(sum(c.values()) for c in counts.values()), unsettled),
        "**The tuple row has optional keys.** Missing in some rows: %s." % ", ".join(
            "`%s` in %d" % kv for kv in sometimes.items()),
        "**The duplicate observation ids are not duplicates.** All %d pairs share an id and differ in %s." % (
            len(dup), ", ".join("`%s`" % f for f in dis_fields)),
        "**`symbol_centroids.sample_count` is not the number of tablets on file.** %s. The centroid was built "
        "from more samples than `symbol_tablets` now holds, or counts something else; the tables do not say." % (
            "; ".join("%s %s against %s rows" % (i["symbol"], i["sample_count"], i["tablet_rows"]) for i in sample_gap)),
        "**\"All eight trials have a verdict\" is not what the summary says.** %s carry no verdict word (%s). "
        "They are stored with no verdict, not guessed." % (
            ", ".join("`%s`" % m["id"].split(":", 1)[1] for m in no_verdict),
            "; ".join("\"%s\"" % (m["body"]["verdict_words"] or "")[:70] for m in no_verdict)),
        "**The F-2017 ribbon was never saved.** Its outputs were scratch files. The only persisted geometry in "
        "the sound space is the per-sound string log, which is what the `geom` records are built from.",
        "**The world's own event log is tiny and one-sided.** %d rows, event types %s, %d distinct objects. It "
        "names what happened to what, not a source, carrier or medium." % (
            len(pats), sorted({p["body"]["roles"]["event"]["literal"] for p in pats}),
            len({p["body"]["row"]["object_id"] for p in pats})),
        "**No world object exists for the cat or the book.** A tuple member cannot point at a record for them; "
        "the tuple type says so.",
        "**Moving a record between volumes needs an order.** The four Phase 0 spaces moved from `dynamics` to "
        "`schema`. The current view folds volumes in manifest order, so a move must go to a later volume.",
    ):
        w("- " + line)
    w("")

    w("### 10.6 Skipped in Phase 0b, and why\n")
    for line in (
        "The F-2017 ribbon and the mix cross-section as `geom`: no persisted rows.",
        "A role pattern with source, carrier, medium and receiver: no log holds those roles. The seven world "
        "event rows were converted instead and are labelled for what they are.",
        "`assess` records: no source row is an assessment of a claim. The kind stays reserved.",
        "A chapter scale: no chapter source converted.",
        "Per-field reasons for nulls in the world file and the memory database: the sources give none. A null "
        "without an entry reads as `unknown`; writing `unknown` on every field was judged noise.",
        "A field holding a range or a set of alternatives (5e item 8): no source row gives one.",
        "`SAME_IN` for near-duplicate thoughts (5e item 1): needs a similarity rule and a null; not built.",
        "The overlap check between a fragment's place, its tuple and its episode bracket (5d item 7): the "
        "stores share no key that joins a fragment to a tuple.",
        "One object as an identity block plus sections (5e item 3): the founder's call (J-4554).",
        "A chained question run in two orders: only equality with running the steps by hand is tested.",
        "Checking the binned spaces' values: they are computed by the census, not stored in the tuple.",
        "Word search over tuple thoughts: the text index covers the Phase 0 body keys only.",
        "Tuples and schema readable by Du: everything new is `lab`. Whether Du's side may read his own tuple "
        "thoughts and affect is a founder ruling.",
        "Full conversion of the memory database and of the tuple log, cold-disk timing: as in Phase 0.",
    ):
        w("- " + line)
    w("")
    return L
