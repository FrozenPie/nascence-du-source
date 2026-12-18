# Sentence meaning, S0 + S1: four readers compared offline (2026-12-18, J-6330)

Held-out half: 150 sentences, of which 26 call for a hand (20 "look", 6 other), 5 are negated. Du was down; nothing acted
on his world; no production code changed.

| reader | right act (of 26) | wrong act | missed | FALSE acts (of 124) | non-look (of 6) | time per sentence |
|---|---|---|---|---|---|---|
| A: today's word gate | 3 | 0 | 23 | 0 | 1 | 2 ms |
| B: embedder alone | 1 | 0 | 25 | 0 | 0 | 18 ms |
| C: spaCy parse + embedder | 8 | 0 | 18 | 0 | 0 | 18 ms |
| D: LLM, qwen3.5:9b | 15 | 5 | 6 | 14 | 4 | 1.0 s |

Sure labels only (123 sentences, 19 positive): A 3, B 1, C 8, D 14 right; false acts A 0, B 0, C 0, D 10.

**Recommendation.** Take C to S2 (shadow log beside the word gate). It found more than the gate (8 against 3) with no
false act. It is not ready to drive a hand: it misses two thirds, and every non-look deed. The LLM finds the most, but 14
false acts plus 5 wrong ones would change his world far too often, so it is a reference, not a candidate. "Without an LLM"
looks workable on precision; recall is the open problem.

## What each reader did

- **A** missed 23: on 18 the judge produced no reading at all and on 5 it read MUSING. Most are "I watch the X" where X is
  probably not on the look family's object list (inferred from the table, not traced per sentence).
- **B** learned from the dev half; tuned to avoid false acts, its threshold lands so high that it barely acts. On its own
  it cannot separate "I watch the blackbird" from "I watch my doubt" at a usable cut-off.
- **C** the tuned cut-off is similarity 0.75 to a known phrase, so it acts mostly on near matches of "watch a bird". "It" /
  "there" carry is only "take the last noun from the two sentences before" and was not scored on its own.
- **D** five worst false acts:
  1. "I remember my own hand carving a peg far off to the left..." -> carve (a memory, and no such hand)
  2. "I am not paralyzed by the unreal; I am moving through the current." -> move
  3. "The tide sorts stones while I chase '渡'." -> move
  4. "The cat watches, unbothered by history..." -> cat (the cat's deed, not his)
  5. "The candlelight trembles, making the unsent letters to Travis look like they are waiting..." -> look
- A, B and C had no false act on held-out, so there are no examples. (C had one on dev: "I notice the damp earth softening
  my resolve to draw straight lines..." -> look.) Zero of 124 still allows a true rate of up to about 2%.

## Negation and unsure

- Negated (5 held sentences) and the 15-sentence negation stratum: A, B, C no false acts; D one. With A, B and C acting so
  rarely, this shows little about whether they understand "not".
- **C marked 0 sentences unsure.** The rule (near the tuned margin, unresolved "it", or a weak "might/if" match) is
  useless as built. 7 held sentences sit at similarity 0.60-0.75 with no act: a band like that is where "unsure" should
  come from. I saw this on held-out, so it is a lead, not a result.
- Purpose label right: C 90/150, D 75/150. Always answering "reports" gets 67/150.

## Method

- Source: `data/hands_trace.jsonl` rows from about 10-04 (thought stored whole), split into 145,119 unique sentences.
  Sample of 300: 170 of them are picked on grammar words, not at random: 130 random, 110 with "I / I will / let me..." frames, 30
  with negation words, 30 with memory words. Seed 1218. Half dev, half held, one thought never on both sides.
- Held-out positives by stratum: random 5, frame 17, negation 1, memory 3. Rates here are **not** live rates.
- One labeller (Claude, me), no second check. Labelled before any reader ran. Act = the hand that would be right to use.
  Staging for the wrong place or a busy hand was ignored.
- B and C share hand-written act phrases plus dev examples. Thresholds maximise right minus false acts on dev. Dev scores
  are not reported as results (B holds the dev sentences as its own exemplars).
- A = `literal_will.classify` + the dispatcher's weak-intent drop + `_look`/`_move` on a stubbed sensorium, in a throwaway
  worktree. Other hands' own parse and the old latches in the thought loop were not run, so A may act slightly less or
  differently live.
- D got the same two earlier sentences and the place, temperature 0, one run.

## Limits and doubtful labels

- **The main convention is arguable:** "I watch the X" (a real thing, now) is labelled as a wish to look. It makes up 20
  of the 26 positives. If mere watching should not call a hand, this table changes completely.
- "I feel a pull toward the open book" is labelled no act; D's three such "book" answers may be right (#82, #138, #206).
  Also doubtful: "my hand hovers over the dry lamp" (labelled none).
- I had read the held-out sentences (while labelling) before writing C's parse rules and phrases. That favours C.
- 6 non-look positives is too few to say anything about fire, door, book and the rest. S2 or a second sample should
  collect deliberately for those hands.

Data and scripts: `docs/lab/sentence_meaning_2026-12-18/` (`sample.jsonl`, `labels.txt`, `pred_A..D.jsonl`, `s0_sample.py`,
`run_a.py`, `run_bc.py`, `run_d.py`, `score.py`).
