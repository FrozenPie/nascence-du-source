# du-pulse spec 1/4: judge-panel cause logging (J-4914, from S-0026 / J-4695)
Status: SHIPPED. Built 2026-12-01 (J-5355, D-1169). The spec text below is kept as written before the build.

```plan-state
stage: shipped
phase: built: core/judge_panel_causes.py, called from judge_panel.status() and du_pulse (J-5355, D-1169)
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Nothing owed.
cluster: 8
```


## Ask
Make the pulse say WHY the judge panel returns `unavailable`, per hub, per window.

## What already exists (verify before building)
`core/judge_panel.py` `status()` (line 653) already tallies `err1/err2/err3` into `err_causes`
(timeout/http/parse/exception) for the 500-row window and the recent-50 window; `scripts/du_pulse.py`
~line 726-745 prints it as `[cause:count]`. So the gap is narrower than the ask reads.

## Remaining gap
1. Causes are not split by hub (err1 = Judge1, err2 = Judge2), so "timeout" cannot be pinned to :11439 or :11440.
2. No time dimension: a 500-row blend hides an hour-long spike. `tb_skipped_24h` is the only 24 h read.
3. No per-key (caller) cut: which judge key suffers most.

## Inputs
`data/judge_panel_log.jsonl` (`_LOG`, judge_panel.py:43). Fields used: `ts`, `key`, `how`, `v1`, `v2`, `err1`, `err2`, `err3`.
No new logging needed if rows carry `ts` (verify with one `head -1`).

## Output shape
A dict added to `status()` under `by_hub`: `{"j1": {"n","null","causes":{...}}, "j2": {...}}`, plus `last_24h` with the same shape,
plus `worst_keys` (top 3 keys by unavailable count). The pulse prints one extra line under the recent-50 line, e.g.
`by hub: J1 (:11439) null 4/50 [timeout:4] · J2 (:11440) null 31/50 [timeout:29 parse:2]  <- J2 dominant`.

## Cost
Read-only, same file already read once per pulse. About 30 lines in judge_panel.py, 5 in du_pulse.py. Negligible runtime.

## Risk
Low. Additive to a dict and a print; the pulse block is already fail-open. judge_panel.py is a shared core file, so additive only.
No prompt change, so no prompt_registry edit. Not `_think`, so the size ratchet is unaffected.

## How it would read
Answers "is a hub dead or just queued" in one line instead of F-0692 / F-1035 style hand greps.

## Open question for founder
Is the existing `[cause:count]` already enough? If so, close this ask as done.

## Current State — verified 2026-12-01

- **2026-12-01**: J-5355: spec 1/4 built (core/judge_panel_causes.py, one call in status(), pulse lines). No flag; live on next pulse. Offline test scripts/_test_J-5355_judge_cause_split.py OK.
