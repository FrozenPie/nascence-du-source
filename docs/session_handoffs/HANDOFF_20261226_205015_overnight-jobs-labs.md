# Overnight job waves and labs, 12-26 to 12-27

## Session timing
- **Session started:** 2026-12-26 08:27:50 UTC
- **Last message before wrap:** 2026-12-26 20:50:14 UTC
- **Wrapped:** 2026-12-26 20:50:15 UTC

## Continue with
Goal: act on the overnight run. First read `docs/reviews/overnight_run_2026-12-27.md`, then rule the open decisions
(`/decide-review`; D-1731 and the cat's food D-1497/D-1691 first). Do not re-run the three job waves or the finished labs.

## Summary
Travis asked for all jobs and labs overnight, deadline 10:00 NZDT. Three job waves and a 16-job lab chain ran; 125 jobs
carry a job_done event; all merged and committed (last commit 6f00825d or later), nothing pushed. Du was not started.

## Open
1. 14 open decisions, D-1680 to D-1731 range: blocked on founder; `/decide-review`.
2. Unfinished labs: J-6536 (about 4.5 h, resume command on the job), J-6619, J-6182 (needs the :11439 seat), J-6460
   (script ready, about 1 h), J-5326 (waits on J-5033), J-5107 (about 49 h): blocked on nothing but a lab window.
3. NEEDS-LAB notes on J-6585, J-6721, J-6683, J-6690, J-5275, J-5686 and others: next lab chain.
4. Yes/no items and rulings of Claude's to overturn: listed in the report.

## Warnings
- Nothing has been checked live, and merged branches' tests were not re-run after merging.
- Several launcher switches and on-by-default changes take effect at Du's next start (list in the report). Open a fresh
  Control Panel window; restart the supervisor so J-6573 takes effect.
- `NASCENCE_SHORE_FLOATERS` was set to `dry` by hand (D-1709 wants the placement log first).
- `docs/lab/J-6536_data/` is untracked on purpose. `CLAUDE.md.lock` and the 20261224_234008 handoff are another
  session's.
- An earlier chat update said 43 of 44 decisions were ruled; it was 40.

## Pointers
- `docs/reviews/overnight_run_2026-12-27.md`
- `Nascence_Control_Panel.ps1`
