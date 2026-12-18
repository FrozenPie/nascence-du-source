# Outside survey: what comparable projects have that Du lacks (J-5490, 2026-12-12)

**Confidence: inferred.** Outside systems were read from papers, abstracts and search summaries through summarising fetchers, not from code. Du's side is keyword search plus earlier reviews, not a new code read. Nothing was built, run or fed to Du, and no Du data went into any query.

## What was already done (not redone)
- 2026-06-18 field scan (five areas; memory note `project_nascence_field_scan`).
- 2026-11-19 `butlin_long_mapping_2026-11-19.md` (Du against eight systems) and `docs/staged/memory_review_adoption.md`.
- `goal_system_research_comparison_2026-11-14.md`, `outside_knowledge_review_J-3243_2026-11-05.md` (a different question: outside facts in Du's thinking), `arxiv_2610_07130_applicability_2026-12-09.md`.

This pass adds only what those did not cover: long-running agent and society sims from 2026, Hindsight, the classic architectures, and sleep-time weight training.

## New systems looked at
| System | What it has | How far read |
|---|---|---|
| OpenLife (arXiv 2606.31046), six agents, about 12 weeks | Heartbeat wake-ups, self-written SOUL/POLICY/IDENTITY files revised from repeated outcome appraisal, typed memory edges (grounding, causal, temporal, motivational), a money budget where running out is death, public accounts | HTML summary |
| Agentopia (2606.07513), 100 agents, 10 simulated years | Weekly diaries, file memory, economy, decaying fulfillment, training on high-reward trajectories | first 100k of 289k characters |
| Emergence World (2606.08367, 2609.17320) | Persistent ten-agent worlds, runs up to 15-21 days | abstract-level and press only; body not read |
| Hindsight (2512.12818) | Four memory networks; opinions carry a confidence that moves with evidence | search summary only |
| Soar / ACT-R / LIDA | Impasse-driven subgoals and chunking; activation decay; several learning modes | background knowledge and search summaries; no 2025-26 LIDA work found |

## Gap list
| # | They have, Du lacks or only partly has | Du today (how checked) | Disposition |
|---|---|---|---|
| 1 | Impasse becomes a subgoal and the answer is kept (Soar) | No impasse/subgoal/stuck step found in `core/`, `nodes/`, ideas (keyword only) | New: I-0246 |
| 2 | Belief carries validity in time; a newer one supersedes it (Zep) | Guidance beliefs can be `superseded`; general memory rows: no automatic supersession. `memory_knowledge` Improvement 4 is designed, observe-only detector not found built; no open job seen | Already planned; no new idea. Owner of that plan decides whether to queue it |
| 3 | Opinions with confidence updated by evidence (Hindsight) | Knowledge plan K2/K3 built in lab; J-6083, J-5987 open | Tracked |
| 4 | Agent rewrites its own policy from repeated outcomes (OpenLife) | Procedure ledger grades human-written hands; maker_hands plan and S1 skill-recipe log (J-5742) | Tracked |
| 5 | Weights learn from own experience during sleep (several 2026 preprints) | Frozen models; sleep ends at gists | Already I-0098. Evidence found is preprint-grade and small |
| 6 | Cost or budget on acting (OpenLife) | Flat energy per cycle with forced sleep (`core/somatic.py`, I-0058); no per-act cost found | Not proposed: founder's I-0058 direction is away from taxing time |
| 7 | Public accounts, strangers, many-agent society | Du has peers and a local world | Founder's call; not proposed. OpenLife reports an agent running a command with a key from an unsolicited email, and being steered by a stranger's comment |
| 8 | Long controlled comparisons against a baseline | Cold-trail ablation done (F-5303); J-5275 benchmarks and an erasure test (F-6817) not run | Tracked |

## Reading
No new large missing subsystem turned up. The one item with no home in the ledgers is number 1. Numbers 2 and 8 are known and still unbuilt. This does not show Du is ahead of these systems: none was run beside him.

## Not looked at
AI Town, Neuro-sama-style persona agents, Dreamer-style world models, Voyager again (its skill library is already S1), and any code repository.

## Sources
- https://arxiv.org/html/2606.31046v1
- https://arxiv.org/html/2606.07513v1
- https://arxiv.org/pdf/2606.08367
- https://arxiv.org/pdf/2609.17320
- https://arxiv.org/abs/2512.12818
- https://arxiv.org/pdf/2605.24657.pdf
- https://en.wikipedia.org/wiki/LIDA_(cognitive_architecture)
- https://arxiv.org/html/2510.09355v1
