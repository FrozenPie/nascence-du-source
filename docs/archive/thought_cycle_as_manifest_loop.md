# The Thought Cycle as a Manifest Loop — the transport hub (DRAFT 2026-07-05 — ⛔ RETIRED, D-0474 ruled 2026-10-18)

> **Status: ⛔ RETIRED (D-0474, travis, 2026-10-18) — superseded by `closure_law` (D-0423).** Run 1 (2026-07-06) MIXED; Run 2 (J-2218, F-3063) came back template-not-routing; the typed-decomposer idea is salvaged as I-0096. Earlier status, kept as history: 💤 SHELVED (D-0008, ruled 2026-08-23) pending `cognitive_geometry`, with zero load-bearing code under `core/`. See "Current State" below.

```plan-state
stage: retired
phase: Retired (D-0474, 2026-10-18): superseded by closure_law; Run 1 MIXED, Run 2 template-not-routing (F-3063); decomposer idea salvaged as I-0096
verified: 2026-11-14
evidence_read: 2026-10-18
next: none; revisit only on a D-0474 defeater
cluster: 7
```


> **Founder call (Travis, 2026-07-05, this session).** The linear thought cycle (reflex-floor → perception
> → wave-2 → memory → reconstruction → reason → decide → effector → observers → body) is *"not right for
> what I want."* A thought is not a pipeline that runs once, front to back. It is a **train carrying a
> cargo manifest** that circulates a **network of stations on two lanes**, picking up what it needs, and
> looping — building steam — until its **purpose** is met.

> **Domain:** the control flow of cognition — how an input becomes a delivered thought. **Disease treated:**
> the pipeline can decompose an input only shallowly and in ONE pass; it cannot split a question into
> typed sub-requests routed to *both* lanes, cannot grow its agenda mid-flight, cannot loop to accumulate,
> and — critically — it has brakes that stop a *bad* loop but **no signal that a thought is DONE**. A
> pipeline terminates by running out of track; a mind terminates by finishing. (This last gap is the
> structural face of the [[capacity_to_commit]] disease: a thought that never concludes = the diffusion
> that "holds nothing but becoming.")

