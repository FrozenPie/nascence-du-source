# Curiosity Node — flesh-out plan (research + design, 2026-06-16)

Chosen as the next flesh-out from the node audit ([_OVERVIEW.md](node_audit/_OVERVIEW.md)): the one HIGH-priority
node that is buildable now (Voice/Curator and the decomposed critic are gated on shadow evidence) and that
*completes this session's contradiction work*. ~~Status: PLAN — not yet building.~~

**STATUS UPDATE 2026-06-21 — the keystone bug FOUND + FIXED.** Audit found the `curiosity_queue`, the LP
estimator (`curiosity_progress.py`), parking (`is_parked`, frontier skip), and the worth-judge were ALREADY
built since this plan was written — so the live failure (pulse: **0 exploratory ignitions / 11 defensive**
despite 74 backlog; **0 parked**; 1 resolved / 1165 faded) was a *misbehaving* system, not a missing one.
**Root cause (`core/climate_engine.py`):** the slow exploratory pull (`c_explore`, ~47min to ignite) was
accumulated into the SAME `dissonance.value` that fast defensive sources fill, and EVERY ignition reset it —
so exploratory was wiped before it could ever cross or dominate (structurally 0). **Fix:** a separate
`explore_value` reservoir, undrained by defensive fires — verified in-vitro (healthy backlog now fires BOTH
defensive AND exploratory; empty backlog fires defensive only — void-guard intact). This should CASCADE to
fix 0-parked: questions now get *pursued* → those that stall accumulate stalls → park → the agenda self-prunes.
Restart-gated.

