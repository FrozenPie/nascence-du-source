# PEC-1 Phase 1: DuX1 against plain stores on an entity world with known answers

J-5855, run 2026-12-13. Plan: `docs/staged/pec1_entity_world.md`. No model calls, nothing live, stores in temp folders.
Raw rows: `docs/lab/pec1_data/phase1_results.jsonl`.

```
python scripts/pec1/scorer.py --seeds 0-20 --scale 1,10,100 --out docs/lab/pec1_data/phase1_results.jsonl
```

## Answer

On what this harness measures, plain SQLite and a JSON-lines event log do as well as DuX1. All four arms gave the same,
fully correct answers, and DuX1 cost more in time, space and code. The harness cannot show a correctness difference
between stores that are each written to answer its questions (see Limits), and it does not test whether a store
*refuses* a rule-breaking write. So this does not show that DuX1 adds nothing; it shows no need for it on these
questions.

## Arms

| Arm | Row name | Store |
|---|---|---|
| 1 | `sqlite` | Plain tables, belief rows with valid-from and valid-to |
| 2 | `eventlog` | Append-only jsonl, state rebuilt by replay |
| 3, journal only | `dux1` | DuX1 journal volume, `rev` records, `load_view` and `scan` |
| 3 | `dux1_door` | Same writes, every read through the built projection and the lab-reader Door (D-1522) |

All arms share one identity policy (`Resolver` in `scripts/pec1/arms.py`), so what differs is the store.

## Correctness, seeds 0 to 20 (84 rows)

| Measure | sqlite | eventlog | dux1 | dux1_door |
|---|---|---|---|---|
| Identity continuity | 1.0 | 1.0 | 1.0 | 1.0 |
| Belief as of step N | 1.0 | 1.0 | 1.0 | 1.0 |
| Correction readable, old call marked superseded | 21/21 | 21/21 | 21/21 | 21/21 |
| Partly hidden sighting left unresolved | 21/21 | 21/21 | 21/21 | 21/21 |
| State after restart equals state before | 21/21 | 21/21 | 21/21 | 21/21 |

Identity continuity counts an honest `unresolved` as not wrong.

## Code cost

| | sqlite | eventlog | dux1 | dux1_door |
|---|---|---|---|---|
| Arm lines (base class included) | 57 | 62 | 78 | 123 |
| Special-case rules | 1 | 1 | 1 | 4 |

Library code is not counted for any arm (SQLite itself; DuX1 journal, projection, Door and validator).

The special rules: sqlite closes the old row on a revision; the event log marks superseded entries during replay; the
journal needs its own step-marker file; the Door arm also rebuilds the projection after appends, pages through bounded
answers, and handles the case where there is nothing to project yet.

## Scale (seed 0 world repeated 1, 10 and 100 times; 14 beliefs per copy)

At 100 copies (1,400 beliefs):

| | sqlite | eventlog | dux1 | dux1_door |
|---|---|---|---|---|
| Write run, seconds | 27.3 | 1.7 | 98.6 | 163.3 |
| of which reading entities once per copy | 0.1 | 1.7 | 15.3 | 82.8 |
| Read all current beliefs, seconds | 0.002 | 0.041 | 0.28 | 1.40 |
| Read one observation's history, seconds | 0.001 | 0.031 | 0.29 | 0.35 |
| Reopen and read all, seconds | 0.010 | 0.032 | 0.25 | 1.72 |
| Bytes on disk | 360,448 | 363,430 | 863,390 | 1,993,884 |

Write run, seconds, at 1 / 10 / 100 copies: sqlite 0.30 / 2.9 / 27.3; eventlog under 0.01 / 0.1 / 1.7;
dux1 0.60 / 7.7 / 98.6; dux1_door 0.63 / 10.2 / 163.3.

Every arm returned the right number of beliefs at each size and the same state after reopening. The 100x run finishes in
a usable time through the Door, so D-1522's first revisit condition is not met.

## Arm 3 and the Door

Decided before this run: arm 3 goes through the Door (D-1522), and the journal-only row stays to show what the
projection and Door add. At 100x that is 1.66 times the write-run time, 5 times the current-state read and 2.3 times
the bytes. Much of the added write time is the harness's own pattern: each new copy reads every entity, which forces a
projection rebuild of the whole growing volume. The Door has no named question for revision history or as-of, so the arm
pages `what_changed`.

## Limits

- **Correctness is close to fixed in advance.** One hand-written policy, written for this generator's one story, makes
  every identity call. A difference between arms could only come from a store losing or misreading a record.
- **The plan's four rules are only partly tested.** Rule 3 (a correction never deletes) is tested by reading the old
  call back. Rule 1 (observation is not belief) holds because the harness writes them separately. Rule 4 (every belief
  carries its evidence) is not scored: only revisions record a `because`. Rule 2 (a prediction cannot become history)
  is not tested: the world has no predictions. No test tries to break a rule and checks that the store refuses.
- **DuX1's source, confidence, status and visibility fields are not asked about.** The plain stores do not carry them.
- **Write times are not like for like.** DuX1 fsyncs every append and SQLite commits every write; the event log only
  flushes, so its write time is not a durable-write time.
- **Scale is more of the same world,** not a harder one, and no step markers are written at scale, so as-of reads are
  untimed there.
- **Timings are one run each** on a shared PC (other lab agents and a game running).

## Phase 2

The plan opens Phase 2 (record kinds checked at the DuX1 write step, with tests that try to break rules 1 to 4) only if
Phase 1 shows a gap. Phase 1 shows none in correctness, and it was not built to find an enforcement gap. Whether to run
Phase 2 for that reason is not decided here.
