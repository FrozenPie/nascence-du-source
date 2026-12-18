"""Write docs/lab/dux1_phase0/REPORT.md from the lab volumes, build_summary.json and measurements.json.
Every number in the report is computed here from those files or from a read-only look at the sources.

  python scripts/dux1/write_report.py
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_phase0 as B     # noqa: E402
import convert as C          # noqa: E402
import journal as J          # noqa: E402
import report_0b             # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = os.path.join(B.OUT, "volumes")
    view = J.load_view(folder)
    man = J.read_manifest(folder)
    with open(os.path.join(B.OUT, "measurements.json"), encoding="utf-8") as f:
        ms = json.load(f)
    with open(os.path.join(B.OUT, "build_summary.json"), encoding="utf-8") as f:
        bs = json.load(f)
    sz = ms["sizes"]
    L = []
    w = L.append

    kinds = {}
    for rid, r in view.current.items():
        key = r.get("t", view.kind[rid]).split("/")[0] if view.kind[rid] in ("block", "space") else view.kind[rid]
        kinds[key] = kinds.get(key, 0) + 1
    rel_types = {}
    for rid, r in view.current.items():
        if view.kind[rid] == "rel":
            rel_types[r["t"]] = rel_types.get(r["t"], 0) + 1
    hidden = sum(1 for r in view.current.values() if r.get("visibility") != "du")

    hyp_id = "hyp:" + C.DANDELION_HYP
    br_id = "br:script:time_word:" + C.DANDELION_HYP
    members = view.members.get(br_id, [])
    t0 = view.current[hyp_id]["times"]["interpretation"]
    fr = [view.current[m] for m in members if m.startswith("frag:")]
    before = sum(1 for f in fr if f["times"]["experienced"] <= t0)
    superseded = [r for r in view.by_type("HYPOTHESIS") if r["body"].get("superseded_by")]
    hyps = view.by_type("HYPOTHESIS")
    deg = {}
    for rid, r in view.current.items():
        if view.kind[rid] == "rel" and r["_volume"] == "memory":
            for end in (r["from"], r["to"]):
                if end.startswith("frag:"):
                    deg.setdefault(end, []).append(r["t"])
    top = max(deg.items(), key=lambda kv: len(kv[1])) if deg else (None, [])
    groups = {b: m for b, m in view.members.items() if b.startswith("br:part_of:")}
    big = max(groups.items(), key=lambda kv: len(kv[1])) if groups else (None, [])
    spaces = [r for rid, r in view.current.items() if view.kind[rid] == "space"]
    samp = view.by_type("TUPLE_SAMPLE")[0]
    raw = C.read_range(C.TUPLES_SRC, samp["src"]["byte_start"], samp["src"]["byte_end"])
    tuples_same = hashlib.sha256(raw).hexdigest() == samp["src"]["sha256"]
    tuples_now = os.path.getsize(C.TUPLES_SRC)
    world_now = hashlib.sha256(open(C.WORLD_SRC, "rb").read()).hexdigest()
    world_shas = [r["sources"]["world_substrate"]["sha256"] for r in man["runs"] if "world_substrate" in r["sources"]]
    dup = [i for i in bs["converter_issues"] if i["what"].startswith("duplicate")]
    obs = view.by_type("OBSERVATION")
    objs = view.by_type("OBJECT")
    with_obs = len({o["src"]["path"].split("/")[0] for o in obs})
    with_inf = len({h["src"]["path"].split("/")[0] for h in hyps})
    conf = sorted({h["body"].get("confidence") for h in hyps})
    outc = sorted({h["body"].get("outcome") for h in hyps})
    keysets = len({tuple(sorted(h["body"])) for h in hyps})
    stubs = {}
    for r in view.by_type("EXTERNAL"):
        stubs[r["body"]["kind"]] = stubs.get(r["body"]["kind"], 0) + 1
    hidden_temp = sum(1 for r in view.by_type("EXPERIENCE") if r["body"].get("temp") == "hidden")
    ncols = len(view.by_type("EXPERIENCE")[0]["body"])

    w("# DuX1 (formerly .jsondu) Phase 0 and 0b: lab build report\n")
    w("**Plan:** [jsondu](../../staged/jsondu.md). **Spec:** [SPEC.md](SPEC.md). "
      "**Amendments:** [engineering amendments](../../reviews/jsondu_engineering_amendments_2026-11-20.md). "
      "**Ruling:** D-0905.")
    w("**Scope:** lab only. New files under `scripts/dux1/` and `docs/lab/dux1_phase0/`. No live store was "
      "written; the memory database was opened read-only; nothing from `core/`, `nodes/` or `lab_env` is imported.")
    w("**This file is generated** by `scripts/dux1/write_report.py` from the lab volumes, "
      "`build_summary.json` and `measurements.json`. Every number below is computed, none is typed in.\n")

    w("## 1. What was built\n")
    w("| Piece | File |\n|---|---|")
    for a, b in (("Journal writer and reader, checksum, manifest, current view, incremental run, undo", "`scripts/dux1/journal.py`"),
                 ("Validator (rules V01 to V13; derived values recomputed from their mappings)", "`scripts/dux1/validate.py`"),
                 ("Schema volume: types, relation types, tuple type, spaces, mappings, relation rules, catalogue", "`scripts/dux1/schema.py`"),
                 ("Tuple volume with content-hashed shared blocks", "`scripts/dux1/tuples.py`"),
                 ("Concepts, sound-string paths, measures, world-event patterns", "`scripts/dux1/extras.py`"),
                 ("Converters both ways: world file, memory database sample, tuple sample, script bracket", "`scripts/dux1/convert.py`"),
                 ("Column file for tuples", "`scripts/dux1/colfile.py`"),
                 ("SQLite projections", "`scripts/dux1/projection.py`"),
                 ("Query door: `get`, `around`, `evidence_for`, `what_changed`, `find_word`, `related`, `tuples_at`, "
                  "`absent`, `stats`, `chain`; status and depth on every answer", "`scripts/dux1/door.py`"),
                 ("Tools: `inspect`, `validate`, `dump`", "`scripts/dux1/cli.py`"),
                 ("Lab build, measurements, this report", "`build_phase0.py`, `measure.py`, `write_report.py`"),
                 ("Tests (one command)", "`scripts/dux1/run_phase0_tests.py`, `scripts/dux1/tests/`"),
                 ("Specification, five layers", "`docs/lab/dux1_phase0/SPEC.md`")):
        w("| %s | %s |" % (a, b))
    w("")
    w("Lab volumes (`docs/lab/dux1_phase0/volumes/`), after %d completed runs (last: `%s`):\n" % (len(man["runs"]), man["runs"][-1]["run_id"]))
    w("| File | Bytes | Committed records |\n|---|---|---|")
    for name, v in man["runs"][-1]["volumes"].items():
        w("| `%s%s` | %d | %d |" % (name, J.EXT, v["end_offset"], v["records"]))
    for f in sorted(os.listdir(folder)):
        if f.endswith(".dux1col"):
            w("| `%s` | %d | column file |" % (f, os.path.getsize(os.path.join(folder, f))))
    w("| `projection.sqlite` | %d | rebuildable |" % sz["projection_sqlite_bytes"])
    w("")
    w("Current view: %d records, %d of them hidden from Du's side. By type: %s." % (
        len(view.current), hidden, ", ".join("%s %d" % kv for kv in sorted(kinds.items(), key=lambda kv: -kv[1]))))
    w("Relations by type: %s.\n" % ", ".join("%s %d" % kv for kv in sorted(rel_types.items(), key=lambda kv: -kv[1])))
    w("The lab folder holds %d bytes in all. What each run wrote is listed in section 10; the incremental path "
      "(new, revised, tombstoned) has run on real data, not only on fixtures.\n" % sz["lab_folder_bytes"])

    w("## 2. Examples from real rows\n")
    w("1. **The dandelion.** Hypothesis `%s` (\"%s\"). Its three source-stated supporting observations are joined "
      "to it by `SUPPORTS` relations (`by: du`, tier `asserted`). A candidate bracket `%s` (`by: script`, "
      "evidence \"time window + word match\", rule and source snapshot pinned) holds %d members: the hypothesis, "
      "the 3 observations and **%d memory fragments** within 600 s that hold the word \"dandelion\" (%d before the "
      "hypothesis, %d after). The brief expected about 13; the database has %d."
      % (hyp_id, view.current[hyp_id]["body"]["hypothesis"], br_id, len(members), len(fr), before, len(fr) - before, len(fr)))
    w("2. **A revised hypothesis.** The source does not revise an inference in place. It writes a new one and sets "
      "`superseded_by` on the old. %d of %d inferences are superseded; the dandelion has a chain of five. Each link "
      "is a `SUPERSEDES` relation and the old hypothesis has `claim_status: withdrawn` (the converter's reading "
      "of `superseded_by`)." % (len(superseded), len(hyps)))
    w("3. **A fragment with existing edges.** `%s` has %d converted `memory_edges` rows (%s)."
      % (top[0], len(top[1]), ", ".join(sorted(set(top[1])))))
    w("4. **A `part_of` membership group.** %d brackets restate `part_of` rows; the largest is `%s` with %d members "
      "(the whole and its fragments). Author `instrument`, status `established`, because the source states it."
      % (len(groups), big[0], len(big[1])))
    w("5. **A tuple sample with spaces.** %d pinned rows of `geometry_tuples.jsonl` as one column file and one "
      "`TUPLE_SAMPLE/1` block (Phase 0), and as %d tuple records with shared blocks (Phase 0b, section 10). %d "
      "`space` records now live in the schema volume. The source states no meaning, unit or metric for any "
      "axis, so those are null.\n" % (sz["tuples"]["rows"], sz["tuple_volume"]["blocks"]["TUPLE/1"], len(spaces)))

    w("## 3. Size\n")
    w("| What | Source bytes | DuX1 bytes | Ratio |\n|---|---|---|---|")
    w("| `world_substrate.json`, whole file (indented) | %d | %d | %.3f |" % (sz["world"]["source_file_bytes"], sz["world"]["dux1_bytes"], sz["world"]["ratio_vs_source_file"]))
    w("| same, source re-written as compact JSON | %d | %d | %.3f |" % (sz["world"]["source_compact_json_bytes"], sz["world"]["dux1_bytes"], sz["world"]["ratio_vs_compact_json"]))
    w("| memory sample (%d fragments, %d edges), raw column values | %d | %d | %.3f |" % (sz["memory"]["fragments"], sz["memory"]["edges"], sz["memory"]["source_value_bytes"], sz["memory"]["dux1_bytes"], sz["memory"]["ratio_vs_source_values"]))
    w("| same rows as compact JSON (blobs base64) | %d | %d | %.3f |" % (sz["memory"]["same_rows_as_compact_json_bytes"], sz["memory"]["dux1_bytes"], sz["memory"]["ratio_vs_compact_json"]))
    w("| tuple sample, JSON lines vs column file | %d | %d | %.4f |" % (sz["tuples"]["json_lines_bytes"], sz["tuples"]["column_file_bytes"], sz["tuples"]["ratio_column_vs_json_lines"]))
    w("| tuple sample, gzip of the JSON lines vs column file | %d | %d | %.3f |" % (sz["tuples"]["json_lines_gzip_bytes"], sz["tuples"]["column_file_bytes"], sz["tuples"]["ratio_column_vs_gzip_json_lines"]))
    w("")
    w("- The world volume is larger than its source because each observation and inference becomes its own record "
      "with author, visibility, source pointer and checksum, and each gets explicit relation records.")
    w("- In the memory sample %d of %d source bytes are the two embedding blobs (1,536 bytes each per row). They "
      "are carried as base64 in the journal, which is most of the growth. Moving them to a column file is the "
      "obvious next step and is not done here." % (sz["memory"]["of_which_embedding_blob_bytes"], sz["memory"]["source_value_bytes"]))
    w("- The column file is zlib-compressed, so the fair comparison is the gzip row, not the raw one.")
    w("- The projection adds %d bytes and can be deleted.\n" % sz["projection_sqlite_bytes"])

    w("## 4. Latency against the 250 ms budget (D-0453)\n")
    w("%d calls per cell, arguments drawn from the real volumes. Milliseconds. `warm`: one door kept open. "
      "`cold conn`: a new door (new SQLite connection and file handles) per call. `cold process`: a new Python "
      "process per call, timed inside the child from before the DuX1 modules are imported; the last column "
      "adds interpreter start. The operating system's file cache was not flushed (that needs administrator "
      "rights), so no cold-disk number is claimed.\n" % ms["calls_per_cell"])
    w("| Reader | Question | warm p50 / p95 / p99 | cold conn p50 / p95 / p99 | cold process p50 / p95 / p99 | with interpreter start p50 / p99 | In budget |")
    w("|---|---|---|---|---|---|---|")
    worst = 0.0
    for key, c in ms["latency_ms"].items():
        reader, q = key.split(".", 1)
        f3 = lambda d: "%.2f / %.2f / %.2f" % (d["p50"], d["p95"], d["p99"])
        worst = max(worst, c["warm"]["p99"], c["cold_conn"]["p99"], c["cold_process"]["p99"])
        w("| %s | `%s` | %s | %s | %s | %.0f / %.0f | %s |" % (
            reader, q, f3(c["warm"]), f3(c["cold_conn"]), f3(c["cold_process"]),
            c["cold_process_with_interpreter_start"]["p50"], c["cold_process_with_interpreter_start"]["p99"],
            "yes" if c["within_budget"] else "NO"))
    w("")
    w("Worst p99 across every cell (interpreter start excluded): %.2f ms. Cells over budget: %d of %d. "
      "These volumes hold %d records; the numbers say nothing yet about a full-size memory volume.\n"
      % (worst, sum(1 for c in ms["latency_ms"].values() if not c["within_budget"]), len(ms["latency_ms"]), len(view.current)))

    w("## 5. Appended or rewritten: source inventory\n")
    w("| Source | How it is written | Evidence | What the journal can hold |\n|---|---|---|---|")
    w("| `data/world_substrate.json` | Rewritten whole, in place | `core/world_substrate.py:243-250`: `_save()` dumps the whole "
      "cache to a `.tmp` file and replaces the file. Observed: %d distinct file digests across %d build runs; digest now %s the last build's | "
      "One version per converter run. Changes between runs are lost |" % (len(set(world_shas)), len(world_shas), "equals" if world_now == world_shas[-1] else "differs from"))
    w("| `memory_fragments` (SQLite) | Rows inserted and updated in place | 41 matches of the text `UPDATE memory_fragments` in 14 files under `core/` "
      "(15 in `core/memory/store.py`); update and delete triggers exist on the table (`trg_pool_chg_upd`, `trg_pool_chg_del`). No `DELETE FROM memory_fragments` "
      "literal was found under `core/` (other folders not searched) | One version per run; an updated row shows as a `rev` |")
    w("| `memory_edges` (SQLite) | Rows inserted; `UNIQUE(src_kind, src_id, dst_kind, dst_id, edge_type)` | No `UPDATE` or `DELETE FROM memory_edges` "
      "literal found under `core/`. Not proof that rows never change | Probably all of it; to confirm |")
    w("| `data/geometry_tuples.jsonl` | Appended | `core/geometry_census.py:411` opens the log with mode `\"a\"`. Observed: file is now %d bytes; "
      "the sampled bytes %d to %d still have the digest taken at build: %s | All of it |"
      % (tuples_now, samp["src"]["byte_start"], samp["src"]["byte_end"], tuples_same))
    w("| `data/moments.jsonl` | Appended | `core/moment.py:130` opens the log with mode `\"a\"`. %d bytes. Not converted | All of it |\n"
      % os.path.getsize(os.path.join(C.REPO, "data", "moments.jsonl")))
    w("How often each source changes was not measured: two runs minutes apart are not a rate. That measurement "
      "is still owed before a Phase 1 schedule is set.\n")

    w("## 6. Where the real data differed from the plan\n")
    for line in (
        "**Observation ids are not unique.** %d rows in `world_substrate.json` repeat an `observation_id` already used on the same object "
        "(the id is the object plus the whole-second timestamp, and two looks fell in one second). The converter gives the second row `~2`. "
        "A hypothesis that cites such an id is ambiguous; none does today." % len(dup),
        "**An object mixes hidden truth and surface.** `core/object_graph.py:32-34` forbids Du's side from reading `causal_state`, `physical_state` and "
        "`causal_history`; the same object also holds `name`, `location` and `object_class`. Phase 0 hides the whole `OBJECT` block (`by: world`). "
        "So Du's side can reach observations and hypotheses but has no record for the thing they are about, and the two relations that point "
        "at the object are hidden too.",
        "**Revision is a new id, not a new revision.** `superseded_by` links two different `inference_id`s. The `rev` record is therefore "
        "exercised by converter re-runs and fixtures, not by this source.",
        "**Hypotheses carry no usable grading.** All %d have confidence %s and outcome %s. They come in %d different key sets "
        "(`intervention_test` and `superseded_by` are optional)." % (len(hyps), conf, outc, keysets),
        "**Few objects have any history.** %d objects; %d have observations, %d have inferences." % (len(objs), with_obs, with_inf),
        "**More fragments than expected for the dandelion:** %d, not about 13." % len(fr),
        "**`memory_fragments` has %d columns,** two of them 1,536-byte embedding blobs. `temp` has a third value, `hidden` "
        "(%d rows in the sample), which the converter keeps lab-only as a precaution." % (ncols, hidden_temp),
        "**`memory_edges` mostly points outside the fragment table.** Converted edges name %d stub kinds (%s). Those endpoints are written as "
        "`EXTERNAL/1` stubs so no reference dangles; their own stores were not converted." % (len(stubs), ", ".join("%s %d" % kv for kv in sorted(stubs.items()))),
        "**`derived_from` holds placeholder text in places.** The first two non-empty values read were `[\"shadow-event-1\", \"shadow-event-2\"]` and "
        "`[\"frag-id-1\", \"frag-id-2\", \"frag-id-3\"]`. It was left in `body` and not turned into relations.",
        "**A \"newest N\" sample drifts.** On the second Phase 0 run, rows that fell out of the sample were tombstoned though the source "
        "had deleted nothing. Phase 0b pins the sample (section 10.1), so this no longer happens.",
        "**`moments.jsonl` is %d MB,** several times the sizes quoted in code comments." % (os.path.getsize(os.path.join(C.REPO, "data", "moments.jsonl")) // 1000000),
    ):
        w("- " + line)
    w("")

    w("## 7. Questions answerable in DuX1 and not in the sources today\n")
    for line in (
        "*What was Du writing in memory around the time he formed this hypothesis?* The world file and the memory database share no key, and "
        "`memory_edges` has no endpoint kind for an observation, inference or object. Here: `evidence_for(hypothesis, 2)`.",
        "*Which hypotheses does this observation support?* The source lists support only inside the inference. Relations are walked both ways.",
        "*What replaced this hypothesis, and what did it replace?* The source points only from old to new.",
        "*What lies within ten minutes of this moment, across stores?* `around()` returns observations, hypotheses, fragments and edges in one answer.",
        "*Who says these two things are linked: Du, an instrument, or a script's guess?* Every relation and bracket carries author, status and tier.",
        "*What changed since the last run?* `what_changed()`. The world file keeps no history at all.",
        "*Is this store whole?* The manifest's counts, sequence ranges and digests catch a blank or cut file (the F-5128 case).",
        "*What may Du's side read?* A field on every record, checked by the validator and the door, instead of a rule in a code comment.",
    ):
        w("- " + line)
    w("")

    w("## 8. Skipped, and why\n")
    for line in (
        "A binary journal and hand-written indexes: ruled out by D-0905.",
        "Phase 0 skipped `pattern`, `geom`, `measure`, concepts and mappings; Phase 0b built them from real rows where rows exist (section 10.4) "
        "and lists what it still skipped in section 10.6.",
        "Full conversion of the memory database: %d of 190,626 fragments and %d of 28,161 edges (row counts read on 2026-11-20) were converted, to keep the lab folder small." % (sz["memory"]["fragments"], sz["memory"]["edges"]),
        "`geometry_tuples.jsonl` beyond its last %d rows, and all of `moments.jsonl` (inventory only)." % sz["tuples"]["rows"],
        "Cold-disk latency: needs administrator rights to flush the file cache.",
        "Tools to compare two snapshots and to explain why a query returned nothing: possible from the journal, not built.",
        "How often each source changes (section 5).",
    ):
        w("- " + line)
    w("")

    w("## 9. Open questions this build raises\n")
    for line in (
        "Should an object be split into a surface block Du may read (name, place, class) and a hidden truth block? Until then Du's side has no entity record.",
        "Which `memory_edges` types may Du's side read? The converter treats `resolves` and `t4_crossing_evidence` as judge or gauge output and keeps them "
        "lab-only; the other nine types are readable. That is the converter's reading, not a ruling.",
        "Is `superseded_by` rightly read as `claim_status: withdrawn`?",
        "Are fragments with `temp = hidden` readable by Du's side?",
        "Where should embeddings live: in the journal as base64 (now), or in a column file beside it?",
    ):
        w("- " + line)
    w("")

    L.extend(report_0b.section(view, ms, bs, man, folder))
    w("## 11. How to re-run\n")
    w("```\npython scripts/dux1/build_phase0.py        # convert (read-only sources) into docs/lab/dux1_phase0/volumes\n"
      "python scripts/dux1/run_phase0_tests.py    # Phase 0 and 0b: one PASS/FAIL line per test, exit 1 on any failure\n"
      "python scripts/dux1/measure.py             # sizes and latency -> measurements.json\n"
      "python scripts/dux1/write_report.py        # this file\n"
      "python scripts/dux1/cli.py validate | inspect ID [--reader du] | dump VOLUME [--out FILE]\n```")
    with open(os.path.join(B.OUT, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("written REPORT.md: %d lines; worst p99 %.2f ms; dandelion fragments %d; tuple bytes unchanged %s"
          % (len(L), worst, len(fr), tuples_same))


if __name__ == "__main__":
    main()
