# DuX1 plan: where it stands and what is new since GPT's last review (2026-11-30)

For the founder, and to paste to GPT. Sources are the plan (`docs/staged/jsondu.md`, history in `docs/plan_history/jsondu.md`), lab reports in `docs/lab/`, and the findings and decisions ledgers. Labels and truth rules in the tests are Claude's, never the founder's. Nothing here is committed, and nothing in Du reads DuX1.

## What DuX1 is, in one paragraph

A real record format with its own files (founder ruling): a text journal of checksummed blocks with revisions and named undo points, SQLite projections for lookup, array files for embeddings, and one query door. It is derived from Du's existing stores by scripts, converts back to plain JSON, and the writers do not change. Du may read it later, only through the memory service door (Phases 3 and 4 need a founder ruling).

## Where the plan is up to

| Phase | State |
|---|---|
| 0, 0b, 0c (lab: spec, converters, journal, SQLite projections, query door, cold archive) | Built in the lab. Phase 0c passed the D-1023 conditions on measurement |
| Converter fixes 1 to 3 | Built in the lab after founder approval, validated on a full DB copy |
| Five spec changes (D-1130) | Applied in the lab, 95/95 tests |
| Carriers for the stores the converter ignored (D-1145) | Built in the lab 2026-11-30 and validated (new, see below) |
| Held-out retrieval tests | Run twice on the fixed conversion; both null (new) |
| 1 (scheduled converter) | Design only (plan section 6c); nothing wired |
| 2, 2b (brackets by script, concept footprints, role patterns, transfer as the judge) | Not started as far as the plan's state shows (inferred) |
| 3, 4 (first live reader in Du; any store becoming DuX1-first) | Need a founder ruling; nothing built |

The plan's own "next" line is out of date: it still says to re-run the retrieval test, which has now been done twice.

## New since GPT's validity review (F-6036)

GPT's review said the relational advantage was unproven rather than the layer useless, that text labels cannot show object or dream identity, that controls were unreliable, and that edge coverage was very sparse. What happened next:

**1. The converter gaps GPT pointed at were real, and are fixed in the lab.**
- Before: `memory_edges` only (27,221 of 29,303 convert); 0 of 42,685 `memory_links`; 0 of 1,165 `dream_log` rows; 41,129 fragments had relations only in `memory_links`.
- Fixes, founder-approved: `memory_links` as its own relation family (D-1126); `part_of` backfill for 710 prefix-identified dream scenes plus minted ids for 282 older ones (D-1127); all 1,165 `dream_log` rows converted, 304 ids minted from timestamps (D-1128). Full-copy run: validator 0 errors, round trip 0 mismatches; dream scenes with `part_of` 2,982 of 2,982.
- The `part_of` prefix rule agreed with all 1,990 existing edges (0 conflicts).
- Still parked: edges for ordinary thoughts (D-1129, idea I-0218, no writer exists for about 75% of fragments) and correspondence exchange ids (D-1134, asked later; nothing in the source carries one).

**2. More stores the converter ignored were found and are now carried (D-1145).**
- `fragment_context` (141,646 rows) as a 1:1 CONTEXT block plus an exact `at_moment` relation from `moment_ts` and `own_moment_ts` only (45,154 keys, to 16,222 moments).
- Relations derived from `chapter_id` (84,221), `derived_from` (82,804) and `encounter_id` (68,476).
- `memory_edge_flags` (2,280) as an edge attribute.
- `co_recall_ledger` (197,585 rows) as SERVING event blocks with 356,888 SERVED_IN relations, shadow rows kept and marked, no pair edges.
- Every carried count equals its source count. Validator 0 errors, round trip 0 mismatches. Fragments with any relation went from 24.45% to 76.89%.
- Left out by ruling: `identity_estate.json` (until an identity-geometry test exists), use and instrument logs, world context, pool-change logs.

**3. Five spec changes applied (from GPT's and the format comparison's points).** fsync order (segment, closing checkpoint, directory); header `format_version` plus a `requires` list; EMBEDDING records with array files and headers; RFC 8785 canonical checksum for new volumes (old volumes keep their rule); field ids in the schema volume, never reused. The history test (D-1133) now runs a real two-run fixture.

**4. Tiering conditions (D-1023) measured, Du down, copies only.**
- Hot file shrinks by 438 MB (28.6%) when 89,010 cold rows leave; the cold volume is 478 MB, so disk grows by about 40 MB.
- Restore from the volume alone: 22.7 s (deleted variant), 28.6 s (blanked variant), table hash identical.
- 12 hard kills of a real writer tore 0 records; a simulated tear was caught and repaired.
- Not tested: OS crash and power loss.
- Found: the memory table's triggers wrote 178,020 rows to `memory_pool_changes` for a delete plus restore, so the tier move needs a guard (D-1132, J-5203).
- Array scan p99 was 4.8 ms warm and 48 ms from a fresh process, against the 250 ms recall budget (Phase 0c, caveats: warm cache, random query vectors).

**5. Moments.**
- Only 19.6% of moments (16,222 of 82,630) have an exact key. `moment_ts` and `own_moment_ts` are both exact and unique, with no collisions at the 0.1 s rounding, but `moment_ts` adds only 15 moments beyond `own_moment_ts`. `moment_ts` is the moment the fragment was stored during, not the thought's own moment (inferred reading).
- A prefix join (J-5203 rule) reaches 94.0% on a frozen held-out sample, with 0 disagreements with `own_moment_ts`, but it cannot make the stored embedding redundant (true-prefix pairs 0 of 5,913 bit-identical, cosine median 0.97).
- Ruled: the moments fold waits for a real key (D-1137); validation only, no backfill (D-1131).
- **A discrepancy you should know about:** Phase 0c (F-6021) said `own_moment_ts` matches the same thought in only 32% of pairs, so the fold must join on text. The J-5209 agent's text test finds 100%. Its guess is that 32% counted bit-identical embeddings. Not checked. It matters for how D-1022's fold is specified.

