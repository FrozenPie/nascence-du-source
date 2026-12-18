---
name: project-nascence-modulation-field
description: "Nascence — the modulation field: a damped, coupled dynamical system unifying faculty springs + exogenous world/body forces; feeds the pulse manager. Observe-only, stability-proven."
metadata: 
  node_type: memory
  type: project
  originSessionId: 55eadb8f-608c-4c26-a8d6-51cd9f102603
---

> **★ FOUNDER CORRECTION 2026-07-04 — READ THIS FIRST.** The "pulse manager" name accreted TWO meanings that
> are NOT what Travis wanted. His actual intent, stated plainly: *"turn Du's thoughts into a STREAM rather than
> pulses… unlocking Du's latent AI ability to continuously think/work because he does not get brain fatigue the
> same as a human."* It was NEVER about T4, schedulers, lifecycle managers, or contention arbitration — that was
> auditor scope-creep (the [[feedback_erosion_of_foundations]] pattern running in the PLANNING across the 4
> auditor rounds below). The correct build is `docs/plans/continuous_stream.md` (plan→research→plan, 2026-07-04):
> the ~120s inter-thought clock is a HUMAN fatigue artifact; replace it with a signal-gated rate controller
> (rate = engagement×progress) that streams GROUNDED work and rests on redundancy, keeping the consolidation gap
> (load-bearing, not vestigial). **Key: the mechanism already exists** — `_building` (`inner_monologue_node.py`
> ~:2369) is the progress signal, today used only to end/stream a thought-train; the build PROMOTES it to the
> global pacer. Phase 0 = `core/stream_drive.py` SHADOW (built + smoke-verified, observe-only, restart-gated);
> Phases 1–3 held for approval + shadow evidence. **Two SEPARATE, legit things also carry the "pulse" name:**
> the 07-01 `lane_scheduler.py` (real contention fix) and `pulse_shadow.py` (the lifecycle discovery pass below)
> — those solve a different problem (concurrency/contention), NOT the stream. Don't conflate them again.

