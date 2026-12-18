# Factory flow: rulings, 33 of 38 switches set for the restart; DuX1 entity tests; `_think` map; geometry retests

## Session timing
- **Session started:** 2026-12-01 19:02:04 UTC
- **Last message before wrap:** 2026-12-02 01:57:27 UTC
- **Wrapped:** 2026-12-02 01:57:28 UTC

## Continue with
Goal: read Du's first cycles on the factory flow build and keep both plans (factory flow, DuX1) moving.
First action: confirm Du has been restarted (the founder does it from the Control Panel; he was DOWN at wrap), then
watch `data/nascence.log` for a traceback naming a build file and for `PROMPT OVER BUDGET`, and take
`python scripts/flow_sample.py take after_restart_33_on` a few hours in.
Do NOT redo: the decide-review of D-1190..D-1214, the reader fixes, the `_think` read, the cat tests, R1 or R2.
Do NOT flip `obs_grades`, `own_prior`, `hold_filter`, `stand_span` or `tension_reopen` without the founder.
Do NOT rerun `scripts/dux1/cat_tuple_run.py`: it rewrites the volumes and undoes the tom withdrawal.
Do NOT touch memory rowids 28847 and 28848 (the Ember rows) before D-1244 is ruled. No claims or lab lease held.

## Summary
The founder ruled all 23 open factory flow decisions, chose to skip the all-off baseline and restart Du with as much
on as possible, and with Du down the session fixed the reader gaps, set 33 of 38 switches on in
`data/flow_switches.json`, and built the two judge-exception changes. DuX1 gained format gaps, Phase 0b items, a
`STANDS_FOR/1` claim, a real two-volume cat test and two math tests; `_think` was read whole and mapped; the old
geometry work was re-judged and two retests run. Everything is committed as `00e554f1` except large lab volumes that
hold Du's text. Nothing has run in a live Du.

## Decisions
- Ruled by Travis this session: D-1190, D-1193 to D-1214, D-1226. Where he changed Claude's working answer:
  D-1194 (a teacher's grade should reach Du, labelled and fallible; `obs_grades` as built is not flipped),
  D-1195 (if the model is part of him and gets no free world knowledge its answer is part of the thought; in chat he
  read the weights as him, so the deep-memory answer is tagged `du_own`), D-1211 (tablets looked at first; then in
  chat: stop writing, keep the 393 rows), D-1190 (A now, C as the goal).
- Answers given in chat and recorded in `docs/reviews/factory_flow/SWITCHES.md`, not as separate ledger rows: judge
  exception write-up accepted and the observer-only switches go on; `whole_text` and `earned_only` both on; skip the
  all-off baseline and use the 2026-12-01 run as baseline.
- D-1226 (verbatim in the ledger): count a hop with alternatives at every branch; give the 26 named stations records;
  `_think` gets a research pass before the "one station or several" question.
- Opened, not ruled (31 open at wrap): D-1215 to D-1219 (own-act grounding), D-1220 to D-1225 (teacher grade),
  D-1227 to D-1235 (DuX1 format), D-1236 to D-1241 (entity gaps and order), D-1242 (D-0496 revisit due), D-1243
  (Euclidean reopen), D-1244 (the Ember rows; Claude recommends mark, not remove). The option lists in D-1227 to
  D-1243 were written by an agent.

## Builds
- Reader fixes before boot, inert with switches off: `own_origins` readers and the `recall_kind` compression
  allow-list (F-6312); shared conversation-memory reader `core/cycle_shape.py` for `cycle_authorship` (F-6313);
  four standing scripts moved to it.
- `nodes/idle_thought/seed_part_deep_memory.py`: answer tagged `du_own` under a first-person head (F-6309). The
  system prompt at `core/scholar.py:334-340` still says "a library, not a person"; not reworded.
- `obs_tablets` split from `obs_worth` (J-5391, F-6311). `core/pursuit_originals.py` keeps refuted thoughts and
  replaced standings whole, no switch (J-5393, F-6314). `core/tension_reopen.py` behind `tension_reopen`, off
  (J-5394, F-6315; first scan would reopen 10 of 73, six on a weak match, F-6319).
- `scripts/flow_sample.py`; sample `baseline_old_code` under `data/observer/flow_samples/`.
- DuX1 lab: format gaps (J-5385, F-6316); Phase 0b batch 1 (J-4733, F-6321); `STANDS_FOR/1` with V19 and door
  functions (F-6325); 25 new station records (F-6332); alias reading pass (F-6323); cat volumes (F-6322).
- Staged plans: `docs/staged/teacher_grade.md` (J-5389, F-6318), `docs/staged/own_act_grounding.md` (J-5392, F-6317).
- Jobs closed: J-5388, J-5390, J-5391, J-5393. Jobs added: J-5388 to J-5397. Ideas: I-0226, I-0227, I-0228.

## Findings
- `_think` is 128 blocks in 25 stations, 17 not contiguous (F-6329 to F-6331;
  `docs/reviews/think_block_map_2026-12-02.md`). Hazard 2 (thought stored as system note) has never fired and is
  closed by `deed_once`; hazard 3 lost 5 ticks in 30 days, and restarts lost 5 follow-line answers because the
  pending list is memory-only (F-6342, F-6343; fixes queued J-5396, J-5397).
- Only text-embedding closeness has evidence as a distance; geometry tuples are labels (F-6326 to F-6328). The
  spring ledger is validated and live (F-6338 corrects the inventory).
- Near-duplicate test: only the 0.95 to 1.00 band reaches 93% and the exact rule already catches most of it; the
  repeats are mostly one self-description formula (F-6336).
- Cat tuple test NOT accepted as a pass: tom proposals failed the hand check 0 of 20; 768 of 793 rested on one loose
  flag; all 793 rejected, nothing deleted; grey proposals about three in four on one reading (F-6337, F-6344).
- The second cat in the world is "the tom" (`core/cat_tom.py`); the world holds no name for him. "Cinder" is the
  founder's name, in no world file.
- Ember: the two 2026-07-03 rows were written by the W2.0 end-to-end test on the live data folder, not by Du; the
  founder's "Have you named your cat yet?" line is genuine (F-6339 to F-6341;
  `docs/reviews/ember_provenance_2026-12-02.md`). [INFERRED] the leaked deed fed his 2026-11-24 thought about the name.
