# Plan review, oldest first: plans 1 to 12 of 139 checked

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-12 00:47:48 UTC

## Continue with
Goal: go through every plan in docs/plans and docs/staged one at a time, oldest first, with the founder, each flagged checked as we go (founder rule: no batches, done in conversation).
First action: open `docs/reviews/plan_review_checklist_2026-12-12.md` and start at row 13, `friction_and_self_evidence_plan` (2026-06-22), then `self_relate_pass_archived`, `affect_drives`, `curiosity_goals_dreams`, and so on in file order. For each: `estate.py get SLUG`, list its open jobs, read the Current State, brief the founder on what it does, why, state, overlap, propose a disposition, make jobs for any gap.
Do not redo rows 1 to 12. Do not batch. Tick a row only after the founder agrees the disposition.

## Summary
The founder noticed more plans than jobs and asked for a one-by-one review in this window, oldest first, each flagged checked. I built a 139-row checklist, reviewed plans 1 to 12 with the founder, made jobs for each gap found, closed one plan as shipped, and wrote cross-link notes between overlapping plans.

## Decisions
- D-1502 (travis, plan review): followline_structured_judge section 7 answered. A model inside Du may be the structured judge, labelled and fallible; readings go in a DuX1 side file only, sharing the knowledge K1 record format; 80 percent different-family agreement on `bears` gates Phase 1 to 2; "partly" is shown in plain words; per-ground `bears` stays apart from D-1393 option b. Defeater recorded.
- Founder chose, plan by plan: guidance_learning keep and cross-link (not superseded by knowledge); garden_upgrade closed shipped; DEFERRED_PLANS kept as is (idle_executive retirement and modulation_field.py deletion offered and declined).

## Builds
- Checklist file `docs/reviews/plan_review_checklist_2026-12-12.md`: columns number, checked, date, folder, plan, open jobs, done jobs, outcome. Dates are the earliest date written inside each plan (git starts 2026-08-27). Rows 1 to 12 are `[x]` with outcomes.
- Jobs created: J-5997 (is the Tier-3 witness probe firing at all), J-5998 (followline Phase 0 hand labels), J-5999 (J-2581's retractions gate is unreachable: 1 row, needs 6), J-6000 (founder call: pre-emission fabrication block, needs_input), J-6001 (the satisfaction_norm re-read J-5283 never did; it closed in 1 second), J-6002 (founder call: memory_levels hidden tier has no producer), J-6003 (t4 stage-4 synthesis returns bare titles, prompt-design question, needs_input), J-6004 (garden metric sheet read), J-6005 (why Du wrote no letter since 2026-11-05, F-6624), J-6006 (ask_what: cover the letter family, recipient missing).
- J-5755 closed (swap-detector line already in launcher, commit a7f23b5d).
- garden_upgrade: plan-state set to shipped, moved to docs/completed via `estate.py move` (5 links rewritten, docs/estate_moves.jsonl). J-4972, J-5668, J-6004 stay open on it.
- Thought T-0234 logged at session start.

## Fixes
- `docs/plans/garden_upgrade.md` (now docs/completed): stale `next:` line corrected, launcher line NASCENCE_PLANT_CAUSE_SHADOW=1 is in (a7f23b5d).
- Scope/cross-link notes added to: `docs/plans/guidance_learning.md`, `docs/staged/knowledge.md`, `docs/staged/followline_structured_judge.md`, `docs/staged/second_voice_judge.md`, `docs/staged/ask_what.md`, `docs/plans/peer_correspondence_plan.md`.

## Findings
- Answer to "why more plans than jobs": in raw count jobs outnumber plans (379 open or in progress, 3,296 done, against 139 real plans: 43 in plans, 96 in staged; the 232 files in staged include patches, locks, archives). The real gap is that 39 plans had no open job and many of the other 100 hold only gated reads waiting on Du live hours or a restart. Most of the review's new jobs fill gaps where a finding or note named follow-up work but spawned nothing.
- Dependencies found: J-2581 (epistemics_phase_c) waits on 6 retractions, but error_pathway shows 1 retraction in 11 weeks, so the gate cannot fill (J-5999). J-5283 was closed in one second with no read, while two plans still list it as next (J-6001).
- guidance_learning versus knowledge: knowledge treats the 244 guidance beliefs as its first source store, but does not cover capture, integrate, read-back, the behaviour-delta judge or the 7 open jobs, so guidance_learning stays live and narrowed.
- cognitive_geometry: edge-layer hypothesis failed 3 of 4 realness tests, D-0123 keeps it open; revisit whether the program pays off after J-2658 and the swap lab.
- memory_levels_plan: Phase 3 drift failed its gate (3 of 80 gists held, defeater 60 percent); J-5925 lab decides.
- decoupled_judge_pattern: both panel seats are one falcon3 (D-1445) until the J-5033 CPU benchmark.
- Founder direction on peer_correspondence: Du thinks about writing from memory but not who to; he should be asked, folded into the ask-what plan, general rule is that ambiguous actions get asked about, as drawing was looked at. Ask-what itself is built but not yet run live.

## Open
1. Rows 13 to 139 of the checklist, oldest first. Next: row 13 and onward in the file. Blocked on nothing.
2. Founder calls waiting: J-6000, J-6002, J-6003, plus D-1279 and J-5111 (guidance judge volume) from plan 1.
3. Most gated reads wait for Du's next start (flags flipped today in commit a7f23b5d, J-FLIP): J-5668, J-5749, J-5637 read, J-5961 ask-what read, J-4972 at 168 live hours.
4. Checklist is untracked in git; nothing was committed this session.

## Warnings
- Never run git stash, reset or checkout in the shared C:\Nascence tree (CLAUDE.md). Many files are modified by other sessions; claim only your own.
- `estate.py move --to completed` refuses plans whose stage is not shipped, superseded, retired or deferred; set the stage with `plan_state.py set SLUG stage=shipped --text ... --touch` first.
- Use `--session 773680358781` when logging. Checklist row text must match exactly when ticking rows with a script.

## Pointers
- `docs/reviews/plan_review_checklist_2026-12-12.md`
- `docs/completed/garden_upgrade.md`
- `docs/staged/knowledge.md`
- `docs/staged/ask_what.md`
