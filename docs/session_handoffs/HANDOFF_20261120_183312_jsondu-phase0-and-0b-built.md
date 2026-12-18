# .jsondu: Phase 0 and Phase 0b built in the lab; design additions from four more GPT pastes

## Session timing
- **Session started:** 2026-11-20 09:02:18 UTC
- **Last message before wrap:** 2026-11-20 18:33:10 UTC
- **Wrapped:** 2026-11-20 18:33:12 UTC

## Summary
This is the second handoff from the same session; the first (`HANDOFF_20261120_093058_jsondu-reviews-amendments-d0905.md`) covers the reviews and ruling D-0905. After it, the founder asked for the build to be done here. Phase 0 and Phase 0b of `.jsondu` were built in the lab by background agents and the main session re-ran the tests: 61 of 61 pass. Four further GPT pastes (storage encoding and three "Polyspace / Mosaic" pastes) were sifted into the design. Nothing in Du reads any of it and nothing was committed by this session.

## Decisions
No new founder rulings after D-0905. The founder said in chat that he trusted Claude's judgement on how much to build and that agents could be used. Everything recorded as a design choice below is Claude's or the build agent's reading, not a ruling.

## Builds
All lab only. Code in `scripts/jsondu/`; output in `docs/lab/jsondu_phase0/` (76 MB: `SPEC.md`, `REPORT.md`, volumes, `projection.sqlite`, column files, `manifest.json`, `sample_pin.json`).
- **Phase 0 (J-4544, done; F-5304 verified, F-5305 inferred).** Text journal (one record per line, per-volume sequence numbers, checksums), validator, all-volume run manifest, converters for `world_substrate.json` and a sample of `data/memory/nascence.db`, conversion back to JSON, SQLite projections, a query door with reader `du` or `lab`, and inspect / validate / dump tools. 31 tests: round trip, damage, meaning (the dandelion), leak, evolution, rebuild, undo.
- **Phase 0b (J-4553 and J-4558, done; F-5362 verified, F-5363 inferred).** Pinned-sample conversion with no false tombstones; a `schema` volume of 111 ordinary records (types, relation types, tuple types, spaces with domains, mappings, the projection catalogue); a tuple volume with shared scene, object-state and body-state blocks; 11 mapping records for derived fields; answer status, depth of read, partial answers when a volume is missing, chained questions, rule-given relations, `SAME_IN` and obstruction records, a statistics view; and concept, geom, measure and pattern records from real rows. 30 new tests.
- **Test command:** `python scripts/jsondu/run_phase0_tests.py` printed `61 tests, 61 passed, 0 failed, 77.4 s`, exit 0, when re-run by the main session.
- **Documents.** `docs/reviews/jsondu_engineering_amendments_2026-11-20.md` gained sections 5b to 5f (which ideas from each paste are taken, held or declined, with reasons). `docs/staged/jsondu.md` has plan-state notes for both phases; its `next` now names J-4554 and Phase 1 design.
- **Ledger.** Ideas I-0182 (storage encoding), I-0183, I-0184, I-0185 (the three Polyspace pastes). Findings F-5304, F-5305, F-5306 (tuple repetition), F-5362, F-5363. Jobs filed: J-4554 (founder question), J-4559 (recoverability map of `data/`), J-4592 (the `snow` weather check).

