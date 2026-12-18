# PEC-1: a ground-truth entity world to test DuX1 against plain stores

```plan-state
stage: idea
phase: Phase 0 and Phase 1 done and reported (docs/lab/pec1_REPORT.md, F-7143): no correctness gap between SQLite, event log and DuX1, DuX1 costs more; store-side enforcement of rules 1-4 untested
verified: 2026-12-13
next: No open job. Phase 2 opens only on a shown gap and none was shown; running it to test enforcement is undecided
```

Staged 2026-12-02 from chat (T-0217, I-0229). Source: the GPT thread "Programming a new way with GPT"
(`C:/AISaves/Programming a new way with GPT.txt`, 6,521 lines; PEC-1 at lines 6153-6230, the two-implementation
test at 3154-3194, "don't build a language first" at 5167-5192, prohibitions at 6294-6320, Perplexity's reply at 6485-6521).
Related: [jsondu](jsondu.md) (the format under test), [cat_dux1_subject](cat_dux1_subject.md) (the real entity case),
[perceptual_identity](perceptual_identity.md) (Du deciding sameness himself), [object_epistemic_loop](object_epistemic_loop.md),
[world_store_write_fence](../completed/world_store_write_fence.md) (the write fence that exists).

> **Status: IDEA, for a later date (founder, 2026-12-02).** No code, no live change, nothing Du reads.
> The thread was read in part (about 1,100 lines plus every heading). Its literature survey (sections 2.1-2.9)
> and experiments A-J were not read; read them before Phase 1 is designed in detail.

## 1. What already exists (searched 2026-12-02: code, ledgers, estate cards)

- **A write fence is built and live.** `core/profile.py` `guard_path()` (J-0610, 2026-09-05; widened J-1797, J-1815,
  J-1821, J-1867) refuses writes to `data/` from any process that has not called `mark_live()`. Tests:
  `scripts/_test_store_write_fence.py`, `scripts/_test_j1797_buses_write_fence.py`. The Ember rows (F-6339, D-1244)
  were written 2026-07-03, two months before the fence. So the thread's "single write gateway" is mostly here already.
  What the fence does not do: check the *kind* of a record or who it is written as. Not verified here: whether
  `memory_fragments` writes and `commitment_trials.jsonl` are both behind `guard_path` today (Phase 0 item).
- **DuX1** (lab only) already has revisions, withdrawn records, source and confidence, and door questions. It is the
  "canonical representation" the thread asks for, in early form. Tests: `tests/test_dux1_*.py` (11 files).
- **The cat tuple test** (`docs/lab/dux1_cat_REPORT.md`) is the real-data version of this question and has no ground
  truth: 14 hand-checked agreements for the grey cat, 0 of 11 for the tom. PEC-1 exists to supply the ground truth
  that test lacked.
- **T-0107** (2026-10-29) logged GPT's earlier, similar tuple ideas (separate state, event, relationship, interpretation).
- **Not found anywhere:** a synthetic world with known answers for entity identity; property-based or generated tests
  (no `hypothesis` import in `core`, `nodes`, `scripts`, `tests`); any bitemporal store.

## 2. The question

Does DuX1 handle persistent entities, corrections and history better than a plain store, on a problem where the right
answer is known? The thread's own rule holds: **the new design does not have to win.** If plain SQLite does as well,
that is a result, and it tells us where DuX1 is not needed.

The four rules under test (from the thread; enforced by the store, not remembered by the writer):

1. An observation is not a belief.
2. A prediction cannot become history without an explicit step.
3. A correction never deletes the original.
4. Every belief carries its evidence trail.

## 3. The experiment

**World (generated, seeded, no LLM, not Du):** three similar entities, four or five places, a few lasting attributes,
a few relationships. A script emits an observation stream and keeps the true answer for every step.

**Sequence:** observe A; observe B; A moves; a partly hidden observation; a misleading look-alike of A; A absent for a
long stretch; C arrives; new evidence contradicts an earlier identity call; the store must revise; restart and rebuild
state from disk.

**Arms (same stream, same outward questions):**

| Arm | Store |
|---|---|
| 1 | Plain SQLite tables (entity, observation, link) |
| 2 | Append-only event log, state rebuilt by replay |
| 3 | DuX1 volumes through the existing door |

A graph or hypergraph arm is in the thread; add one only if arms 1-3 leave a question open.

**Scored against the generator's truth, by script, not by a model:**

- identity continuity (right entity per observation, including the look-alike and the return after absence)
- correction: the earlier wrong call is still readable after the fix, and marked as superseded
- "what was believed at step N" answered correctly after later corrections
- uncertainty: an unresolved observation stays unresolved instead of being forced onto an entity
- state after restart equals state before
- cost: lines of code and special-case rules per arm; time and size as the world grows 10x and 100x

## 4. Phases (proposal, not ruled)

- **Phase 0, cheap, no ruling needed.** (a) Read which stores are behind `guard_path` and which are not, with the Ember
  writers as the test case; record a finding. (b) Write the seeded world generator and truth file under `scripts/pec1/`,
  output under `docs/lab/pec1_data/`.
- **Phase 1.** Arms 1-3, the scorer, one report in `docs/lab/pec1_REPORT.md`.
- **Phase 2, only if Phase 1 shows a gap.** Record kinds (observation, belief, prediction, historical event) checked at
  the DuX1 write step (`scripts/dux1/validate.py`), with generated tests that try to break rules 1-4.
- **Not in this plan:** a programming language, a runtime, the six file types the thread proposes, self-changing
  architecture. A language is reconsidered only if Phase 2 finds a rule that Python plus DuX1 cannot enforce.

## 5. Questions for the founder, when this is picked up

1. Should PEC-1 run before or after the DuX1 entity build order (D-1241) is ruled? Its result could inform that ruling.
2. Is one short read of OpenCog Hyperon / MeTTa (how it handles time and provenance) wanted first? The thread calls it
   the closest prior art (lines 3297-3355).
3. Should the generated world resemble Du's (cats, study, garden) or stay abstract? Abstract keeps Du's data out entirely.

## 6. Not done, not verified

- Nothing built. No job is in progress.
- The claim that the fence would have stopped the Ember writes is inferred from dates and the fence's design, not tested.
- The thread's grading of the project (its first 2,000 lines) was not assessed and is not relied on here.

## Current State — verified 2026-12-13

- **2026-12-13** (F-7143): J-5855 done: Phase 1 run and reported in docs/lab/pec1_REPORT.md (merge b1fa330c). No correctness gap between SQLite, event log and DuX1; DuX1 costs more; store-side enforcement of rules 1-4 was not tested, so whether to run Phase 2 is undecided.
- **2026-12-12** (F-7061): J-5855: arm 3 Door question decided (D-1522) and built as dux1_door on branch jobrun/w5-pec1 (2d72245f, not merged). Scale run 1,10,100, seeds 0-20 and docs/lab/pec1_REPORT.md still not done: another window held the cpu lab lease.

- **2026-12-08**: J-5716 done: commitment_trials writers fenced (merge 26988f19), live at next Du restart.
