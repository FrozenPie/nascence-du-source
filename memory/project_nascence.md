---
name: project-nascence
description: "Nascence — distributed single-spirit neuromorphic architecture. New project at C:\\Nascence\\, separate from FreshStart sim."
metadata: 
  node_type: memory
  type: project
  originSessionId: 16603ad3-941e-485e-9dea-3274b735247d
---

Nascence is a new standalone project at `C:\Nascence\` — a single-spirit distributed cognitive architecture using multiple Bonsai-8B instances as specialised cognitive nodes (Physical MoE).

**Why:** FreshStart sim proved the memory architecture. Nascence is the consciousness research project — one spirit with richer cognition than any single-model approach, aiming toward genuine persistent identity.

**Inference engine:** NOT Ollama. Uses llama.cpp `llama-server` (same as FreshStart swarm). Proven contract: POST `/v1/chat/completions`, system prompt MUST be prefixed `/no_think\n` or Bonsai emits reasoning traces. Model = `Bonsai-8B-Q1_0.gguf`.

**Serving topology (corrected):** Two llama-server instances, NOT one-per-node (hot path is sequential; 8 model copies would waste RAM). HOT lane (11450) serves all 8 hot-path nodes; BACKGROUND lane (11460) serves consolidation+curiosity. `SERVE_URLS` + `lane` in schema.py.

**Architecture:** 10 nodes, all Bonsai-8B baseplate. Nodes communicate via structured JSON written to shared CognitiveState (not free text). Voice node is the only node that produces natural language. Each node = own system prompt (specialisation in prompt until trained models).

**Node map:** Perception → Emotion → Salience → Memory Router → DB Query → Reflection → Critic(1 retry) → Executive → Voice. Background: Consolidation (60s), Curiosity (120s, can trigger internal cycle if urgency>0.6). Interrupt system: salience urgency>0.7 pre-empts.

**TWO DEPLOYMENT CONSTRAINTS (see C:\Nascence\docs\DEPLOYMENT.md):**
1. FreshStart's `swarm\bin\llama-server.exe` is CPU-ONLY (no ggml-cuda.dll). Cannot use 1080 Ti without a CUDA-enabled llama.cpp build. Both lanes currently run on Threadripper CPU. The GPU/CPU brain-region split is aspirational until a CUDA build is obtained.
2. FreshStart control panel `Stop-Swarm` kills ALL `llama-server` processes by name → would kill Nascence too. Plus both contend for 32 cores. Run with sim paused, OR give Nascence a renamed binary (nascence-server.exe).

**Key files:**
- `C:\Nascence\core\schema.py` — CognitiveState + node output schemas + NODE_REGISTRY + SERVE_URLS
- `C:\Nascence\core\model_client.py` — llama-server /v1/chat/completions client, /no_think, json_object, retry
- `C:\Nascence\core\node_base.py`, `orchestrator.py`, `memory/store.py`
- `C:\Nascence\nodes\*.py` — all 10 nodes
- `C:\Nascence\scripts\run_nascence.py` (REPL), `launch_servers.ps1`, `_smoketest.py`
- `C:\Nascence\docs\SCHEMA.md`, `DEPLOYMENT.md`

**Identity:** Test build = **Jung** (Carl Gustav Jung). axiom.json grounded in individuation/psyche-map. Loader composes full identity block (values+voice+constraints) into state.axiom for Critic+Voice.

**FIRST THOUGHT RAN 2026-05-29 21:14** — all 10 nodes fired on CPU, valid JSON throughout, 73s for one cycle (10 sequential 1-bit calls). Voice held the consciousness question open per axiom constraint. Observation: Executive and Voice produced near-identical text (Voice may be redundant on some inputs — watch).

**Model truth:** Bonsai-8B-Q1_0.gguf = 1.08GB, true 1-bit GGUF, the RIGHT model. The prism-ml/Bonsai-8B-mlx-1bit HF repo is Apple-Silicon MLX format — won't run in llama.cpp, not on disk.

**Parallelism reality:** Hot path is sequential by DATA DEPENDENCY (each node eats previous output). CPU parallelism is a mirage (one inference saturates all cores; concurrent calls just subdivide them). True node-parallelism is a GPU win — deferred to CUDA build. Background lane (8 threads) already runs concurrent with hot lane (24 threads). Fan-out topology planned for GPU phase.

**Canonical plan doc:** `C:\Nascence\docs\System_Overview.html` — full FreshStart-style HTML report (mermaid diagram, all sections, first-thought proof, roadmap). This is where the plan lives.

**GPU BREAKTHROUGH 2026-05-29:** Nascence now runs on the GTX 1080 Ti. OxiBonsai (cool-japan/oxibonsai) was explored as the GPU path but is OBSOLETE: pure-Rust, builds + runs our GGUF, but CPU-only result was 3.3 tok/s (7x slower than llama.cpp) and its CUDA build needs CUDA 12.x toolkit (winget only has 13.3 which DROPPED Pascal sm_61). Abandoned.
INSTEAD: Antigravity found a prebuilt PrismML CUDA llama.cpp fork (`C:\FreshStart\swarm\bin_cuda\` — has ggml-cuda.dll, llama-server.exe, cudart64_12.dll, CUDA 12.4, supports Pascal sm_61). Benchmark on 1080 Ti: ~936 tok/s prompt, ~65 tok/s gen (Q1_0). API-identical to llama-server → Nascence's model_client works UNCHANGED, just point SERVE_URL at it.
**Nascence GPU config (LIVE):** HOT lane = CUDA llama-server on 1080 Ti, port 11470, model **Ternary-Bonsai-8B-Q2_0.gguf** (2-bit), -ngl 99, **--parallel 4 --ctx-size 16384 (=4 slots × 4096) --cont-batching**. BACKGROUND lane = CPU llama-server, port 11460, Q1_0. `SERVE_URLS` (hot→11470). `scripts/launch_servers.ps1` updated.
**VRAM breakdown (exact, from server log):** model 1918 MiB (loaded ONCE, shared across 4 slots) + KV cache 2304 MiB (scales with TOTAL ctx, NOT slot count — was the bloat at 16384) + compute 304 MiB = ~4.5GB process + ~1.6GB Windows desktop = ~6.5GB nvidia-smi. KEY LESSON: KV cache is sized by total n_ctx; dropping ctx is the VRAM lever. One server with --parallel N shares the model (don't run N separate processes = N model copies). 4 slots cost the same VRAM as the old 1-slot 16K config.
**GPU concurrency PROVEN:** 4 reqs sequential 4.9s vs concurrent 2.2s = 2.2x. Real GPU batching (impossible on CPU). This is the substrate for the fan-out topology (roadmap 0.3). Orchestrator still runs hot path SEQUENTIALLY for now — fan-out not yet built, but slots are ready.
**Q1 vs Q2 finding:** Q1_0 on GPU = 6.6-11s/thought but ~1/3 runs TRUNCATE (1-bit emits premature closing-quote under JSON grammar — intermittent, parses valid-but-short). Q2_0 on GPU = 12.6-17.3s/thought, **0/4 truncation**, markedly better Jung voice. Q2 is the chosen hot-lane model — the model swap fixed truncation cleanly, no retry hack needed. All vs 73s CPU baseline = ~5x faster.
**VRAM coexistence constraint:** GPU hot lane ~6.4GB + Buddha's deepseek-r1:8b ~6GB > 11GB. Can't both fully fit on 1080 Ti. Run Nascence GPU lane with sim/Buddha paused, or relocate one.

**RELIABILITY + FAN-OUT BUILT & PROVEN 2026-05-29 (Test Build 0.2):**
- **GPU→CPU failover** (model_client): `SERVE_CHAINS` per lane (hot=[11470 GPU,11460 CPU]). call_node_json now takes a URL chain — TRANSPORT failure → next server, CONTENT failure (bad JSON) → retry same. PROVEN: killed GPU server, hot call logged "recovered on fallback server 11460", returned valid result.
- **Watchdog** (`scripts/supervisor.py`): launches/adopts both lanes, health-checks every 15s, auto-restarts a dead server. Supersedes launch_servers.ps1 for production (`python scripts/supervisor.py`, runs in own terminal). PROVEN: killed GPU, supervisor relaunched it unaided.
- **Wave-2 fan-out** (orchestrator): Perception → gather(Emotion ∥ Salience ∥ Memory-Router) → DB → Reflection → Critic → Executive → Voice. Salience + Memory-Router relaxed to read Perception ONLY (emotion not yet available in Wave 2; still reaches Reflection/Executive). Peak concurrency 3.
- **Hedged Reflection** (`NodeBase.run_best_of`, n=`REFLECTION_HEDGE`=2): fires 2 concurrent drafts, keeps best via `_score_candidate` (ReflectionNode penalizes drafts not ending in terminal punctuation = truncation guard). Critic-retry path also hedged.
- **Slot decision:** --parallel 4 is correct (fan-out peak 3 + 1 spare; hedge uses back-half slots). Rejected "2 slots per node ×6" — duplicate slots share ONE process so don't survive a crash; Q2 already fixed the content-failure (0/4). Real redundancy = separate-process GPU→CPU failover + watchdog.

**node_base attr renamed:** `self.base_url` → `self.base_urls` (list/chain). Any helper referencing base_url must use base_urls.

**EMBEDDING MEMORY + SEEDING DONE 2026-05-30 (Test Build 0.3):**
- **Embedding retrieval** (`core/memory/store.py`): every fragment stored with 384-dim float32 vector (sentence-transformers `all-MiniLM-L6-v2`, in-process, lazy-loaded, ~90MB). `retrieve()` embeds query (raw_input + perception.summary, passed from orchestrator) → cosine similarity, time-bias multiplier, keyword fallback for vectorless fragments. Proven: "what am I hiding from myself?" → shadow 0.435, math −0.017. numpy 2.4.4 + sentence-transformers 5.4.1 already installed.
- **DB schema:** added `origin` column ('seed'|'lived', default lived) + migration (ALTER if missing) + idx_origin. `store_fragment` takes origin + optional timestamp. `SEED_WEIGHT=0.9` in retrieve → seed fragments weighted below lived so the entity individuates BEYOND its seed corpus over time (provenance distinction, founder's key call).
- **Memory seeding** (`scripts/seed_memory.py`): 24 EPISODIC first-person fragments (lived self-history, "I met Freud in 1907...") + 30 SEMANTIC abstracted-3rd-person concept fragments (shadow, individuation, etc). All origin='seed', timestamp=2015 (deep background, never recency-boosted). Curated+sparse by design (NOT the full corpus — flooding would make it retrieval-completion over Jung text). Re-running clears prior seeds first (idempotent). PROVEN: "relationship with Freud?" → grounded first-person autobiography from seeded memory.
- **Gutenberg source:** `C:\Knowledge` = SPGC corpus (55,905 books, tokenized lowercase no-punctuation format). Jung's actual work = PG48225 "Collected Papers on Analytical Psychology" (~168k tokens). Token format unusable for readable injection → seed fragments hand-authored from known biography/framework instead. FreshStart `data/Library/cache/` has separate readable .md chunks (Freud, James, Kant) but those are the sim's library.
- **Layer→person mapping (founder design):** episodic=first person (inhabited memory), semantic=abstracted 3rd person (concepts as tools, avoids self-quotation collapse).
- **Known minor issue:** open-ended "tell me about yourself" still leans on axiom recitation (lists speaking_constraints) even with seeding — broad self-questions are the hardest case. Specific questions (Freud, shadow, childhood) ground cleanly in seeded memory.

**Voice/echo fixes 2026-05-30:** voice_example REMOVED from state.axiom (was injected into every node prompt → all nodes copied it verbatim). Voice node loads it separately as "register only, never reproduce". Reflection got anti-echo rules. Hedge temps spread 0.35/0.75 (were 0.2/0.5, too similar).

**SPECIALIST RESEARCH + TEACHER LOGGING 2026-05-30:** Researched roadmap 1.0 (docs/RESEARCH_specialists.md). Key findings: (1) segment nodes — Emotion/Salience/Perception need NO LLM (distill to MLP regressor on MiniLM embedding, sub-ms); only Reflection/Executive/Voice need generative specialists. (2) "Same base" = ONE Bonsai base + tiny swappable LoRA adapters (Bonsai is ALREADY BitNet-format ternary → directly LoRA-fine-tunable, no train-from-scratch). (3) Data problem solved: prompt-engineered nodes ARE the teachers. Tooling: Tether QVAC fabric (GPU LoRA on BitNet, Vulkan/Metal not CUDA — 1080Ti Vulkan untested, CPU fallback on Threadripper). Founder has OllieEmerges peft_forge.py LoRA experience.
**Teacher logging LIVE (Phase 0 done):** `core/training_log.py` → `data/training/<node>.jsonl`, one line per node call: {user_prompt → output, raw_input, cycle_id, system_prompt, hedged}. Wired into NodeBase.run + run_best_of (best-effort, never breaks cycle). Toggle `NASCENCE_TRAINING_LOG=0`. Verified: 1 cycle = clean teacher examples for all 8 hot nodes. Test data cleared; real data accrues from next conversation. **Specialize only AFTER node behavior stabilizes (specializing freezes a node) — logging is the only thing to do now.**

**MINIMAL AFFECT LOOP LIVE 2026-05-30 (Direction stage 3/4, within-session):**
- `AffectState` in schema.py: carried 8-dim affect, persists across cycles (the ONE field new_cycle does NOT reset). Homeostatic update: `A = A + gain·(reading−A) − decay·(A−baseline)`, gain=0.5 decay=0.2, clamped. AFFECT_BASELINE = neutral except arousal 0.3. One timescale by design.
- Orchestrator calls `state.affect.integrate(state.emotion)` after Wave-2 emotion runs. EmotionOutput = instantaneous reading (the stimulus / teacher output); AffectState = carried/integrated mood that modulates.
- **Modulation channel = sampling temperature only, generative nodes only** (reflection/executive/voice have `affect_modulated=True`; executive/voice base_temperature=0.4). `AffectState.temperature_bias()` = 0.25·arousal − 0.30·fear − 0.15·anger + 0.10·joy, clamped [−0.15,+0.25]. node_base `_temperature()` + run_best_of shift the hedge spread by bias. Classifier nodes NOT modulated (JSON stability). NO routing gates yet (deferred — earn from data).
- **Telemetry:** `data/affect_log.jsonl`, one line/cycle {emotion reading, carried affect dict, temp_bias} via orchestrator `_log_affect()`. THIS is the point — instrument before gating.
- PROVEN: "I am terrified" → fear 0.50 (tbias −0.11, narrows generation), then 2 neutral inputs → fear 0.15 → 0.04 (homeostatic recovery, NO spiral/lock-in). The restoring force is the safeguard against the rumination-attractor failure mode (= FreshStart coord death-spiral pattern).
- **Design contract (from long affect discussion):** affect = neuromodulation/control-layer, NOT representation/VRAM. "Fear reshapes the space cognition occurs in." Next timescales (cross-session tonic mood, refractory gating, affect-gated ROUTING: skip Curiosity under fear / collapse Reflection hedge when urgent) are DEFERRED — add only when affect_log shows they're needed. gain/decay/bias coeffs are first guesses to tune from observation. "Safety and realism share mechanisms but diverge in boundary conditions" — allow attractors, prevent absorbing states.
- System Overview has new "Affect Loop" section + pathway stages 3/4 marked ◐ started/within-session.

**CONVERSATION QUALITY FIXES 2026-05-30:** (1) Test contamination in DB — 6 test fragments from dev runs were causing bad retrievals (weather non-sequitur). Cleaned via `scripts/_clean_test_fragments.py`. (2) **Conversation history window** — CRITICAL missing piece: no rolling context between cycles. Added `conversation_history: list[dict]` to CognitiveState (persists, NOT reset by new_cycle, rolling 5-exchange window). Orchestrator appends each completed exchange. Reflection + Executive _build_prompt now inject last 3 exchanges at top of prompt. This fixed referential statements, echoing, and conversational coherence. (3) Test data cleanup script: `scripts/_clean_test_fragments.py`.

**SUBCONSCIOUS NODE DONE 2026-05-31 (Test Build 0.3):**
`nodes/subconscious_node.py` — standalone class (not NodeBase). Three timescales: T1 (30s, zero LLM) clusters Critic rejection embeddings into tensions + tracks resolution_attempts + applies pattern decay + reads affect_log for emotional signature; T2 (event-driven, one LLM call) fires only when cluster crosses MIN_RECURRENCE=3 + MIN_SPREAD=2h + not echoing (cosine dist > 0.15) → writes first-person self-observation to archive origin='lived'; T3 (1h) nudges state.affect.baseline toward 7-day emotional signature (bounded ±0.1 per dim). Shadow capture wired into orchestrator critic retry block — stores pre-suppression draft + corrections to `shadow_events` table before draft is overwritten. `subconscious_state.json` written every 30s. `subconscious_log.jsonl` on T2 events. Proven: clustering detects tensions from seeded shadow events.

**S-MMU 4-TIER MEMORY DONE 2026-05-31 (Test Build 0.3):**
All seeded fragments now use layer='archive'. Retrieval uses tier-mixed slots (2 archive + 2 semantic + 4 episodic) instead of flat cosine sort. Affect-importance scoring on new episodic fragments (importance = 0.4 + 0.6 × arousal). prune_episodic(keep=500) available. Migration adds `importance` column to existing DBs. Proven: "born in 1875" (archive, score 0.414) now always surfaces for biographical queries; "age is a construct" (semantic, score 0.339) stays in its own tier and doesn't displace it. Changed files: core/memory/store.py (full rewrite of retrieve()), scripts/seed_memory.py (layer='archive' for all seeds), core/orchestrator.py (affect-importance passed to store_from_cycle).

**Status (2026-05-29):** Test Build 0.2 COMPLETE — GPU-accelerated, fan-out, hedged, fault-tolerant, all proven live. Fan-out cycle ~17s (hedge offsets fan-out's ~1.5s saving; net same wall-clock but +quality +truncation-immunity +resilience). Servers: 11470 (GPU hot Q2, --parallel 4), 11460 (CPU bg). **Supervisor running in background (watchdog).** Harnesses in scripts/: _smoketest, _first_thought, _concurrency_test, _failover_test. Roadmap next: 0.2 live REPL use / accumulate episodic memory → embedding retrieval → (optional) Executive+Voice collapse for latency.

**How to apply:** This is a separate project from FreshStart. Do not cross-reference or modify FreshStart files when working on Nascence. The sim stays running independently.
