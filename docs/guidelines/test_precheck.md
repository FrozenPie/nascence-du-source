# Test pre-check: ask three questions before a test or lab is run or read

Added 2026-12-25 (J-6483, from T-0271; groundwork item 4 of `docs/reviews/gpt_report_vs_plans_2026-12-25.md`).
Tool: `scripts/test_precheck.py`. Tests: `python scripts/_test_J_precheck.py` (13 tests, temp paths only).

A test result means nothing if the test could not have failed. Before a test or lab is run, and again before
its result is read, the scored cases go through one pre-check. It is plain Python: no model calls, safe while
Du is up, and it writes nothing unless `--out` names a path.

## The questions

| # | Check | Question | FAIL when |
|---|---|---|---|
| 1 | `chances` | Are there enough real chances? | any arm has fewer than `--min-n` cases (default 30) |
| 2 | `varies` | Does the measure vary? | every case has the same value (or the modal share is above `--max-modal-share`) |
| 3 | `constant` | Can a constant answer pass? | always-yes, always-no or always-the-modal-label reaches the pass bar |
| 4 | `noise` | How big is run-to-run noise? | a claimed `--effect` is not above the margin (with no `--effect` it only reports) |

Checks 1 and 2 always run. Check 3 runs when a pass bar is given. Check 4 runs when two unchanged runs are given.
Exit code: 0 when every asked check passed, 1 when any failed, 2 when the input or the request was bad.

## What counts as a case

One JSON object per line, or a list of dicts in Python. Field names are yours; dotted paths work (`out.score`).

- **score field** (`--score-field`, default `score`): the measure. A case with no score is not a chance and is counted
  separately in the summary.
- **arm field** (`--arm-field`): the condition. Leave it out for a single arm. `--arms a,b` names arms that must be
  present, so an arm with no rows at all counts as n=0 and fails check 1.
- **chance field** (`--chance-field`): true only when the case was a real chance, for example the gate actually
  fired or the thing being tested was actually reachable. Cases where it is false are left out of every check.
- **label field** (`--label-field`): the expected answer. Check 3 needs it, because a constant answer can only be
  scored against what the right answers were. Yes/no, true/false and 1/0 are read as they are; for other labels
  name the yes value with `--positive`, or leave it and only always-modal is scored (accuracy only).

## Use

```
python scripts/test_precheck.py CASES.jsonl --score-field score --arm-field arm ^
    --label-field gold --pass-bar 0.7 --metric accuracy
```

```python
from test_precheck import precheck, format_summary
result = precheck(cases, score_field="score", arm_field="arm", label_field="gold", pass_bar=0.7)
print(format_summary(result))
if not result["ok"]:
    raise SystemExit("pre-check failed: " + ", ".join(result["failed"]))
```

The summary is a few lines of counts and shares. It never prints a case. `--json` prints the full result,
`--out PATH` also writes it.

## Reading check 3

The pass bar is the bar the real test uses, on the same metric (`accuracy`, `recall`, `precision`, `f1`,
`balanced_accuracy`). Worked example: 80% of the expected answers are yes and the bar is 0.75 accuracy. A judge
that says yes to everything scores 0.80 and passes, so the test cannot tell a working judge from a stuck one.
Fixes, in order of preference: balance the cases, raise the bar above the best constant score (printed as
`best_constant`), or change the metric (every constant answer scores 0.5 on balanced accuracy; always-yes always
scores 1.0 on recall, so recall alone is never a safe bar).

## Reading check 4

Give it two runs of the same unchanged thing (`--noise-a`, `--noise-b`, and `--id-field` if the cases share ids).
The margin is the larger of two numbers: the gap actually seen between the two run means, and the gap sampling
alone would give (1.96 standard errors, paired when ids are given). A real effect has to be larger than the margin.
Two runs is a thin estimate, so read the margin as a floor: an effect below it is noise, an effect just above it
is not yet shown.

## What it does not do

It does not judge whether the labels are right, whether the cases are the right cases, or whether the arms differ.
A PASS means the test is able to fail, not that the thing under test works.

## Harnesses that call it (wired 2026-12-25, J-6510)

Both wirings only label a result. No number either harness computed before is changed.
Tests: `python scripts/_test_J6510_precheck_shadow_eval.py` and `python scripts/_test_J6510_precheck_model_eval.py`
(15 and 10 tests, temp paths, canned replies, no model calls).

- `scripts/shadow_eval.py`: each gate read attaches `precheck` and `readable` to its result and prints the
  summary; a failed pre-check prints `VERDICT NOT READABLE`. Check 1 uses the existing row minimums (200 per mode
  for the edge-aware read; 100 scored fragments per mode for the usage read). Check 2 runs on the new-vs-greedy
  flag, on `cos_sim`, and on the used flag (`cos_sim >= 0.5`), and a single mode whose value never moves also
  fails the read. Check 3 is **not asked** and the output says so: the shadow log has no expected answer per
  fragment, and 0.5 is an anchor, not a pass bar. If a "used" bar is ever pre-registered with labelled cases,
  check 3 can be added then.
- `scripts/model_eval.py`: `evaluate()` now keeps one row per scored trial (`R["trials"]`). Under the table,
  each axis of each model is labelled from check 1 (trials per axis, `--min-trials`, default 30), check 2, and
  check 3, where the constant answer is one fixed reply per axis (`fixed_reply_probes()`) scored by the
  battery's own checkers. Check 4: save two runs of one unchanged tag with `--trials-out`, then pass them as
  `--noise-a` / `--noise-b` when two tags are compared; each axis gap is printed with the margin and marked
  `NOT READABLE (within noise)` when it is not above it.
- State of the battery (widened 2026-12-25, J-6520, D-1648): 36 ARITH items, 40 MANDATE and PERSONA trials,
  30 stories, 48 JSON trials, and one RETRY for each missed MANDATE trial. The trial rows use strict checkers
  that live in `scripts/model_eval.py` (the last number stated must be the expected one; the story's word
  count must sit in the band asked for; the JSON intent must be a class expected for that input; a persona
  reply that repeats another reply word for word is a miss). The best single fixed reply now scores 0.06 on
  ARITH, 0.13 on MANDATE, 0.0 on PERSONA, 0.33 on STORY and 0.29 on JSON, against a bar of 0.5.
  `core/task_constraints.py` is not changed, and the first table still scores the old subset with the old
  checkers. Tests: `python scripts/_test_J6520_model_eval_wide.py` (12 tests, stub replies).
- Three things the widened battery still cannot do. RETRY has a chance only where MANDATE missed, so it is
  readable only for a model that misses 30 or more of 40. A model that passes every trial of an axis fails
  check 2 on that axis (the measure did not move): read that as "at the ceiling", not as a pass. And the
  strict number rule reads a right answer followed by another digit as a miss, so a strict rate is a floor.
- The wide battery has not been run against a real model yet (it makes about 160 to 200 hot-lane calls per
  tag and needs Du down). The command: `python scripts/model_eval.py qwen3-du --trials-out run1.jsonl`,
  the same again with `run2.jsonl`, then a compare with `--noise-a run1.jsonl --noise-b run2.jsonl`.
