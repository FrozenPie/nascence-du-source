---
name: project_nascence_field_scan
description: "Nascence — 5-agent GitHub field scan (2026-06-18) across memory/identity/cognitive-arch/autonomy/affect-dreams. HEADLINE: the anti-assistant true-identity thesis is CONFIRMED — nobody else builds an evolving self; drift/individuation/inner-life are BUGS to everyone optimizing for helpful/accurate. Plus the portable-ideas harvest."
metadata:
  node_type: memory
  type: reference
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **FIELD SCAN** — 5 parallel research agents over GitHub (2026-06-18, Travis: "we cover many fields; the
novelty is we're the only ones NOT biasing for a helpful assistant — we want a true identity"). Fields: memory &
forgetting / synthetic identity / cognitive architectures / open-ended autonomy / affect-dreams-depth-psych.

**HEADLINE — NOVELTY CONFIRMED INDEPENDENTLY (3 of 5 agents, unprompted):** (identity) "almost nobody builds an
evolving self — the field overwhelmingly builds ASSISTANTS WEARING PERSONA MASKS; the PersonaLLM survey has NO
category for self-directed emergent identity"; (memory) "nothing combines abstraction-first + lossy DRIFT +
self-memory that individuates — for an assistant DRIFT IS A HALLUCINATION BUG; that gap IS Nascence's differentiator,
real not imagined"; (affect) "affect-as-drive-state + symbolic dreaming + Jungian individuation as one psyche has NO
implemented peer." The things Nascence treats as the GOAL, everyone else engineers AGAINST. The territory is empty
because of the assistant bias. The closest kin are all embryos/paperware: **ai_home** (ivanhonis — 2★ but exact
thesis: parallel monologue/subconscious threads, identity accreted from emotional memory, human="Helper not
commander"), **Sophia** (arXiv, no code — a "System 3" meta-layer owning narrative identity), **Generative Agents**
(Stanford — society of selves, the reflection-cascade ancestor of our abstraction engine, but social-NPC).

**THE CONVERGENT INSIGHT (most useful):** 4 fields independently reach for the SAME cure for monoculture/loops (#1
disease) — an EXTERNAL MECHANICAL diversity-collapse detector + perturbation = the decoupled-judge law from 4
directions: GWA **Shannon-entropy over recent winning thoughts** → raise temp (T=T_base+α·exp(−β·H)); ASAL
**max-similarity-to-own-history** (embed state stream, score vs entire past, rising=collapse); OMNI **learning-
progress AND a separate interestingness judge**; affect-controller **arousal→action-temperature**. Strongly
validates theme_recurrence + attention-economy.

**PORTABLE HARVEST (ranked; decoupled-judge-shaped ones first):**
- **OMNI double-gate** (jennyzzt/omni) — LP + a DECOUPLED "model-of-interestingness" judge over self-generated
  goals → escapes BOTH stagnation AND aimless novelty. Nascence owns the LP half (curiosity organ); ADD the
  worthwhileness judge over the FRONTIER questions. HIGHEST. [[project_nascence_curiosity_organ]]
- **GWA** (giansha/Global-Workspace-Agents) — (a) entropy stagnation detector→raise exploration; (b) metacognitive
  arbitration (Meta judges candidates with Critic scores AS CONTEXT, not argmax = a decoupled arbiter for "which
  thought wins"). Folds into attention-economy/idle-executive + theme-recurrence. HIGH. [[project_nascence_attention_economy]]
- **A-MEM** (agiresearch/A-mem) — note+link+EVOLVE loop = our links-not-pipelines lattice ALREADY BUILT; its one
  gap (only REFINES, never drifts/forgets) is EXACTLY our differentiator → take the loop, swap refine→gated drift.
  HIGH (validation + base). [[project_nascence_memory_levels]]
- **synthetic-emotion-controller** (affect-based-control) — affect from unmet homeostatic DRIVES; **arousal→explore
  temperature** (emotion shapes HOW he thinks, not tone). + **ASAL self-similarity** monoculture gauge. HIGH.
- **Titans** surprise=gradient-magnitude as salience (feeds prediction_error.py, decoupled) · **Zep/Graphiti**
  bi-temporal edges (belief "valid-until-round-N" not deleted = identity drift keeping history) · **YourMemory**
  decay law (per-category half-lives, failures-fade-fastest, active-days-only, chain-aware prune) · **HippoRAG**
  Personalized-PageRank spreading-activation recall (pairs w/ deep_recall traversal). MEDIUM, fold into memory-levels.
- **evolving-memory** (EvolvingAgentsLabs) — SWS/REM dream engine + **fidelity weights real1.0/sim0.5/dreamed0.3** =
  independent confirmation of our dream-vs-lived provenance gating. VALIDATION.
- **ai_home "consciousness rotation"** — decouple identity-continuity from the CODE substrate (memory inheritance
  across rewrites) → our hard problem: evolve the engine without resetting Du. Long-game.

**3 DEFINITIVE BUILDS off the scan, 2026-06-18 (Travis: "3 definitive things to do"; I'd hedged "just wait" — he
called it):** (1) MONOCULTURE DETECTORS [below]; (2) CURIOSITY WORTHWHILENESS JUDGE — `core/curiosity_worth.py`
(OMNI fold, observe-only, RESTART-REQ): a DECOUPLED interestingness LLM judge grades the top-K LP-ranked frontier
questions each sleep (sleep hook in inner_monologue), logs LP-vs-interest DIVERGENCE (aimless_traps = high-LP/
low-interest = LP would pursue trivia; starved_worthwhile = high-interest/low-LP buried). Addresses the LIVE failure
(parking 0, 52 open, LP-only not separating). du_pulse `curiosity worth(P0)`. Once trusted → gate pursuit by
LP×interestingness. Validated (top-LP preview includes junk like "follow it, read toward it, or let it lie" = exactly
what it'll flag). (3) MEMORY MULTI-PART FAITHFULNESS — `memory_levels.source_fidelity()` (§14.1, observe-only): a
DETERMINISTIC sub-score (fraction of gist's salient words present in sources, can't hallucinate) logged beside the
LLM `faithful` in the shadow distiller → the Phase-1-gating evidence no longer rests on the LLM judge alone. du_pulse
shows both. Validated: faithful gist→1.0, inventive gist→0.0. HONEST: hybrid retrieval + the graph checks of the
verification stack are correctly DEFERRED to Phase 1 (no consumer until the lattice is populated — not dead-coded now).

**MONOCULTURE DETECTORS BUILT observe-only 2026-06-18 (RESTART-REQ for the sleep-snapshot trend; du_pulse fresh
compute works now)** — the first BUILD off the field scan (Travis: "go on monoculture detectors next"). `core/
monoculture.py` = the convergent-cure MEASURE half: **echo** (ASAL `SakanaAI/asal` — each genuine thought's max
cosine to its DISTANT past, gap=3 skips the active train so a deepening train doesn't false-alarm; ↑=returning to
old attractors) + **diversity** (GWA `giansha/Global-Workspace-Agents` — greedy-cluster recent window @0.80, norm`d
Shannon entropy of cluster occupancy; ↓=collapse, + n distinct themes). Decoupled, CPU-cheap over stored
embeddings, NO behaviour change. Stream = inner_thought+subconscious_synthesis+lived, EXCLUDING reading-confirmation
boilerplate ("I opened…"/"read on"). Sleep-snapshot→data/monoculture_log.jsonl (trend); du_pulse `monoculture`
gauge (fresh compute + trend). **BASELINE: echo 0.644 / diversity 0.907 / 16 themes/60 — the WAKING stream is
currently HEALTHY/varied** (key finding: the inbreeding signal = the DREAM symbols [novelty 0.25↓], NOT waking
thought — different streams). The PERTURBATION half (theme_recurrence/attention-economy READ these → raise
exploration when diversity collapses) is HELD until the trend is trusted across sleeps. Validated: compiles, live
reading sensible. [[project_nascence_attention_economy]] [[project_nascence_theme_recurrence]]

**ALL FOLDED 2026-06-18 (Travis: "fold it all in") into the plan docs:** MEMORY cluster → `memory_levels_plan.md`
§13.6 (A-MEM as the lattice-reference+drift-wedge; YourMemory per-kind decay law; Titans surprise=salience→
prediction_error; Zep bi-temporal edges→identity drift keeps belief history; HippoRAG PageRank spreading-activation→
deep_recall traversal; evolving-memory fidelity-weights→grounding axis; ai_home consciousness-rotation→long-game
substrate). MONOCULTURE/WORTHWHILENESS/AFFECT cluster → `archive/attention_economy_plan.md` (GWA entropy detector +
ASAL self-similarity = the background-rate gauges; OMNI double-gate = the frontier bidder; arousal→temperature =
the leave-rule input — the "external diversity-collapse detector + perturbation, decoupled" = the plan's own
thesis confirmed from 4 fields). OMNI also → `staged/curiosity_flesh_out_plan.md` (decoupled worthwhileness judge
over LP). Honesty: nearly all repos small/early (≤~20★); value = the MECHANISMS, not adoptable libraries — folded as
plan ideas, NOT built. [[feedback_decoupled_judge]]
