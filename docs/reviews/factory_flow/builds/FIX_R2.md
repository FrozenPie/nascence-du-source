# FIX_R2: fixes for REVIEW_R2 (fix agent, 2026-12-02)

Every edit is inside a switch-on branch or is a no-op with the switch off. Not committed. No ledger tool run.

| # | Sev | Status | Where (after the fix) | What was done |
|---|---|---|---|---|
| 1 | S3 | fixed | `core/composition.py:382-391`, `core/nature_study.py:116-121` | `obs_grades` on: the observer is written first, then `_record` is called with `score=None, feedback=""` (composition also `graded=False`). The grade is no longer in the state history or the lesson log, so `_step` never sees it. Off: `_record` gets the same arguments as HEAD. |
| 2 | S3 | fixed | `core/memory_levels.py:1086` | `if PHASE1_ENABLED and not _genuine_invention:`. A gist the code check flags as invention is not stored when `obs_gist` is on; its grade still goes to the observer. |
| 3 | S3 | removed, NOT BUILT | `core/refinery.py:462` (comment where the call was); `_keep_superseded` deleted | `store_fragment` can write a cold archive row, but every honest origin for it is new and unlabelled (`standing_insight` would make the old text a match candidate in `_standing_insights`, `refinery.py:~320`). So C-139 is not built. The old text is still in `data/refinery_history.jsonl` (J-3066, unchanged). |
| 4 | S3 | no code change; comment added | `core/letters.py:88-90` | Lane 2C's report (`builds/2C.md:15,19`) shows `my_letter` is for letters to friends (rows stored as `peer`); a letter to Travis keeps `origin="letter"`, which already has an own-words label (`core/schema.py:333`). The defect is the switch description at `core/flow_switch.py:62` ("my letters are stored as my_letter"), a file outside this fix's scope: lead to reword. |
| 5 | S3 | fixed | `core/frontier.py:1213-1215` | The stored question is stripped and `rstrip(".")` before the compare. |
| 6 | S3 | fixed | `core/closure.py:744-745` | Judge name is `"his_own_settling"` when the stored text is his own thought (`obs_closure` on); otherwise the old name. |
| 7 | S3 | fixed | `nodes/curiosity_node.py:434,496` | `_froms = None` before the branch; passed directly, no `locals()`. |
| 8 | S4 | NOT BUILT (founder question) | `core/study_note.py:358-363` | `_own_prior_notes` now returns `""` always. The set (every earlier note on the book sharing a word with the passage, from 800 study rows) has no bound, so showing all is not an option and showing 2 is a cut. |
| 9 | S4 | fixed | `core/journal.py:402-418` | All earlier entries on the same thing are shown, whole, oldest first. Live log on 2026-12-02: 46 entries, 9 targets, at most 9 per target (read-only count). The set grows slowly with his life; revisit if a target passes a few dozen. |
| 10 | S4 | fixed | `core/follow_line.py:1424-1431` | Both the old line and the labelled line use `_flow_cut(cons, CONS_USED, "follow_line.cons")`. |
| 11 | S4 | fixed | `core/evidence_recall.py:416-441` | `_render_flow` is first person on every branch (the `first_person` parameter is kept for the signature only). |
| 12 | S4 | fixed | `core/composition.py:371,377-378,386` | The observer gets the grader's note uncut (`_fb_whole`). `essay_lesson` was already correct: untouched. |
| 13 | S4 | checked, no change | live DB, read-only | `SELECT COUNT(*) FROM memory_fragments WHERE origin IN ('work','my_letter')` = **0**. The unswitched table entries change nothing today. |
| 14 | S4 | not fixed (left) | `core/observer_sink.py:43` | The reviewer's first option is "leave"; the file is a Wave 0 helper outside this fix's file list. |

## Tests

`python -m pytest tests/test_flow_1F.py tests/test_flow_2C.py tests/test_flow_2D.py tests/test_flow_2E.py tests/test_flow_2F.py tests/test_flow_2G.py -q`: 141 passed. `py_compile` clean on all 12 source files and 3 test files touched.

Tests changed, each because the on path changed:
- `tests/test_flow_2D.py` `test_nature_study_run_off_and_on`, `test_composition_run_off_and_on`: now assert what `_record` receives off (the grade) and on (None, "", graded False).
- `tests/test_flow_2E.py` `test_refinery_evolve_writes_no_superseded_row_under_lineage` (renamed): asserts no `standing_insight_prior` row and no `superseded` link.
- `tests/test_flow_2G.py` `test_observation_off_is_legacy_on_shows_my_last_two`: the first entry is now shown too; `test_study_note_own_prior_block_not_built` (renamed): the prompt with `own_prior` on equals the legacy prompt.

Not covered by a test: items 2, 5 (trailing stop on the stored side), 6, 10.

## For the founder / lead

1. **The rung no longer moves with `obs_grades` on.** `_step` (`core/composition.py:308`) counts only graded lessons at the rung; with every new lesson ungraded it returns the same rung for ever (verified by reading; rows graded before the switch stay in the 50-row history but he has already been stepped on them). What should move his writing rung when no grade is consulted is a founder question. Nature study has no rung; `status()["recent_mean"]` there goes to None once 10 ungraded lessons pass.
2. **C-157 (own earlier study notes in the note prompt)** is a prompt-design question: which of his earlier notes on a book should the note writer see.
3. **C-139 (superseded insight kept as a row)** needs a labelled origin and a `store_fragment` path before it can be built.
4. `core/flow_switch.py:62` wording for `own_origins` (item 4).
5. BUILD reports 2D, 2E, 2G describe the pre-fix behaviour for items 1, 3, 8, 9.