## Findings
- **The D-0905 shape holds.** Every named door question is inside the 250 ms recall budget; worst p99 is 237 ms from a cold process, warm reads are 1 to 12 ms. The file cache was never flushed, so there is still no cold-disk number, and the Phase 0b latencies were measured one run before its final rebuild.
- **Small reads belong to the index, bulk reads to the column file.** One tuple: 1.0 ms through journal plus index, 100 ms from the column file. One scene (about 58 rows): 5.5 ms against 124 ms. One place (2,500 rows): 494 ms through the index against 138 ms from the column file. The catalogue should route by expected size; that routing is not built.
- **Shared blocks cut both ways.** They shrink the tuple journal by 29% (15,951,131 to 11,326,641 bytes) and make the column file 18% larger (349,127 to 413,242 bytes). The column file should stay whole-row.
- **The tuple is highly repetitive (F-5306).** In the newest 10,000 rows: 684 distinct scenes, 388 object states, 150 body states; `at_*` and `n_sounds` are exactly derivable.
- **The leak test caught a real leak** during the 0b build (a `du` answer named a hidden rule record's id); it was fixed, and 14,078 hidden records now answer like nonexistent ids.
- **History for rewritten sources starts at first conversion.** `world_substrate.json` is rewritten whole in place; `geometry_tuples.jsonl` and `moments.jsonl` are appended (writer lines cited in `REPORT.md`, not re-read by the main session).
- **Source oddities (F-5363, all [INFERRED], reported by the agent):** `snow` is assigned at `core/sensorium.py:241` but absent from `_WEATHERS` at line 43; `at_the_door` exists under both study and garden; `stamp` is missing in 3,893 of 10,000 tuples; `symbol_centroids.sample_count` far exceeds the tablets on file (fire 489 against 85); trials 5 and 7 in `docs/plans/udms_du_capability_trials.md` carry no verdict word; the five duplicate observation ids differ in timestamp; there is no world object for the cat or the book; 18 fragments name the dandelion within ten minutes of the hypothesis, not the 13 of F-5294.
- **Design conclusions from the pastes** are in the amendments document: 5d (shared scene blocks, recipes for derived fields, conservation contracts, tuple types, nested spaces with domains, projection catalogue, overlap checks), 5e (sameness in a stated respect, one object with several sections, scales with bridges, two-route tests, relation types as records, statistics view, nulls that say why, schema volume), 5f (answer status, obstruction records, depth of read, per-question needs, rule-given relations). Declined each time: any design with no single authority, since the damage and rebuild tests rest on the journal being it.

## Open
1. **J-4554 (needs founder input).** World objects mix hidden truth with facts Du already perceives; hiding the whole object leaves his side with no entity record. The proposed shape is an identity block plus a hidden world section and a Du-side section (amendments 5e item 3). Only matters before a live reader.
2. **Whether the new record kinds stay lab-only.** The 0b agent made every new kind (`concept`, `geom`, `measure`, `pattern`, scene blocks, statistics) invisible to reader `du`. That is the safe default, not a ruling.
3. **Not built in 0b:** the F-2017 sound ribbon (never persisted to disk), a role pattern with source, carrier and medium (no such log), `assess` records, the chapter scale, near-duplicate-thought `SAME_IN`, a fragment-to-tuple overlap check (no join key), object sections, the two-order chain test, size-based routing in the catalogue, word-indexing of tuple thoughts, a full memory database conversion.
4. **J-4592 (ready).** Check the `snow` weather oddity; it may be a real defect in `core/sensorium.py`.
5. **J-4559 (ready, lab).** Recoverability map of `data/`: what could be rebuilt from other stores and what exists nowhere else.
6. **Phase 1 (a scheduled converter) is not designed.** Inputs for it: the appended-or-rewritten inventory and the pinned-sample lesson. Next action: design it in a fresh session after the founder answers items 1 and 2.
7. **Plan text still carries superseded wording** in sec 3.1, 3.3, 3.7 and 4; the amendments document overrides it. The plan is close to its 40 KB cap.
8. **J-4566** (a recall-routes lab test on `.jsondu`, filed by another session) can now run against the built volumes. [OPEN] not looked at here.
9. **Earlier founder directions on `.jsondu` remain outside the decision ledger** except D-0905.
10. **Carried from the first handoff, untouched:** J-4545, J-4546, the UDMS space inventory, the four UDMS maths-audit bugs.

## Warnings
- The code was written by agents. The main session re-ran the tests and checked what was touched (no `core/`, `nodes/` or `lab_env` imports; no writes under `data/`), but did not review the code line by line. Treat it as a lab prototype.
- Nothing from this session is committed. `scripts/jsondu/`, `docs/lab/jsondu_phase0/` (76 MB, includes a SQLite file and generated volumes) and the amendments document are untracked; decide what to track before committing, and do not commit the generated volumes blindly.
- The working tree also holds other sessions' uncommitted edits in `core/follow_line.py`, `core/light.py`, `core/smell.py`, `nodes/inner_monologue_node.py` and many plan docs (they cite J-2213 and J-4119). They are not this session's.
- Hidden world records, script candidates, statistics and measures must never reach Du (D-0434). Any new door feature needs a leak test before it is trusted.
- Phases 3 and 4 (a live reader in Du, a store becoming `.jsondu`-first) still need a founder ruling. Do not build a binary journal; D-0905's defeater has not been triggered.
- The Phase 0b build was interrupted once by a usage limit and resumed; its first step on resuming was a full test run.
- I-0181 was logged without a session id and is missing from the rollup.

## Pointers
- `docs/lab/jsondu_phase0/REPORT.md` (section 10 for Phase 0b) and `SPEC.md`.
- `scripts/jsondu/run_phase0_tests.py`, `scripts/jsondu/door.py`, `scripts/jsondu/convert.py`.
- `docs/reviews/jsondu_engineering_amendments_2026-11-20.md`: the design record, sections 1 to 5f.
- `docs/staged/jsondu.md`: the plan.
- First handoff of this session: `docs/session_handoffs/HANDOFF_20261120_093058_jsondu-reviews-amendments-d0905.md`.
- Memory: `project_nascence_jsondu.md`.
