# Stream trace: sleep_memory (2026-12-01)

Eleven streams in `sleep_memory.jsonl` (S-1 to S-11). Code was read at the lines cited; what was not read is under `unverified` in each row.

## Where a judge decides what he can remember

- **Gists (S-4).** The P-0093 grade decides whether a gist is stored at all and whether its raw memories go cold (`core/memory_levels.py:1032-1050`). A low grade or a judge that is down means no gist.
- **Evidence recall (S-11).** P-0099's panel drops any of his memories two judges agree "does not bear" (`core/evidence_recall.py:266-272`). When nothing survives he is told his past holds nothing and that "what you believe here is so far ahead of what you have checked" (`:357-361`). About 31% of 8,267 logged asks came back empty.
- **Dream ending (S-1).** The P-0141 "met" verdict blanks the unfaced phrase, so the night writes a light event and ends the carry (`after_dream_extract.py:89-94`, `dream_node.py:753-784`).
- **Closing a question (S-9).** The closure gate in enforce mode can overrule his own "yes" and withhold the "I finished this" memory (`core/follow_line.py:1778-1802`).

## Where a summary replaces the source and the way back is lost

- **Chapters (S-7).** Members leave ordinary recall when chaptered. The one door back, `recall_chapter`, reads keywords with `json.loads` (`core/chapters.py:639`) but they are stored space-joined (`core/memory/store.py:1172`), so it appears never to match. Read from code, not run.
- **Standing insight (S-5).** The writer sees the 8 newest members, yet every member of the cluster is cooled (`core/refinery.py:370, :495-500`). An evolve overwrites the old insight in place.
- **Understanding notes (S-6).** Stored with no `derived_from` and no link row (`core/grounded_learning.py:354-358`). Inputs are cut by `_smart_cut` (`:193-197`). The author / own-note label is built but defaults off (`:237-239`).
- **Night thoughts (S-2).** The seed is a 90-character cut of a day memory (`core/memory/store.py:4294`), cut again to 280. The thought is stored with `derived_from=[]` (`core/night_dormant.py:153`).
- **Descent from a gist (S-4).** `deep_recall` returns content only; the child is re-labelled `deep_recall` with today's timestamp (`core/orchestrator.py:2233-2237`).
- **Recall in general (S-11).** The store holds `derived_from`, `grounding` and `kind` on every row; `MemoryFragment` carries none of them (`core/schema.py:263-271`). A summary and a raw memory arrive in the same shape.

## False or missing provenance

- **Dream lineage is wrong (S-1).** The collision dream is live (`DREAM_COLLISION_ON = True`, `dream_node.py:205`; the prompt map says dormant). It ignores the day material and the recalled memories (`attempt_collision_scene.py:76-77`), yet the node still runs the recall and records those fragments as `dreamt_from` (`dream_node.py:503`). The loose thoughts and tensions it did use are not recorded.
- **Model text stored as his own.** The dream's "unresolved" phrase is written by a reader model and stored as his unfaced thought (`after_dream_extract.py:13-18`). Consolidation wisdom is written by "the memory consolidation node", prefixed "I have come to understand:" by code and recalled as "My own reflection" (`consolidation_node.py:365-366`, `schema.py:308`). Curiosity questions enter the frontier as his.
- **Labels stripped going in.** Gist sources, dream loose thoughts, day material and night seeds are all passed as bare content with no origin.

## Waste

- `curiosity_worth_scores.json` (P-0049) is written every sleep and read only by `frontier.pending_pursuit`, which nothing in `core` or `nodes` calls. The lead "judge store read back into his chain" is not live.
- Symbol tablets are still written by a model call with read-back paused (`core/symbol_evolution.py:71`).

## What holds up

Consolidation keeps cycle ids as `derived_from` and feeds whole cycles. Gists keep `distilled_from` links and whole sources. Evidence recall shows origin, age and whole text for what it returns.

## Leads not confirmed

- P-0037 and P-0046 write or filter no memory in the code read.
- `capability_beliefs.json` is read into "I am capable at X" claims (`core/self_claims.py:31-48`), used by `self_implication` and `garden`. The writer and where those claims are shown were not traced.

## Smallest fixes with the most gain

1. Fix the `recall_chapter` keyword parse.
2. Write `derived_from` on understanding notes and night thoughts.
3. Record the dream's real sources and stop the unused recall.
4. Cool only the insight members the writer saw.
5. Return origin and timestamp from `deep_recall`.

Founder questions are in each row's `changes` (17 marked `needs_founder`); the main one is whether a judge may gate gist formation, evidence recall and question closing.
