# Self-rating redesign (P-0127 drill, P-0077 essay)
> **Status: 🔵 DESIGNED 2026-12-09, direction ruled D-1490 (12-12) — design only, nothing built; offline trial is next (D-1377 ruled redesign, not retire).**

```plan-state
stage: designed
verified: 2026-12-16
next: Offline trial on logged items (needs a free model lane, no runtime change). Harder drill items and showing his own last attempts go to /decide only after the trial result.
```

Job J-5819. Ruling D-1377 (travis, 2026-12-09): redesign, not retire. Defeater: revisit if a redesigned rating still shows no spread. Design only; nothing is built.

## What already exists

- `core/drill_self_rating.py` (D-0736, J-3830): log-only P(correct) before each item; `scripts/thick_introspection_read.py` reads it against an item-difficulty baseline.
- `core/essay_lesson.self_predict` (D-0586, F-3791, F-3792): "reads as grounded", observer-only. D-0586 also chose a closed-book re-derivation share as the real essay measure; a shadow for it is in `essay_lesson` (`_CB_CTX`).
- `estate.py find` shows no plan on self-rating. Related ideas: I-0113 (predict before reading a book), I-0128 (stated confidence on held-out predictions), I-0160 (confidence per claim category).

## Why there is no spread

Measured 2026-12-09 from `data/drill_self_rating_log.jsonl` joined on `item_id`:

| domain | ratings | outcomes of joined items |
|---|---|---|
| mathematics | 1.0 on 70 of 70 | 70 of 70 correct |
| music theory | 0.95 on 68 (one unparsed) | 56 of 57 correct |

The rating is flat, but so is the outcome. "I will get this right" is nearly true. No wording can produce an informative spread on items he almost never misses. The question must change to something that varies, or the items must be hard enough to miss.

The essay rating has a different fault: it is asked after writing, of fluency, with nothing to check against, and the number depends on which model answers (F-3791).

## Where the D-0434 line is

Allowed, because it is his own life as he met it: the exercise he was given, the answer he gave, and the correction he received at the time ("mine was X, it was Y"); an essay he wrote; feedback that was actually said to him.

Not allowed: any figure or label computed about him (competence belief, hit rate, calibration gap, past self-rating against outcome, judge or grader score, "you are overconfident"). A count we add up for him ("7 of your last 10") is a readout even though each item was lived. So: show episodes whole, never totals, and never a selection chosen to make a point (taking only his misses is leading). The rule for selection is fixed in advance: the most recent N of the same kind.

The rating itself stays log-only and is never shown back.

## Design

### A. Drill (P-0127)

1. **Compare two items.** Before a pair is worked: "Which of these two am I more likely to get wrong, and why?" Answer is forced (A or B), so it cannot saturate. Grader gives the outcomes; the score exists only when exactly one of the two is missed. Offline only.
2. **Name the weakest step.** "Which step of this am I least sure of?" Free text, logged. Checked offline against where a wrong working actually broke.
3. **Own recent attempts shown.** The last 3 items of the same kind and level, each with his answer and the correction he got. Then ask for the number he expects to get right out of the next batch of N, asked once per batch, not per item.

1 is the recommended first arm: it is the only one that gives spread by construction. Its cost is that it still needs misses to be scored, so it needs harder items (founder question 1).

### B. Essay (P-0077)

Ask before the grade, with the essay whole:

1. "Which one claim here am I least sure the book says?" Logged, then checked offline against the study notes. The check returns nothing to him.
2. Compare with his previous essay (both whole, if the window allows; if it does not, that is a prompt-size question for the founder, not a trim): "Which of these two sticks closer to its book?" Forced choice, scored offline against the grader's two scores.

Drop the 0 to 1 number.

### Offline trial before any wiring

Run on logged items and essays with no runtime change, two lanes, repeated runs. Pass: the answer is not the same option or step nearly every time, it is stable across re-asks, order-swapped pairs flip with the swap, and it beats the difficulty-only baseline. If not, D-1377's defeater has fired.

## Ruling D-1490 and the consumer read (J-5819, 2026-12-12)

D-1490 (claude, under Travis's delegation; defeater: revisit if any consumer still lets a self-rating feed back as evidence) fixes the direction: a self-rating is an observation about his own state, kept apart from externally established outcomes, never used as evidence of capability, history kept. Read of the consumers:

- Drill rating: `core/drill_self_rating.py` writes `data/drill_self_rating_log.jsonl`; its only reader is `scripts/drill_self_rating_read.py` and `scripts/thick_introspection_read.py` (offline). The runtime never reads it (stated in `nodes/inner_monologue_node.py` near line 2396). No feedback path.
- Essay rating: `core/essay_lesson.py` `FELT_FEEDS_SELF_MODEL = False` (line 887), so `competence.record_drill_accuracy` gets the measured result only, with no predicted value and no calibration pair. The gap is a logged field, not an input. While `obs_grades` or `teacher_grade` is on, `predicted` is moved to the observer sink and nulled before anything else sees it. No feedback path while the constant stays False.
- Result: the defeater has not fired. The one risk is the constant being flipped later; any change to it must cite D-1490.
- Rules that follow for every arm below: ratings, forced choices and weakest-step answers are written as observations with their own provenance label ("his own estimate, before the outcome"); outcomes are written separately by the grader; no code joins them into a belief he reads, a competence figure or a reward. The offline join exists only in read scripts. History stays: rows are appended, never rewritten or dropped.

## Answers to the two questions (design position under D-1490)

1. Harder drill items: yes in design, as a later step. It changes the lesson, so it is not wired here. It is only proposed if the offline trial shows the forced-choice arm has no spread on existing items for lack of misses; the proposal then goes to /decide as its own question with the trial numbers.
2. Showing his own last attempts: the rule in "Where the D-0434 line is" stands as the design (whole episodes, most recent N of the same kind, no totals, no chosen misses). Because it touches D-0434, the founder's own line, it is not built until the founder has seen the trial result; nothing in the offline trial shows him anything.

Next step: the offline trial (no model call run here, Du is up; it needs a lane and is scheduled with the next down window or a free lane).

## Current State — verified 2026-12-16

- **2026-12-16** (F-7304): J-6035 ran 2026-12-16 (F-7304): forced-choice pick arms FAIL on falcon and hot; free-text arms spread but unlinked to outcome. D-1377 defeater fired for these models. Harder items / own last attempts still go to /decide; do not build a forced-choice rating on this evidence.
- **2026-12-12** (F-7065): J-6035: trial script scripts/lab_j6035_forced_choice.py built (branch jobrun/w5-lab-banks, commit 0d55a444), not run. 330 missed math items and 162 whole essays available; run needs two model lanes with Du down.

Design only, nothing built. D-1490 ruled direction; consumer read found no feedback path. Offline trial is next.
