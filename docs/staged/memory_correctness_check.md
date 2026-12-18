# Was that recall right? A check that can say wrong (J-5532, F-6766, D-1262)

> **Status: 🟡 PARTIAL (2026-12-09) — part B built, shadow, log only; part A planted test built, model seat not yet run (J-5847).**

```plan-state
stage: shadow
verified: 2026-12-13
next: J-6081 (F-7087): part B cannot reach 30 verdicts from replies (1 claim in 181); offline replay over all idle thoughts next, then decide on an idle shadow tap; J-5847 (part A seat) still owed. No wiring into recall_wager.settle.
```


Status: 2026-12-09, all section 6 recommendations approved. Part B built, shadow (see section 7). Part A: planted test built, seat not yet run (J-5847). Founder ruling in chat the same day: "Redesign".

## 1. What exists

| Piece | Where | State |
|---|---|---|
| Recall wager | `core/recall_wager.py` | Live (D-0495, D-0803). A confident SUSPECT or similar grade is scored against a constant, not against correctness |
| Store check `memcheck_store` | `core/recall_check.py` | Shadow. Asks whether each named word was ever in memory (164k words; half passes). Cannot say wrong (F-6766) |
| Later verdicts | `recall_wager.settle`, sources `tier3_model`, `tier4_user` | Built. Almost never arrives (1 of 387 rows, F-4508) |
| Served set per cycle | `core/recall_served_log.py` | Observe-only. Says which records were in front of me when I spoke |
| Lost wager to question | `core/wager_curiosity.py` | Shadow. A loss could become one question |
| Evidence recall | `core/evidence_recall.py` | A way for me to put a question to my own past |

`estate.py find` showed no plan for this.

## 2. What "right" can mean

Not truth about the world. A recall is a claim about my own past ("Travis said", "I planted", "the driftwood was"). It is wrong when the record of that past says otherwise. A claim about the world at large is not a recall and stays unscored.

Five kinds of accuracy stay separate (D-1492, Claude under Travis delegation 2026-12-12): source (did the record come from where the recall says), factual (does the record say it), temporal (is it the right time, and is a later record newer), contextual (does it fit the situation it was said in) and internal consistency (do my records agree with each other). Agreement between models is none of these and is never a score. This check scores factual-against-own-record and consistency; the other three are named so a pass is not read as covering them.

## 3. Design: two checks, both silent

Nothing from either check is shown to me (D-0434). The only effect is the one already built: a confident wager is lost, or not.

**A. The record check (what I said against what I had).**
1. Take only the sentences of my reply that claim a past event. No such sentence: unscorable.
2. Fetch records for each claim by a fresh search on the claim, plus the served set. Records from before the cycle, of events (not my own later retellings). Pass them whole; too many means several calls.
3. A seat other than the one that spoke answers one question per claim: do these records SAY this, say OTHERWISE, or not settle it? "Otherwise" needs a quoted line, checked in code to be in a record.
4. Outcome: any quoted "otherwise" = 0. All "say" = 1. Anything else = unscorable and nothing is fed.

The judge compares two of my own texts. It adds no fact about the world.

**B. The world check (the cleaner one, narrower).** When the claim is about where a thing is or what state it is in, and I later go there, the world store settles it in code: found as remembered, or not. No model. I meet it the way I already meet the world, by looking and finding. This feeds the same wager through `settle`.

B is real consequence but covers few claims. A covers more and depends on a model reading well, so it stays shadow until section 4 passes.

## 4. Test with planted wrong recalls (offline, before any wiring)

- 40 real records, hand-picked, each turned into a claim I might make.
- For each: one true paraphrase, and one wrong copy with a single change using words that DO exist in memory (swap who, which object, when, order, or yes/no). 80 claims.
- 20 more claims with no record either way (must come out unscorable).
- Run the old check and A on the same set.

