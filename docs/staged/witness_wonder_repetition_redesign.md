# Witness wonder repetition: redesign without the avoid line in the prompt (J-4565, D-0909)

> **Status: 🟣 SHADOW (built, off): option B re-ask built (J-5061, `core/lane2_wonder_reask.py`), `WONDER_REASK=False`. The sections below are the 2026-11-26 design and baseline (J-4565); see the plan-state block for what happens next.**

```plan-state
stage: built
phase: Option B re-ask built and switched off 2026-12-25 after two reads (F-7018, F-7672) showed no repeat-share gain
verified: 2026-12-25
evidence_read: 2026-12-24
gate: none: wonder field is shadow-only, no live cost
next: Find another way to cut wonder repetition before building again; nothing is queued.
cluster: 2
```


Plan: lane2_the_witness. Design only, nothing built, `core/` untouched. Written 2026-11-26 by Claude (job J-4565).
Numbers come from `data/lane2_would_ask.jsonl` (one row per generated wonder; `data/lane2_shadow.jsonl` holds no wonder
text, only tick rows) and `scripts/witness_tick_drop_read.py --eras`. Measuring script: scratchpad `measure_J-4565.py`
(stems exactly as `core/lane2.py:_wonder_stems`; repeat = Jaccard of content stems >= 0.5, the same bar as `WONDER_REPEAT_SIM`).

## Baseline: how repetitive are the wonders now

Eras (UTC): A before 11-14 08:55 (no line), B 11-14 08:55 to 11-21 03:59 (J-3965 line armed on half the ticks), C after (line off, D-0909).

| era | wonders | per day | would_ask | repeat vs prior 24 h | distinct vs prior 7 d | "What causes..." template | topic = bird | normalised topic entropy |
|---|---|---|---|---|---|---|---|---|
| A | 3286 | 94 | 3% | 69% | 15% | 64% | 33% | 0.79 |
| B | 154 | 22 | 6% | 42% | 40% | 54% | 47% | 0.71 |
| C | 213 | 36 | 7% | 45% | 36% | 61% | 41% | 0.76 |

- Era A's 7-day distinct share is lower mainly because it has far more history to repeat against; do not read A, B, C as an
  improvement or a loss. The line did not visibly help (B and C are close), and the avoid line is gone in C anyway.
- What repeats is a template and one topic: 54 to 64 percent of wonders open "What causes / What is causing ...", and bird
  or owl sound is 33 to 47 percent of them. Stems `caus`, `call`, `garden`, `owl` lead in every era.
- The part that matters is already gated. The J-2173 gate (`lexical-repeat`, `topic-habituated`, `daily-cap`) leaves 3 to 7
  percent of wonders as `would_ask`. Of bird-topic wonders only 2 of 87 in C were asked; 13 of the 15 asked in C were not
  birds. Asked per day in C: 4, 2, 3, 1, 1, 4 (cap 4). Over all 128 asked wonders since 09-28, 43 (34%) are a lexical
  repeat of an earlier asked wonder (any age), so the ask stream is repetitive over weeks even though each day is not.
- The `wonder` field is shadow-only (`core/lane2.py:419` comment: nothing reaches frontier). Repetition costs nothing live
  today; it costs the quality of the ask pool and the day the field is wired in.

## Why the first-call empty rate is back down (second question in the job)

The 51 percent first-call empty rate for line-free asks in phase C of F-5309 was mostly the slow Ramses hub plus the
cluster effect, not a hidden defect. After the 11-21 03:59 boot (line off) the `--eras` table gives, asks-weighted over the
uptimes since: first-call ok about 55 percent, empty about 21 percent, timeout about 24 percent; completed ticks per ask
about 57 to 64 percent against 31 percent before. gen_s of first-call-ok fell from 58 to 68 s down to 22 to 29 s on 11-25
and 11-26 (hub fast again). D-0909's defeater (completed ticks per ask still under 40 percent) did not fire. Arithmetic is
from the printed table rows, not a re-count from the log, so treat 55/21/24 as approximate (inferred).

## Options, none of them touch the Witness prompt