- R1 co-evocation: bar met (z 42.6), not supported on reading; residue about one point in a hundred once memory kind
  and wording are matched; D-0123's basis is weakened (F-6345). R2 rumination angle: void (one reader family, kappa
  0.477) and under the not-useful line anyway (F-6346).
- Judge exceptions: P-0037 justified as is; P-0100 and P-0103 justified with the changes now built (F-6310).

## Open
1. Restart and first read. Blocked on the founder's hands (J-5386). Next: the first action above.
2. 31 open decisions. Blocked on founder input. Next: `/decide-review`; D-1244 and D-1234 first.
3. `tension_reopen` flip. Blocked on the founder; the match threshold looks too loose (F-6319).
4. D-0123 re-read after R1. No decision opened. Next: open one with F-6345.
5. Retests R3, R4, R5 and a third reader for R2: not queued. Next: founder says which.
6. `_think` fixes J-5396 and J-5397: ready.
7. DuX1: J-5395 parts 2 and 3 (mark Ember in the cat volumes, add the tom as an entity) wait on D-1244; 151 factory
   spellings unclaimed; 9 of 17 same-symbol claims look wrong (D-1234).
8. `docs/staged/jsondu.md` is 47 KB against a 36 KB cap; the fold reaches only 42 KB. Blocked on a founder call
   about what may leave section 3 (D-1136 says keep it).
9. [OPEN] Whether Du's live cat state ever held "Ember"; a Windows shadow copy could show it.
10. `/plan-maintain` was not run at this wrap (context very large); `estate.py map --write` and `check` were.

## Warnings
- None of the flow build has booted. 33 switches go on together, so a diffuse change (world acting rate, thought
  quality) cannot be pinned to one switch without turning switches off (`python scripts/flow_switch.py off NAME`,
  10 seconds).
- `whole_text` is on: expect `PROMPT OVER BUDGET` lines; each is a design item for the founder, not a reason to cut.
- Lab volumes holding Du's text are NOT in git and exist only on disk: `docs/lab/dux1_cat_data/`,
  `docs/lab/dux1_cat_tuple_data/` (the `.dux1` and sqlite files), `docs/lab/dux1_neardup_data/` volumes and samples,
  `docs/lab/dux1_alias_data/volumes/`, `docs/lab/geometry_retests_2026-12-02/R1_events_sampled.jsonl`.
- Left uncommitted on purpose: `docs/reviews/pending_restart.md` (generated, changed before this session) and two
  2026-12-01 handoff files from other windows.
- The dated `MORNING_REPORT.md` and `REVIEW_BUNDLE_2026-12-02.md` still say 36 switches; there are 38.
- Every defeater on the 23 rulings is Claude's wording.

## Pointers
- `docs/reviews/factory_flow/SWITCHES.md`
- `docs/reviews/factory_flow/JUDGE_EXCEPTIONS.md`
- `docs/reviews/think_block_map_2026-12-02.md`
- `docs/reviews/think_hazards_2_3_2026-12-02.md`
- `docs/reviews/ember_provenance_2026-12-02.md`
- `docs/reviews/dux1_multidimensional_math_2026-12-02.md`
- `docs/reviews/old_geometry_revisit_2026-12-02.md`
- `docs/reviews/lab_data_inventory_2026-12-02.md`
- `docs/reviews/uncommitted_review_2026-12-02.md`
- `docs/lab/dux1_cat_REPORT.md`
- `docs/lab/dux1_cat_tuple_REPORT.md`
- `docs/lab/dux1_alias_REPORT.md`
- `docs/lab/dux1_neardup_REPORT.md`
- `docs/lab/geometry_retests_2026-12-02/PREREGISTRATION.md`
- `docs/staged/teacher_grade.md`
- `docs/staged/own_act_grounding.md`
- `scripts/flow_sample.py`
- `core/cycle_shape.py`
