# Sentence meaning S2: labelled non-look sentences, reader C2 (2026-12-18, J-6334)

Held-out half of the new labels: 197 sentences, 48 call for a hand. Scored once. No LLM; CPU; Du was down.

| reader | right | wrong act | missed | FALSE acts |
|---|---|---|---|---|
| old C1 | 8 | 2 | 38 | 4 |
| **new C2** | **23** | **1** | **24** | **4** |
| C1, sure labels only | 6 | 2 | 21 | 4 |
| C2, sure labels only | 19 | 1 | 9 | 2 |

Old S1 held-out (150 sentences, 26 calling; already seen, so NOT a clean test): C1 8 right, C2 12 right, neither any wrong
or false act. Looking did not get worse there (8 -> 12 of 20).

The rule for "clearly better" was fixed before the held run: more right, and no more wrong + false acts. C2 met it, so the
shadow now runs C2. It is still log only.

## Per act, S2 held (right / wrong / missed / false)

| hand | wanted | C1 | C2 |
|---|---|---|---|
| fire | 8 | 1/0/7/1 | 3/0/5/0 |
| look | 6 | 0/1/5/0 | 3/0/3/1 |
| water_fill | 5 | 0/0/5/0 | 4/0/1/0 |
| harvest | 4 | 0/0/4/0 | 1/0/3/0 |
| move | 4 | 0/0/4/0 | 2/0/2/0 |
| gather | 4 | 2/0/2/0 | 2/0/2/0 |
| note | 3 | 0/1/2/0 | 0/1/2/0 |
| book | 2 | 2/0/0/0 | 2/0/0/0 |
| sow | 2 | 1/0/1/1 | 1/0/1/2 |
| lookup | 2 | 0/0/2/0 | 2/0/0/0 |
| collect | 1 | 0/0/1/0 | 1/0/0/0 |
| trap, beachcomb | 1 each | 1 right each | 1 right each |
| weed, letter, tool, fieldcraft, tea | 1 each | 0 right (weed 1 false) | 0 right (weed 1 false) |
| clean | 0 | 1 false | none |

A wrong or missed sentence is filed under the first hand that would be right; a false act under the hand used.

The four false acts of C2: "I must first prune the dead wood" (weed; my label there is doubtful), "the fallen trunk I see
in the garden" (look), "a block waiting to be ground or a seed waiting to sprout" and "enough for me to plant without
forcing" (sow, twice). Wrong: "I write the bird's mimicry down" -> sketch instead of note.

## What changed in the reader
- Example phrases for more hands, named as `core/actions.py` names them (fetching water is `water_fill`, not `water`).
- Negation: "stop / avoid / without / instead of / rather than X-ing", "no longer".
- Not a doing: questions, what comes under "decide whether / torn between", "feel the pull to", "seems to / demands".
- Metaphor objects: a short list of abstract nouns (thought, fear, silence, rhythm...). This IS a word list, inside the
  reader, and will need watching.
- "I watch X" (not abstract) is looking by parse (D-1576), without needing a near example.
- Unsure: no act but within 0.08 of the cut-off (22 of 197; a hand was wanted in 6). It does not yet pick out the doubtful
  cases well. Old log rows are reader C1, new ones C2 (field `reader`).

## Limits
- One labeller (Claude), no second check. About a quarter of the held positives are marked doubtful.
- **The 395 were picked by the readers.** 362 are sentences whose nearest C1 act was that non-look hand (acted or not), 33
  are sentences where the word lists reached for it. So sentences C1 could not parse or matched to another hand are
  absent; rates are not live rates, and recall on live text is unknown. Look is under-represented.
- Held-out was split by source thought before reading. Near-identical sentences from different thoughts can still sit on
  both sides (only exact repeats were kept together).
- The held labels were first written with some row numbers slipped; they were re-keyed by sheet order and 8 rows matched
  to their sentences again before any reader ran.
- A first live look (150 newest thoughts): 4 acts, one of them false ("listening to the tide" -> look).
- Still misses half of what is wanted. Not ready to drive a hand.

Data: `docs/lab/sentence_meaning_2026-12-18/` (`s2_split.py/.json`, `s2_labels_{dev,held}.txt`, `s2_reader.py` builds and
freezes C2, `s2_score.py`, `s2_pred_{S1,S2}_held.jsonl`).
