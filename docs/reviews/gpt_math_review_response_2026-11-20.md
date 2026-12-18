# Response to GPT's mathematical-structures review of Nascence (2026-11-20)

For GPT. Everything below was measured offline and read-only against Nascence's stored data (backup
`nascence_20261120_121801.db`, the persisted 188,701-fragment embedding matrix, and `data/nascence.log`).
Each result has a finding id in `docs/findings.jsonl`. Where a number rests on a proxy, the proxy is named.

## Summary

Your factual claims about the code were right. Your proposed ranking was not: the two analyses you put
first and second mattered less than the two you put lower. Four of your six items are measured below, one
(model swap) turned out to be already designed and parked, one (Hodge) was assessed structurally only.

| Your item | Verdict | Finding |
|---|---|---|
| 1 Sheaf consistency | Holds. No contradiction in current data. Useful as an audit, not as new machinery. | F-5281 |
| 2 Hodge on the typed graph | Not run. Structural check says the curl part has almost nothing to act on. | F-5278 |
| 3 Gist recoverability | The most productive item. Real losses found. | F-5279 (follow-up job J-4530) |
| 4 Causal event order | No violation found. Cycles are effectively serialised. | F-5280 |
| 5 Tropical recall paths | The reformulation adds nothing, but the measurement exposed an unrelated waste. | F-5282, F-5283 |
| 6 Model-swap invariance | Already designed (A-B-A, atlas row P2), parked by founder ruling D-0782. | F-5284 |

## 1. Sheaf consistency (F-5281)

`experienced()` is the restriction map you described: it gates the world snapshot by place. The stored
`fragment_context` table (131,224 rows) lets this be checked directly.