Pass marks, fixed now: A calls at least 28 of 40 wrong copies wrong; at most 2 of 40 true ones wrong; at most 2 of 20 unrecorded ones anything but unscorable. The old check is expected to catch none of the wrong copies. Then hand-read 30 live shadow verdicts of "wrong" before D-1262 is reopened: fewer than 25 correct means it stays off.

## 5. Known limits

A false record makes a faithful recall count as right. A correction Travis gave later is a record too, and which one wins is not decided here. A claim never tested is not a correct claim.

## 6. Questions for Travis (answered, D-1492 and J-5846; see section 7)

1. Is "wrong against my own record" the meaning of wrong you want? (Recommended: yes.)
2. May a model seat compare my claim with my records, given nothing it says reaches me? (Recommended: yes, shadow first.)
3. When two of my records disagree, score it unscorable, or let the older event record win? (Recommended: unscorable.)
4. Build B first (small, no model), or A first? (Recommended: the planted test for A first, then B.)

## 7. Built (J-5846)

- Ruled: wrong means wrong against my own records; a model seat may compare, shadow; disagreeing records are unscorable; planted test first, then B.
- Planted test: `scripts/lab_recall_planted.py`, pass marks in the code. Frozen set in `docs/lab/recall_planted_data/` (untracked, sha256 pinned). It does not test retrieval.
- Old check on the same set, no model: 14 of 100 scorable; 2 of 40 wrong copies called wrong, 2 of 40 true ones called wrong.
- Part B: `core/recall_world_check.py`, switch `RECALL_WORLD_CHECK` (on, log only, `data/logs/recall_world_check.jsonl`). No feed into the wager; wiring the verdict into `settle` is a later flip. Loads at the next start.

## Current State — verified 2026-12-13

- **2026-12-13** (F-7134): J-6136: keep() no longer moves garden/study/wood place-module items (branch jobrun/w12-kept-items d897363a, unmerged); J-6135 repair run already covers the three split garden items.
- **2026-12-13** (F-7130): J-6128 built on branch jobrun/w11-world-stores (1d00dfb6): a kept sprig no longer moves a rooted plant and world_objects moves keep world_substrate in step. Live repair not yet run (J-6135).

- **2026-12-13** (F-7126) [SUPERSEDES the earlier note 'Run J-5847 when a seat is free' - where they disagree, this bullet wins]: J-6134: J-5847 ran; both seats failed the part A marks (falcon 8/40, gemma 15/40 wrong copies caught, 0 true ones called wrong); part A stays unwired. Only 19 of the 40 wrong copies are exclusive of their record (23 at most), so 28/40 was not reachable. Caught on the exclusive 19: falcon 7, gemma 12. Recommendation: drop part A as a wiring candidate; redesign only with a changed seat method, a new frozen set and marks fixed before any run. The earlier "run J-5847" next step is done.
- **2026-12-13** (F-7113): J-6112: offline replay over 85,602 idle thoughts gave 43 claims, 23 wrong verdicts, 0 correct on hand-read (store split puts thyme in the study, plus 2 mis-extractions). Bar D-1262 not met: check stays off and no idle shadow tap is worth building until the world stores agree (F-7113).

### What we have
- Part B `core/recall_world_check.py`, switch `RECALL_WORLD_CHECK` on, log only to `data/logs/recall_world_check.jsonl` (file does not exist yet at 2026-12-12: the code loads at the next restart); no feed into the wager.
- Part A planted test `scripts/lab_recall_planted.py`; frozen set in `docs/lab/recall_planted_data/` (sha256 pinned). Old check on that set: 14 of 100 scorable, 2 of 40 wrong copies caught, 2 of 40 true ones called wrong.

### What we need
- The model-seat run on the planted set (J-5847) against the pass marks in the code.
- A restart so part B starts logging, then rows in that log before judging it.

### What we're doing next
- Run J-5847 when a seat is free; then decide whether to wire the verdict into `recall_wager.settle` (a later flip, not done).
