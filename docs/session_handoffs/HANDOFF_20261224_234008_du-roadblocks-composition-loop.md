# Du's recurring roadblocks, and the composition learning loop instrument

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-24 23:40:08 UTC

## Continue with
Goal: prove one closed loop on music composition (`docs/staged/composition_learning_loop.md`, pass marks ruled in D-1632).
First action: ask Travis whether to build section 4 item 4 (meter and unit in the brief builder) with the lab runner.
Do not redo the roadblock research (`docs/reviews/du_roadblocks_research_2026-12-25.md`) or the grader fix (commit 94c73aed).

## Summary
Travis asked where Du keeps hitting the same walls and what is too immature for him to count as exceptionally cognisant;
the report is written. Travis then chose to close one loop: a composition lab plan was staged, its marks ruled, first-try
logging and the grader fix built, and the whole working tree committed.

## Decisions
- D-1632 (Travis): the composition lab pass marks accepted. The defeater wording is Claude's: revisit if repeating an
  unchanged arm moves faulty-bar share by 10 points or more, or fewer than 10 first tries fail.

## Builds
- `docs/reviews/du_roadblocks_research_2026-12-25.md`; F-7704; T-0268.
- `docs/staged/composition_learning_loop.md`.
- `core/music_drill.py`: grader 2 (`GRADER_VERSION = 2`), `try_record`, `save_composition(..., tries)`.
- `nodes/inner_monologue_node.py`: `_solve_attempt` takes `temperature` and `served`; `_music_lesson` logs both tries.
- `scripts/_test_composition_instrument.py` (passes); `scripts/_test_J2988_drill_graders.py` fake call takes `**_kw` (passes).
- Commit 94c73aed, 140 files on master, not pushed. It also holds other sessions' work from 12-23 to 12-25.

## Findings
- The walls: acts do not come back to needs, goals or beliefs; he rarely finds out he is wrong; no judge can say true,
  genuine or met; no way to show a change helped; things built then stall; offered things not taken up; test events too rare.
- There are two "compositions". Writing lessons (`core/composition.py`) are teacher marked. Music tunes
  (`core/music_drill.py`) are code marked and are the learning test bed. The report first mixed them; corrected.
- Tune baseline under grader 2: 5 of 15 pass, 28 of 68 bars faulty (old grader: 36 of 77).
- The retry shows him the faults but not his own tune, and nothing stored reaches the next composing prompt.

## Open
1. Composition lab runner and section 4 item 4: waiting on Travis's go; the run itself needs a Du-down window.
2. Du runs the old music code until a restart. After it, check that new rows in `data/compositions_log.jsonl` have `tries`.
3. The ear: `core/real_ear.py` thin-thanks filter was saved at 08:18 on 12-25 by another session and the ear process
   dated from 22:03 the night before (F-7628). Next: check whether the ear has restarted since. [OPEN]
4. 106 thoughts in the three days to 12-25 say "thank you", likely from invented speech [INFERRED]. No job filed.

## Warnings
- The 94c73aed changes by other sessions were compiled and secret-scanned only, not reviewed or tested.
- `docs/session_events.jsonl` line 1254 is broken (already broken before this commit).
- Ledger class counts in the research are rough: about 43% false positives on a spot check.
- Du was running on 12-25; do not restart him without Travis.

## Pointers
- `docs/staged/composition_learning_loop.md`
- `docs/reviews/du_roadblocks_research_2026-12-25.md`
- `docs/reviews/plan_research_2026-12-20/school_and_skill_recommendations.md`
- `docs/reviews/plan_audit_2026-12-20/REPORT.md`
