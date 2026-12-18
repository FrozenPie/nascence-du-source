# DuX1: conversion completeness report, converter fixes 1-3, five spec changes, moments join validation

## Session timing
- **Session started:** 2026-11-30 04:18:00 UTC
- **Last message before wrap:** 2026-11-30 05:16:16 UTC
- **Wrapped:** 2026-11-30 05:16:17 UTC

## Continue with
Goal: re-run the held-out relational-retrieval test on the fixed DuX1 conversion, after the founder rules the open decisions D-1138..D-1144 (use `/decide-review`). First action: `python C:/Users/USER/.claude/skills/decide/decide.py list --open` and check D-1138..D-1144; then run the retest with Du stopped (the first run of J-5178 is the template: `scripts/dux1/j5178_run.py`, frozen questions in `docs/lab/J-5178_data`, fixed conversion by `scripts/dux1/j5199_full.py`). Do NOT re-run J-5197 or rebuild the fixes (done, committed b60a5fb9), do NOT fold moments, do NOT treat any Claude label as the founder's, and use the ruling numbers in this handoff (an earlier mix-up of D-1133 and D-1134 is corrected below). Another window is working on adjacent DuX1 material (J-5200, J-5201, `dux1_retrospective_audit_REPORT.md`); do not touch its files.

## Summary
J-5197 (conversion completeness report) ran with Du down and became the base for three founder-approved converter fixes, built in the lab and checked on a full DB copy (0 validator errors, 0 round-trip mismatches). The same window measured the D-1023 tiering conditions, applied the five J-5179 spec changes (95 of 95 tests), validated the moments prefix join, and trimmed the plan under its size cap. Everything is committed (b60a5fb9); seven founder questions are logged as open decisions D-1138..D-1144.

## Decisions
Founder rulings this session (all by chat answers, recorded by travis): D-1126 memory_links as its own relation family; D-1127 part_of backfill of 710 prefix scenes plus minted ids for 282 unprefixed; D-1128 convert all 1,165 dream_log rows (304 ids minted from ts); D-1129 fix 4 (ordinary-thought edges) parked as a separate plan, idea I-0218; D-1130 apply all five J-5179 spec changes; D-1131 moments join validation only (no backup tail, no backfill); D-1132 the tier move must not fire the memory_pool_changes triggers; **D-1133 restore the full history.record_moved_between_volumes test**; **D-1134 fix 5 (correspondence exchange ids) asked later**; D-1135 keep docs/lab/jsondu_phase0 until after the retest; D-1136 trim the plan doc; D-1137 the moments fold waits for a real key. Opened, NOT ruled: D-1138 tighter two-way moment key on Du's side (mid + fid), D-1139 older ~66k moments standalone or labelled candidate layer, D-1140 moments.jsonl stays a permanent separate store, D-1141 refused-volume semantics (skip and list vs refuse whole folder), D-1142 retrofit field ids on the 70+ existing types, D-1143 recall as a Door question, D-1144 big-integer refusal above 2^53.

## Builds
- J-5197 closed, F-6045: `docs/lab/dux1_conversion_completeness_REPORT.md`, `docs/lab/J-5197_data/report.json`, scripts `scripts/dux1/j5197_*.py`.
- J-5202 closed, F-6052: `scripts/dux1/convert_fixes.py` (new, additive), `convert.py` (`memory_records(..., skip_stub_ids)`), tests `tests/test_fixes.py`, full-scale `scripts/dux1/j5199_full.py`, report `docs/lab/dux1_converter_fixes_REPORT.md`.
- F-6047 (D-1023 conditions, `scripts/dux1/j5198_hot_shrink.py`, `j5198_crash.py`): hot file shrinks 438 MB (28.6%) when 89,010 cold rows leave; cold volume 478 MB, so disk +40 MB; restore from the volume alone 22.7 s (deleted variant) and 28.6 s (blanked variant), table hash identical; 12 hard kills of a real writer tore 0 records, a simulated tear was caught and repaired; OS crash/power loss NOT tested; delete plus restore added 178,020 rows to memory_pool_changes through the triggers.
- F-6058 (subagent, verified by me: 95/95 tests): fsync order segment, checkpoint, directory; header `format_version` plus `requires` (rule V14); `EMBEDDING/1` records with `.dux1arr` array files (V15, `scripts/dux1/embedding.py`); RFC 8785 canonical checksum for new volumes (old volumes keep rule py1); field ids on payload types (V16, `fieldids.py`); the D-1133 test now runs a real two-run fixture.
- F-6053 (subagent): `docs/lab/dux1_moments_join_validation_REPORT.md`, scripts `scripts/dux1/j5203_*.py`, data `docs/lab/J-5203_data/`. NOTE: the folder and scripts carry "J-5203" but the real J-5203 is the pool-trigger guard job.
- Plan trim (subagent): `docs/staged/jsondu.md` 53,358 to 36,144 bytes; moved text is in `docs/plan_history/jsondu.md`; lint clean except `NEXT_FOUNDER_QUESTION_NO_OPEN_DECISION` (now has open decisions, should clear).
- Jobs: J-5203 (pool-trigger guard, needs_input), J-5204 (moment key plan, corrected note appended), J-5206 (validator ignores quarantined seq ranges, ready), idea I-0218 (edge writer for ordinary thoughts).

