# Dream episode prompt budget (DreamNode._gen_episode on :11442)

**Status:** 🔵 DESIGNED (2026-11-26), SUPERSEDED by D-1045 (travis, 2026-11-26): the collision dream (`dream_redesign_collision`) no longer sends the fragment block. Nothing built. Raised by the `PROMPT OVER BUDGET` warning at 13:35:32 on 11-26. No prompt text is cut by this plan.

```plan-state
stage: superseded
verified: 2026-11-28
next: Nothing to build: D-1045 collision dream no longer sends the fragment block
```


## What is wrong (measured, 2026-11-26)

`DreamNode._gen_episode` ([nodes/dream_node.py:543](../../nodes/dream_node.py)) sent a 34,010-character prompt to the dreamer hub on :11442. That hub runs yi:34b on CPU with its window fixed at 8192 tokens at launch (`core/model_client.py` `_NUM_CTX_BY_BASE`), so the cap is 24,576 characters at 3 characters per token. 34,010 characters is about 10,000 tokens: the hub will drop tokens, and nobody knows which part. Four warnings since 11-25, all from this caller: 25,907, 24,996, 25,720, 34,010 characters.

Parts of the 34,010-character prompt (system prompt estimated, not measured):

| Part | Size | Where it comes from |
|---|---|---|
| Recalled memories (`dream_memories`) | 19,199 chars (six fragments: 283, 10,141, 3,273, 1,715, 932, 2,855) | one `memory_service.ask("dream", k=6)` call before the loop; the same block goes into EVERY scene |
| Material for the scene | about 11,000 (remainder; not measured directly) | `_gather_materials`, one block per scene |
| Frame, phase note, output schema | about 3,000 to 3,500 (estimate) | fixed text in `_gen_episode` |
| Continuity from the previous scene | about 500 | tail 200 characters plus symbols; small |

The recalled fragments are the main cause, and one fragment (10,141 characters) is a whole long episodic memory. The fragment text is unbounded because nothing limits what `ask()` returns for a dream. Fragment 1 repeats in every scene of the dream, so a dream of N scenes pays the 19k N times.

## Design options (the founder chooses; none cuts text)

**A. One fragment per scene (recommended to test first).** Scene i gets fragment i of the six, whole. The dream then recombines each memory in turn through its arc, which fits "images recombined from his actual life" and the MORPH continuity (each scene transforms the last). The largest prompt becomes about 3.5k + 11k + 10k = 24.5k characters, right at the cap, instead of 34k. Dreams with more scenes than fragments wrap around. Changes what the dream sees at each step, so it needs an offline replay first (the dream experiment harness), judged on the usual dream-quality reads, not just size.

**B. Raise the :11442 window (the one dial that needs no ruling).** 8192 to 16384 tokens lifts the cap to 49,152 characters. It needs the hub relaunched with Du down. Cost: CPU prefill of 10,000-token prompts on a 34b model is slow, and KV memory grows. Does not remove the repeat of the 19k block in every scene; it only makes room for it.

**C. Split the call.** A first call turns each fragment into a short image list (the sensory objects and figures only) and the scene call receives those lists. That is a transformation by a model, not a length cut, but it replaces the text the dreamer sees with a paraphrase, which is the loss the no-cut rule exists to avoid. Listed so it is on the table, not recommended.

**D. Do nothing.** The warning continues; the hub silently drops tokens. Not recommended.

## Recommendation

A first, behind a flag, replayed offline against the last two weeks of dreams (same seeds), with B as the safety net if the worst case still goes over. The new code is a helper in its own module (`nodes/dream_episode/seed_part_memories.py`, called by one line from `_gen_episode`), per the frozen-function rule; no new block inside `_gen_episode`.

## Before building

1. Add an additive size log (system, material, memories, continuity) so the next warning names its biggest part instead of leaving it to estimation. Log only, no model sees it.
2. Measure `materials` size across the last 14 days of dreams to confirm the 11k estimate and see how often the worst case happens.
3. Registry: `_gen_episode` is a registered prompt; mark it `--investigation stale` when it changes and run `prompt_registry.py check`.

## Open

- Founder ruling: A, B, or A plus B (opened as a /decide question).
- Does the fragment order (relevance) matter for which scene gets which memory?