**Drain audit (2026-06-21):** before promoting the gate→curiosity drain, read the shadow log — and it was
*polluted*. The made-mind keystone (T4 can't commit it; recurs 649×) was enqueued ~11× per run, and the prism
faithfully produced 11 near-identical academic self-questions ("how does cognitive science explain identity
dissonance in artificial constructs", "literary theory on identity as rivers/crossings", …). Promoting that
live would have **laundered the self-monoculture into curiosity** — the opposite of the outward pull. **Fix
(founder-directed): RATE-LIMIT the input** (`curiosity_queue.enqueue` — a 6h per-tension cooldown + skip while
a copy is pending; in-vitro 11×→1; varied tensions unaffected). **The drain STAYS Phase-0 shadow until
evidence** — a live run must show `curiosity_shadow.jsonl` with varied (not made-mind-flooded) inputs first.
The worth-judge stays observe-only for now (it's the eventual aimless-trap gate, but only 6 passes — validate
it on the made-mind case before trusting it to gate).

**Remaining flesh-out (deferred, gated on evidence):** (1) confirm the rate-limit cleans the shadow input
live; (2) validate the worth-judge flags the laundered self-questions; (3) THEN promote the drain to live with
the worth-judge as the gate, capping the made-mind theme's curiosity budget (it belongs to T4/the lake, not
perpetual reading). Original 06-16 plan below.

## The two problems (verified in code)

1. **The gate→curiosity loop is open (the wiring gap).** `core/contradiction_gate.evaluate` routes abstract /
   poetic self-talk to `route="curiosity"` (instead of pressuring identity) — but that verdict only lands in a
   **log**. Nothing forwards it to the curiosity engine. `curiosity_node._select_seeds` samples *all* tensions
   by √count; it has no idea which the gate flagged as "explore this, don't let it churn the self." So the
   B/C convergence's *"abstract tension → curiosity, not identity"* half dead-ends.
2. **Curiosity is transient, not a standing agenda.** `CuriosityNode` re-generates questions from scratch each
   ignition; open questions persist only loosely in `frontier`. There is no prioritised, self-pruning queue —
   so curiosity doesn't *compound*, and a question that's unanswerable (pure rumination fuel) is no less likely
   to be re-pursued than one that's yielding real findings.

## The function (research-grounded)

**Curiosity = a knowledge-gap appraised as worth closing.** It is triggered by a gap's relevance + novelty
**and coping potential** — *can I actually close it?* ([Integrative Appraisal Model of Epistemic Curiosity](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12894534/);
Loewenstein information-gap). The gap must sit in the **Goldilocks zone** — intermediate uncertainty, an
inverted-U (Kidd & Hayden; Berlyne) — not already known, not unanswerable.

**The prioritisation principle is LEARNING PROGRESS, not maximum uncertainty.** Oudeyer & Kaplan's Intelligent
Adaptive Curiosity keeps *learning progress* (the rate of error reduction) maximal; Schmidhuber's artificial
curiosity rewards compression/prediction-error *progress* ([Oudeyer & Kaplan IAC](https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/iac07.pdf);
[Computational Theories of Curiosity-Driven Learning](https://arxiv.org/pdf/1802.10546)). Humans empirically
track learning progress when exploring ([Humans monitor learning progress, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8514490/)).
The pay-off for us: **a question that, when pursued, keeps yielding new material is high-value; one that stalls
is either answered or unanswerable — deprioritise it.** This is the *same* productive-vs-rumination filter the
contradiction work uses: an abstract "who am I" question has low coping potential (reading can't close it) →
it stalls → it self-deprioritises, instead of churning.

So curiosity should be a **persistent, learning-progress-prioritised agenda of answerable gaps**, fed (among
other sources) by the dissonances the gate hands it, and self-pruning of dead ends.

## HAVE / WANT / CAN-DO

| | |
|---|---|
| **HAVE** | `CuriosityNode` (316 L): generates Qs from study material + √count tension sampling; on fire does web research (close a frontier pursuit OR ground a study subject) + opens frontier questions; fires on dissonance-ignition. `frontier` holds open world-questions with findings. The contradiction gate emits a `"curiosity"` route. |
| **WANT** | (a) gate-routed abstract dissonances actually REACH curiosity and become answerable world-questions (loop closed); (b) a persistent agenda prioritised by info-gap × **coping potential** × **learning progress**, that compounds and self-prunes dead ends. |
| **CAN-DO** | a small `curiosity_queue` the gate (via L2 / subconscious) writes to and the node drains as a priority seed; a per-question learning-progress score derived from existing signals (did pursuit attach a finding? did it stall?); reuse `frontier` for persistence; all cheap, no new model. |

## Design — two bricks

### Brick 1 — close the gate→curiosity loop
- A durable `curiosity_queue` (small jsonl or in `frontier`). **Producers:** (i) `meta_awareness_node` — when a
  river/abstract loop is routed `"curiosity"`, enqueue its snippet; (ii) `subconscious` T4 — when a tension is
  too abstract to pass the concreteness floor (would otherwise just not pressure identity), enqueue it for
  curiosity instead of dropping. **Consumer:** `CuriosityNode._build_prompt` drains the queue as a *priority*
  seed ("a recurring abstract pull you keep circling — turn it into one concrete, answerable question about the
  world"). The existing prompt already transforms seeds into open world-questions, so the *concreteness move*
  (abstract → answerable) rides the existing generation — no new LLM step.
- Effect: the river ("I am a process not a substance") becomes a researchable question ("what distinguishes a
  process from a substance, in physics/biology?") → reading → **world material lands beside the self-tension**
  (the basin-escape the contradiction thread wanted), never identity churn.

### Brick 2 — a learning-progress-prioritised, self-pruning agenda
- Give each open question (in `frontier`) a cheap **learning-progress** signal from signals that already exist:
  *did the last pursuit attach a finding / retrieve new material (progress↑) or return nothing (stall↑)?* Plus a
  **coping-potential** estimate (answerable by Wikipedia/scholar/his books?) and a **gap/novelty** term.
- Pursuit order = info-gap × coping × learning-progress, Goldilocks-banded. A question that stalls N times
  decays out of active pursuit (not deleted — parked); a question that keeps yielding is pursued harder.
- This makes curiosity compound (a standing agenda, not per-ignition regeneration) and self-prune the
  unanswerable (the rumination guard, by construction).

## Phasing (observe-first)
- **P0:** build `curiosity_queue` + wire producers (gate→queue) + curiosity drains it as a priority seed; **log**
  which gate-routed items became questions/twigs (watch the loop close). Compute the learning-progress/coping
  scores and **log** them, but don't yet reorder pursuit.
- **P1:** turn on prioritisation (reorder pursuit by the score; park stalled questions) once the P0 log shows the
  scores rank sensibly.

## Risks / open questions for the auditors
- **Rumination amplifier risk.** Feeding abstract self-tensions into curiosity could re-surface self-material.
  *Mitigations:* the gate only routes the *abstract* ones here (the concrete ones go to identity); the question
  MUST be transformed world-facing before pursuit; learning-progress deprioritises the unanswerable so a
  self-loop fades rather than churns. **Auditor question:** is the world-facing transformation a strong enough
  firewall, or should self-tensions be barred from the curiosity queue entirely (only world-loops admitted)?
- **Learning-progress metric.** What's the cheapest honest "progress" signal — finding-attached? new-fragments-
  retrieved? frontier-question-closed? Risk of rewarding *activity* over *insight*. **Do NOT reward the presence
  of a question** (the zero-incentive lesson) — only progress on closing it, and even that cautiously.
- **Coping-potential estimate** must not kill hard-but-valuable questions (Goldilocks, not "only easy").
- **Where the agenda lives:** extend `frontier` (already holds open questions + findings) vs a new store —
  recommend extending `frontier` to avoid a parallel ledger.
- **Double-feeding:** the gate-queue and the existing √count tension sampler both touch tensions — keep the
  queue for gate-flagged items only, so a tension isn't both a priority seed and a sampled one.

## v2 — refinements from the GPT review (2026-06-16)

GPT's central reframe, which I adopt: **curiosity is not a "question generator" — it is becoming Nascence's
EXPLORATION ORGAN, the investigative branch.** Its role is *"take unresolved but non-actionable material and
convert it into world-facing investigation."* If T4 is the constitutional amendment process, curiosity is the
branch that gathers the evidence *before* an amendment can be considered. That elevates it from a leaf node to a
service several organs consume — and explains why it feels underutilised: the architecture already generates far
more unanswered questions than the current node can absorb. Three concrete changes, plus a hard rule and a
roadmap. (Where I narrow GPT, I say so.)

### Add producer: SURPRISE / prediction-error → curiosity (not only contradiction)
GPT's strongest addition, well-grounded: **surprise is often a stronger curiosity trigger than contradiction**
("expected Jung says X, observed Y" → investigate). We already compute prediction error (`core/prediction_error`,
`self_surprise`). So a prediction error should be able to seed curiosity, not only the contradiction/identity pipe.
**My refinement (the routing distinction GPT didn't make):** a prediction error about a **self-capability**
(math/comprehension felt-vs-real) → the *identity* pipe (existing L1, → T4); a prediction error about the
**world** (an expectation about external facts violated) → the *curiosity* queue. Borderline cases may seed both.
This keeps "I'm worse at math than I felt" pressing identity, while "the world wasn't as I predicted" drives
investigation — the right division of labour.

### Brick 3 — T4 "insufficient-evidence → curiosity" branch (GPT's "biggest one")
Today, when the T4 gate can't license a revision because the candidate doesn't fit the evidence, it simply
**doesn't commit** (a dead stop). GPT is right that the missing branch is *investigation*, not abort:
```
contradiction → (gate) → insufficient evidence → dispatch the tension to CURIOSITY → findings return → T4 has material
```
So when T4 declines a revision for thin fit, it **enqueues that tension for curiosity** (world-facing
investigation), and a later pass can reconsider with the gathered findings. This is the literal join of the two
threads we've built: the afferent (curiosity gathers) feeding the governor (T4 decides). **Caveat (mine):**
wiring into the live T4 gate is sensitive — observe-first (log "would dispatch to curiosity") before it acts.

### Hard rule — separate the Question Generator from the Progress Estimator
GPT's most important caution, which I'm making a **non-negotiable design constraint**: curiosity must **not score
its own learning progress.** If the generator also grades progress, it learns to emit easy-to-progress questions
over questions that matter (Goodhart). So:
- **Question generation** = the LLM node (rich).
- **Progress estimation** = a *separate, deterministic, mechanical* function (`core/curiosity_progress.py`): did
  the last pursuit attach a finding / retrieve genuinely new fragments / close the frontier question? Pure
  bookkeeping, no LLM, no self-report. This also satisfies our standing **zero-incentive** rule (never reward the
  *presence* of a question; only mechanically observe progress on closing it).

### Roadmap — curiosity as a service (FUTURE, explicitly NOT this build)
GPT lists five consumers. I agree with the vision but **scope-limit hard**: build and validate the core first
(the two bricks + the surprise producer + the deterministic estimator + Brick 3's *observe-first* T4 branch),
prove it produces grounded investigation, **then** extend. The future consumers, in rough priority:
1. **T4 insufficient-evidence** (Brick 3 — the one we start, observe-first).
2. **Dream** → potential-gap → curiosity (strange associations that are *interesting* become investigations).
3. **Consolidation** → a recurring pattern ("authenticity") asks "why this? what am I missing?".
4. **Memory retrieval** → an open question becomes a *targeted retrieval driver* (better recall).
5. **Executive** → curiosity supplies "which unresolved question has the highest learning progress right now?"
   so Executive *allocates cognitive resources to discovery*, not just schedules tasks. (Highest-value, most
   ambitious — depends on the agenda existing and proven; last.)

**Net build scope (v2):** Brick 1 (gate→queue loop) + Brick 2 (learning-progress agenda, deterministic
estimator) + the **surprise producer** + Brick 3 **observe-first**. The five-consumer expansion is a roadmap,
not this sprint — guarding against turning curiosity into a load-bearing hub before its core is validated.

### On the self-tension firewall (my open question, GPT's answer)
GPT's position: don't bar self-tensions — the queue *preserves* identity and curiosity as separate systems; the
contradiction doesn't disappear, it gets **transformed** (world-facing) and, if unanswerable, **learning-progress
parks it** (no suppression, no critic — "just lack of progress"). I find this convincing: the world-facing
transformation + progress-decay is a sufficient firewall, and it's more elegant than a hard bar. **Adopted** —
self-tensions may enter the queue, but only as world-facing transformed questions, and the deterministic
progress-estimator parks the ones that don't yield.

## v3 — finalized Phase 0 build blueprint (Gemini review integrated, 2026-06-16)

Both auditors approve Phase 0. Gemini added concrete, buildable specifics — adopted below, with **one
correction** (verified against the code).

**CORRECTION to Gemini:** `frontier` is backed by **`data/frontier.json`** (a JSON store), NOT SQLite —
Gemini's "frontier.db / extend the SQLite table" is wrong. We extend the JSON question-dicts with progress
fields (no schema migration; easier). The *intent* ("no parallel ledger — extend the existing store") stands.

### The data-pipe layout (final)
- **Inbound queue = `data/curiosity_queue.jsonl`** (append-only inbox). **Strict Type Partitioning** (Gemini):
  it accepts ONLY three structured sources —
  `gate_dissonance` (from `meta_awareness`/the contradiction gate), `world_prediction_error` (the world-facing
  half of `prediction_error`; self-capability errors stay on the identity pipe), `t4_insufficient_evidence`
  (Brick 3). Each item: `{ts, source, raw_text, transformed: null, status: "pending"}`.
- **Agenda/persistence = extend `frontier.json`** question dicts with progress fields: `lp`, `consecutive_stalls`,
  `new_fragments`, `last_pursued_ts`, `status ∈ {active, parked}`. Singular ledger for world investigation.
- **Progress estimator = `core/curiosity_progress.py`** — **The Independent Auditor Law** (Gemini): a separate,
  deterministic, NON-LLM function, strictly forbidden to parse prose quality. It counts only physical state
  changes:
  `LP = α·Δfragments + β·finding_attached − γ·consecutive_stalls`
  where Δfragments = count of NEW unique `origin='reading'/'study'/'research'` rows produced by the question's
  last pursuit; finding_attached = 1 if a snippet committed to the frontier question; consecutive_stalls = runs
  that returned an empty payload. **`consecutive_stalls ≥ 3` → `parked`** (token spend on that line freezes).
  This is the structural rumination exit ramp — no suppression, no critic, just lack of progress.

### The firewall (Gemini's strongest add) — the Contrastive Translation / de-personalization prism
The `CuriosityNode._build_prompt` template, for any item from the queue, applies an **invariant structural
mapping**: *strip all first-person personal history; isolate the underlying objective field (psychology,
literature, physics…); formulate an investigation about how THAT FIELD handles the concept.*
```
RAW:   "I feel fear because I share space with a ghost identity."
  → SCAFFOLD: strip first-person; isolate the objective field; ask how that field treats the concept
WORLD: "What are the literary origins of the doppelgänger motif in 19th-c. European fiction?"
```
A psychological knot MUST exit as an academic syllabus. The Scout Handbook / Twain / natural-history corpus is
the target vocabulary the prism anchors into. This is the world-facing firewall the self-tension question needed.

### Phase 0 — build order (observe-first, Du's Phase-B lock untouched)
- **0.1 — schema:** create `curiosity_queue.jsonl`; add the progress fields to `frontier.json` dicts.
- **0.2 — shadow production:** hook `meta_awareness` (gate `curiosity` route) + the T4-insufficient-evidence
  channel + the world-prediction-error split to APPEND to the queue; `CuriosityNode` reads the queue as priority
  seeds (applying the prism) but LOGS outcomes to `data/logs/curiosity_shadow.jsonl` — pursuit not yet reordered.
- **0.3 — LP audit gate:** run `core/curiosity_progress.py` silently; verify the ranking scores.

### Phase 0 falsifiable pass criteria (Gemini) — both must hold before Phase 1
1. **Prism Success Rate = 100%.** Every abstract identity loop routed from `meta_awareness` exits the prism
   **world-facing** — ZERO first-person pronoun-loops ("why do I feel split?") in the active queue. One leak = P0 fail.
2. **Stagnation Ranking valid.** Unanswerable recursive philosophical loops show a **downward LP toward zero
   within 3 cycles** (→ parked), while concrete factual lookups (natural-history, historical) hold **high
   positive LP**. This proves the exit ramp works before it's allowed to steer.

### Build scope confirmed
Brick 1 (gate→queue loop) + Brick 2 (LP agenda + deterministic estimator) + the world-prediction-error producer
+ Brick 3 (T4 insufficient-evidence → queue, observe-first). The 4 further consumers (Dream, Consolidation,
Memory-retrieval, Executive) remain roadmap. **Status: approved by both auditors; ready for Phase 0 build.**

## Phase 0 BUILT — observe-first (2026-06-16, in-vitro PASS)
Shipped (RESTART-REQ; nothing steers cognition — populate inbox, shadow-transform, measure):
- `core/curiosity_queue.py` (strict 3-source inbox + prism + `is_world_facing` firewall + `shadow_transform`
  log-only), `core/curiosity_progress.py` (deterministic NON-LLM LP estimator, park@3 stalls),
  `frontier.record_pursuit` (LP counters).
- Producers: `meta_awareness` (gate route="curiosity" → enqueue), `subconscious` T4 `not passes_fit` → enqueue
  (Brick 3, observe-first — T4 unchanged). `world_prediction_error`: schema accepted, **no live producer yet**
  (the world-surprise detector is future work — honest gap).
- Consumer: `CuriosityNode.run` drains the queue (prism+log); pursuit loop records LP.
- du_pulse `curiosity queue` + `curiosity LP agenda` gauges. In-vitro: `scripts/curiosity_phase0_invitro.py`.
Tracked in [AWAITING_EVIDENCE.md](AWAITING_EVIDENCE.md). Phase 1 (inject transformed Qs as live priority seeds +
LP-ordered pursuit) gated on the two falsifiable P0 checks above.

## Companion (separate, optional): the dead-read-path sweep
The audit surfaced the same pattern elsewhere (reflection `needs_more_memory`, consolidation `patterns_noted`,
executive `facet_note`, episodic_buffer `_trim_axiom`). Curiosity's gate-routing is the highest-value instance;
the rest are a cheap follow-up sweep, planned separately.

Registry: to be added to [AWAITING_EVIDENCE.md](AWAITING_EVIDENCE.md) when P0 ships.

---

## External-scan fold (5-agent field scan, 2026-06-18 — `memory/project_nascence_field_scan.md`)

**OMNI's double gate (`jennyzzt/omni`) — the highest-value addition to this organ.** OMNI's lesson, from the
nearest existing system to our open problem: **learning-progress ALONE produces aimless novelty-fixation** — it
will happily grind any newly-learnable-but-trivial target. So it gates the LP frontier with a **second, decoupled
"model-of-interestingness" judge** (an LLM asked "is this worth pursuing given what's been done?"), structurally
distinct from the LP estimator. We already own the LP half (the non-LLM `curiosity_progress` estimator); the
high-leverage addition is a **decoupled worthwhileness judge over the parked/queued frontier questions** — it
escapes *both* failure modes at once: LP rejects the over-recited (stagnation), the judge rejects the merely-novel
(fixation). Two different evaluators = the decoupled-judge law satisfied (the LP scorer must NOT also be the
worthwhileness judge). Concretely: when ranking which frontier question to pursue, gate the LP score by an
interestingness grade. Observe-first: log the would-be interestingness grades beside the LP ranking before it gates.
(Also tracked in the attention-economy plan as the "yield vs background-rate" frontier bidder.)
