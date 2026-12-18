# Plan review finished: rows 1-27 with Travis, 28-139 by Claude overnight

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-12 08:33:24 UTC

## Continue with
Go through `docs/reviews/overnight_plan_review_2026-12-12.md` with Travis: "Look at first", then the 33 questions, then the proposed closes and shelves. Do not re-review plans; nothing in that report has been acted on except the job adds and four holds.

## Summary
Rows 1-27 of the checklist were reviewed in conversation and ticked `[x]`. Rows 28-139 were checked by eight read-only reviewers and ticked `[c]`; 39 jobs were added (J-6047..J-6085). Supersedes the 02:55 handoff (rows 13-16).

## Decisions
- D-1505 (travis): tension-judge resolves no longer mark Du's shadow events resolved (274d70b9). D-1504 superseded: it wrongly said nothing consumed them.
- D-1512, D-1513 (travis): real-moon tide on; king tides follow the coast (~50-60 days a year), not the 8-day draw.
- within_cycle_reentry closed as tried and not successful, archived (F-6981). Hooks removal J-6028.

## Open
1. 33 founder questions and the proposed closes/shelves (32 job closures proposed, none done): in the report.
2. Recall wager is live, scores a constant 0.5, fed on every one of the last 200 rows (checked). Recommend off: founder.
3. Closure kill date about 12-16 while the gate judge is off (D-1433): founder.
4. J-6032 (ask_what recorder gap) wants doing before Du's next start.

## Warnings
- Du is down on purpose for lab windows. Never offer a restart as the lever.
- Another window runs labs and commits in the shared tree; commit only your own files by path. Ledger and map files are uncommitted shared churn.
- J-5740, J-4131, J-5425, J-5387 are held as needs_input; do not set them ready.
- Code changed this session takes effect at the next start: TENSION_JUDGE_RESOLVES_SHADOW False, TIDE_MODE live.
- One reviewer ran a recursive grep over data/ against the rules and stopped it; no stray process was found.

## Pointers
- `docs/reviews/overnight_plan_review_2026-12-12.md`
- `docs/reviews/plan_review_checklist_2026-12-12.md`
