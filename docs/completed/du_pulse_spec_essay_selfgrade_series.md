# du-pulse spec 3/4: essay self-grade series (J-4914, from S-0026 / J-4695)
Status: SHIPPED (J-5357, D-1169): scripts/du_pulse_essay.py, read by du_pulse.

```plan-state
stage: shipped
phase: built by J-5357 (scripts/du_pulse_essay.py, line in the essay lessons block, self_grade gauge)
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Nothing owed.
cluster: 8
```


## Ask
Show whether Du's own prediction of how his essay will grade tracks the measured grade, as a series, not a single latest row.

## Inputs
`data/essay_lesson_log.jsonl` (`core/essay_lesson.py:32` `_LOG`; 165 rows). Fields: `ts`, `title`, `predicted`, `measured`,
`felt`, `graded`, `grade_chars`, `closed_book`, `check`, `path`, `section_overlap`, `reduce`, `wider`.
The pulse already reads this file at `scripts/du_pulse.py:1103` (latest-row view; `reduce` reader ~1161) and exposes
`_g_essay_lessons` at ~1896. This spec adds a series, not a new data source.
Comments at essay_lesson.py:805 and :1008: `felt` is logged beside the measured grade and Du is not told.
The first row has `predicted` 0.0 with `measured` 0.6, so check how often `predicted` is a default zero before reading it as a prediction.

## Output shape
Over the last 20 graded rows: mean `measured`, mean `predicted`, mean absolute gap, Pearson r (only with >=8 rows of non-default predicted),
and a trend word. Example:
`essay self-grade (last 20): measured 0.58 · predicted 0.41 · gap 0.19 · r=0.22 (n=14) · measured trend up`
Return `{"n","mean_measured","mean_predicted","mae","r","trend"}` from `_g_essay_lessons`.

## Cost
165 rows, trivial. About 25 lines in du_pulse.py. No model call.

## Risk
Medium on interpretation, low on code. Rows with `graded` false or `closed_book` differ in meaning; filter or split, never average blindly.
Measuring calibration with a gauge Du never sees fits D-0434. Small n: always print n; no flag below n=8.

## How it would read
A calibration-drift line next to the existing essay-lesson line; flag only when the mean absolute gap widens by more than 0.15 across two windows.

## Current State — verified 2026-12-01

- **2026-12-01**: Built J-5357 commit 17e84bff: scripts/du_pulse_essay.py plus pulse line and self_grade gauge key; labelled with n, thin-series tag under n=16. Defeater unchanged: graded rows pass 40.
