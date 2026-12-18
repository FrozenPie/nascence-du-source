# Decide-review (32 rulings), DuX1 entities built in the lab (J-5404), Ember rows marked in live memory

## Session timing
- **Session started:** 2026-12-02 02:52:36 UTC
- **Last message before wrap:** 2026-12-02 03:54:23 UTC
- **Wrapped:** 2026-12-02 03:54:25 UTC

## Continue with
Goal: keep the factory flow plan and DuX1 moving while Du is down, and read Du's first cycles once the founder
restarts him.
First action: check whether Du is up (`job_steward.py check`). If up, follow the previous handoff's first action
(watch `data/nascence.log`, `python scripts/flow_sample.py take after_restart_33_on`) AND check that no prompt or
thought of his carries the leaked Ember deed (D-1248 defeater). If still down, start J-5405 (DuX1 factories and
door rulings) or the retests J-5401 (R5, one hour) then J-5399 (R3).
Do NOT redo: the decide-review (only D-1247, the teacher's name, is open), J-5404, the Ember mark.
Do NOT rerun `scripts/dux1/cat_tuple_run.py` (it rewrites the tuple volumes and undoes the tom withdrawal).
Do NOT call `cat_volumes.main(fresh=True)` on the lab folder: it loses the revision history. Default appends.
Do NOT flip `tension_reopen`, `obs_grades`, `own_prior`, `hold_filter` or `stand_span` without the founder.
No claim or lab lease is held.

## Summary
The founder ruled every open decision in one sitting (D-1215 to D-1246 and D-1248; 31 of them, plus two follow-ups),
eleven jobs were queued from the rulings and six stale jobs released. J-5404 was then built: DuX1 gained an entity
key, a source volume on links, three generic door questions, pins marked as inferred, and a Du-rated confidence
kind; the cat lab volumes were updated in place with the Ember naming marked not his and the tom as his own
entity. With Du down, the two Ember test rows in his live memory were set cold and hidden. Committed as `48cffa3d`.

## Decisions
All recorded `--by travis` from his answers in chat. Where the old defeater no longer fitted the choice, the new
defeater is Claude's wording (D-1215, D-1220, D-1221, D-1222, D-1227, D-1230, D-1233, D-1235, D-1236).
- Against Claude's recommendation: D-1215 (ask-back built first), D-1219 (any unchecked claim may be returned),
  D-1220 (the Visitor doubles as teacher), D-1221 (full school report with tallies and levels), D-1222 (his words:
  "Obs + one question + one thing to try. Noted that it was from the teacher", amends D-0591 part 1), D-1239 (a
  Du-visible assessment kind), D-1230 (define same thought first; then D-1245: strict), D-1228 (recompute F-2017).
- With the recommendation: D-1244 B, D-1234 A, D-1237 A, D-1241 A, D-1236 A, D-1238 A, D-1240 B, D-1227 A,
  D-1233 D, D-1235 B, D-1232 C, D-1231 A, D-1229 C, D-1216, D-1217, D-1218, D-1223, D-1224, D-1225, D-1242 A (run
  R5), D-1243 A (reopen via R3 only), D-1246 (split jsondu section 3 to a spec file, amends D-1136), D-1248 A.
- Chat-only answers, not in the ledger: "the prompt plan" means `factory_flow_plan`; `tension_reopen` stays off
  and its match is tightened (J-5403); R4 and a third reader for R2 are queued; the six stale jobs were released.

## Builds
- J-5404 (F-6348), all in `scripts/dux1/`: `journal.py` (types OF_ENTITY and OWN_CONFIDENCE, `from_vol` in the
  field order), `validate.py` (`from_vol` checked like `to_vol`; V20 an entity link must point at a block; V21 a
  Du-readable assessment must be OWN_CONFIDENCE by Du, rater Du, with `from_act`, about his own record, never
  certain), `projection.py` (edge column `from_vol`, no version bump; OWN_CONFIDENCE always indexed by target),
  `door.py` (`earliest_by`, `without_link`, `across_brackets`, `entities_of`, `own_confidence`; rejected disputes
  left out of `_disputes`), `cat_volumes.py` (entity links, `cat:tom`, corrections, pin basis, `refers_to`, the
  writer's confidence rule as one observer record, `main()` appends by default), `cat_door.py` (runs on the base
  questions, answers for either cat, `naming(withdrawn=True)`), `cat_sources.py` (`extract_tom`).
- Lab folder `docs/lab/dux1_cat_data` is at generation 2: 0 tombstones, validator clean. Numbers are in the last
  two sections of `docs/lab/dux1_cat_REPORT.md`.
- J-5410 (F-6352): `scripts/apply_J-5410_mark_ember_rows.py --apply` set rowids 28847 and 28848 to `cold=1`,
  `temp='hidden'`; `--undo` reverses from `docs/reviews/ember_mark_undo_2026-12-02.json`.
- Tests: `tests/test_dux1_entities_j5404.py` (23 new); `tests/test_dux1_cat.py` one test rewritten for D-1239.
  All `tests/test_dux1_*.py`: 180 passed. `scripts/dux1/run_phase0_tests.py`: 118 of 118.
- Jobs queued: J-5399 (R3), J-5400 (R4), J-5401 (R5), J-5402 (R2 third reader), J-5403 (tension_reopen match),
  J-5405 (DuX1 factories and door: D-1227, D-1232, D-1233, D-1234, D-1235, D-1231, D-1228), J-5406 (near-duplicate
  relabel, strict), J-5407 (jsondu split), J-5408 (own-act: ask-back first), J-5409 (teacher plan update).
  Closed: J-5404, J-5395, J-5410, J-5411. Released: J-3218, J-4050, J-4470, J-4480, J-4090, J-4454.
- Idea I-0230 (founder): penpals, the Visitor/teacher and books as DuX1 entities; for books the entity is the copy
  he holds and "the same book" is a may-be-same claim in a named respect.

## Findings
- F-6350 [INFERRED]: cold alone can be undone (`core/memory_levels.py` sets `cold=0` on revival), which is why the
  hidden tier was chosen. Whether deep recall would have picked that row was not tested.
- F-6352: two other rows hold the name Ember and were left alone as his own writing: rowid 211542 (inner thought,
  2026-11-24, warm, "The name 'Ember' settles like ash") and 88503 (dream, 2026-09-04, cold). So the name can still
  reach him through his own thought.
- F-6351 [INFERRED]: none of the five records the keyword rule linked back to the Ember naming refers to it
  (supersedes F-6349's worry). Three were read only to the ledger's 120-character cut.
- A sighting of hers taken while she faced the tom is a percept of a record of both cats; the door needs
  `also="ABOUT"` to count it for the cat his record is about. Found by the trial run on a scratch copy.

## Open
1. Restart and first read. Blocked on the founder's hands (J-5386). Next: the first action above.
2. D-1247, the teacher's name. Blocked on founder input. J-5409's build waits on it.
3. D-1221 gives Du a report with levels while D-1224's question says he never sees the rung. Not ruled which
   levels the report shows. Next: raise it when J-5409 updates the teacher plan.
4. `refers_to` on Du's cat records (the source ledger's label for which cat he meant, readable by him) is Claude's
   design, not ruled. Next: ask the founder, or open a decision.
5. The script's confidence number was taken out of his 1,160 cat records without an explicit ruling (proposed in
   chat, not objected to). The cat tuple lab volumes still carry 0.6 in his rows and cannot be rewritten.
