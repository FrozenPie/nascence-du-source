# du-pulse spec 4/4: conversation block + age window for missing-object flags (J-4914, from S-0026 / J-4695)
Status: SHIPPED (J-5247 Part A, J-5344 Part B). Two small pulse-side reads in one doc.

```plan-state
stage: shipped
phase: Part A (J-5247) and Part B (J-5344, D-1153) built in scripts/du_pulse.py and core/missing_object_flags.py
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Nothing owed.
```


## Part A: conversation block
### Ask
A pulse section showing the recent human-to-Du exchange, so a status pass shows who spoke to Du and whether he answered.
### Inputs
`data/nascence.log` lines `[CYCLE xxxx] human: ...` (orchestrator logger). The reply is on a later line of the same CYCLE id.
The log is large: tail-read the last ~2 MB and group by CYCLE id.
### Output shape
`conversation (last 24h): 3 human lines · last 4.2h ago · 3 answered`, then up to 3 pairs `HH:MM human: <text>` / `  Du: <reply>`.
This is text for a human reader only (no model reads it), so `clip_field` is allowed; it must never be fed to a model.
### Cost
Tail read of ~2 MB plus a regex, under 100 ms. About 50 lines in du_pulse.py.
### Risk
Low-medium. Log format may drift: fail-open to "no conversation lines parsed". Do not paste conversation text into shared artifacts.
Keep `sys.stdout.reconfigure(encoding='utf-8')` for Windows charmap.

## Part B: age window for missing-object flags
### What already exists
`core/missing_object_flags.py` `triage(window_days=14)` (line 251) already windows severity by age (F-0690, J-0498), and
`scripts/du_pulse.py` ~1519-1545 warns when the gap since the last pulse exceeds the window. So the age window itself is built.
### Remaining gap
The pulse line prints totals and critical/watch counts but not the age of the newest flag or of each critical phrase, so a CRITICAL
phrase last seen 13 days ago reads the same as one recurring today.
### Output shape
Add `newest_flag_age_h` and, per critical phrase, `last_seen_age_d` to the triage dict (rows carry `ts`, line ~213);
the pulse prints `critical: 'face' (last seen 11d ago)`. Optional second tier (3 d window) labelled "active now".
### Cost and risk
Read-only over the existing shadow log. About 15 lines in missing_object_flags.py (additive) and 6 in du_pulse.py. Low risk.
Row `ts` is the memory-fragment timestamp, not scan time; confirm that is the intended "age".

## Open question for founder
Is Part B's remaining gap worth building, given the 14-day window is already live?

## Current State — verified 2026-12-01
- **2026-12-01**: Part B built (J-5344, D-1153 A): triage()/status() carry newest_flag_age_h and per-phrase last_seen_age_d from row ts; du_pulse prints them. Offline-tested with temp log (critical face 13.0d). Live on next du_pulse run.

- **2026-11-30**: Part A built in commit a297e56f: scripts/du_pulse.py section [6.4] RECENT CONVERSATION (tail 2 MB, group by CYCLE id, fail-open). Smoke-tested against live log, read-only: printed 2 human lines, 2 answered. Part B still waits on D-1153.