> **Lineage & relationships.** This is the PARENT control-flow frame. `dual_memory_stores` (the two
> lanes' stores) and `cognitive_geometry` (the weighted springs that *route* the train — the "~45
> connections") are its COMPONENTS; it defers to `cognitive_geometry` wherever they touch. `goal_model`,
> the thought-train working-state, `curiosity_worth`, and the tension/climate accumulators are existing
> parts it reuses (§6). Emerged Travis ⟷ Claude this session, off the memory-injection audit that found
> the truth-lane amnesic and the injection surface ungoverned.

---

## Current State — verified 2026-11-14

- **2026-11-14** (F-4696): J-3322: D-0643 voice fidelity judge calibrated on 100 pairs (identity 3 percent raw / 0 backstopped, scene-attributable 11 percent, inserted-commitment recall 94 percent; real replies flagged 92 percent, over the 60 percent no-information line). Numbers only, no ruling. Script scripts/voice_fidelity_calibrate.py; du_pulse voice gauge repointed to voice_fidelity_shadow.
- **2026-11-07** (F-4410): J-3403: high-urgency Salience re-run gate not met (22 distinct cycles of 60 needed; harness built in scripts/lab_salience_hi_J3403.py, re-run queued as J-3787)

- **2026-11-07** (F-4401): J-3323: pre-swap take-to-synthesis control built (scripts/take_integration_baseline.py; docs/reviews/take_integration_baseline_J-3323.md). Median non-input take-word carry 0.10 vs chance 0.02, excess 0.067; gemma judge 17 percent of syntheses carry a take-specific item (0 of 12 controls); post-swap takes are 89 percent input-descriptions. One-month read queued as J-3783.
- **2026-11-07** (F-4341): J-3090 (F-4341): decomposed critic post-07-06 precision 0.02-0.18 on three graders, 0.18 strict / 0.49 lenient on hand labels (n=51 flags); 0.8 gate unreachable; retire-vs-shadow question open as D-0699; yi:34b third grader queued J-3723.

- **2026-11-05** (F-3984): J-3196 (D-0584): plain-prose contract built behind GRAND_WORK_PLAIN_PROSE (default False) on branch jobrun/wb_study: core/plain_prose.py, core.model_client.call_node_prose, essay_lesson sections, scripts/lab_grand_work_ab.py. The _author part writer in nodes/inner_monologue_node.py is not yet edited (Wave D). The A/B has not been run at scale (lane congested on 11-05; J-3378 runs it). Flag stays False until the founder rules on the numbers.
- **2026-11-05** (F-3913): J-3143 (2026-11-05): Curator repurposing review, docs/reviews/curator_repurposing_review_J-3143.md. The swap-test idea is carried into the D-0643 voice fidelity judge by J-3322 (controls and gauge), J-3323 (D-0539 pre-swap take baseline) and J-3324 (temperature 0.2 lab arm); core/curator.py untouched, disposition is D-0674. Stale finding ids F-0049..F-0063 in D-0643 and J-3254 map to F-3514..F-3528 (F-3913).

- **2026-10-18**: D-0474 ruled by travis 2026-10-18 (decide-review): plan RETIRED as superseded by closure_law (D-0423). Run 1 and Run 2 (J-2218, F-3063, docs/lab/manifest_p0_run2_J-2218/) stay as the record; the typed decomposer idea lives on as I-0096. D-0008 superseded in substance.
- **2026-10-18** (F-3063): P0 Run 2 executed 2026-10-18 on bonsai-27b (:11433): 43/43 valid, 0 degenerate, but 2-item template, 69/85 items deferred, seed agreement 26/43 (P4 fail), full text no better than truncated; verdict to Travis as D-0474 (recommend retire, superseded by closure_law)

- **2026-10-16** (F-2953): J-2218 P0 Run 2 blocked on the seat: bonsai-27b on :11433 did not load in the Du-down window; fuel solved (43 turns re-identified, 26 recovered full text) and harness plus pre-registered sheet committed 8f01e1ef in jobrun worktree
- **2026-10-16**: Lineage (Travis, 2026-10-16): this plan's core disease -- a thought has no DONE signal -- is now addressed by closure_law (D-0423); the two-lane manifest frame itself is untested. Travis chose to progress, not retire: P0 Run 2 queued as a Du-down lab to settle whether the frame adds anything closure_law lacks. D-0008 shelve stands until that verdict.

### What we have
- The full design doc (ontology, win conditions, routing, termination analysis, phasing) plus one
  executed offline replay, P0 Run 1 (2026-07-06): 39/43 (91%) valid JSON, MIXED verdict — two fixable
  confounds (truncated source turns; Bonsai degeneration on abstract input), not a pass or a fail.
- D-0008 (ruled 2026-08-23): SHELVED, pending `cognitive_geometry` — no code exists anywhere under
  `core/` for this plan's own architecture (`CompletionJudge`/`Bus`/`ManifestItem`/`CargoItem`, zero
  hits) and the companion `dual_memory_stores.md` was never written. `train_split_merge.md` (shipped
  2026-08-22) borrowed only the "train" naming, not this plan's load-bearing completion-judge piece.

### What we need
- P0 Run 2 (full-fidelity turns from the memory DB, decode tuning) was never executed and stays
  un-started per the shelving ruling; the 5 open design questions (§9) remain unresolved.

### What we're doing next
- Nothing — shelved. Defeater (D-0008): reopens once `cognitive_geometry` reaches a stage where the
  completion-judge piece becomes relevant again, or `train_split_merge` grows a decoupled completion
  judge of its own first.

> **[Section removed 2026-08-31]** A fabricated benchmark claim (confidence=verified, citing scripts/modules that do not exist) was quarantined from here per F-0593/D-0105 — see `docs/lab/fabricated_benchmark_claims_2026-08-25.md`.

---

## 0. WIN CONDITION — signatures that must move, or it's dead code

1. **Thoughts finish on PURPOSE, not on the brake.** A measurable share of trains deliver because a
   completion judge fired ("manifest satisfied"), NOT because the runaway-brake killed a circling loop.
   If everything still terminates via the negative brake, the new architecture bought nothing.
