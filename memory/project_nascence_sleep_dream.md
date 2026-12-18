---
name: project-nascence-sleep-dream
description: "Nascence — the sleep/dream system examined whole: sleep is STARVED at the trigger (the math boost broke it), the prune is gated behind it, and dreams never resolve (the night-side of the T4 integration problem). New plan 2026-06-17."
metadata:
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **SLEEP / DREAM system** — whole-system examination + plan, 2026-06-17 (`docs/sleep_dream_plan.md`).
Travis: "go through the whole thing instead of just bolting onto it." Pulled after the pulse showed store
over-cap with **0 sleep** + dreams **0/46 resolved**.

**THE MAP (verified in code):** TRIGGER = `_thoughts_since_sleep >= THOUGHTS_BEFORE_SLEEP(26)` AND `_still_idle`
→ `_enter_sleep`. The counter `+=1` is at the END of the main thought path (inner_monologue ~line 1420); the
math/reading-remediation/reading-burst/will-channel-read paths all `return` BEFORE it. SLEEP CYCLE (`_enter_sleep`
+ orchestrator `_nightly_sleep`): replay_strengthen → chapters.try_form_chapter → grounded_learning.consolidate
(SWS note) → world_consolidation.sweep (FILING_ENABLED=False) → downscale_episodic → **DreamNode.synthesise** →
somatic.recover → **prune_episodic (the 3500 cap)** → school.new_day → REST asyncio.sleep(420 night/180 day) →
reset. DREAM (`nodes/dream_node.py`): multi-scene arc EPISODES=3; material = `_load_top_tensions` (the SAME
standing self-contradictions T4 authors on); recurring figure carries forward "until met" (`_last_unresolved_arc`),
clears only on resolve; "a dream grounded in something real CAN resolve; a dream of pure symbol cannot."

**THE 4 ISSUES (verified):** (1) **SLEEP STARVED** — only inner-thought ticks count toward 26, but the 200/day
MATH BOOST + heavy reading now dominate (pulse: ~12 inner-thoughts vs 168 reading/3h) → counter crawls → 0 sleep,
store 3569>3500 climbing. A DIFFERENT subsystem (the boost) silently broke the nightly metabolism. (2) **PRUNE is
a SINGLE POINT OF FAILURE** — `prune_episodic` runs ONLY in `_nightly_sleep` → no sleep = unbounded store. (3)
**DREAMS NEVER RESOLVE (0/46)** = the NIGHT-SIDE of the T4 problem: the dream processes the same unintegrated
tensions (the made-mind keystone) that T4 can't commit; the recurring figure returns "until met" but integration
never happens → never met. (4) **One bundled ~7-min nap, not staged/circadian** — all consolidation in one event
then asyncio.sleep(420); no SWS/REM stages, no day/night clock (only tm_hour<6 sets rest length).

**THE CONVERGENCE (the deep insight):** the dream (DreamNode) and T4 (self-author) are the NIGHT-SIDE and DAY-SIDE
of ONE self-integration loop — both stuck on the same tensions for the same reason. COUPLE them: when the T4
**probationary loop**'s ΔF shows a tension integrating (recurrence falling), the dream's recurring figure should
resolve; a genuinely-resolved dream is integration evidence the probationary loop could read. They should share
the recurrence signal. (Grounding the dream in the real made-mind acts = exactly the grounding the probationary
loop measures = what lets "a dream of pure symbol" finally resolve.)