**6. Retrieval tests, twice, on the fixed conversion. Both null.**
- **J-5209** (the original 54 frozen questions): a time window alone matches or beats the relational route. `memory_links` on or off changes nothing, but none of the 37 fragment questions has a link or a chapter, so it could not test them. CONTEXT adds +0.03 in dream sources only. SERVING lifts class ii R@10 from 0.39 to 0.70, which is answer leakage: 275 of 275 dream-family question-answer pairs are co-served in `source=dream` ledger rows, against 0 of 151 random pairs. Without those rows the gain is +0.04, and the difference from the time control is +0.020 [-0.030, +0.060]. The harness reproduced J-5178's original numbers exactly.
- **J-5211** (a new frozen set of 202 questions, truth not any edge family under test, pre-registered, leakage-checked before any method ran): 18 of 26 strata testable; six failed leakage and were dropped; four passed. In those four the relation adds nothing or hurts (KP|DF -0.25 [-0.50, -0.056]). The time control scores 0.92 to 1.00 on kept-from and dream-pair questions. Two near-positives are outside the rule and exploratory only. Cells are capped at 12 questions, so a small effect could be hidden.
- Reading: the earlier "relational routes help on hypothesis to observation" signal is the time window, and the one large new gain is leakage. This does not show the relations are useless; it shows these tests cannot find a gain.

**7. Link replay in live recall (J-5200).** Adding `memory_links` as a second adjacency to the live M2 recall raises reach but the added memories score below the pre-registered bar. The replay is approximate: the shadow log has no seed ids. A proposal to log them was ruled yes, fields only (D-1146); build job J-5210 is queued.

## What the evidence now says about the plan

- The format claims are independent of retrieval gains: round trip, validator, undo points, checksums, cold archive size and restore, recall latency. These are measured and pass, with the crash caveat above.
- The relational-retrieval case for DuX1 is not supported by either test. The honest state is "unproven, and our best tests are dominated by a time window and by leakage."
- The data side is now much closer to complete: 76.89% of fragments carry at least one relation, up from 24.45%. The remaining 23% have no writer that ever linked them.

## Open for the founder (decisions)

D-1138 a tighter two-way moment key written by Du from now on (the only way to get exact keys for future history; today the moment row has no id and no fragment id). D-1139 whether the older ~66k moments become a labelled candidate layer. D-1140 whether `moments.jsonl` stays a permanent separate store. D-1141 what the loader does with a refused volume (skip and list, or refuse the whole folder). D-1142 retrofit field ids on the 70+ existing payload types. D-1143 recall as a Door question. D-1144 refuse integers above 2^53 in new volumes (follows from RFC 8785).

Open jobs: J-5219 (scale the question set to about 60 per testable cell, not yet run), J-5210 (shadow-logging build), J-5212 (mark dream SERVING rows as copies, add carrier tests to the suite), J-5206 (validator ignores quarantined sequence ranges), J-5203 (pool-trigger guard, waits on a move script), J-5204 (moment key plan, waits on D-1138), J-5207 (embedding cache vs DB mismatch on 38,265 vectors).

## Questions for GPT

1. **Is the retrieval case still worth testing?** Two pre-registered nulls, both dominated by a time window. Should the plan's justification rest on the measured format claims only, with relational retrieval kept as a later experiment? What would a fair relational test have to look like when time proximity explains most of the truth?
2. **A truth source independent of embeddings.** The ledger and the edges are both embedding-selected, so any truth correlated with embeddings inflates the embedding and relational arms. What truth is independent and available at about 60 per cell?
3. **SERVING visibility.** The ledger is a usage log of what recall served, and part of it copies the answer (dream rows). Is lab-only visibility right, or should it not be a Du-visible relation at all?
4. **Moment key (D-1138).** Is a two-way key written at moment creation worth a change inside Du, given that only history from then on benefits and retrieval gains are unproven?
5. **D-1141, D-1142, D-1144.** Any engineering view on refuse-whole-folder versus skip-and-list, on retrofitting field ids, and on the 2^53 refusal?
6. **Tier move guard.** The memory table's triggers turned a delete plus restore into 178,020 `memory_pool_changes` rows. Better to disable and restore the triggers inside the move, or to change what they record?

## Pointers

Plan: `docs/staged/jsondu.md`; history: `docs/plan_history/jsondu.md`. Reports: `docs/lab/dux1_conversion_completeness_REPORT.md`, `dux1_converter_fixes_REPORT.md`, `dux1_moments_join_validation_REPORT.md`, `dux1_merged_retest_REPORT.md`, `dux1_new_questions_REPORT.md`, `J-5200_memory_links_replay_REPORT.md`, `J-5201_nondb_relational_stores_REPORT.md`, `dux1_phase0c_REPORT.md`, `dux1_J-5178_REPORT.md`, `dux1_J-5183_REPORT.md`. Findings: F-6021, F-6025, F-6036 to F-6040, F-6045, F-6047, F-6052, F-6053, F-6058, F-6064 to F-6067, F-6075 to F-6077, F-6059 to F-6063. Decisions: D-1022 to D-1027, D-1115 to D-1146.