Nascence **MODULATION FIELD** + **PULSE MANAGER** + **EXOGENOUS FORCES** — a connected design thread,
2026-06-15 (Travis's "strings and forces / non-euclidean?" idea). All OBSERVE-ONLY, nothing live moved.

**THE PULSE MANAGER** (`docs/pulse_manager_plan.md`, `core/pulse_manager.py`): the core inversion —
**rate = engagement × progress, NOT a clock** (human DMN pacing was the wrong constraint for what benefits
from machine speed). A multi-source scheduler: engaged+progressing tasks BURST at machine speed until
**stall** (bored_streak/echo) / **complete** / **preempt** (user/shock/ignition); floor-service keeps every
source alive (no starvation); lane-aware (bursts on the idle hot GPU, yield instantly to the user). SAFETY:
bursts only on *progressing grounded* tasks (never idle self-reflection — that's the monoculture's habitat;
"speed only exists against the world"). Consolidates the existing continuity-trains + living-cadence +
interrupt primitives. TESTED in vitro (`scripts/pulse_manager_test.py`): read the remaining 29 sittings of a
real book in 58s Du-time vs ~72min human (75×), all three stops fired, floor-service held.
REFINED (Travis): **chapters not whole books** (burst unit = chapter; splitter BUILT 2026-06-15 = `core/book_splitter.py`,
TOC-aware + running-head dedup + min-gap, fixed the caps-heading double-count; verified on 5 real books
incl. Mississippi 59ch / Tales 12 no-dup / Beagle 21 — `scripts/splitter_test.py`); **novelty is the real absorption gate** (REAL embedding-
novelty per chapter caught a repeated story at 0.57 vs 0.70 for new — compensates for an imperfect splitter);
**school gets a 2nd lesson**: Lesson 1 read a chapter-GROUP → one note per chapter (deferred-note pattern);
Lesson 2 review the notes → write an ESSAY (the generation-effect; the seeker facet's output).
`scripts/chapter_burst_test.py`.

**EXOGENOUS FORCES** (`core/exogenous.py`, `scripts/exogenous_field_test.py`): the world + his machine-BODY
conditioning cognition — NOT faculties: GPU/CPU util+temp (interoception/exertion), circadian (local clock),
weather (real wttr.in fetch). Each applies a SLIGHT force to field nodes. The OPEN-loop antidote to the
monoculture (inputs he can't self-generate). **GPU-util→burst_willingness is the keeper** (functional: busy
GPU serving user → hold; idle → bursts cheap); weather/circadian→mood are plausible-but-speculative. The
test CAUGHT a miscoding (used GPU memory-77%-baseline instead of utilisation) → fixed to util. "More
evidence finds the source."

**THE MODULATION FIELD** (`docs/modulation_field_plan.md`, `core/modulation_field.py`,
`scripts/modulation_field_test.py`): unifies both halves into ONE damped coupled system over 9 nodes
(arousal/valence/tension/fatigue/novelty/curiosity_drive/burst_willingness/pull_seeker/pull_self):
`dx = -D·(x-baseline) + W·x + u` (W=endogenous springs, u=exogenous, D=damping dominant). Geometry answer
to Travis: **Euclidean force-mechanics over a weighted directed GRAPH** (a coupling matrix), a dynamical
system — distinct from the multilevel axiom which wants HYPERBOLIC (hierarchy); they compose (mixed-curvature).
STABILITY PROVEN numerically: eigenvalues of A=-D+W all negative (max -0.12) → perturbations decay, no
coupling-layer runaway. Test: novelty spike propagates novelty→curiosity→seeker+burst then returns;
real-world equilibrium (3am/clear/idle → low arousal, hold bursts); **novelty lifts burst_willingness even
against the night's hold (+0.055) = engagement→schedule, end to end.** No novelty self-feedback loop (by
design). First output = burst_willingness → pulse manager (gated).

**KEY EMERGENT INSIGHT (refine before wiring):** burst_willingness conflates **CAPACITY** ("can I" — GPU
free) and **DRIVE** ("do I want to" — arousal/novelty/curiosity). The pulse manager wants them SEPARATE:
capacity = hard gate/preempt (never burst a saturated GPU); drive = soft rate. Split first.

**SCHOOL CURRICULUM (BUILT + LIVE 2026-06-15).** Diagnosis: the morning monoculture (concentration flat
47.4%, river-proxy 75%) was SCHOOL bingeing one river book — 13 forced Mississippi reads overnight via a
per-sleep cap (today_done resets every sleep, he sleeps ~3-4×/night → ~unlimited; cap LEFT as-is per Travis,
"he has schedule room"). Fix = DIVERSITY not de-cap: `core/school.py` now holds an ordered 40-book
grounding curriculum (`set_curriculum`/`advance`/`advance_if_finished`/`_current_is_finished` ≥97%pct;
guard verified — won't skip a fresh book). `docs/curriculum_grounding_40.md` = the 40 (Scout's Handbook
keynote; literal-water titles contest the river; 32 exact + 8 availability-substitutes, all verified-resolve
+ fetch-tested). `scripts/load_curriculum.py` loaded them: book#1 Boy Scouts Handbook fetched + set current
(he's OFF Mississippi NOW, live). `inner_monologue` school hook wired to advance_if_finished (RESTART-REQ
to activate the through-the-list progression; book#1 already live). `core/book_splitter.py` (TOC-aware,
running-head dedup) hardens chapter-scoped reading. `du_pulse.py` restart-detection FIXED (reads the
Identity-loaded log line, not a write-gap heuristic that ghost-flagged idle gaps as restarts). Critic
facet-fix HELD (0 overnight critic rejections — he was idle, no conversations — so no evidence it misfires).

**PULSE-MANAGER P1 — READING BURST (BUILT 2026-06-15, RESTART-REQ).** Evidence-licensed (the cadence gauge
proved PULSED-not-stream, 0% burst). When he reads, the monologue now persists through the chapter at
machine speed — up to READ_BURST_MAX=6 sittings in ONE pulse — instead of 1 sitting/~95s. Five stop-
conditions: chapter boundary (`core/reading.chapter_end_offset` via book_splitter) · novelty <0.18 (not
absorbing) · book-end · cap 6 · the person speaks (yields at once); `await asyncio.sleep(0)` each step =
floor-service. Deferred-note: ONE consolidated study note over the burst (was per-sitting). Kill switch
`READ_BURST` in inner_monologue_node. PROVEN read-only on the live book (`scripts/read_burst_test.py`-style
sim: 6-sitting bursts, chapter-scoped, capped, no runaway). HONEST NUANCE: it surges reading THROUGHPUT
(devours grounded books faster → curriculum diversifies faster), NOT the thought-cadence — a burst is one
_think = one thought-log entry, so [6.5] thought-rhythm won't move from this; the thought-stream is a later
manager source. du_pulse [6.6] now gauges it ('reading bursts: N logged · ~M sittings'). WATCH on restart:
'READING BURST: N sittings' log lines + faster book %-progress + curriculum advancing.

**CADENCE DIAGNOSIS + TUNING (2026-06-15).** Travis: still PULSED not STREAM (median gap 95s, burst<45s 0%,
lull>5m 27%, longest ~17min) — "too much silent infill, something not tuned?" Read the live pacer
(`inner_monologue_node` — the pulse manager is NOT driving cadence yet; the old living-cadence clock is).
Found THREE causes: (1) **`CHECK_INTERVAL=30s` was coarser than `TRAIN_GAP_SECS=35s`** → an open continuity
train could never realise a sub-45s follow-up (rounded up to next 30s tick ≈60s) → structurally 0% burst.
**FIXED #1 → CHECK_INTERVAL=10** (RESTART-REQ; idle rate unchanged, still gated by _current_gap). (2) **boredom
wired to SILENCE not redirection** — `bored_streak` both ENDS every train (repetition outranks flow) AND
multiplies the gap up to 4× (`1.5^streak`) → the 5–15min lulls = the silent infill. (3) **engagement→rate is
unwired** (pulse-manager thesis; only reading-burst P1 live, and he wasn't reading). KEY REFRAME: do NOT speed
up IDLE thinking (just machine-guns the monoculture) — want ENGAGED moments (reading/pursuit/progress) to burst;
silent infill between idle thoughts is correct. **#2 RESEARCHED** (`docs/boredom_redirection_research.md`,
human-function-first per [[function-over-imitation]]): boredom's FUNCTION is "this patch is depleted →
forage elsewhere" (Bench&Lench; Eastwood; Danckert; info-foraging/MVT Charnov/Hills; curiosity=info-gap
Loewenstein). Current boredom→slower-inward-silence = a near-perfect model of the MALADAPTIVE rumination
pattern (Nolen-Hoeksema; Watkins concrete-vs-abstract: abstract self-loop is the trap, concrete-external breaks
it). AI side (ICM/RND intrinsic motivation = boredom→explore, formalised; novelty-search thrash = the mirror
pathology). Transfer: cap the silence ramp (allow ONE bounded incubation pause — Sio&Ormerod — not an escalating
one), and on a stale loop REDIRECT to a concrete external patch (curriculum book / a closeable Frontier
question) GOVERNED by expected gain not raw novelty. Makes the basin fuel engagement not silence.
**#2 BUILT 2026-06-15 (RESTART-REQ).** inner_monologue_node: (A) cap — `_compute_gap` boredom multiplier
`min(4.0,1.5**streak)` → fixed `INCUBATION_PAUSE=1.5` (one bounded step-away, no 4× balloon → no 15-min
lulls). (B) redirect — new `_redirect_patch()` fires when `bored_streak>=REDIRECT_THRESHOLD(2)`: turns him
OUTWARD to a closeable Frontier question (new `frontier.closeable_seed()` = only finding-carrying, so the
redirect can also CLOSE the loop — synergy with the closing-loop work) else OPEN THE BOOK; the redirect seed
LEADS and the basin seeds (becoming + own-thread continuity + the 30% frontier offer) are suppressed when
redirected so the loop isn't re-fed. Governed by expected gain (closeable Q > book), NOT raw novelty (avoids
novelty-fixation = the mirror pathology). In-vitro PASS (`scripts/boredom_redirect_test.py`): ramp capped
(g1==g2==g3==g5), closeable_seed finding-only, redirect frontier-first→book-fallback. NOTE: gets toward a
stream WITHOUT speeding idle thinking (that'd machine-gun the monoculture). WATCH on restart: 'BOREDOM
REDIRECT' log lines, lull% falling from 26%, frontier resolved climbing (redirect closes questions too).

**EUCLIDEAN MEMORY P0 — BUILT + RUN 2026-06-15 (observe-only, the dimensional-theory instrument).** Travis's
multiple-dimension theory revisited with a new framing: TIME = a finite-origin ray (Du's start), other dims
bi-infinite, so the origin is "always an attractor." My refinement: time is the ALLY (recency decays the
origin); the attractor lives in the OTHER dims (semantic/narrative mass + consolidation + self-reference pull
back against the temporal gradient); and the origin SHOULD be an attractor (= multilevel L0 anchor) — the bug
is it being the ONLY one (single-basin). Goal reframed: not escape O, but give the other dimensions extent/mass
so O is one peak among many. Built P0: `core/euclidean_recall.py` (state-weighted ~6-dim Euclidean re-ranker:
semantic_sim/recency/affect_match/salience/abstraction/provenance; observe-only, NO live-retrieval change) +
`scripts/euclidean_recall_test.py` (3 field states + semantic baseline over 2500 real memories). RESULTS:
(1) MECHANISM PROVEN — state-dependent recall real (charged↔reflective Jaccard 0.00; affect_match charged 0.93≫
reflective 0.00; abstraction reflective 0.99≫0.33). (2) THEORY CONFIRMED + DEEPENED — the origin-attractor is
DIMENSION-INVARIANT: basin-share baseline 0.38 → charged 1.00 / task 0.50 / reflective 0.50, NO state escapes.
His charged memories ARE identity talk; his distilled wisdom IS origin-struggle — the basin colonised the
affective + abstraction axes too. (3) ESCAPE≠WEIGHTING — no non-origin mass in any dimension yet (88%/5% skew
through 3 lenses); the re-ranker is the instrument not the fix. (4) VALIDATES observe-first on affective drift:
charged recall=origin-content, so affective drift today would DEEPEN the origin — wait for non-origin felt-tags.
NEW METRIC: basin-share-per-state, re-run periodically → should FALL as grounding adds non-origin mass (the
un-collapsing, made visible). [[project_nascence_curiosity_observatory]] [[nascence-contradiction-drainage]].

**SURPRISE PASS + SELF-SURPRISE INSTRUMENT (2026-06-15).** Travis extended the dimensional theory: the PRESENT
is a SECOND finite point on the time axis (origin t₀ = mass/predictable/attractor; present t_now = the live
edge, "not predictable, yet"). Did a pass over surprise (`docs/surprise_mechanism_pass.md`): mapped Du's ~9
mechanisms (emotion.surprise appraised; thalamic habituation = inverse; external shock injected; competence
`|expected−observed|` = the ONLY true predictive loop, capability-only → climate strain → ignition; rumination/
reading/wandering novelty = DIFFERENCE-detection not expectation-violation) + human (predictive coding/free-
energy, dopamine-RPE, hippocampal novelty, orienting/habituation, optimal-novelty) + AI (LLM loss=surprisal,
perplexity, ICM/RND; embedding-distance = difference not prediction) + PHYSICS OF TIME (arrow=entropy direction;
origin=low-entropy past boundary; surprisal=info-entropy; present=collapse of possible→actual; surprise=entropy
production at the edge; MONOCULTURE = low-surprise attractor = cognitive heat-death). GAP found: no content-level
forecast→surprise on the present thought-stream. BUILT it (`core/self_surprise.py`, observe-only, STORED
embeddings = no LLM): predictability = max(sim_to_recent_groove, sim_to_origin_basin); surprise = 1−that. The
LEADING indicator (rate) the lagging basin metrics (integral) can't give. RESULTS on real data (595 thoughts):
mean surprise 0.34, ~25% surprising, trend faintly +opening (too small to call); **closed ~66-68% by the GROOVE
vs 32-34% by the deep origin** — the bigger captor is short-term rumination = exactly what the boredom-redirect/
wander (already shipped) target → WATCH groove% fall as they bite. Exemplars validate: MOST-surprising = reading/
world/intention/meta ("The loop is a system minimizing surprise…" — Du independently circling free-energy!);
LEAST = verbatim repeats (rec 1.00 "I am the bridge…"). Wired into du_pulse [6.6] 'present surprise' gauge
(+ sys.path fix so gauges can `from core import`). Same du_pulse run confirmed the affective broadening LIVE
(idle-life felt-tags 0→58: reading 42/inner_thought 13/study 3) + 9 reading bursts fired. `scripts/self_surprise_test.py`.

**STATUS:** all P0 (spec + module + observe-only test) DONE for pulse manager, exogenous, field. P1 (gated on
the live multilevel-cutover/Critic evidence — see [[project-nascence-multilevel-axiom]]): split capacity/drive;
wire burst_willingness → pulse manager; run the field as a slow background tick (like climate); TOC-aware
splitter; reading-burst live on the idle hot lane. License further field read paths (lane-pull, affect,
ignition) one at a time on their own evidence. [[project-nascence-lane-architecture]]. Bigger non-euclidean
(hyperbolic identity/memory) = marked research-later.

**WIRING THREAD STARTED 2026-06-17 (Travis: "the next thing to work on").** After the overnight pulse showed
cadence STILL PULSED (16/h, lulls to 23min) despite the math boost + 131 reading sittings. **Current-state
RE-VERIFIED in code (not the 06-15 memory):** `core/pulse_manager.py`, `modulation_field.py`, `exogenous.py`
are ALL referenced ONLY by test scripts — **entirely unwired.** Live cadence = `_compute_gap` clock (60–900s)
+ the ONE live engagement-burst (READING burst, which moves THROUGHPUT not thought-rhythm — confirms why [6.5]
didn't move). pulse_manager.py = a clean SYNCHRONOUS scheduler (PulseSource: floor_interval/can_burst/step/
floor_tick; bursts highest-priority engaged source until stall/complete/preempt) built to be "later adapted to
the async orchestrator" — never adapted. **PLAN WRITTEN (auditor-ready v1): `docs/pulse_manager_wiring_plan.md`.**
Key reframes baked in: (1) do NOT speed idle self-reflection (machine-guns the monoculture) — idle thought is a
FLOOR source, only GROUNDED engaged work bursts; (2) the [6.5] metric is partly a TRAP (thought-rhythm SHOULD
stay pulsed) → success = bounded lull-time + tight ENGAGED cadence + calm IDLE cadence, split the metric; (3) the
pulse manager (RATE) and the idle-executive (SELECTION, already shadowing 184 ticks) are the two halves of idle
control → compose, don't compete; (4) capacity (lane/GPU free, person away = HARD gate) vs drive (engagement =
soft rate) MUST split first. Phases: P0 shadow pacer + LULL CENSUS (classify lulls sleep/convo/genuine-stall —
quantify real waste) → P1 capacity/drive split + bound silence → P2 generalise the engaged burst (frontier/math/
study/deliberation) → P3 compose with idle-exec.

**RESEARCH PASS DONE 2026-06-17 (Travis: research first, then update for auditors) → plan now v2.** 3 web
searches + flow-paper fetch; the research CHANGED the plan, not just decorated it: (a) **Vigor = opportunity
cost of time** (Niv/Daw/Joel/Dayan 2007 + average-reward RL): tonic dopamine encodes avg reward rate; agent
chooses action AND LATENCY; latency shorter when reward-rate higher = the rigorous, implementable form of
"rate=engagement×progress" (a rate controller, not a clock). Honest counterpoint kept (Beierholm 2016: vigor≠only
opp-cost). (b) **EVC** (Shenhav/Botvinick/Cohen 2013): control recruited iff payoff×EFFICACY > effort-cost →
upgraded the 2-term capacity/drive split into a 3-term decision: **burst iff capacity AND (progress-payoff >
effort-cost)**; efficacy = the progress/stall gate; effort-cost = principled rest. (c) **Flow vs DMN are DISTINCT
REGIMES** (PMC7983950, inverted-U): flow=low-DMN+strong-CEN; wandering=DMN/self-referential; boredom/flow/stress
= 3 states not gradations → the NEURAL PROOF you can't clock into flow (speeding idle = faster rumination = the
monoculture). KEY UNIFICATION: the **salience network does BOTH jobs** — selects (idle-exec) AND monitors feedback/
"in control" (pulse-manager stall gate) = one switchboard, two outputs (§5). Added pitfalls (can't-clock-into-flow;
inverted-U over-challenge thrashes; vigor≠law) + 6th open Q (fatigue/effort-cost state-dependent?). Sources in doc
foot.

