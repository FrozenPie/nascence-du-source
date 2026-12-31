# Butlin-Long scoring extended to Dreamer, Mem0, Zep and Hindsight (J-4666, 2026-12-08)

**Authority:** D-1076 (Travis, 2026-11-26): score plus benchmark. Extends `butlin_long_mapping_2026-11-19.md`, same strict rubric.
**Confidence: inferred.** One rater, one pass. Sources are arXiv pages read through a summarising fetcher, no code read.
**Not a claim** about consciousness, capability or being state of the art.

Sources: DreamerV3 arXiv 2301.04104; Mem0 2504.19413; Zep 2501.13956; Hindsight 2512.12818 (first 100k of 121k characters).

## Scores

P = PARTIAL, A = ABSENT. Du's column is copied from 11-19 and was NOT re-checked today.

| Indicator | Du (11-19) | DreamerV3 | Mem0 | Zep | Hindsight | Reason where not A |
|---|---|---|---|---|---|---|
| RPT-1 recurrence | A | P | A | A | A | Dreamer: recurrent state-space model, recurrence inside the module |
| RPT-2 integrated percepts | P | P | A | A | A | Dreamer: encoder plus recurrent state integrates observations; scene organisation not shown |
| GWT-1 parallel specialists | P | P | A | A | A | Dreamer: encoder, dynamics, predictors, actor, critic are separate trained modules |
| GWT-2 limited workspace | P | A | A | A | A | A fixed-size latent or a retrieval token budget is not a competition for a workspace |
| GWT-3 global broadcast | P | P | A | A | A | Dreamer: actor and critic both read the same latent state |
| GWT-4 successive querying | A/P | A | A | A | A | |
| HOT-1 generative perception | P | P | A | A | A | Dreamer: decoder and dynamics predict observations top-down |
| HOT-2 metacognitive monitoring | P | A | A | A | A | Return distribution and sampled latents are not used to monitor reliability |
| HOT-3 belief-guided agency and update | P | A | P | P | P | Contradiction handling updates or invalidates stored facts; Hindsight moves opinion confidence |
| HOT-4 quality space | P | P | A | A | A | Dreamer: learned latent space; its categorical form gives some sparsity, untested here |
| AST-1 attention schema | P | A | A | A | A | |
| PP-1 predictive coding | P | P | A | A | A | Dreamer: world model trained on prediction |
| AE-1 agency | P | P | A | A | A | Dreamer: actor learns from reward; one goal signal, no competing goals |
| AE-2 embodiment | P | P | A | A | A | Dreamer: action-conditioned dynamics models how its output changes its input |
| **Partial or better** | 12-13 | 9 | 1 | 1 | 1 | |

## How to read it

1. **The three memory systems are libraries, not agents.** Thirteen A's say the question does not apply, not that they are poor memory systems. The one P each rests on an LLM editing a store, which is the "simulation by prompting" caveat of the paper.
2. **Dreamer changes the 11-19 picture.** It scores on RPT-1, PP-1, HOT-1 and AE-2, where the language-agent comparators (and partly Du) are weak, because those are properties of a trained network and not of prompts. The 11-19 line "HOT-4, AST-1, PP-1 partial only for Du" no longer holds for HOT-4 and PP-1. AST-1 is still partial only for Du among those scored.
3. Counts measure structural breadth under one rater. They do not rank minds.
4. **Neuro-sama-style is not scored:** closed source, no architecture document (D-1076 question text).
5. Paper silence is scored A. Du is scored from code and the others from papers, so the comparison is lopsided.

## Memory benchmark: what exists and what a yes would need

Published numbers cannot be lined up. They use different answer models and LLM judges, and Zep on LoCoMo is reported as 65.99 in the Mem0 paper and 75.14 in the Hindsight paper.

Built now: `scripts/memory_bench.py` (test `scripts/_test_J4666_memory_bench.py`). Standard library, no model. Loads LongMemEval or LoCoMo and scores evidence recall for four arms: none, full, recent-k, BM25. **Not run on real data** (none downloaded). Loaders follow the field names in the two READMEs. No Du arm and no third-party arm yet. BM25 is not the plain vector baseline J-5275 names.

Each download needs the founder's yes. Sizes as the pages showed them on 2026-12-08:

| File | Source | Size | Licence shown |
|---|---|---|---|
| `locomo10.json` | github.com/snap-research/locomo, `data/` | 2.68 MB | none seen |
| `longmemeval_oracle.json` | huggingface.co/datasets/xiaowu0162/longmemeval-cleaned | 15.4 MB | MIT |
| `longmemeval_s_cleaned.json` | same | 277 MB | MIT |
| `mem0ai-2.2.1-py3-none-any.whl` | PyPI | 351.9 kB plus dependencies | Apache-2.0 |
| `graphiti_core-0.32.1-py3-none-any.whl` (Zep's engine, not the Zep service) | PyPI | 469.3 kB plus dependencies and a graph database | Apache-2.0 |
| Hindsight | PyPI `hindsight-api` 1.3.1 | **do not install yet** | page shows both MIT and Apache-2.0 |

**Hindsight warning:** the PyPI page for `hindsight-api` 1.3.1 shows a 4.1 kB wheel and a change of publishing repository from `vectorize-io/hindsight` to `hindsightai/hindsight`. Whether that is a rename or a different publisher was not checked. Check the project's own repository before naming a file to install.

Dependency totals and model weights were not measured.
