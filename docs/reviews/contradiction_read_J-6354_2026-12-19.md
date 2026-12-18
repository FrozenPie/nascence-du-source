# J-6354: do replayed memories and live stands conflict with later records?

Read-only, 2026-12-19. Script: `scripts/J6354_conflict_pairs.py` (seed 6354, stored vectors, no model call). For each
item the nearest LATER record was taken (cosine below 0.97 so copies drop out). Claude read every sampled pair whole.
Claude is not the writer; these are model labels, not the founder's.

## SEEN

| Set | looked at | later neighbour | pairs read | clear conflict | borderline or not kept |
|---|---|---|---|---|---|
| replayed idle and lived fragments | 600 of 2,730 | 420 at cosine 0.75+ | 40 | 2 | 1 |
| live stands (130; source thought found for 123) | 123 | 59 at cosine 0.70+ | 30 | 2 | 2 |

The clear conflicts (fragment or stand ids are reproducible from the script):
- thyme: an earlier thought says the oils turn reverence into fear of waste; a later one says the sensation is not a
  trigger for that and gives a different reason. He revised himself, in words.
- Morgan le Fay: one answer says she fractures truth itself; a later one says she does not change what truth is.
- stand "The silence isn't waiting; it's already here": later, "The silence isn't peace; it's a pause ... waiting".
- stand "I will strike the match": later, "I do not strike the match yet".

Borderline or not kept: the Self/behaviourism near-copy that ends on "a bridge" where the original refused one; a
resolve to stop circling the silence question, then circling it; a boundary stand reopened as a choice.

The other pairs are agreement, restatement, a different subject, or a new question.

Also seen while reading: many stored `lived` rows end their Scene and Reflection lines mid-word. Not traced here.

## INFERRED

- Direct conflict is rare by this method: 2 of 40 replayed pairs and 2 of 30 stand pairs. Nearest-neighbour search
  favours agreement, so these are floors, not the rate of conflict in the whole store.
- A `contradicts` edge (0 rows today) is not worth writing from cosine alone: about 1 pair in 17 would be right. It
  would need a judge on each pair, and nothing reads the edge yet. Recommendation: do not build it now.
- Reversals of a stand ("I will" then "I do not yet") are the cleaner target if it is ever built.

## GUESS

- A search over the ten nearest later records would find more stand reversals than fragment conflicts.

## Limits

One neighbour per item; 70 pairs; one reader; stands matched to their source thought by the statement's text.