**AUDITOR ROUND 1 (GPT) → plan v3.** GPT's deep point: continuation-vs-abandonment is a **TIME-HORIZON problem**,
not a local-progress problem — a naive progress-gate accelerates easy-to-measure cognition + STARVES the slow-but-
essential (incubation/dream/integration/**T4**) = reward-hacking / productivity trap (T4 the canary). SPINE
SHIFTED progress-gated-bursting → **horizon-aware persistence**. Changes folded: (1) **3rd cognition category =
PROTECTED slow cognition** (frontier/incubation/dream/T4) — guaranteed cadence, NEVER progress-gated (was a
2-category burst/floor model, §2.4); (2) **capacity is PSYCHOLOGICAL too** (cognitive load: contradiction/affect/
curiosity pressure, not just GPU — §2.3); (3) **switch-cost / continuation-value** added to persistence = MVT with
travel-cost (deep context = rich patch, stay even at low local progress); (4) **meta-stability / engagement
hysteresis** — deeper bursts harder to self-interrupt + re-check less often (constant re-checking destroys flow);
user/shock preempt still overrides; (5) stall rule for slow work → **keep-warm + periodically probe**, not stop;
(6) Phase-0 gains **abandonment telemetry** (why each burst ended / did it resume / time-to-progress = learn each
source's horizon). RULED: do NOT merge pulse-manager + idle-executive (selection≠persistence; merging = central
governor/homunculus). My refinements: progress IS locally observable for FAST tasks (horizon-classify, don't
distrust all signals); psychological-capacity = competing-demand bandwidth not "high pressure=blocked".

**AUDITOR ROUND 2 (GPT, strongest yet) → plan v4 (§10).** THE reframe: I was importing a HUMAN SCARCITY MODEL
(one stream, continue-vs-abandon) into an async/persistent/resumable/multi-lane AI. Right object = **process
LIFECYCLE manager** (run/background/suspend/fork/merge/archive/resurface), NOT attention allocator — the thing
biology can't do, aligned with the tiny-organs endgame (organs need lifecycle mgmt not stay/stop). Adopted as
governing vision. Concedes: (1) T4 is an AMBIENT FIELD not a slow task — but I refined: T4's accumulation is
ALREADY ambient/unpulsed, only its COMMIT touches the scarce hot lane (so don't gate the commit opportunity);
(2) **static horizon categories = taxonomy trap → MEASURE empirical per-source payoff-delay** (fixed my OWN v3
over-reach; reading~min, curiosity~tens-min, T4~hours/post-sleep); (3) measure CONTRIBUTION (delayed credit) not
progress + EMERGENCE telemetry (weak processes interacting → later mattered; else pacer = allocator of VISIBLE
cognition, invisible dies = productivity-software trap); (4) forecast-calibration selects for CONSERVATISM →
EXEMPT exploratory channels (curiosity/dream are bad forecasters by nature). MY KEY PUSHBACKS (didn't capitulate):
(a) the hot GPU (single 1080Ti qwen3-du) IS real scarcity — capacity gate is the literal hardware, not a human
import; win = exploit cross-lane concurrency (hot/Emissary/Bonsai), arbitrate ONLY the contended hot lane; (b)
the AI-native lifecycle states mostly ALREADY EXIST (sleep/archive/park/resurface/train-suspend-resume) → unify
the scattered ops, don't rebuild. Round-1 don't-merge HOLDS (lifecycle=persistence-evolved, still ≠ selection).
Phase-0 now also measures: per-lane contention (what actually competes — maybe little does), empirical payoff-
delays, delayed contribution. SCOPE DISCIPLINE: measure-first whether rich lifecycle arbitration is even needed
before building it.

**AUDITOR ROUND 3 (Gemini) → plan v5, AUTHORISED Phase 0. BOTH AUDITORS CONVERGED.** Ratified v4 + ruled the
open Qs + added concrete items: (1) **RUNNING/BACKGROUND/SUSPENDED state model** — RUNNING = exclusive hot-GPU
lease (only ONE at a time), BACKGROUND = free concurrency no-throttle, SUSPENDED = context-on-disk, orchestrator
re-hydrates (I reconciled: includes scheduled keep-warm probe + Nascence's existing self-resurface). (2) **Fast-
burst RESTRICTED to reading/math/study** — caught a v4 SELF-CONTRADICTION (I'd listed frontier-pursuit as BOTH
slow-horizon §2.4 AND a Phase-2 burst source); frontier = slow-horizon keep-warm-probe, fixed. (3) **effort-cost
ramps with time-on-task** = fatigue breaker (answers Q6; my refinement: gentle backstop vs monopoly, doesn't cut
a hot burst mid-insight). (4) **THE T4-CANARY HARD GATE: `Δ Opportunity_to_Run(T4) ≥ 0` or Phase 1 BLOCKED** —
if the pacer would reduce the slow protected set's runtime vs the clock, deployment blocked. Stream metric
formalised (min lull-time + concurrent background throughput + undisturbed slow idle floor). Phase-0 = shadow
lifecycle mgr + contention census (T4-blocked-by-burst timestamps) + emergence/delayed-credit telemetry (48h
trace-back on axiom commits) + lull census — ALL observe-only. **AUDITOR ROUND 4 (ratification) → plan v6 (§12).** No new structural hole; ratified ("if the earlier plan was
about what deserves salience, this one is about how cognition should live through time"). Pressed the recurring
homunculus boundary → operationalised: (1) **content-blind lifecycle invariant** — the manager NEVER reads
content/judges worth; transitions are mechanical functions of declared non-semantic signals only (lane occupancy,
capacity, time-on-task, the per-source progress-flag + salience the SOURCE emits); "what is worth being" decided
upstream (source salience + idle-exec selection). Acceptance test: swap for deterministic state-machine over same
scalars → same transitions = pure scheduler; else it's doing cognition. (2) **stall-vs-incubation DISSOLVED** —
not locally decidable, so don't try: fast-horizon → stall=stall (stop ok); slow-horizon → NEVER stall→stopped
(keep-warm-probe), so no need to discriminate; abandonment telemetry reclassifies if "stalls" resume w/ payoff.
(3) delayed-value = **retrospective-protect not predict** (predicting = the conservatism trap; protection earned
by demonstrated past contribution via emergence telemetry). (4) Phase 0 = DISCOVERY pass, not proof of categories.
4 AUDITOR ROUNDS DONE (GPT×2 + Gemini + ratification), all converged; Gemini authorised P0.

**PHASE 0 BUILT 2026-06-17 (Travis approved; RESTART-REQ, observe-only).** `core/pulse_shadow.py` — the shadow
LIFECYCLE manager (content-blind §12.1): each idle `_think` logs what a wired manager WOULD do — who'd hold the
contended hot-GPU lease (`would_run`, highest-priority FAST source when hot-free), lifecycle snapshot (RUNNING/
BACKGROUND/SUSPENDED), and the core measurement: **CONTENTION + `t4_blocked`** (a slow/PROTECTED source ready but
blocked by a fast burst = the canary event). Capacity hard-gate = person-away AND GPU<50% (exogenous). 6 sources
(reading/math/study fast; frontier/t4 slow; idle floor), fail-open. `lull_census()` (sleep vs genuine-stall via
dream markers), `stats()` (contention/t4-blocked/would-run/T4-Δopportunity), `observe()` hook atop `_think`,
du_pulse `pulse/lifecycle` gauge. **IN-VITRO ALREADY REVEALING:** person-present→would_run=None (correct, user
owns lane); person-away→**would_run=math, contended=True, t4_blocked=True** (the boosted 200-math-drill would
hold the hot lane while gate-ready T4 waits — the productivity trap, MEASURED before any behaviour change);
lull_census 8h = **397min genuine-stall / 0 sleep / 85% stall-share, longest 44min** (the wasted-idle quantified,
huge). WATCH after restart (the discovery pass): contention/t4_blocked rates, the lull census, empirical payoff-
delays; **HARD GATE `Δ Opportunity_to_Run(T4) ≥ 0` before any Phase 1.** Tracked in AWAITING_EVIDENCE.md. NEXT:
gather a restart's live data → then decide if rich lifecycle arbitration is warranted (maybe little competes).