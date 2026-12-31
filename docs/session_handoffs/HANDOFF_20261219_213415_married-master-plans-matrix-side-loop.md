# Two married master plans, the plan matrix, and the general side loop

## Session timing
- **Session started:** 2026-12-19 20:03:32 UTC
- **Last message before wrap:** 2026-12-19 21:34:08 UTC
- **Wrapped:** 2026-12-19 21:34:15 UTC

## Continue with
Goal: link the independently-working plans under two married masters (by idea, by psychology), research phase.
First action: go through the expectations in `docs/staged/master_by_psychology.md` group by group with Travis (the question was asked; they answered "Commit and wrap", so start there next).
Do not redo the matrix, the plan sort, or the RDoC name check. Do not edit the linked plans' headers until Travis has corrected the groups.

## Summary
Travis set out a general, no-code-per-case side loop for turning intentions into deeds, then asked for all plans to be sorted into a multi-dimensional matrix and held by two married master plans. All drafted; nothing built in Du. This supersedes the earlier handoff 20261219_200909.

## Decisions
- Travis: the motor loop runs as a side channel to Du (catch an intention, is it one, who/what/why/where/when/how, what he knows and can do, is it worth it, motor cortex acts, missing information goes back into his thought, he learns success or failure and why). No code per case; the cold room is one test item. Verbatim in `docs/staged/motor_system.md` section 2b.
- Travis: cold with the fire out is the worked test case (`self_direction_program.md` section 8; step wording is Claude's proposal, unconfirmed).
- Travis: two married master plans, each carrying its own expectations; every linked plan returns to both for results and testing.

## Builds
- `docs/staged/master_by_idea.md`, `docs/staged/master_by_psychology.md`: rules (membership, contribution, evidence obligation; pass/fail/inconclusive; one evidence record, two verdicts; superseded is history), expectations and tests per group (Claude's proposal), generated member lists. Rules follow an outside review Travis pasted.
- `docs/reviews/master_results.md`: the one shared results table (empty).
- `scripts/plan_matrix.py` -> `docs/reviews/plan_matrix.html` / `.csv`; judgement columns in `docs/reviews/plan_matrix_tags.tsv` (edit and re-run). Re-running also rewrites the member blocks in both masters.
- `docs/staged/motor_system.md`: section 5b, M0 = record-only loop over real logged intentions (`data/hands_trace.jsonl`, `data/logs/deed_vote.jsonl`), model calls offline with Du down.
- `docs/staged/self_direction_program.md`: motor_system added; section 8.

## Findings
- 258 plan files, 151 unfinished (before the two masters). 122 were linked from none of the three program indexes (file links only).
- Same job split across plans: "is this a deed" (deed_reading, literal_will, sentence_meaning, hands_friction, ambiguity_window); "ask when something is missing" (ask_what, ask_for_the_missing_argument, self_asking). [INFERRED from card lines]
- RDoC: domain and construct names match NIMH's matrix page (fetched 2026-12-20; definitions not read). "Is it worth it" is close to Reward Valuation (probability, delay, effort); the motor cortex to Sensorimotor Systems.
- Fire case, code read not run: one hand lights the fire when wood, kindling, match and grate are all there; `sensorium.comfort_call` tells him "you could light the fire", against "the world never leads".
- `spark_and_loops` section 4 already describes a persistent side loop; no loop object exists (its G1).

## Open
1. Expectations in both masters: founder input. Next: psychology groups one by one.
2. Back-pointers and per-plan "contribution" lines in about 150 linked plans: waits on 1.
3. "Du leads himself" wording: founder input.
4. Motor research's eight proposed changes: founder input.
5. Overlap clusters above: no blocker; read the plans and propose a merge or a split of duties.
6. `/plan-maintain` was not run for this session's plan edits (it writes many shared files). Next: run it in the fresh window.
7. Matrix tags come from one-line cards, not full plans: correct in the tags file as groups are reviewed.

## Warnings
- Plan files named by a plan are not proof it changes them; overlap pairs are leads.
- Du may be running. Shared ledgers `docs/*.jsonl` (except estate cards and session events) and older sessions' untracked files were left uncommitted.

## Pointers
- `docs/staged/master_by_psychology.md`
- `docs/staged/master_by_idea.md`
- `docs/reviews/plan_matrix.html`
- `docs/staged/motor_system.md`
- `scripts/plan_matrix.py`