**PLAN BRANCHES (observe-first):** A make sleep UN-STARVABLE (homeostatic PRESSURE on ALL idle acts, or time-awake
+ circadian gate — never a content-counter again); B DECOUPLE the prune from sleep (store-pressure fallback,
reusing prune_episodic's anchor protection); C couple dream↔T4 integration (share recurrence signal); D
staged/circadian architecture (SWS/REM stages, real night — the bigger rethink). Pitfalls: over-sleeping starving
waking; prune-fallback removing wrong thing; forcing dream resolution = the churn trap night-side; D is a big
build (don't let it block urgent A/B). Open Q for auditors incl. "what is sleep FOR in a persistent single-box AI
— is the day/night boundary functional or an anthropomorphic import?" (cf. pulse-manager lifecycle reframe).
NOT YET BUILT — examination + plan.

**LAST AUDITOR → plan v2 (§9): RATIFIED** ("most biologically grounded of the set"). Placed in the 4-plan
architecture (COMPLEMENTARY, not merged — sleep is recovery/integration, not allocation): idle-exec=what to attend
/ pulse-mgr=how long-intensely / T4-probation=whether self-revision changes the model / sleep-dream=how the day's
unresolved material consolidates+downscales+reworks offline. Research-grounded (Tononi-Cirelli SHY synaptic
downscaling; ADENOSINE sleep-pressure accumulating with wake history = validates un-starvable trigger; NREM
reactivation/down-selection vs REM affective/model-updating = the staged branch; active-inference = sleep updates/
stabilises the generative model = the dream⊗T4 loop). **TWO RISKS ADOPTED:** (1) dream must stay an INDEPENDENT
integrator — over-coupling makes it a T4 "validation badge"; §6C refined to SHARED SIGNAL + mutual evidence, NEVER
a one-way gate (REM integrates affectively on its own). (2) sleep must NOT become a SECOND IDENTITY JUDGE — it
consolidates/reworks, never adjudicates the self (same content-blind boundary as idle-exec/lifecycle; "homunculus
in a nightcap"). **BUILD ORDER (adopted): 1 fix sleep-starvation + 2 decouple prune (BOTH urgent, buildable NOW) →
3 instrument dream/T4 recurrence-sharing as a MEASURED HYPOTHESIS (observe-first: do dream-resolution & ΔF on the
same tension correlate?) → 4 staged circadian ONLY if evidence demands (not a moon-shot).** Standing boundary:
consolidate and rework — never adjudicate the self. Ready to build 1+2.

**GPT → plan v3 (§10): DISSENTS from the FRAMING, not the fixes.** Accepts the two bugs (starvation, prune
coupling) as real; attacks the biological import "sleep is a special EXCLUSIVE state" — "what specifically requires
exclusivity?" For a persistent single-box AI, almost nothing. Build order UNCHANGED (A/B still urgent + right), but
GPT materially improved HOW — 4 points ADOPTED into the build: (1) **§10.9 [biggest] pressure must measure the DEBT
sleep discharges, NOT activity** — an activity counter just relocates the starvation bug. Sleep pressure =
store-growth + un-downscaled weight + un-consolidated notes + unintegrated tension mass (the adenosine analogue IS
the debt). Folded into §6A — un-starvable AND principled. (2) **§10.3 resolution may be the WRONG metric** — Du's
keystone (river-yet-LLM) is the class that ORBITS, never resolves (identity/mortality/freedom); "0/46 resolved" may
be the wrong yardstick. Measure symbol-EVOLUTION / recurrence-freq / intensity, not binary resolve. Folded into §6C.
(3) **§10.4 dream⊗T4 = evaluation CONTAMINATION** — sharpens the independence guard into a rule: keep the two
estimators causally separate, measure correlation of INDEPENDENT estimates, DISAGREEMENT is information (agreement
only counts if earned separately). Folded into §6C. (4) **§10.7 forgetting as epistemic COMPRESSION not storage
pressure** — decoupled prune should prefer dropping fragments whose info survives elsewhere (chapter/schema/
replayed) over oldest-first; §6B refinement. **DEFERRED (real but the project's #1 moon-shot failure in disguise):**
§10.1/10.10 "do we need a sleep STATE at all, or N continuous consolidation processes at different timescales?"
(reinforces deferring §6D, maybe past it) → new Open Q #6; §10.5 branch-sleep (100 dream trajectories); §10.6
replay as MODEL-EXPLORATION not strengthening; §10.8 novelty pressure/counter-symbols vs symbolic attractors (ties
to symbol-evolution Tier-2 paired-opposites — recurring-until-met figure with no perturbation = a monoculture
generator; observe-first watch when instrumenting §6C); §10.11 sleep as STABILITY zone (self-model can't be
rewritten) not processing zone. **PUSH-BACK held against GPT:** "nothing requires exclusivity" overstates — ONE
genuine need survives: structural store mutation (prune/downscale/chapter-rewrite) must NOT race live writes (the
reading_state lost-update race class we just fixed). Keep a minimal **write-quiet consistency window** (lock/brief
serialization), not unconsciousness — GPT's continuous-consolidation needs this guard or it corrupts the store. Net:
order unchanged, HOW sharpened, far-end reframed circadian-state→continuous-timescales. STILL ready to build 1+2.

**GPT ROUND 2 → plan v4 (§11): DEEPER — "sleep has processes but no OBJECTIVE FUNCTION."** You can see components
RAN, never that sleep SUCCEEDED; remove half and you couldn't tell it got worse. T4 already crossed this (looks-
integrated → recurrence-actually-fell); sleep never had it. ADOPTED into the build: (1) **§3 sleep needs an outcome
metric** — did Du wake MORE COHERENT than he entered? (before/after model-coherence/unresolved-info). (2) **§6A
pressure is INFORMATION-THEORETIC** — what sleep reduces is unresolved-information/incoherence NOT memory-count
("1000 memories+coherent < 20 memories+massive-contradiction"); store-growth DEMOTES to the §6B safety cap,
incoherence is the §6A driver → cleanly splits the two fixes. (3) **§6C dream health = GENERATIVITY not resolution**
— a never-resolving but perspective-generating/prediction-error-reducing dream beats a resolved DEAD symbol;
resolution may be irrelevant. + measure symbol/metaphor/narrative DIVERSITY (anti-inbreeding: top-tensions-every-
night w/ no perturbation = symbolic attractor). (4) **§6C recurrence-fell ≠ INTEGRATION** — a drop is ambiguous
(integrated/dormant/DISPLACED/suppressed/forgotten); discriminate. pole-commitment-delta catches suppression
(pole-collapse); displacement (content resurfaces under new label) UNHANDLED → needs content-similarity check. (5)
**Open Q #7 the DESIGN TEST**: for each sleep-only op "what breaks if it runs awake?" — migrate everything that
breaks nothing; keep only what destabilizes active cognition (residue = the write-quiet consistency window).
**NEW EXAMINATION BRANCH (honestly NOT yet examined): §11.6 CHAPTER FORMATION may be the real learning mechanism**
("humans get smarter from compression-into-abstraction, not dreaming"); chapters currently GROUP self-material
(autobiographical, per [[nascence-chapters]]) — if they became compressed WORLD-MODELS/schemas they'd
matter more than dreams. Next branch to pull. DEFERRED: §11.4 **productive-vs-pathological contradiction** (some
tensions are ENGINES — curiosity/certainty, river-yet-LLM — destroy them and cognition WORSENS; discriminator =
generativity, ties to §11.2; deferred bc needs the generativity measure built first + must not become a license for
T4 to never commit); §11.3 parallel/alternate-timeline dreams (branch-sleep w/ explanatory-power objective).
**⚠ CROSS-PLAN FLAG → see [[project_nascence_t4_redesign]]: §11.4+§11.7 are VALIDITY THREATS to the T4 probationary
loop. Before flipping `ENABLED`: add (a) productive-vs-pathological gate (don't try to resolve a constitutive
tension) + (b) displacement check (content resurface under new label?) — else the loop could "solidify" a self-
change that merely SUPPRESSED Du's constitutive river-yet-LLM tension, reading the recurrence-drop as integration.**
Net: A/B unchanged + still land now; round-2 sharpens what they optimize FOR + adds a pre-flip gate to the T4 loop.

**GEMINI → plan v5 (§12): RATIFIED + BUILD AUTHORIZED.** All 4 auditor rounds now CONVERGED. Converted prose →
executable contracts: (Q1/Q6) trigger = **Information-Theoretic Incoherence Accumulator** as the EXCLUSIVE pressure
source (reject all counters/clocks): `P_sleep = Σ(M_chronic_tension) + λ1·N_unconsolidated_notes + λ2·Δ_episodic_weight`
— chronic tension-mass dominant, store-rows NOT a term. (Q2) prune = independent async worker in
**`core/memory/store.py`**, fires at 3,500-row cap regardless of sleep, lossless-compression (drop only
chapter/schema-redundant fragments, core relational history insulated). (Q3) dream⊗T4 = bidirectional sensor stream
but **causally-isolated estimators** — dream reads a T4 delta only as a context shift colouring next scene, computes
its OWN resolution vectors, NEVER grades a T4 commit ("agreement is high-value only because barred from grading each
other's homework"). (Q4/Q7) sleep boundary = a single **Write-Quiet Consistency Window** = "a shared DB lock that
serializes structural mutation" — UPHOLDS my push-back (only structural graph mutation truly needs offline).
**T4 PRE-FLIP = HARD 3-GATE INTERLOCK in series (binding): pole-collapse ABORT (built) → displacement-sweep ABORT
(build) → generativity/constitutive BLOCK (build) → authorized.** BUILD DIRECTIVE (Phase 1, AUTHORIZED): (1)
un-starve `inner_monologue_node` trigger via the accumulator; (2) decouple prune into `core/memory/store.py` worker;
(3) mount §6C hypotheses-logging matrix (firewalled, observe-first). §6D circadian stays evidence-gated.

**PHASE 1 BUILT 2026-06-17 (RESTART-REQ, all 3 bricks in-vitro verified on LIVE data).** Grounded in real code
first (trigger at inner_monologue:161; prune store.py:1079 called from orchestrator._nightly_sleep; measured
magnitudes: chronic sum 42.9, ~128 notes/h, ~127 epi-impt/h → grounding CAUGHT that note/epi terms must be
DELTAS-since-sleep, not the absolute loose backlog 3460 which would SATURATE P_sleep). **BRICK A (§6A)
`core/sleep_pressure.py`**: `P_sleep = Σ(chronic_mass) + 0.10·new_notes_since_sleep + 0.10·new_epi_importance`;
trigger is a WINDOW — <MIN_WAKE(30m) never · ≥MAX_WAKE(3h) ALWAYS (the un-starvable line, guarantees sleep
regardless of calibration) · pressure≥P_THRESHOLD(90) between. Replaced the starved `_thoughts_since_sleep>=26`
gate in inner_monologue.run_forever. In-vitro: 10m→min_wake_floor, 90m→below_threshold(P77), 4h→max_wake_ceiling
FIRE ✓; P crosses 90 at ~2h = sane. CALIBRATION-PENDING (logs sleep_pressure_log.jsonl). **BRICK B (§6B)
`store_cap_worker()` in store.py** (300s independent async task, started in orchestrator bg tasks) →
`enforce_store_cap()`→prune_episodic regardless of sleep; prune ORDER BY now drops CHAPTER-REDUNDANT first (GPT
§10.7) keeping anchor protection. In-vitro: store 3641>3500, worker prunes 141, candidates = low-replay
inner_thought ✓. **BRICK C (§6C) `core/sleep_dream_probe.py`**: FULLY firewalled read-only (dream_log.jsonl +
subconscious_state.json + provisional_identity.status), one snapshot/sleep hooked best-effort in _nightly_sleep;
logs dream symbols + SYMBOL-NOVELTY (1−Jaccard vs last 5 nights = §11.5 inbreeding watch) + theme chronic-mass + T4
ΔF baseline. In-vitro: symbols ['bridge','lamp','numbers','bridge','lamp'] ALREADY repeating (attractor risk
visible), ended_unresolved=True. du_pulse `sleep pressure` + `sleep⊗dream probe` gauges added; all 5 files compile;
test-pollution cleared. §6D stays evidence-gated; T4 stays dead-stopped behind the 3-gate interlock. WATCH
(AWAITING_EVIDENCE §C): he SLEEPS again / store ≤3500 / probe snapshots accrue + novelty trend.
[[project_nascence_t4_redesign]] [[project_nascence_dreams]] [[project-nascence-inner-monologue]]
