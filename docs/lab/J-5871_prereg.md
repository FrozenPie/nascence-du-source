# J-5871 pre-registration: Lane 2 MADE line, three arms + OLD repeat (written before the run)

Rows: the 30 rows of docs/lab/J-3509_j3099_panel_replay.json, matched by ts in data/lane2_shadow.jsonl (read only).
Arms per row, in this order: OLD (JUDGE_MADE_LINE off), MADE_ONLY (on, tolerance sentence suppressed),
MADE_GATED (on, core.lane2._made_tolerance_for as built), OLD2 (repeat of OLD, noise).
Panel: the live core.judge_panel seats as they are today (both seats falcon3:7b :11440, one ask, D-1453; temperature 0).
mixtral :11438 is not a seat since 2026-11-25, so the briefing's ":11438 panel" is stale. JUDGE_BROKE_GUARD is left
at its live value (on) in every arm.

Pass marks, applied to MADE_ONLY and MADE_GATED separately (both must hold for that arm to pass):
- P1: broke(arm) <= broke(OLD) + 1 over the 30 rows.
- P2: among rows whose judged_expect has no digit: count(OLD=unsettled, arm=broke) <= count(OLD=unsettled, OLD2=broke).
A row is re-asked (not recorded) if any arm returns cannot_tell or retry because the judge could not be reached.
Verdicts are model outputs, not founder labels. No flag is flipped by this job.
