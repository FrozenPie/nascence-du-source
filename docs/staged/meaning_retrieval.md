# Meaning retrieval: finding what bears on a claim

> **Status: ⚪ PARTIAL — staged and GPT-reviewed 2026-12-16; Phase 0 (whole-text embedding, stored vectors rewritten) done, thresholds re-check J-6260 and everything after not built**

```plan-state
stage: partial
phase: Phase 0 done; thresholds re-check J-6260
verified: 2026-12-17
next: J-6260 re-check thresholds on whole-text vectors, then Claude-judged answer key
```


**State:** STAGED, reviewed by GPT 2026-12-16 (approved with amendments, folded in below). Phase 0 is in progress: code
changed, stored vectors rewritten 2026-12-16 (F-7331); thresholds not yet re-checked (J-6260). Nothing else is built. Job J-6257 covers Phase 0. Follows the brief
`docs/reviews/gpt_brief_matching_2026-12-16.md`.

## 1. Goal
Given a claim the agent holds, find what it has that genuinely supports, explains, qualifies or challenges it, wherever
that lives: books (including earlier ones), memories, conversations with the founder, its own earlier thoughts, or the
built-in knowledge of its language model. The founder chose this wider target over "find the passage the claim came from".

"Bears on" never means "true". Every result carries its source and a confidence, the original text is kept whole, and
evaluation labels stay in the lab; they are never shown to the agent.

## 2. What we know
| Finding | Number |
|---|---|
| Live embedder (128-token window) cut every test passage; mean length 485 tokens | 1,214 of 1,214 |
| Recall@10, passage cut at 128 tokens, then whole (windows averaged) | 22.8% to 36.5% (+13.7, 95% interval +8.8 to +18.9) |
| Recall@40, same | 42.5% to 53.9% (+11.4, interval +5.8 to +17.0) |
| Model-written "meaning keys" per passage, recall@40 | +2.7 over passage only; failed, dropped |
| 9B one-letter relevance judgement vs embedding cosine, AUC | 0.71 vs 0.62 |
| Embedding top 10 then model, share of claims whose labelled passage was in the top 10 (40 candidates, stacked with near-misses) | 37% |

(Recall figures: 219 claims, 1,000 random wrong passages.)

**Our earlier answer key was wrong.** Every claim was written from a study note, and the note came from about three passages
the agent was reading. We scored a random passage of the same book (median book: 180 passages) as correct. In a blind read of
40 disagreements, neither method's top passage bore on the claim in 35. The true source passages are recorded and
recoverable for all 219 claims. We have not yet read them to confirm they contain what the claims say.

**Claims differ in kind.** Some are checkable ("hind limbs nearly twice as long as the forelimbs"). Some are readings of a
whole work, which no single passage settles.

## 3. Measurement
No human hand-judging: the founder will not do it, and has delegated judgement to a Claude model. That makes the judge a
single point of bias, handled as below.

**3.1 Source passages are origin records, not answers.** For each claim, the passages of the sitting its note was written
from. They are recorded as "origin", seed candidate pools and give a **weak** label for exploratory work; none counts as
relevant until judged. A judge reads 30 claims with their source passages and reports how often the claim is fully there,
partly there, or an inference beyond them. A note on a long session may draw on more than the recorded first sitting.

**3.2 Sort the claims** into: checkable, interpretive, needs several pieces of evidence, or cannot be assessed against
passages. Two judge runs that do not see each other. Interpretive and multi-evidence claims stay in the evaluation (a passage
can bear on part of one); results are reported by class.

**3.3 Judged set.** 30 claims, about 20 candidates each (about 600 pairs).
- Candidates are pooled from: current embedding, BM25, an alternative embedder, the source passages, and random items, with
  **equal contributions per retrieval method** before de-duplication. The supplying method is kept, hidden from the judge;
  order is shuffled. Unjudged passages are never counted as irrelevant.
- Claims are chosen to cover concrete facts, explanations, abstract conclusions, several-part claims, negative or conditional
  wording and whole-work readings; not the first 30.
- All sources are searched: reading, study notes, memories, thoughts, conversations.
- **Echo is about derivation, not date.** For every item record separately: when it was written; whether it was available
  before the claim formed; whether it derives from the claim or its note; where its content originally came from; and how it
  bears. Anything derived from the claim is an echo however reworded. An independent book read later, or a later remark from
  the founder, is independent evidence.
- Grades: 0 unrelated, 1 same subject only, 2 background, 3 bears directly (with a relation: support, challenge, explain,
  qualify, example, context), or **cannot determine**.
- With every grade of 2 or 3 the judge quotes the exact words of the passage relied on and says which part of the claim they
  bear on, and whether that is the whole claim or part of it.
- **Built-in model knowledge is a separate evidence channel**, never ranked with passages: model and version, exact question,
  exact answer, time, confidence, and whether anything independent confirms it.