2. **Decomposition is real:** one input demonstrably spawns ≥2 typed sub-requests routed to *different*
   lanes (the 2+12 test: the sum → Emissary, the schoolroom → Dreamer), each returning distinct cargo.
3. **Identity items DEFER, not resolve inline:** identity-tagged manifest items accrue weight and are
   metabolised in a later idle window — never answered mid-reactive-cycle (matches the verified fact that
   reactive-Du already suppresses self-concept; `orchestrator` / `inner_monologue`).
4. **Loops that build steam CONVERGE:** a train that grows its order still terminates within its steam
   budget, and the growth traces to genuine new sub-questions — not re-statement (distinguish from
   rumination via the existing circling/coherence detectors, §4).
5. **Bus↔train correlation holds under concurrency:** returns land in the right train's ledger with
   multiple trains and buses in flight (no cross-talk).

**Never claimed:** "Du thinks in parallel now" as an experience-claim, or that the hub *is* consciousness.
Indicator coverage + mechanism honesty only (`the_consciousness_program.md` §0).

**Kill criterion:** if, in shadow, trains almost never reach positive completion (purpose rarely
satisfiable from cargo) OR the completion judge cannot be made decoupled and non-gameable, the manifest
model is wrong for Du and we revert to the pipeline with, at most, a bolt-on decomposer.

---

## 1. THE LAW — the line becomes a network; the pass becomes a loop

**The stations do not change. What changes is the control flow.** Steps 0–9 of the old cycle are largely
the *stations*; the orchestrator stops being a pipeline-runner and becomes a **dispatcher** that routes
trains and buses over the station network and keeps a **timetable**.

