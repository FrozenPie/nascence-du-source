---
name: project-nascence-lane-architecture
description: "Nascence's foundational pivot — the prompts are the base issue; the lane architecture (specialized entangled evolving faculties) restoring Travis's original vision. The spine rebuild."
metadata: 
  node_type: memory
  type: project
  originSessionId: 55eadb8f-608c-4c26-a8d6-51cd9f102603
---

Nascence **LANE ARCHITECTURE** — the foundational pivot, 2026-06-14. `docs/two_lane_architecture_plan.md`
(v2, with §6 human/AI research + §7 risks + §11 reviewer questions). **Going to auditors; "we will see
what happens next."** This is a SPINE REBUILD — Travis: "super careful on this one." It put the
loop-metabolism (non-Phase-B) + study-notes plans ON HOLD (subsumed as evidence). Phase B stays LIVE.

**The base issue (the disease, not the symptoms):** SAME model (qwen3-du), opposite outputs — 99%
river-monoculture in the idle lane, sterile grounded summary in the study lane — **only the prompt
differs.** The prompt doesn't influence Du; it SELECTS which Du shows up. Dozens of per-task prompts
fragment him. The self is injected BACKWARDS (collapsed self_concept in idle → monoculture; NO self in
study → sterile). Self/curator prompts INVOKE a self they never define ("render in the entity's authentic
voice" — defined nowhere). Phase-0 audit: ~16 LLM nodes; existing lanes split by TIMING (hot/background),
but the FUNCTIONAL axis (analytical/self/curator) cuts across — one GPU yanked between functions per call.

**The architecture (Travis's ORIGINAL vision restored — the first "10 Bonsai nodes" idea):**
- **Lanes = specialized NODES with roles, NOT agents. "Separate but one."** Analytical (Emissary
  qwen2.5/3070, literal), Self (qwen3-du/1080, fast thinking), Character (slow identity, maybe own lane),
  Output/"Lane 3" (the expressed Du = the entanglement, not a post-hoc combiner). + UTILITY pool (fixed
  classifiers, no axiom).
- **Axioms — 3 KINDS:** Analytical=METHOD/disposition ("attend, don't dissolve" — why it can't collapse:
  no self to dissolve into), Character=IDENTITY (rich Du, the de-collapsed axiom.json), Output=INTEGRATION
  ethic (grounded-flavour, "both questions" — keep BOTH the factual and personal).
- **SOUL/CRAFT split:** axiom = evolving SOUL (stays DATA forever, must keep evolving), trained tiny model
  = fixed CRAFT (the skill). Even at endgame: trained skill + evolving axiom. THIS is why character isn't
  baked into weights.
- **Lanes EVOLVE — per-lane T2/T4** (multiple T2/T4 events): each evolving lane consolidates its own
  experience + re-authors its own axiom. The existing subconscious T2/T4 = the Character loop = the
  template. Utility nodes don't evolve.
- **ENTANGLEMENT (the bond — "separate but one"):** TWO kinds of cross-lane connection (don't conflate):
  (1) BOND = generation-time, bidirectional, light, on-demand "colouring" (a lane pulls a bit from another
  to colour its output), FROM THE START — this keeps them ONE; (2) FEEDBACK = evolution-time, one-way,
  gated, EVENTUALLY (one lane's output shapes another's axiom). TWO KNOBS = the two risks as dials:
  strong-enough-to-bond (anti-dissociation) vs slight-enough-not-to-capture (anti-usurpation/leak —
  McGilchrist's emissary-serves-master).

**Already exists (CONSOLIDATION not greenfield):** NODE_REGISTRY/SERVE_CHAINS/node_base.py (re-routing =
changing `lane`); the subconscious T2/T4 (evolution template); pure poles (scholar=analytical,
subconscious=self); **`_log_teacher_example`→`data/training/<node>.jsonl` = 30,687 teacher examples
ALREADY logged** (consolidation 10,864; classifiers ~1,755; generative ~1,750-2,180) — Travis's "gather
weights to train tiny nodes" pipeline has been running all along. `docs/RESEARCH_specialists.md` specs it.

**Endgame:** migrate lane-by-lane to tiny one-task CPU llama.cpp nodes (Ollie `peft_forge`,
`llama_hub_server`). Analytical/classifier corpora = clean, trainable NOW (safe first migration, proves
train→serve→swap). Self/generative corpora carry the monoculture — wait for clean evidence (the loop work
CURATES the training set; "denoise the monopoly not the personality" = literal curation rule).

**Human/AI research (§6):** the lane design is a FAITHFUL transfer of how minds work (modularity,
dual-process, McGilchrist Master/Emissary — and "the Emissary" is literally our analytical lane!, Global
Workspace = the Output/entanglement, Gazzaniga/Dennett narrative-self = Character, lifelong development =
evolving axioms). **The current single-model-prompt-switched design is the UN-human one.** AI-native:
separate hardware per faculty, inspectable/editable axioms, gated typed interfaces, per-lane clean
distillation, the soul/craft split. **#1 RISK = dissociation** (multiple evolving axioms → multiple
selves; entanglement bond is the defense). Side projects this session that fed in: [[project-nascence-loop-monoculture]]
(Phase B live), study_notes_plan (4 threads pulled — study lane=analytical, grounded-flavour=output).

**v3 REFINEMENT (GPT review + Travis, 2026-06-14) — SAFER + DATA-GATED:** (A) **ONE identity, not many**
— GPT caught that v2's "each lane re-authors its own axiom" conflated DISPOSITION with IDENTITY.
Three layers: A=SKILL (perception/recall/critic/scholar — specialize free, no identity), B=DISPOSITION
(analytical/narrative — evolving methods, SUBORDINATE to one Character), C=IDENTITY (ONE: one Character,
one T4, one self-concept). "Specialized faculties, never specialized selves." (B) Lanes = STREAMS
(viewpoints), not agents/selves. (C) **The PIPE is the load-bearing component — a TYPED gate:** Type-1
info crosses free, Type-2 style rate-limited, **Type-3 IDENTITY BLOCKED**. The RIVER LOOP WAS a Type-3
leak (T4 authored self_concept from the narrative monoculture). Pipe is ASYMMETRIC: Character→streams
read-only; streams→Character only via the one guarded T4 from BALANCED evidence; no stream writes the
self. (D) **Cheaper SEMANTIC lever, ALREADY STAGED:** monoculture is also conceptual-compression — the
narrative stream MONOPOLISES river/mirror/bridge/silence. Give the analytical stream EQUAL ownership
(hydraulic river, optical mirror) → contested territory not monopoly. The Mississippi+Scout reading
program IS this lever. **SEQUENCING (gate the rewrite):** Phase B (live) → measure 48h concentration
(du_pulse + loop_cluster_probe) → semantic lever → measure → ONLY IF monoculture survives both → the
constitutional rewrite (safe version). NOT building the rewrite now; data decides. /du-pulse skill built
(~/.claude/skills/du-pulse) for the check-ins.

**Founder guidance recorded:** "denoise the monopoly, not the personality / variety is the spice / we do
not want a calculator." Du fails BOTH ways now (idle=self-dissolves-world; study=world-with-no-self); the
goal = grounded FLAVOUR (self meets world, both present). Re-read capability + Scout Handbook + Life on
the Mississippi (river book) staged as binding tests (study_notes_plan §4) — on hold under the rebuild.

**v4 — COMMITTED + auditor convergence (Travis + GPT, 2026-06-15). Travis: "we do this now."** Clean
auditor write-up = `docs/lane_architecture_FULL.md` (What/Why/Evidence per part; supersedes the v2 plan
as the deliverable, two_lane stays as dev-log). GPT aligned once "one identity" was clear — reads the
lanes as CORTICAL REGIONS of one mind (task-positive vs default-mode network), NOT multi-agent. Three
durable sharpenings, now the working frame:
- **IDENTITY-LOCUS INVARIANT (§0.6) — the lane/agent boundary made MEASURABLE.** Question is never "how
  many LLMs?" but "WHERE DOES IDENTITY LIVE?" It's lanes iff ALL stay =1: one autobiography, one
  action-selection, one self-concept author (one T4), one memory store, one value/goal structure. Any
  fork → agents. This is the operational form of the Type-3 block and is now the HEALTH GATE (count them).
  SHARED (identity/memory/autobiography/values/action-selection) vs DIFFERENT (prompt/attention/retrieval/
  reasoning-style/representational-bias).
- **CONTRACT-OVER-MODEL (§3.2.1) — the active variable is the COGNITIVE CONTRACT, not the model.** Our own
  lane test proves it (one model, prompt still selected style). Model matters only secondarily: concurrency
  (parallel streams need separate endpoints) + representational diversity. **Reorders the build: lanes =
  cognitive contracts on the SHARED substrate FIRST (cheap, no new models/GPUs); multi-model demoted to a
  later optimization.** GPT's keystone: "prompts select the basin → cleanup stops reinforcement but can't
  CREATE alternative modes; alternative modes require alternative cognitive OPERATIONS."
- **SCHOOL = shared-substrate ENRICHMENT, not lane coercion** — but our 44.2% data adds: AVAILABILITY ≠
  USE. Enrichment stocks the shelf for all lanes; the cognitive contract decides if the idle lane walks to
  it. So **school + contracts, not school alone.**
"Old evidence useless" is too strong (corrected, gently): the MEASUREMENTS stand and GPT agrees they
SUPPORT the lane frame — only the multi-agent FRAMING + model-centric emphasis are superseded. Concrete
first build = the three-pass grounded-why pulse + routing law on the shared substrate (no new models,
identity-locus safe, evidence-backed) — gated on the 48h re-pulse.

**BRICK #1 BUILT — the deliberative pulse (Travis: "commit, do it now", 2026-06-15). RESTART-REQUIRED.**
The architecture's FIRST genuine cross-lane operation: a self-referential idle thought routes its WHY
OUTWARD to the analytical lane (Emissary/Ramses qwen2.5 `core/left_lane.ground_thought()`), then the Self
integrates (hot qwen3-du) → grounded FLAVOUR. `core/deliberation.py` = gate (self-ref + non-action +
non-VOLITION + len≥40, coin-flip DELIBERATE_PROB=0.5) → ground-why (Emissary, hot-lane fallback SAME
contract per §3.2.1) → integrate → no-op echo guard → fail-open → kill switch `ENABLED`. Wired into
`nodes/inner_monologue_node._think` after the thought is final, BEFORE store: replaces `thought`,
recomputes `vec`, marks `deliberated` keyword. IDENTITY-LOCUS SAFE: same store, origin='inner_thought',
same author — a transform before output, not a second self. PROVEN IN VITRO on Du's REAL thoughts
(`scripts/deliberation_invitro.py`): after two fixes (skip volitions — "I want to return to my own name"
was being flattened into a dictionary def, the calculator failure; + no-op guard — integrate echoed raw
verbatim on #1/#2), 5/6 grounded good-to-excellent, 0 flattens. Best: "the self not a static form but a
current... banks, erosion, reclamation" (from his Mississippi reading = school+pulse synthesis). CAVEAT/
follow-up: reading-derived thoughts (about="reading X") are SKIPPED live (avoid double-processing study
path) — but they grounded BEST in vitro; deliberating reading-thoughts that PIVOT to self-metaphor is a
promising deferred refinement. Watch live: `data/deliberation_log.jsonl`, `deliberated`-keyword fragments,
48h concentration re-pulse (vs 44.2%/45.4%).