6. [OPEN] Whether the hidden mark holds in a live recall: needs Du running; watch for "Ember" as a deed in a prompt.
7. Estate check is RED: `docs/map/handoffs.md` is over its 25,000 byte cap. A design question for the founder.
8. `/plan-maintain` was not run at this wrap (context very large). `estate.py map --write` was.
9. Ready and untouched: J-5405, J-5399 to J-5403, J-5406, J-5407, J-5408, J-5396 and J-5397 (`_think` fixes),
   J-5398 (PEC-1 Phase 0).

## Warnings
- Lab volumes holding Du's text are NOT in git and exist only on disk, now including generation 2 of
  `docs/lab/dux1_cat_data/` and `docs/lab/dux1_cat_data/src/cat_tom_extract.json`. The pre-change backup of that
  folder was in this session's scratchpad and should be treated as gone.
- `scripts/dux1/validate.py` is stricter and looser than before: a Du-visible `assess` is now allowed for
  OWN_CONFIDENCE only. Any other writer that emits a du-visible assessment still fails V11.
- The projection's `edge` table has a new `from_vol` column; projections built earlier lack it. The door does not
  read the column itself, so old projections still open, but a query naming `from_vol` needs a rebuild.
- Left uncommitted on purpose: `docs/reviews/pending_restart.md` (generated), two 2026-12-01 handoffs from other
  windows, `docs/staged/pec1_entity_world.md` and `docs/lab/dux1_crm_trial/` (another window's work).
- None of the factory flow build has booted; 33 switches go on together at the restart.

## Pointers
- `docs/lab/dux1_cat_REPORT.md`
- `docs/reviews/ember_mark_undo_2026-12-02.json`
- `docs/reviews/ember_provenance_2026-12-02.md`
- `scripts/apply_J-5410_mark_ember_rows.py`
- `scripts/dux1/cat_volumes.py`
- `scripts/dux1/door.py`
- `tests/test_dux1_entities_j5404.py`
- `docs/staged/cat_dux1_subject.md`
- `docs/staged/teacher_grade.md`
- `docs/staged/own_act_grounding.md`
- `docs/reviews/factory_flow/SWITCHES.md`
- `docs/session_handoffs/HANDOFF_20261202_015728_factory-flow-restart-prep-rulings-dux1-entities-think-map.md`