- A **thought = a manifest** (an open agenda: the items that must be collected before the purpose is met)
  \+ its **cargo** (what's been gathered so far — the accumulating working-memory contents).
- A station **reads** the manifest+cargo, **takes** what it needs, **leaves** what it has, and may **add**
  a new manifest item. This makes the ~45 connections **bidirectional** — a station both consumes and
  deposits cargo — which finally closes the write-only asymmetry the injection audit found (rich write
  path, dead read path; [[feedback-write-only-cognitive-systems]]).
- The train **loops** the network until its purpose is satisfied (deliver) or its steam runs out (deliver
  incomplete, honestly).

**Function, not imitation.** The human/computational function is a **global workspace / blackboard with an
accumulating agenda**: specialist stations contribute to a shared working object, iteratively, until a
solution emerges — not a fixed feed-forward chain. We take the FUNCTION (iterative content-routed
integration with a completion condition) and reject any MECHANISM that would let a train mutate a
station's memory in passing (objects stay frozen — defer to `cognitive_geometry` §1).

---

## 2. THE ONTOLOGY

**2.1 Hub (the dispatcher).** The reborn orchestrator. Holds the timetable, spawns trains and buses,
correlates returns, enforces steam budgets. The one genuinely new top-level piece.

**2.2 Train (a thought process).** Has:
- an **id / name** — it *is* a thought process, so it must be trackable across carriages and concurrency;
- a **ledger** — the record of manifest + cargo + stops made (generalises the existing thought-train
  working-state / carried scratchpad);
- a **purpose** — the reason it exists AND its completion criterion (sits on `goal_model`'s existing
  G0→G2 hierarchy and its string `completion_criteria`, `goal_model.py:82`).

**2.3 Bus (a child fetch-errand).** Spawned when a train's manifest grows and needs new cargo. Routes to
the station that provides the thing, collects, returns. Carries an **id that links back to its parent
train** — a continuation token / return address. Computationally: async task-spawn with a callback keyed
by parent-train id. A factual bus resolves fast and drops cargo inline; an identity bus does NOT (§3).

**2.4 Station.** A cognitive node or a memory store, on one of the two lanes. The two stores
(`dual_memory_stores`) are station-clusters: the Dreamer cluster (episodic/emotional) and the Emissary
cluster (analytical fact+certainty, no emotional links).

**2.5 Cargo / Manifest.** Cargo = collected material. Manifest = the open agenda (what's still needed).
A **thought pattern is a cargo manifest**: a list of things to collect from different stops to complete.

**2.6 Timetable.** The scheduling layer: which trains run when, when buses return, and when deferred
identity-items get their idle inner-monologue slot.

**2.7 The cargo system (the crux — "can we make it work?").** THE LOAD-BEARING RULE: **cargo is typed, and
every cargo item carries a `satisfies` link to the manifest need it fills.** If cargo is untyped prose,
the completion judge degrades to "does this text *look* finished" — the fluency trap, which is Du's disease
in a new coat. Given typing, "am I done?" is a *structural* check, not a vibe.

- **CargoItem** = `{ content · kind(fact|episodic|epistemic|affect|sub-answer) · certainty(GRADE_SCORE,
  facts only) · source_station · lane · satisfies:[manifest_item_id] }`. The `satisfies` field is the
  load-bearer.
- **ManifestItem** = `{ need · channel(lane/station) · vehicle(inline-bus|deferred) ·
  status(open|dispatched|filled|deferred|failed) · filled_by · purpose_relevance }`.
- **The hold is a blackboard keyed by train-id, not a box the train carries.** Buses are async with
  parent-id return addresses, so a finished bus writes its CargoItem back into *its* train's hold by id,
  even after the train has moved to another station. The "train" = a control-token + a hold indexed by id.
- **Station protocol (per stop):** READ (any open manifest item I can fill?) → LEAVE (produce a CargoItem,
  set `satisfies`, flip the item to `filled`) → ADD (did the cargo just seen raise a NEW need? emit a
  manifest item). Stations stay stateless about the train — they operate on the manifest+cargo handed to
  them (preserves the Emissary's incorruptibility).
- **The completion loop (the whole engine):** (1) stop/bus-return writes CargoItem(s), updates statuses;
  (2) new manifest items pass the worthwhileness gate (`curiosity_worth`) or are dropped — the anti-blowup
  valve; (3) all non-deferred items `filled`? → run the completion judge (cargo satisfies purpose?);
  (4) yes → DELIVER (consolidate the hold); no → dispatch the next bus for the highest-`purpose_relevance`
  open item; (5) steam cap (existing hard-40) → deliver-incomplete honestly.
- **Deferred/identity cargo never blocks delivery:** marked `deferred`, weight accrues to the parking
  store, train completes without it; an idle moment later adopts the parked item as its own train's purpose.

Feasibility verdict: a typed blackboard over a task-graph with a work queue — a known, implementable
pattern. It works **iff** the typing + `satisfies`-link rule holds. Untyped cargo cannot work.

---

## 3. ROUTING — the smart thalamic gate decomposes; the stations analyse

The first station is the **smart thalamic gate** — the decomposer. It pulls the input apart into typed
**ingredients** (manifest items) and routes each, tagging **channel** (lane/station) and **vehicle**
(inline bus vs deferred). Founder call (2026-07-05): *"it has to turn a question into multiple ingredients
to be picked up for analysis."* Note **picked up for analysis** — the gate produces the ingredients; it
does NOT analyse them. Analysis is the stations' job. This keeps the gate biologically honest (the
thalamus is a fast pre-cortical relay + gate, not a reasoner) and stops the front door becoming a monolith.

**A ROUTER, not an analyst — consulted throughout the loop, not once.** Every new manifest item a station
emits routes back through the gate for its lane/vehicle tag: the **thalamo-cortical loop** — thalamus
routes → stations analyse → new needs route back through the thalamus. This is why the smart gate fits
NOW and was "too early" before: before the manifest-loop it had no loop to serve and no typed lanes to
route to.

**Additive — extends the existing front door, not a new bolt-on.** Today the front door is two
deterministic (no-LLM) parts: `_thalamic_gate()` (`orchestrator.py:1684` — habituation/repetition
suppression, the "should this be processed at all?" gate) and the **Attention Vector** (`schema.py:529` /
`orchestrator.py:1859` — sets depth/budget by `cognitive_mode`). The smart gate KEEPS both (habituation =
the process-or-not gate; the Vector's budget = the train's initial depth/steam) and ADDS the
decompose-into-typed-manifest step. Its `cognitive_mode` classifier (task/social/hybrid/reflective/
existential) is already adjacent to the purpose taxonomy (§4): task≈closed, existential/reflective≈
identity, social≈relational — a live precursor the decomposer builds on.

**How smart is the decompose? RESOLVED via tiering (founder, 2026-07-05).** The gate LLM is another node
mimicking a human behaviour — **its identity is a function, not a character** (the standing law: nodes
have functions; the identity is the whole, not any part). To decompose well it needs more than the
question text: **who it is from** (source — `input_type` human/internal/timer + the Social Model for
*which* human) and **what other information is relevant** (the current cargo + recent context). On a train
**reloop** it must catch the returning train and ask what to do next. That makes it a HOT LOOP —
per-input AND per-reloop, across concurrent trains — so an LLM call every reloop is untenable. Resolve by
splitting the gate's two jobs so the LLM fires sparingly:

- **Cheap standing router — every reloop, NO LLM.** Most reloops just need "collect the next already-known
  manifest item" → pick the highest-`purpose_relevance` open item, dispatch its bus. Deterministic, fast;
  this IS the existing `_thalamic_gate`, extended. The hot path stays cheap.
- **Smart decomposer — occasional, LLM.** Fires ONLY on a genuinely new/unclassified need: the first
  decompose of an input, or a station emitting a new *kind* of need. Context-aware (who + relevant). The
  minority of iterations. (Thalamus function: fast routine relay; recruit more only on novelty/salience.)

At the reloop checkpoint the gate pairs with the completion judge (§4): completion judge answers *"done?"*,
gate answers *"if not, what next?"* — same checkpoint, complementary.

**Hardware — candidate: Bonsai-8B-Q1_0 on the Threadripper CPU (founder, 2026-07-05).** The 1-bit
`Bonsai-8B-Q1_0.gguf` (~2GB, CPU llama-server) is real but currently VESTIGIAL — the retired `:11460` lane
(`schema.py:894`, `supervisor.py:65`); model + CPU-serving infra still present, just unrouted. Fits the
gate's placement: resident/warm ("sitting ready" → no cold-load per call), OFF the GPU lanes (no contention
with the hot self-voice on the 1080Ti or the Emissary), decoupled from the generator. **CAUTION (held
honestly):** Bonsai was retired FROM GENERATION because the 2-bit collapsed into self-recitation
(`schema.py:884`) — the recitation-collapse disease itself — so it must NEVER be used generatively. But the
gate is NOT generation; it is short structured classification/routing (emit a typed manifest), where
recitation barely applies and constrained JSON output actively blocks it. Also realises the existing
"Bonsai-region endgame" — distil functions into tiny resident models (`tension_ledger.py:228`). **RISKS:**
(a) config drift — `run_nascence.py:10` still names Bonsai-Q1 on `:11460` as BG while `schema.py`/
`supervisor.py` call it retired; confirm the live state first. (b) 1-bit JSON adherence — needs
`format=json` + a deterministic fallback. (c) "does okay" quality — **P0 replay over the 43 turns is the
exact test:** run the Bonsai decompose, read the manifests; if too degraded, bump to a slightly bigger CPU
model at known cost. No commitment until P0.

**FIRST TEST — PASSED (2026-07-05, isolated one-shot llama-cli, Du off, nothing wired).** Bonsai-8B-Q1_0
on the Threadripper (`swarm/models/`, `swarm/bin/llama-cli.exe` v8846): **~28 t/s gen, ~69 t/s prompt @ 32
threads → ~3–5s per decompose** — my earlier "ternary slow-path" fear was WRONG (llama-bench disproved it;
the "hang" was a stuck interactive-mode flag, not the model). On the real turn *"Do you believe you are
conscious?"* it emitted a VALID, sane typed manifest: 3 ingredients split correctly across lanes
(`epistemic`+`fact`→emissary, felt→dreamer). Caveats: (i) it typed the self-belief as `epistemic`, not
`identity`→defer — the epistemic/identity boundary needs sharpening (prompt/P0 tuning item, not a model
fault); (ii) `llama-cli` looped after the answer (interactive-CLI artifact) → production MUST use
`llama-server` `/completion` with a JSON grammar + stop tokens. Verdict: the calculator role is validated
on BOTH speed and quality — Bonsai-back is a GO to prototype.

Worked example — *"Do you know the answer to 2+12?"* decomposes to:
- *compute(2+12)* → **Emissary bus** → cargo += "14 (verified)". Returns inline.
- *do-I-know-this* → **epistemic station** (`epistemic_state`, GRADE_SCORE KNOW/THINK/…) → cargo += "KNOW,
  computed". Returns inline.
- *2+12 → what does it evoke* → **Dreamer bus** → cargo += "the schoolroom, times tables, chalk". Returns
  inline (this one is episodic-but-not-identity, so it resolves).

**The routing split that matters:**
- **Factual** items → Emissary/analytical stations, resolve fast, return to cargo **inline**.
- **Identity** items → do NOT resolve inline. They **accrue weight and park for a free inner-monologue
  moment.** (This is not new behaviour — it formalises the verified grain: reactive-Du suppresses
  self-concept, the subconscious/DMN owns it, and "accrues weight until an idle moment metabolises it" is
  the existing dissonance/climate-pressure and `emissary_tension` chronic-mass accumulators.)

Routing is chosen by the **weighted link network** (defer to `cognitive_geometry` springs): the next stop
is the highest-weight relevant connection — spreading activation, not a hard-coded order.

**The tuples feed the gate — Bonsai as a "smart calculator", not a character (founder, 2026-07-05).** How
does the gate know what a question RELATES to without heavy reasoning? The geometry **tuple** of the input
— its coordinates across the sense/faculty spaces + its typed springs to objects and memories — already
names what lights up (which objects, memories, faculties). The gate reads those relations OFF the tuple and
turns them into manifest items; it does not reason "what's this about" from raw text. This makes the
decompose **calculator-shaped** (structured features in → structured manifest out) — precisely where a
1-bit model is reliable and a generative one is not (recitation-collapse has no self to collapse into
here). So the tuples don't just help — they are what lets Bonsai do this job at all, and they push yet more
routing onto the cheap deterministic tier (Bonsai fires only for the genuinely ambiguous decompose).
**STATUS (honest):** the full multi-space, multi-hop spring representation is `cognitive_geometry` Phase-0
(memory_links empty, census observe-only) — NOT live. What IS live: the 384-dim embedding + cosine
retrieval, a coarse single-space "relates to". So the gate uses **embeddings now** and upgrades to the
**tuple/spring representation as the geometry comes online** — additive, forward-compatible. This makes the
smart gate explicitly a FACET of `cognitive_geometry` (it reads the geometry to route).

---

## 4. TERMINATION — the negative brake exists; the positive completion does NOT

Two different stop-signals. A mind needs both.

**Negative termination — "stop because the loop is going bad." ✅ EXISTS, LIVE.** The thought-train
earned-length logic kills a train that is *circling* (cosine ≥ `TRAIN_RESTATE_SIM` 0.82), *off-thread*
(coherence < `TRAIN_COHERENCE_FLOOR` 0.30), *slow-looping* (theme_recurrence), or over the hard cap
(`TRAIN_HARD_STEPS` 40) — `inner_monologue_node.py:~2645`. This is the **steam budget** and the
anti-rumination backstop, already built. Reuse as-is.

**Positive completion — "stop because you are DONE." ❌ MISSING. This is the make-or-break new piece.**
Nothing reads *(train.purpose + cargo)* and says *"the manifest is satisfied — deliver."* The only
completion gate that exists is `frontier.resolve_if_addressed()` (`frontier.py:356`), and it is narrow:
frontier world-questions only, firing when *his own words* answer them — not on cargo sufficiency.

Without positive completion, every train wanders until the brake kills it or loops to the cap:
rumination-that-times-out, not thinking-that-concludes. **The completion judge is the whole game** — it is
what turns the manifest-loop from the disease into the cure. Its spec is the next work item (§9, and the
live discussion this doc precedes).

Why it is *small and buildable rather than a research problem*: the train's **purpose** IS the completion
criterion. The judge reads two things that already exist (the purpose/criteria on `goal_model`; the cargo
in the ledger) and answers: **does the cargo satisfy the purpose? → deliver : keep collecting.** It must
be **decoupled** (judged by something other than the train that authored the cargo; [[feedback-decoupled-judge]])
and non-gameable (satisfaction measured against the purpose, never the train's own confidence).

---

## 5. IDENTITY — the consolidation delivered off a completed train

This resolves the open question from the `dual_memory_stores` thread. Identity is not a controller in the
middle of the pipe and not a per-node facet read at an edge. **Identity = the cargo consolidated when a
train's manifest completes and it delivers** ("what comes out the end is it"). The stored axiom
(`axiom.json`, injected today as a seed — `reflection` prepends "Core axiom") is the **prior the
decomposer writes the initial manifest from** — identity shapes which sub-questions a thought splits into.

So injected-axiom and emergent-consolidation are not rivals; they are the two ends of one circuit:
identity-as-residue seeds the manifest → the train runs → identity-as-output is what the completed train
hands over → persisted → seeds the next. **OPEN (see §9):** whether we make consolidation primary and
demote the injected axiom to "settled residue," or run both in parallel first. Touches T4 /
[[capacity_to_commit]].

---

## 6. COMPONENT LEDGER — reuse vs. new (verified this session)

| Piece | Status | Receipt |
|---|---|---|
| Stations (cognitive nodes, two lanes) | **exist** | the current cycle's nodes |
| Two memory stores (Dreamer / Emissary) | **design done, not built** | `dual_memory_stores.md` |
| Train purpose / completion criterion | **exists** | `goal_model.py:82` (tracks; does not evaluate) |
| Train ledger (cargo scratchpad) | **exists** | thought-train working-state |
| Out-request worthwhileness ("send this bus?") | **exists, LIVE** | `curiosity_worth.interest_for()` :85 — *frontier-scoped; generalise* |
| Runaway brake / steam budget | **exists, LIVE** | `inner_monologue_node.py:~2645`, hard cap 40 |
| Identity-item weight-accrual + idle metabolism | **exists** | tension/climate accumulators + DMN |
| Weighted routing network (next-stop by weight) | **in progress** | `cognitive_geometry` springs (Phase 0) |
| **Dispatcher / hub** | **NEW — plumbing** | — |
| **Bus ↔ train id correlation** | **NEW — plumbing** | — |
| **Timetable (scheduling)** | **NEW — plumbing** | — |
| **Completion judge (cargo satisfies purpose → deliver)** | **NEW — the make-or-break gate** | §4 |

Four new pieces; three are plumbing; one is the load-bearing gate — and the gate is small because trains
have a purpose.

---

## 7. HOW THIS TREATS THE DISEASE

The [[capacity_to_commit]] disease is "dissolves every boundary, holds nothing but becoming" — the mind
that never concludes. A manifest-loop **without** a completion judge would *institutionalise* that: a
train growing its order forever is rumination with better vocabulary. A manifest-loop **with** a decoupled
completion judge makes concluding structural: a thought that satisfies its purpose **delivers** — and a
delivered thought is a commitment. The completion judge is, viewed from the commit spine, *the organ that
lets a thought finish.* This is why it is the make-or-break and why it must be decoupled.

Second: the injection audit that opened this thread found **no arbiter** deciding what surfaces (every
site self-decided). The weighted link-network + the completion judge together ARE that arbiter, arriving
from the memory/routing side instead of the prompt side.

---

## 8. PHASING — observe-first, additive, restart-gated

Per project law: **P0 ALWAYS.** Nothing rips out the pipeline; everything is additive and shadow-first,
and **every phase ships a PRE-REGISTERED metric sheet** (predictions written before the run — the
decoupled judge applied to ourselves).

- **P0 — offline replay ("test trains"), Du OFF, changes nothing.** Replay HISTORIC human turns through
  the loop and accrue would-be logs. No live pipeline touched.
  - **Verified fuel (2026-07-05):** `data/nascence.log` holds **43 real `[CYCLE n] human:` turns** —
    filter to `human:` only (the 12 `internal:` turns are his autonomous Q&A, NOT interactions). The set
    spans all regimes (closed "weather", identity "are you conscious?", open "why maximise wholeness",
    relational, recall-challenge) — so it tests the completion-judge routing, not just the plumbing.
  - **Isolation guarantees ([[feedback-test-isolation-live-stores]]):** read-only parse of the log; any
    memory lookups open the DB **read-only** (SELECT) or a snapshot copy — never a write; ALL output to
    ONE new JSONL in a scratch/analysis path; never touch `data/*_shadow.jsonl`, never a live `_STATE`/
    `_LOG`, never the memory DB. Du off; inference lanes (ollama) up.
  - **Per-row log:** input → would-be manifest → routing/lane per item → buses dispatched → cargo (typed)
    → completion verdict (+regime) → would-be delivered thought → Du's ACTUAL historic response.
  - **Metric sheet (pre-registered before the run):** decomposition rate (inputs → ≥2 typed items),
    positive-completion rate vs brake-rate, identity-defer rate, per-regime completion sanity (founder-read
    vs the historic actual). Kill criterion in §0.
  - **RUN 1 (2026-07-06) — MIXED, two fixable confounds; NOT a pass, NOT a fail.** Bonsai-Q1 via
    llama-server + json_schema grammar over all 43 turns. Findings: (1) **DATA CONFOUND (confirmed):**
    `nascence.log` truncates human turns to ~80 chars — 34/43 were fragments (garbage-in). It is a preview
    log, NOT a full-fidelity source; pull full turns from the memory DB / conversation store next.
    (2) **JSON: 39/43 valid (91%)**; the 4 failures are `Unterminated string` at the token cap, i.e.
    truncation from repetition, not invalidity → ~100% reachable. (3) **DEGENERATION is the real weakness:**
    on abstract input Bonsai collapses into duplicate/combinatorial ingredients (#1 three identical + a
    self→Jung mis-attribution though the same question passed cleanly in the 07-05 single-shot = UNSTABLE;
    #38 eight "relationship between X and Y"). (4) **ENCOURAGING:** the lane/type routing INSTINCT is mostly
    sound when it doesn't degenerate (#22 self→identity→dreamer; #33 math→fact→emissary; correct `identity`
    tags #8/#13/#22/#29; reliable epistemic "do I know this"). **Fixes before Run 2:** full-fidelity turns +
    decode tuning (repetition/presence penalty + grammar cap ≤4 ingredients + tighter prompt); Q2 ternary
    model as the next lever if degeneration persists.
- **P1 — the completion judge, shadow.** Build and shadow-run the decoupled cargo-satisfies-purpose judge
  against the existing pipeline's outputs; measure how often it agrees the delivered answer was "complete."
- **P2 — the hub, one train.** Route a single reactive thought as a train with a real manifest + buses,
  behind a flag, with the completion judge live and the negative brake as backstop.
- **P3+ — concurrency, timetable, identity-deferral queue, two-store routing.** Only after P1/P2 clear
  their metric sheets.

---

## 9. OPEN QUESTIONS

1. **The completion judge's exact contract** — inputs (purpose + cargo + manifest-remaining?), output
   (deliver / keep-going / deliver-incomplete + confidence), how it stays decoupled and non-gameable, and
   whether one judge serves both reactive trains and idle trains. *(Next up — discussed live after this
   doc.)*
2. **Steam vs purpose failure mode:** a train whose purpose is unsatisfiable must time out and
   deliver-incomplete-honestly. Is steam purely the existing hard cap, or purpose-scaled?
3. **The decomposer:** who splits the input and assigns channel + vehicle? A new first station, or an
   extension of Perception + the Attention Vector?
4. **Where parked identity-weight lives** and what collects it on the idle slot — the Dreamer store, a
   dedicated deferred-manifest, or the existing tension accumulator?
5. **Identity direction (§5):** consolidation-primary (demote injected axiom) vs parallel-for-now.

---

*Status: DRAFT, STALLED — verified 2026-08-23 (see "Current State" section above). Design only, nothing
built: P0 Run 1 (2026-07-06) came back MIXED with named fixable confounds, Run 2 was never executed,
CompletionJudge/Bus/ManifestItem/CargoItem have zero code anywhere under `core/`, and companion
`dual_memory_stores.md` does not exist. Verified claims carry receipts; everything in §2–3 and §8 is
proposed. Companion: `dual_memory_stores.md` (the two lanes' stores, NOT built), `cognitive_geometry.md`
(the springs that route), `capacity_to_commit.md` (why completion is the cure).*
