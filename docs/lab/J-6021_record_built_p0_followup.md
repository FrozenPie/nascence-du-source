# J-6021: record-built P0 follow-up (26B second reader, the false "against" answers)

Date 2026-12-13. Lab only, Du down; nothing in `core/` or `nodes/` changed and no registered prompt changed.
Script `scripts/record_built_p0b_j6021.py`; rows and `measures.json` in `docs/lab/J-6021_data/`.
Both lanes at temperature 0.2, thinking off, both texts whole. Record-built (R) form of J-5952 throughout. The 26B
(gemma-4-26B-A4B on :11442) was given the schema generated from the link vocabulary (verdict enum, why).

## 1. The 26B as second reader on the 35 hand-labelled pairs
| | hot lane (J-5952 r1, r2) | 26B old wording (seeds 5909, 5910) | 26B new wording (5909, 5910) |
|---|---|---|---|
| exact agreement with hand (of 35) | 27, 29 | 27, 27 | 27, 27 |
| bears-or-not agreement (of 35) | 33, 32 | 33, 32 | 32, 32 |
| answers that did not parse | 0 | 0 | 0 |
| mean seconds per call | about 5.1 | 22, 18 | 22, 18 |

- 26B against hot lane: exact 26 to 29 of 35, bears-or-not 33 to 35. 26B against itself: 34 of 35 (hot: 32 of 35).
- The 26B is not closer to the hand labels than the hot lane, and is about 4 times slower.
- It says `unclear` on 4 or 5 of 35 (S112, S78, S98, S97 among them) where the hand label is does-not-bear or bears
  in some other way; the hot lane never said `unclear` on these.
- Both families answer `against` on S22 (hand: bears_other) and S39 (hand: supports).

The 26B is the second, different-family rater. It reads under the same prompt as the hot lane, so it is not a blind
hand label; the 35 labels are still one Claude model's, and no founder labels exist.

## 2. The "against" answers
**Correction to J-5952:** "none real by hand" does not hold. Of the 10 linked pairs the hot lane called `against`
(R run 1), only 3 had a hand label (S22, S39, S114). The other 7 had not been read. I read all 10 in this job
(Claude Sonnet 5.5, **not blind**, the model answers were on screen; mostly from the relevant sentences of each
passage, not the whole passage):

| Read | Pairs |
|---|---|
| not against | S14, S22, S39, S104 (a different crop), S114 |
| real | S79 (claim: the argument is weakened by no first-hand knowledge; passage: it is not), S35 |
| contested | S34 (the passage quotes Hale against the claim inside a text that argues the other side), S61, S74 (the held item is a question and the passage answers it) |

So the false share is about 5 of 100 linked in that run, with 2 to 5 of the 10 defensible. Outside the linked set, the old wording also called HN10 `against` in both runs
(hand: supports), and the new wording still does. The 26B (seed 5909, old
wording) disagrees on S79: it answers `for`, and its why does not take in the passage's "this lack ... does not
diminish" clause.

**Wording change tried** (only the `against` line of the choices):
> A and B cannot both be right about the same thing: A says something about the very subject, time and case that B
> speaks of, and it denies what B claims. If the clash only shows after a step I add myself (a different time, place,
> object or emphasis, or something I infer that A would imply), it is not against.

| hot lane, all 130 | old r1, r2 | new r1, r2 |
|---|---|---|
| `against` among the 100 linked | 10, 6 | 5, 7 |
| of the 5 read as not against, still `against` | 5, 2 | 0, 3 |
| of the 2 read as real, still `against` | 2, 2 | 2, 2 |
| planted reversed claims caught (of 7) | 7, 7 | 7, 7 |
| exact agreement with hand (of 35) | 27, 29 | 29, 28 |
| controls does-not-bear (of 15) | 15, 15 | 15, 15 |

- **Not shown to help.** The drop (mean 8 to mean 6 of 100) is inside the gap between two runs of either wording.
- It does not hurt what was measured: all 7 planted positives are still caught on the hot lane. The planted claims
  are blunt reversals written by me, so they show only that the wording has not stopped `against` being said.
- On the 26B the wording changes nothing on S22 and S39, and it missed one planted reversal once (HN12, 6 of 7).
- One hot answer under the new wording hit the 600 token limit (S104).

## 3. What this means for P1
Nothing here blocks P1 (renderer, handle table, parser). P1 should keep the `against` gloss as data that comes from
the link type, so it can be swapped; this set is too small to choose between the two lines. A false `against` is
stored as one reader's reading with its rater id, so a later second reading can disagree with it.

## Limits
One book for most arrivals, 35 labels, two seeds per arm, the 26B run used one server with other wave work possible
(timings are not a benchmark). The 130-pair sample is the J-5952 one. Live data was read only (the hashes of
`arrival_links.jsonl`, `frontier.json` and `memory/nascence.db` were the same before and after).
