# Uncommitted work against today's three commits (2026-12-02, about 11:35 NZDT)

Read-only review (`git status`, `git show --name-only`, `git diff --stat`). Nothing was staged or committed.

## What the three commits touched

- **84541e3f** (09:50): `docs/reviews/founder_waiting_sheet_2026-11-28.md` only.
- **75eeb15a** (09:51): `docs/estate_cards.jsonl`, the eight `docs/map/*.md` files, one handoff
  (`HANDOFF_20261201_205023_...`).
- **0a798aa0** (09:53): nine files under `docs/lab/jobrun_wave3_leftovers_2026-11-29/`, the eight `docs/map/*.md`
  files again, one handoff (`HANDOFF_20261201_205149_...`).

None touched code, tests, `scripts/`, plan docs or any ledger other than `estate_cards.jsonl`.

## Working tree now: 61 modified, 59 untracked entries, 0 deleted, 0 staged

| Area | Modified | New |
|---|---|---|
| core | 18 files, small edits (2 to 18 lines each) | `cycle_shape.py`, `pursuit_originals.py`, `tension_reopen.py` |
| nodes | `inner_monologue_node.py` (3 lines), `subconscious_node.py`, `idle_thought/attempt_letter_context.py`, `idle_thought/seed_part_deep_memory.py` | none |
| scripts | `curiosity_flow_replay.py`, `estate_ask_judge.py`, `source_monitoring_audit.py`, `t5_reentry_check.py` | `flow_sample.py`, `lab_geometry_r2_sample.py`, `measure_dux1_source_change_rate.py`, `measure_tension_reopen_first_scan.py`, `measure_think_hazards.py` |
| scripts/dux1 | `door.py` (+239), `door_streams.py`, `journal.py`, `native_streams.py`, `projection.py`, `validate.py` (+120) | 15 files: alias (3), cat (3), cat tuple (4), neardup (3), `named_stations.py`, `phase0b_batch1.py` |
| tests | `test_dux1_streams.py`, `test_flow_2A.py`, `test_flow_2C.py`, `test_flow_W3.py`, `test_flow_wave0.py` | 12 files: 8 `test_dux1_*`, `test_cycle_shape.py`, `test_own_origins_readers.py`, `test_pursuit_originals.py`, `test_tension_reopen.py` |
| docs/reviews | `factory_flow/SWITCHES.md` (+88), `pending_restart.md` (274 lines rewritten) | `dux1_multidimensional_math`, `old_geometry_revisit`, `think_block_map` plus two `.tsv`, `lab_data_inventory`, this file, `factory_flow/JUDGE_EXCEPTIONS.md`, `factory_flow/REVIEW_BUNDLE_2026-12-02.md` |
| docs/lab | `dux1_streams_REPORT.md`, five files in `dux1_streams_data/` | four reports and four data folders (alias, cat, cat tuple, neardup), `geometry_retests_2026-12-02/`, `dux1_source_change_rate_2026-12-02.md`, `tension_reopen_first_scan_2026-12-02.md` |
| docs/staged | `jsondu.md` | `own_act_grounding.md`, `teacher_grade.md` |
| ledgers | `decisions`, `findings`, `ideas`, `job_queue`, `session_events`, `estate_cards`, `prompt_registry` (all `.jsonl`) | none |
| other | eight `docs/map/*.md` | two handoffs, see flags |

## Files in a commit and modified again

Nine, all from 75eeb15a and 0a798aa0: `docs/estate_cards.jsonl` (+6 lines) and the eight map files
`MAP.md`, `cold.md`, `handoffs.md`, `intentions.md`, `plans.md`, `reviews.md`, `triage.md`, `work.md` (30 lines in,
18 out in all). The working-tree change **is on top of the committed version**: `git diff` against HEAD shows only
small additions (new cards, regenerated counts), no reverted hunks, and nothing is staged. The map files are
generated, so the next `estate.py map --write` rewrites them again; commit them last.

## Flags

1. **No deletions and an empty index.** No `D ` status anywhere and `git diff --cached` is empty, so the stale-index
   trap (F-2570) has not fired.
2. **Two handoffs that are not from today's session:** `docs/session_handoffs/HANDOFF_20261201_033031_ssd-grep-orphans.md`
   and `HANDOFF_20261201_033159_udms-question-sensibleness-gate-check-pool.md`. Written by other windows on 12-01,
   never committed. The 09:51 and 09:53 commits took their own handoffs and left these.
3. **Core and nodes edits are not DuX1 lab work.** 18 `core/` files, four `nodes/` files, three new core modules and
   the `test_flow_*` changes look like follow-on to the factory flow build (1bbffb52) and the own-origins, tension
   reopen and cycle shape work. They were not made by this records task. Whoever owns them should confirm before a
   commit. `nodes/inner_monologue_node.py` changed by 3 lines, so `scripts/function_size_ratchet.py check` should
   be run before it is committed.
4. **`docs/reviews/pending_restart.md`** is a full regeneration (274 lines). Commit it with the switches work, not
   with reviews.
5. **`docs/prompt_registry.jsonl`** changed (4 lines). Run `prompt_registry.py check` before committing code.
6. **Lab data.** About 64 MB of untracked lab folders, three of which hold Du's own text. See
   `lab_data_inventory_2026-12-02.md` before any `git add docs/lab`. Do not add those folders by directory.
7. **`docs/lab/dux1_cat_tuple_*`, `geometry_retests_2026-12-02/`, parts of `scripts/dux1/`** are still being
   written by other agents.

## Suggested split into commits (each staged by explicit path)

1. **Factory flow follow-on:** all `core/` and `nodes/` changes, `test_flow_*`, the four new core tests, the five
   non-dux1 `scripts/` changes, `SWITCHES.md`, `pending_restart.md`, the two new `factory_flow/` docs,
   `prompt_registry.jsonl`. After the ratchet, prompt registry and `cut_census.py --check` pass.
2. **DuX1 format library:** the six modified `scripts/dux1/*.py`, `phase0b_batch1.py`, `test_dux1_streams.py`,
   `test_dux1_gaps_j5385.py`, `test_dux1_batch1_j4733.py`, `dux1_streams_REPORT.md`, the streams volumes.
3. **DuX1 alias and stations:** the four alias and station scripts, their three tests, `dux1_alias_REPORT.md`,
   the small lists from `dux1_alias_data/`.
4. **DuX1 cat and near-duplicate labs:** scripts, tests, three reports; data per the inventory. After the other
   agents finish.
5. **Reviews and measures:** the think block map files, the geometry reviews and retest folder, the `measure_*`
   and sample scripts with their lab notes, the two inventories.
6. **Plans:** `docs/staged/jsondu.md`, `own_act_grounding.md`, `teacher_grade.md`.
7. **Ledgers, cards, map, handoffs (last):** the seven `.jsonl` files, `docs/map/*`, the two stray handoffs.