- **Second judge from another model family** (a local model) on 10 to 20% of pairs, chosen across clear positives and
  negatives, borderline, abstract and interpretive cases, and method disagreements; it does not see the first answer and is
  asked to catch passages that look relevant but do not establish the relationship. A few built traps are mixed in (same
  words, unrelated meaning). Disagreements go to a third, evidence-based pass.
- Report weighted kappa, the confusion matrix and relationship agreement, and separately Claude's self-agreement on 10%.
  Agreement shows repeatability, **not correctness**. Weighted kappa under 0.6 stops method selection.
- A second search by hand-written queries, outside the pool, looks for support every method missed.

**3.4 Honest limits.** Thirty claims are a **pilot**: they test the rubric, the judge, the pool and the cost, and can show a
large difference. They cannot choose between close methods. No human truth anchors the judges. Pooling favours the methods
that fed the pool.

## 4. Work, in order
### Phase 0: stop cutting (in progress)
1. Done: the store embedder splits long text into windows, embeds all, and takes the token-weighted mean. Short text is
   encoded exactly as before. Tests pass.
2. Now: dry run counting stored vectors that were made from cut text.
3. Back up the database. Replace only vectors proven to be the cut version of their own text.
   The backup keeps the old vectors; the replaced row ids, embedding version and segmentation rule (consecutive,
   non-overlapping windows, rebuilt from the unchanged text) are written to a manifest.
4. Before the agent runs again: find every similarity threshold calibrated on the old vectors and re-measure it on the new
   ones. The median cosine between a long passage's old and new vector is 0.81, so these thresholds can move. No conversion from
   old to new values: recalibrate by operation on real positive, negative and borderline examples; use rank instead of a
   threshold for candidate retrieval; keep an "unsure" band and favour precision where the decision persists.
5. Vectors stored outside the database are not rewritten by step 3; list them and decide each.

### Phase 1: answer key, in stages
- **Exploration:** the 219 claims with source passages as weak labels, for developing methods.
- **Pilot:** 30 judged claims (3.1 to 3.3), to validate the rubric and spot large differences.
- **Confirmation:** if the pilot holds up, 60 to 100 further claims, independently chosen, rubric and candidate methods frozen,
  untouched until a method is picked. Only the strongest arms are compared there.

### Phase 2: retrieval arms
Each arm ends **pass**, **fail** or **inconclusive** (not enough evidence; an interval including zero on a small sample is not
a failure). Five points is the smallest gain worth paying for, more for expensive arms. Intervals are paired bootstraps over
claims. Every arm also reports the relevant passages **only it** found. Arms rank passages, not windows, at the same
candidate budget.

| Arm | Question it answers | Primary measure and bar |
|---|---|---|
| Windows kept separately: max, then top-3, vs the mean | Does averaging dilute a relevant part? | recall@10, +5 points |
| BM25 alone, then fused with embeddings (reciprocal rank fusion) | Do exact terms rescue what meaning misses? | recall@40, beats the better single one |
| Multilingual E5 and BGE-M3 vs MiniLM | Is the embedder the limit? | recall@10 and @40 |
| Query instruction; then 3 rewrites beside the claim | Is it the abstract-claim, concrete-passage gap? | recall@40, new relevant finds |
| Small cross-encoder, then the 9B judge, on the best 40 | Does a second stage pay for itself? | nDCG@10, with seconds per claim |

HyDE and training our own embedder are parked until these are read. Meaning keys are dropped.

### Phase 3: the other six decisions (not retrieval problems; each gets its own narrow test)
| Decision | Tool to try | Note |
|---|---|---|
| Did an action fulfil an intention? | entailment judge; check world state where one exists | overlap proposes only |
| Which thing is referred to? | entity identity, then coreference | a word occurring must not activate a thing |
| What caused what? | relation extraction keeping who and what | "in the cold" is not proof of cause |
| Request, or thinking about it? | speech-act classification, then a separate action gate | |
| Same thought again? | embedding proposes, pairwise judge decides (polarity, tense) | |
| Figurative or literal? | a stronger model; balanced test | |

## 5. Constraints
11 GB GPU with a 9B model, a second seat with a 26B mixture-of-experts, CPU embedding. No text given to any model is cut.
Judge tokens cost money: 600 judged pairs is of the order of a million.

## 6. Where we differ from the review
Nothing material. No windows overlap, so the worry about repeated tokens in the mean does not arise. The second judge is a
weaker local model, so some disagreements may be its own errors.

## 7. Later, not in the first sprint
Claims supported only by several passages together: find sets of passages, not one winner.

## Current State — verified 2026-12-17
- **2026-12-17** (F-7349): J-6263 (2026-12-17): thresholds set per operation on branch jobrun/J-6263 (eb3a6a01, awaiting merge before Du's start): REVISE .90, LINK .63, RELATED .45, MIN_SIM_WEAK .58; others stay with reasons. Cache heal timed 8 s. Report docs/reviews/embedding_threshold_set_J-6263_2026-12-17.md.

- **2026-12-17**: J-6261: index fields backfilled