## Fixes
`scripts/dux1/convert.py` (skip_stub_ids), `journal.py`, `validate.py`, `door.py`, `tests/test_phase0b.py`, `run_phase0_tests.py` (tests added), `docs/lab/dux1_phase0/SPEC.md`.

## Findings
- Converter before the fixes: memory_edges only (27,221 of 29,303 convert; 2,082 transformed_into dropped for a non-fragment destination), 0 of 42,685 memory_links, 0 of 1,165 dream_log rows. 41,129 fragments had relations only in memory_links. The two stores differ in meaning: links have no provenance or kind, direction is distilled_from parent = gist (newer), duplicate_of parent = earlier copy (all 6,095 pairs share content_hash), relates_to parent newer; only 50 fragment pairs appear in both stores. `content_hash` is not an identity (13,050 hashes cover 35,499 fragments).
- part_of prefix rule agreed with all 1,990 existing edges (0 conflicts), (dream, scene) unique, all dream ids in dream_log; 710 scenes (180 dreams) exact; 282 oldest scenes match one dream_log row by exact text but those rows have no dream_id, so ids were minted (D-1127).
- After the fixes (full copy): dream scenes with part_of 2,982 of 2,982; fragments with any relation 3.5% to 24.45%; 75.5% (151,633) still have none because no writer links ordinary thoughts (D-1129 parks it).
- Moments: prefix join 94.0% on a frozen held-out sample (10,000 of 82,630), 94.15% over all, 0 disagreements with `own_moment_ts`, but that key exists only for the newest 16,207 moments; equal-text pairs bit-identical in embeddings, true-prefix pairs 0 of 5,913 (cosine median 0.97), so the join cannot make `emb` redundant there; 21% of the oldest-quintile moments have no match, unexplained.
- A real key already half exists: `own_moment_ts` is stamped on new inner-thought fragments since 2026-11-06 (J-3479, `core/memory/store.py:378`, `nodes/inner_monologue_node.py:6539`). The weak spot: `core/moment.py:126` rounds the moment ts to 0.1 s, the moments row has no id and no fragment id. History before 11-06 can never be stamped at write time; any older key is inference. Options discussed: going forward only; a two-way key (mid + fid) written by Du at next restart; a labelled candidate layer in DuX1 only.
- Subagent flagged: the validator ignores quarantine ranges (J-5206).

## Open
1. Founder rules D-1138..D-1144 via `/decide-review`. Blocked on: founder input. Next: run it (check each id with `show` first, not memory).
2. Held-out retrieval retest on the fixed conversion (`j5199_full.py` output folder is in the scratchpad and will not survive; rebuild it). Blocked on: Du stopped for a clean timing read, and ideally D-1138/D-1139 for how moments are treated. Next: rerun `j5178_run.py` style over the fixed volumes, with the same frozen questions.
3. J-5206 validator quarantine fix: ready; next action `job_queue.py next`.
4. J-5203 pool-trigger guard: waits for a move script (needs_input).
5. J-5204 moment key plan: waits on D-1138.
6. Fix 5 (D-1134, ask later) and fix 4 (I-0218) are parked, not forgotten.
7. Old lab dir `docs/lab/jsondu_phase0` (76 MB) stays until after the retest (D-1135); then ask again.
8. Untracked leftovers from the earlier session not committed here: `docs/session_handoffs/HANDOFF_20261130_041400_dux1-rename-phase0c-validity-jobs.md`, and the other window's J-5200, J-5201 and retrospective audit files.

## Warnings
- Commit b60a5fb9 included docs/decisions.jsonl, findings.jsonl, job_queue.jsonl and docs/map (so it carries the other window's rows too). Nothing from the other window's lab files was committed.
- The shared tree has other sessions' uncommitted work; never run git stash/reset/checkout --/restore. Commit explicit paths.
- Du was stopped for all measurements; the live files' sha256 (nascence.db, wal, shm, moments.jsonl, world_substrate.json, dream_log.jsonl) were identical before and after each run (guards in `docs/lab/J-5197_data/`).
- The derived fix records (992 part_of, 304 minted dream ids) are lab candidates (status candidate, visibility lab); they are not Du-visible and need a later ruling to become so.
- The subagent reports (F-6053, F-6058) are model output that I re-checked only partly: the suite (95/95) and the lab volumes untouched I verified myself; the join numbers I did not recompute.

## Pointers
- `docs/lab/dux1_conversion_completeness_REPORT.md`
- `docs/lab/dux1_converter_fixes_REPORT.md`
- `docs/lab/dux1_moments_join_validation_REPORT.md`
- `docs/lab/J-5197_data/j5199_full_result.json`
- `docs/lab/dux1_phase0/SPEC.md`
- `docs/plan_history/jsondu.md`
- `scripts/dux1/convert_fixes.py`
- `scripts/dux1/j5199_full.py`