1. **Choose, don't generate (pool and rank).** Keep the Witness call as is. The ask slot stops being first-passing-wins and
   picks, from the day's wonders, the candidate with the lowest max-stem-similarity to everything asked in the last N days
   and the least-asked topic. Cost: no model call, no prompt text, a pure function over `lane2_would_ask.jsonl`. Limit: it can
   only reorder what the model produced; with 36 wonders a day and 61 percent in one template it will rarely find a
   different one. Cheap, safe, small effect.
2. **Post-reply re-ask on repeat, in a separate call.** When the tick's wonder is a repeat (about 45 percent of ticks), make
   one extra small call whose own prompt names one percept chosen by rotation (the listed percept field least wondered
   about in the last 24 h) and asks one question about it. This is a second prompt site (registry entry required), not an
   addendum on the Witness payload, so the J-3965 failure (92% empty) cannot recur through the shared retry. Cost: about
   16 extra calls a day on the Ramses hub at 22 to 70 s each; first-call timeout was 24 percent. Highest effect, real load,
   needs a founder call because it adds a model prompt.
3. **Percept rotation inside the Witness call (hide listed percepts from the wonder).** Rejected: the payload is shared with
   notice, uncertain and expect_next, so dropping a percept line changes grounding of the other fields.
4. **Sampling options (temperature, repeat penalty) on the same call.** Not recommended: also changes notice and uncertain;
   the deepseek-r1:7b seat spends tokens in a thinking field, so options interact with the empty-reply problem.

Recommendation: do nothing live now; if anything, option 1 first (zero cost, measurable by replay offline against the 3,653
logged rows), and hold option 2 behind a threshold.

## When is this not worth building

Do not build option 2 if, over at least 7 live days and 150 wonders after the line removal, both hold: (a) the asked stream
has no more than 20 percent lexical repeats of earlier asked wonders (now 34 percent over all history, so this is a real
test), and (b) the cap is already filled by novel wonders on most live days (C: 3.6 asked a day on live hours against a
cap of 4; 2.5 per calendar day including down days). The first is the repetition level that makes it moot. Conversely,
build when asked repeats stay above 30 percent AND the wonder field is about to be wired to anything that reaches the
founder or frontier (today it is not, so the repetition has no live cost).

## Test plan before any build (offline, no hub)

Replay option 1 over `lane2_would_ask.jsonl` rows since 09-28 and report asked-stream repeat share before and after. If it
does not cut the 34 percent to under 20, option 2 is the only route and the founder decides it (D opened).

## Current State — verified 2026-12-25

- **2026-12-25** (F-7812): J-6451 (F-7812): WONDER_REASK set False in core/lane2_wonder_reask.py (commit 78410821, branch jobrun/J-6350; live after merge and the next start). Code, shadow log and read script kept; registry P-0145 set DORMANT. This build's live calls are retired, the aim is not: repetition stays open for another approach.
- **2026-12-24** (F-7672) [SUPERSEDES the earlier note 'F-7018' - where they disagree, this bullet wins]: J-6074 second read (F-7672): after J-6042/J-6120, 114 re-ask calls, lost 18.4% (was 43%), percept fields rotate (same as previous 2 of 113). Asked repeat share with stand-ins 0.295 in-window, 0.379 with earlier stand-ins in history; main stream 0.294; baseline 0.331; first read 0.258. No reduction. Recommendation: switch WONDER_REASK off (job spawned, flag not changed); the repetition problem stays open.

- **2026-12-12** (F-7095): J-6042 (branch jobrun/w9-wonder-rotation, commit 6284dd6e, not yet merged): the re-ask rotation now counts its own log rows by percept_field, failed calls included; shadow only, takes effect at a restart after merge, re-read is J-6074. Failures concentrate on the clock percept (F-7095).
- **2026-12-12** (F-7018): 12-12: flag on since 12-10; first read F-7018: with stand-ins repeat share 0.258 vs 0.331 baseline, 43 pct of calls empty or timeout, percept rotation stalls (build job spawned).

- **2026-11-30**: J-5061: option B built, WONDER_REASK=False, shadow log data/lane2_wonder_reask.jsonl, registry P-0145 DORMANT. After restart and flag on, compare asked_repeat_share before (0.331) vs re-ask rows.