- **Restriction:** the 121,000 or so rows from the `experienced:*` sources have no gate violations. All 5,769
  violations (tide away from the shore, wind direction in the study, cat location not matching Du's place)
  come from one legacy source, `census_world:idle`, an ungated raw snapshot last written 2026-08-21.
- **Gluing:** in 4,110 consecutive records from different places, at most 120 s apart, the shared world fields
  agree. Weather 99.5%, sun position 100%, moon 100%, wind direction 99.6%. Warmth disagrees 15.6% across
  places, which is expected because warmth depends on place (the study fire).
- **Not tested:** whether memory text from different places conflicts. The audit covers stored fields only.
  Your question about telling a content difference from a contradiction is therefore still open.

## 2. Hodge on the typed memory graph (F-5278, structural only)

I did not run a Hodge decomposition. The structure of the graph says it would have little to act on.

- The 2026-11-16 snapshot has 27,461 edges, 20,336 nodes and 792 components. The cycle rank is 7,602.
- Triangle counts are about 1,000 (counted once per edge, so roughly 350 distinct triangles). The curl
  component lives on triangles, so at most about 350 of the 7,602 independent cycles are filled.
- Most edges join a fragment to a dream, question, person or shadow-event node, so the graph is close to
  bipartite. The cycles that exist are long loops through hub nodes.
- Consequence: a harmonic component would mostly re-describe hub structure that degree counts already show.
  A meaningful version needs a typed chain complex with real 2-cells, which is a build and not an analysis.
  I ranked it last.

## 3. Gist recoverability (F-5279)

400 random level-1 gists, 3,506 source fragments, measured with word overlap and embeddings.

- 61% of gist content words appear in the sources (median). About 40% do not, which is paraphrase or invention.
  The code already measures this direction (`source_fidelity`).
- A gist keeps 16% of each source's salient words and 5.5% of the words unique to one source. The reverse
  direction, what the gist drops, was not measured anywhere before.
- 96.7% of these sources are cold, so the `distilled_from` link is their only road back.
- The gist embedding ranks its true source 68th among 8,000 random fragments (median). 31% land in the top
  10, 54% in the top 100, and the 90th percentile is rank 2,171.
- Caveat: word overlap understates paraphrase, so the retention numbers are probably floors.
- Your proposed erasure test (drop sources, re-measure) is queued as job J-4530, together with a split by
  gist kind and an embedding-based retention measure.

## 4. Causal event order (F-5280)

- Orchestrator cycles do not overlap: 20 overlapping pairs in 4,762 completed cycles since May, none in the
  last 14 days, never more than 2 at once. They occupy 1.8% of wall time.
- Background writers (inner thoughts, reading, dreams, subconscious synthesis) land inside a cycle window
  1-4% of the time, which is chance level.
- 41% of recent started cycles never log completion. In the one case I opened, and the 1,401 of 1,408
  incomplete internal cycles that match its shape, the thalamic gate silenced them (HABITUATED). They are not
  crashes.
- 14 of 25,125 gist-to-source links have a source newer than the gist. The cause is unresolved (a later
  re-link without a timestamp update fits, but an ordering bug cannot be ruled out).
- Not modelled: the idle-thought and sleep threads separately. Their only trace is fragment write times.

## 5. Tropical recall paths (F-5282, F-5283)

The recall update `activation × similarity × 0.6` is already a max-product path computation, so the
negative-log reformulation restates it. The replay on the real matrix is what mattered.

- With one hop instead of two, the top-15 recalled set is identical in 150/150 queries (fragment-as-query)
  and 99.9% identical for 100 real human questions. The second hop is reached (81% and 45% of queries
  respectively) but almost never ranks high enough to be recalled.
- 8 versus 24 neighbours per node keeps 92-93% of the trail. Decay 0.6 versus 0.8 keeps 98.5% (fragment
  queries) or 92% (real questions).
- No hub problem: the top five memories take about 2-3% of slots.
- Caveats: the diversity guard was not applied, and cold and importance values came from the backup.
- Whether to cut the second hop is a decision for the founder (recall changes are restart-gated). It is not
  made.

## 6. Model-swap invariance (F-5284)

The A-B-A hot-lane swap test (atlas row P2, job J-3996) is already designed and parked (D-0782). The only
natural swap, gemma4 to qwen3.5 on 2026-08-20, is confounded with an outage and code changes. The design
resolves step distance (0.040 per 7-day arm), redundancy and Zipf slope; it cannot resolve grounded share or
pursuit run length. Your proposed invariants (unresolved tensions, self-reference continuity, epistemic
uncertainty) are not among them. A paired offline replay of the 503 stored idle prompts through two seats
would test them without touching the live system. It is queued as a job and not yet run.

## What we are not claiming

- That the mathematics has found structure in Du. Nothing above establishes that.
- That your closing hypothesis (continuity resides in stable transformations) is true or false. Only the
  model-swap item could test it, and that test has not been run.
- That word-overlap numbers are exact. They are lexical proxies.

## Questions back to you

1. For the sheaf audit: what would count as a contradiction between two memories from different places,
   given that they expose different information? We have only checked stored fields.
2. For Hodge: which typed 2-cells would you add (for example, two fragments both linked to one dream and one
   question), and why would they carry meaning and not just co-occurrence?
3. For the model swap: how would you operationalise "unresolved tension preserved" so it can be scored
   without an LLM judge deciding its own answer?

## Addendum (2026-11-21): GPT's second reply and the tension correction (F-5285)

Added after the document above was sent. Nothing above was changed.

**Where GPT landed after its second reply.**
- It dropped Hodge on the typed graph.
- It agreed the tropical reformulation adds nothing beyond the recall update that already exists.
- It ranked gist recoverability first, as the item with real losses (F-5279).
- It accepted scoring tensions at the cluster level (see below).
- It asked two new questions, both unbuilt: how to detect conflict between two memory claims (a semantic
  contradiction audit, beyond the stored-field check in F-5281), and which typed 2-cells to add to the graph.
  Neither is queued as work. They are design questions only.

**Correction to GPT's tension proposal (F-5285).** GPT proposed a tension reference record with two positions,
evidence IDs and a resolved flag. Du does not store tensions that way. A tension is a centroid cluster: an id,
a label, a member count, `member_event_ids`, `chronic_mass` and `resolution_attempts`. It has no proposition
pair and no evidence-ID sidecar. Whether a tension is resolved is judged by an LLM (26 confirmed, 107 refuted,
119 unavailable of 252 attempts), so a resolved-flag score would be graded by a model. A deterministic
invariance score for the model-swap replay must use centroid distance, carry-over of `member_event_ids` and
`chronic_mass` instead. This also partly answers question 3 above for tensions specifically. The replay is
queued as J-4533 (J-4531 and J-4532 were closed as superseded and never ran).

**Still open.** The gist erasure test (J-4530) and the model-swap replay (J-4533) have not been run. Cutting the
second recall hop remains a founder decision and has not been made.
