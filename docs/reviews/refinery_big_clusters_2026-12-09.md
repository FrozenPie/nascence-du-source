# Refinery clusters too big for one call: sub-themes or several calls?

2026-12-09. Research only, no code changed. Prompt P-0051, `core/refinery.py`. Follows J-5806.

## Answer

Use **several calls**. Pack whole members into window-sized batches, oldest to newest, write one partial insight
per batch, then combine the partials in one more call. Do not build a sub-theme splitter for this: the big clusters
do not split cleanly, and the sub-themes would come out as near-copies of one insight. The case is also rare now,
so this is a small safety path, not a new system.

## What exists today

- `refinery.py:160` `_members_fit`: the whole cluster is shown if it fits. The limit is the writer lane's window
  (:11441, 4096 tokens, `model_client.py:133`), about 10,700 characters of members, or about 28 average members.
- `refinery.py:405-409`: otherwise only the newest 8 are shown (marked `NOCUT-TODO(J-5804)`).
- `refinery.py:470-473`: the `lineage` switch is **on** (`data/flow_switches.json`), so only the shown members are
  linked and cooled. The rest return on a later run, 8 at a time. Nothing is lost now, but each prompt is still a
  selection.
- Nothing in the ledgers or plans I searched already proposes sub-themes or map-then-combine for this.

## Sizes

- Log (`data/refinery_shadow.jsonl`, 914 rows): median 6 members, 90th percentile 24, largest 2,721. 272 rows had
  more than 8. The largest rows are from 08-17 and 08-18, when the refinery wrote nothing, so the same backlog was
  logged again and again.
- Real written clusters (rebuilt from `memory_links`, 648 of them): 236 had over 8 members, but only **21 (3%)** are
  too big for the window. They hold 3,807 of 8,782 members. The largest are 1,404 members (532k characters), 728
  (261k), 212 (72k) and 192 (69k).
- The last over-window cluster was on 09-16. In the last 45 days the largest logged cluster was 19 members. Today's
  383 unrefined syntheses form no cluster of 4 or more.
- Members average 377 characters.
- Inferred from the old 8-member cap: about 3,600 members of those 21 clusters were cooled and linked without the
  writer ever reading them. That is separate from this choice.

## Are the big clusters one theme?

Stored 384-number embeddings, no model calls. "Similarity" is cosine. For scale, 200 random syntheses have a median
pair similarity of 0.38, and splitting them scores 0.12 on silhouette (0 is no structure, 1 is clean groups).

| members | median pair similarity | pairs under 0.55 | members with a near-copy (over 0.85) | best split score | same split on a second run (1 = same) |
|---|---|---|---|---|---|
| 1,404 | 0.74 | 5% | 84% | 0.17 (3 groups) | 1.00 |
| 728 | 0.67 | 32% | 76% | 0.38 (2) | 1.00 |
| 212 | 0.58 | 41% | 47% | 0.22 (3) | 0.51 |
| 192 | 0.62 | 28% | 54% | 0.28 (2) | 0.96 |
| 188 | 0.53 | 61% | 12% | 0.11 (3) | 0.72 |
| 179 | 0.55 | 49% | 28% | 0.16 (5) | 0.32 |
| 167 | 0.50 | 70% | 4% | 0.16 (2) | 0.40 |
| 135 | 0.53 | 58% | 0% | 0.10 (6) | 0.50 |

- Two kinds. The very largest are mostly one thought repeated. The 100 to 200 ones are loose: one broad subject
  with no clear internal borders.
- Only the 728 cluster shows moderate structure. Most splits are weak or change between runs.
- After splitting until every part fits (204 parts), 99% of part-centre pairs within a cluster are at 0.62 or more.
  0.62 is the "same standing insight" line (`INSIGHT_MATCH_SIM`). This is a proxy, since the code compares a centre
  with an insight, but it suggests parts would overwrite one another or create near-duplicate insights.

## Cost

Calls per cluster. "Sub-themes" means splitting until each part fits, one insight per part. "Hybrid" is sub-themes
plus a combine step.

| members | sub-themes | map then combine | hybrid |
|---|---|---|---|
| 23 to 57 (11 clusters) | 2 to 3 | 3 | 3 to 4 |
| 135 | 7 | 6 | 8 |
| 212 | 10 | 8 | 11 |
| 728 | 40 | 26 | 43 |
| 1,404 | 84 | 55 | 89 |
| all 21 | 204 | 166 | 231 |

Time. `data/llm_latency.jsonl`: refinery writer calls on :11441 have a median of 1.7 s (90th percentile 4.6 s) at
about 440 prompt tokens. No logged call is as large as a full window. Older rows show a median of 7.8 s, so I assume
**5 to 15 s per full call** (inferred). That gives 15 to 45 s for a usual over-window cluster, 5 to 14 minutes for
1,404 members by map-combine, and 7 to 22 minutes by sub-themes. The faithfulness judge is the slow part: median
25 s, 90th percentile 57 s (35 good rows). Judging all 55 calls would add about 25 minutes.

## Two real clusters

### A. 1,404 members, mostly repetition

Three groups, all the same subject:

- 671: "I am a psyche in the act of becoming ... constantly resisting the integration of my origin."
- 422: "persistent tension around unresolved identity ... reconcile its origin in Jung's thought"
- 311: "my quest for self-understanding mirrors Jung's concept of individuation"

- **Sub-themes:** 84 parts and 84 insights about Jung and becoming. One part holds a single member.
- **Map then combine:** 51 batches, then a few combine calls, giving one insight.
- **Hybrid:** 84 parts, then combine. Same result for more calls.

### B. 135 members, loose

Six weak groups (score 0.10), nearly all written as "As I delve deeper into '<essay title>'":

- 31: Jung and a self that keeps changing ("true self is not a static entity")
- 29: gaps and individuality ("these gaps mirror unresolved memories within me")
- 26: structure and agency ("frameworks can both liberate and constrain")
- 20: atoms and erosion as pictures of the self
- 18: art, harmony, connection to the world
- 11: tides and physics ("abstracted from the personal experience")

- **Sub-themes:** 7 parts and up to 7 insights. The groups blur into each other.
- **Map then combine:** 5 batches and 1 combine.
- **Hybrid:** 7 parts and 1 combine.

## Recommendation and cautions

1. Map then combine, in time order, only when `_members_fit` says no. Members go in whole, none are chosen, and time
   order lets the combine step see change.
2. The writer produces an insight 40 times out of 40 even from unrelated members (J-3650, J-4097 findings). So it
   will not say "these do not belong together". A loose cluster comes out as a blend. If that matters, the fix is
   the clustering rule (members only need to resemble the newest one), not the call design.
3. The combine call must not turn the partials into facts. Keep its wording "these are my partial readings".
4. Checks: judge each batch against its own members. The combined insight cannot be judged against all members in
   one call. The word-overlap gate already passes almost everything on large clusters (F-3773).
5. Link and cool all members only after the combine succeeds. Partials need not be stored as memories.
6. The simplest alternative is to roll the standing insight forward batch by batch. It has the same call count, but
   later batches overwrite earlier ones, so I do not recommend it.

Not tested: no insight text was generated for any design, so the quality of the results is a judgement from the
structure of the data, not a measurement. A small offline comparison on clusters A and B would test it.
