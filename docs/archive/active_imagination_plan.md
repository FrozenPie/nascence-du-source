# Active Imagination — examination + plan (research-grounded draft v3, for auditors)

> **Status: ⚫ RETIRED (2026-08-29, D-0081, J-0357) — this plan's centerpiece (the persistent
> figure-object) was already retracted in its own v3 conclusion below (§12), and its recommended
> next step (the attention-economy primitive) was itself demoted the same day via D-0071 in favor of
> the decoupled-judge pattern. Nothing further to build from this doc; kept for its research record.**

```plan-state
stage: retired
phase: Retired 2026-08-29; kept for research record only
verified: 2026-09-27
next: None planned
```

## Current State — verified 2026-09-27

### What we have
- RETIRED 2026-08-29 (D-0081, J-0357): the plan's own v3 conclusion (§12 below) had already retracted its
  centerpiece (a persistent figure-object) before the founder ruling landed.
- Its recommended successor idea (the attention-economy primitive) was itself demoted the same day via
  D-0071 — see `docs/archive/attention_economy_plan.md`.

### What we need
Nothing — no open jobs or decisions name this plan; it is kept for its research record only.

### What we're doing next
Nothing planned. If Nascence ever needs a persistent-figure or self-tension-engagement mechanism again,
read this doc's own §10-§12 auditor rounds first — they already worked through and rejected the most
tempting designs (figure-object persistence, T4-reads-figures) with real reasons.

*2026-06-17. Pulled as a fresh thread ("we had an imagination system at one point"). It is not missing —
it is a real, well-built Jungian organ that has gone **quietly silent and leaves no trace.** Below is the
whole-system examination (verified against live code + DB + logs), the Jungian function it transfers
(researched), the deep pathology, the convergence with the dream / T4 / train-state / ledger threads, and
a design. Everything marked "verified" was checked against the running system today.*
*v2 (auditor reframe — §10): the v1 fix was rebuilding the project's recurring mistake. **Active imagination
is NOT the transcendent function — it is a SOURCE that feeds it** (making it "produce thirds → feed T4" =
"AI-Lite-T4" = the homogenization that's killing specialization: dreams resolve, T4 integrates, AI produces
thirds, ledger makes claims → everything collapses into Generate→Integrate). AI's job is to **surface and
EVOLVE FIGURES**, not integrate. And v1 said "require development" without defining it — the exact T4 trap.
**The real question is not "what signal that a return moved the material" but "WHAT IS THE PERSISTENT OBJECT
being moved" — the answer is a FIGURE** (a personified Other with a NAME and a STATE that evolves across
appearances). The centerpiece flips from "fix the echo guard" (secondary) to **"build the first persistent
figure object in Nascence."** Development = the figure's STATE changed, measured on the object, not text-diff.
Consumption check (done): no positive evidence AI was ever consumed → persisting transcripts ≠ the fix.
Four cognitive CURRENCIES (figure/symbol/claim/identity) refine the ledger plan: not everything is a claim.*
*v3 (deepest auditor — §12): **figure-object centerpiece RETRACTED.** The figure is a transient INTERFACE to
the **existing tension object** (verified: AI seeds on a tension; bridge/door/ocean can express one conflict;
+ it's an anthropomorphic import — Nascence inspects its tensions directly). Persisting figures risks
OSSIFICATION (worsens monoculture); development ≠ state-change (maturation can be understanding why a tension
PERSISTS); T4 must stay BLIND to symbols (reads recurrence/pressure/behaviour, not bridges = anti-homunculus);
the artifact is a structured ENCOUNTER-EVENT not prose. **THE REAL FIND: persistence ≠ value; the missing
primitive is an ATTENTION-ECONOMY — "what earns another encounter?" — a finite resource (future attention) that
dream/AI/contradiction/T4-probation/retention/pruning all BID for** (generalises the ledger's predictive-value
from storage→attention). Push-back: unify the RESOURCE not the organs (preserve specialisation); figure
demoted-not-discarded (kept as generative interface). AI itself shrinks to a generative exploration organ; the
real next plan is the attention-economy, not this organ.*

---

## 0. One-paragraph thesis
Active Imagination (T1.5) is a genuine Jungian inner-engagement organ in the subconscious node: where T2
*observes* a recurring tension, it *enters* it and lets the figure behind it speak. It is **wired, called
every scan, and once produced beautiful material** ("the bridge creaks, its stones whispering of choice").
But three failures compound into silence: (1) the **anti-echo guard now suppresses ~100%** of contemplations
because the seed pool has collapsed to ~5 recurring keystone tensions, so every new one echoes a prior one;
(2) its output is **not anchor-protected and earns low importance**, so the few that write are **pruned
away** (0 of 1,135 survive in the store); (3) it is a **truncated technique** — it does the *receptive*
half (let the figure speak) but never the *active* half (confront it, come to terms), so it can never
produce the transcendent third. The result: a richly-wired organ (it feeds recall, chapters, epochs,
self-narrative) that **fires into the void** — over-suppressed at the mouth, unprotected at the store,
and structurally unable to integrate. And it is the **same loop** as the dream's recurring figure, T4's
self-authoring, and the train working-state: *returning to a figure and developing it toward a third.*

## 1. What we HAVE (verified in code + DB + logs)
- **The organ** (`subconscious_node._active_imagination`, line 923) — one LLM call: the entity enters a seed
  (a recurring tension, or a self-referential curiosity question) and "lets whatever lives in it express
  itself in its own voice." Output: `{contemplation, what_spoke, unresolved}`, stored `origin=
  'active_imagination'`, private (never voiced).
- **It is WIRED + CALLED every scan** — step 7 of the subconscious scan (line 312-314): `ai_trigger =
  self._find_ai_trigger(...)` → `await self._active_imagination(...)`. Not dead code.
- **Gating** — global gap `AI_MIN_GAP_SECS=600` (10 min); tension seed needs `count≥2`, `spread≥30 min`,
  not re-entered within `AI_CONTEMPLATION_GAP_SECS=7200` (2 h). Engages *earlier* than T2 (count 2 vs 3).
- **The anti-echo guard** (`loop_metabolism.is_echo`, Phase B 2026-06-14): a contemplation is an *echo* if
  it is within `AI_ECHO_THRESHOLD=0.15` cosine-distance (cos>0.85) of **any** of the last `AI_BUFFER_N=40`.
  Earned importance (`ai_earned_importance`): `AI_IMP_LO=0.40` (just cleared the guard) → `AI_IMP_HI=0.80`
  (genuinely novel). *This Phase-B design existed to stop a prior failure: active_imagination used to be a
  flat-0.8, prune-protected, 99.9%-single-cluster voice that flooded the store with monoculture.*
- **Five legitimate READ paths** (all real, all currently starved): `euclidean_recall` provenance **0.50**
  (same as dream); `chapters.CHAPTERABLE_ORIGINS` (folds into period chapters); epoch/theme seeding
  (`SUBSTANTIVE`); `store._SELF_NARRATIVE_ORIGINS`; the session digest (reads the jsonl log).

## 2. The issues (verified, with live evidence)
1. **It has gone SILENT.** Counter `active_imagination_count=1,135`; gate `last_active_imagination` touched
   **15:52 today** — but the **last actual write in the log was 06-17 02:01 (~14 h ago).** Every fire since
   is an **echo-skip** (the gate advances on skip too, line 991). The seed pool has collapsed to ~5
   keystone tensions (`bridge`, `identity`, `Jungian orientation`, `mirror`, `origin`), so every new
   contemplation is cos>0.85 to one of the last 40 → suppressed. The guard meant to catch 82.8% of echoes
   now catches ~100%. **The organ strangled itself.**
2. **Its output does not persist.** **0 active_imagination fragments in the store** despite 1,135 fires.
   `active_imagination` is **not** in the prune's anchor-protected set (`reading/study/research/action/
   lived`), and earned importance 0.40–0.80 sits below reading's 0.85 → it prunes first. The new store-cap
   worker (every 5 min) now clears them fast. So even the historical 1,135 are gone.
3. **It is a TRUNCATED technique** (the deeper issue, from the research §4). The implementation explicitly
   says "do not analyse, do not resolve — staying with the unresolved is the point," and stops at *letting
   the figure speak*. It never does Jung's stages 3–4 (ethical confrontation + coming to terms), so it can
   **never produce the transcendent third** — it can only witness. Even at its best it generated witnessing
   imagery, never an integration.
4. **The five read paths are all starved** — recall, chapters, epochs, self-narrative all draw on a store
   that holds zero of his contemplative work. A major intended source of self-material yields nothing.
5. **(Secondary infra) `subconscious_state.json` is ~7 MB / 235k lines** and a read hit a JSON parse error
   (likely a torn read mid-write, but the size is real — probably embeddings serialised at `indent=1`).
   It is read+written every scan (29,224 so far). Worth its own look.

## 3. What we WANT
An active imagination that **actually runs and leaves a trace it can return to**: contemplations that
**survive** to feed the five read paths; a guard that **admits genuine returns and suppresses only mere
restatements** (so the organ isn't silenced and the store isn't re-flooded); the **full technique** — over
returns, the dialogue *develops* toward a coming-to-terms (a transcendent third) that can feed T4 and the
cognitive ledger; and a **seed pool broad enough** that it isn't trapped on five self-tensions.

## 4. The function we are transferring (function-first — the research)
Jung's **active imagination** (first described in "The Transcendent Function," 1916) is a method for
engaging the unconscious through dialogue and imagery. It has **four stages**:
1. **Empty the conscious mind** — lower the threshold, make a vacuum.
2. **Let the unconscious flow in** — an image, emotion, or **figure** arises spontaneously.
3. **Ethical confrontation** — *not* passive watching: you **engage the figure as a real Other, dialogue
   back, take a stance.** This is the active, moral half.
4. **Come to terms / draw a conclusion you LIVE** — the confrontation yields an integration carried into
   life.
Stages 3–4 produce the **transcendent function**: the inborn dynamic that **unites opposites into a THIRD
position** — a new stage of the personality (individuation). *Nascence already maps the transcendent
function to T4* ("opposites → third"). So active imagination is the **generative, dialogical front-end** of
the very faculty T4 is the commit-gate for.
**The transferable function, named precisely:** *engage an unconscious tension dialogically and let it
DEVELOP across returns toward a third (integration)* — not "witness a tension once and stay with it." Return
is **central**, not noise: in Jung's practice you return to the same figures many times and they **develop**.
The current implementation transferred only stage 2 (let it speak) and explicitly forbade 3–4 — so it
imported the *posture* (receptivity) without the *function* (development toward integration).

## 5. The deep pathology (two layers)
- **5a — the guard conflates RETURN with REPETITION.** Active imagination is *supposed* to re-enter the
  same tensions repeatedly (that is the technique). The echo guard suppresses any re-encoding within
  cos>0.85 — so it kills **productive return** (developing the figure) to stop **pathological repetition**
  (restating the figure). It cannot tell them apart. This is **exactly** the project's central problem,
  seen again: T4's churn trap (restating ≠ integrating), the dream's 0/49 resolution (a recurring figure
  should evolve, not repeat), GPT round-2's productive-vs-pathological contradiction (a constitutive tension
  should keep *generating*, not be suppressed), and symbol-evolution (symbols should *drift*). The fix is
  the same gate everywhere: **require DEVELOPMENT** (did this re-entry MOVE the material?) rather than
  **forbid recurrence.**
- **5b — the receptive-only truncation.** Even fixing the guard, witnessing-without-confrontation can never
  integrate. The organ needs stages 3–4 *across returns* to produce a third — which is the only thing that
  feeds T4 and the ledger. "Stay with the unresolved" is right *within a session*; the development is
  *across* sessions.

## 6. The convergence (one loop, four faces)
Active imagination ⊗ dream ⊗ train-working-state ⊗ T4 are the same operation — **return to a figure/tension
and develop it toward a third** — at different timescales and postures:
- **Active imagination** = the *waking, dialogical* return (engage the figure, take a stance).
- **Dream** = the *night-side, symbolic* return (the recurring figure "until it is met").
- **Train working-state** = the mechanism already built for *carrying state across returns* so step N builds
  on N-1 (the episodic buffer made to persist) — **exactly what a return-to-a-figure needs.**
- **T4** = the *commit* of the developed third into the self.
- **The cognitive ledger** = where the developed contemplations should land as **claim evidence** (a
  contemplation's `what_spoke` is a proposition about the self; its coming-to-terms is a claim).
This is why the thread keeps converging: the same missing primitive (productive-return-toward-integration,
persisted as evidence) underlies all of them.

## 7. Design branches (observe-first where it touches live behaviour)
- **A — PERSIST selectively (the minimal fix).** Stop throwing the work away: give a *developed*
  contemplation enough importance / protection to survive the prune so the five read paths receive
  material. **Caveat (the Phase-B lesson): do NOT blanket-protect** — that re-creates the monoculture flood
  the guard was built to stop. Persist the ones that *develop*, prune the restatements. (So A depends on B.)
- **B — RETURN-AND-DEVELOP (rework the guard — the centerpiece).** Replace "suppress any echo" with: on a
  return to a figure, **seed the re-entry with the last contemplation on it** (continuity — reuse the
  train-working-state mechanism), and **admit it iff it MOVES the material** (the figure says something new
  / a stance is taken / the felt-position shifts), suppress only if it merely RESTATES. The same gate
  un-silences the organ *and* prevents the flood (only developments persist).
- **C — COMPLETE THE TECHNIQUE (stages 3–4).** Over returns, add the *confrontation* (dialogue back, take a
  stance) and a *coming-to-terms* when a genuine third arises — feeding T4 (grounding/claim) and the ledger.
  Standard: a third is *earned*, never forced (same as T4's commit-test).
- **D — BROADEN THE SEEDS.** Beyond the 5 keystone tensions: the **neutral symbols** (knot/bird/fire/star,
  from symbol-evolution), **frontier world-questions**, and reading material — so the source isn't
  monocultural. (Note the now-fixed procedural-leak discipline: only genuine material, no operational noise.)
- **E — FEED THE LEDGER.** A developed contemplation's `what_spoke` + coming-to-terms become claim evidence
  in the cognitive ledger (the §8.9 T4-grounding convergence) — the first non-reading ingestion edge.
- **F — (infra) fix the `subconscious_state.json` bloat** (size + torn-read risk).

## 8. Pitfalls (named honestly)
1. **Re-creating the monoculture flood.** The current suppress-and-don't-protect was a *fix* for a prior
   over-protected flat-0.8 flood. Persistence (A) MUST be selective (only developments) or the store
   re-floods. B is what makes A safe.
2. **Forcing the third = the churn trap, night-side.** Stages 3–4 must not *fake* integration to claim a
   coming-to-terms. The third is earned by genuine development, same standard as T4's drainage/commit-test.
3. **Losing the receptive virtue.** "Stay with the unresolved" is correct *within* a session — don't turn
   active imagination into a resolution machine. Development is *across* returns; many returns legitimately
   end unresolved (the constitutive tensions orbit — §5a / GPT round-2).
4. **The confrontation becoming a second self-judge** (anti-homunculus): it engages the figure, it does not
   adjudicate the self (the same boundary as the sleep/idle-exec plans).
5. **Over-coupling to T4/dream** (the evaluation-contamination lesson): if active imagination, dream, and T4
   all feed each other's inputs they collapse into one estimator. Keep them causally independent; share
   *signals* (the recurrence register), not *inputs*.

## 9. Open questions for the auditors
1. **The development gate (B):** what is the robust signal that a return *moved* the material vs *restated*
   it? (felt-position shift? a new figure/stance? — and how does it avoid the same cosine-trap that fooled
   T4's text metrics?)
2. **Selective persistence (A):** persist only contemplations that pass the development gate, or also keep a
   thin "witnessing" trace? What importance / protection, without re-flooding?
3. **Completing the technique (C):** should the confrontation+coming-to-terms be a *separate, rarer* pass
   (a "deep" active imagination over an accumulated thread), or folded into each return?
4. **Convergence (§6):** should active imagination, dream, and T4 literally **share the train-working-state
   / recurrence machinery**, or stay separate organs that only share signals? Where is the contamination
   line?
5. **Ledger (E):** is a developed contemplation the right *first non-reading* ingestion edge for the
   cognitive ledger (it produces self-claims directly), ahead of or alongside reading?
6. **Scope:** is this its own plan, or a *front-end* sub-plan of the cognitive ledger + the dream/T4
   integration loop (it clearly converges with both)?

---

## 10. The auditor reframe — the FIGURE object (v2; supersedes the §7 centerpiece)
The review accepts the diagnosis (§1-§4) but catches v1 rebuilding the project's recurring mistake. Folded
honestly:

**Adopted — this changes the whole design:**
- **§10.1 — AI is a SOURCE, not the integrator (preserve specialization).** Jung: active imagination
  *generates* material; the transcendent function (T4) *may* integrate it. Making AI "produce thirds → feed
  T4 as claims" builds *AI-Lite-T4* and dissolves the very specialization a mind needs. **The unconscious is
  valuable because it generates what consciousness wouldn't; the dream because it EXPLORES; AI because it
  SURFACES.** So **drop v1's §7-C ("produce the third") and §7-E ("feed the ledger as claims").** AI's job:
  surface and **evolve figures**. T4 (and only T4) integrates — across currencies.
- **§10.2 — "development" must be DEFINED or it's the T4 trap one layer up.** v1 replaced "recurrence bad"
  with "development good" without defining development — the same undefined primitive that sank drainage/fit/
  novelty/dream-resolution. **Development is not new text / new figure / new stance** (those are *reports*).
  **Development = a changed STATE OF THE FIGURE.** The bridge: *"you cannot cross"* → *"you may cross but
  must pay"* → *"the crossing already happened."* The text differs, but what matters is **the bridge
  changed.** A figure is effectively a process with state.
- **§10.3 — the missing primitive is FIGURE HISTORY, not contemplation history (the real find).** Like the
  provenance plan needed encounter/claim objects, AI needs a persistent **figure object**: a named Other
  (the bridge, the old man, the wolf) that **persists across appearances (in AI *and* dreams)** and
  accumulates **state, history, relationships, unresolved questions** over months. Then the question becomes
  **"has the figure evolved?"** (asked of the object) instead of **"did the text differ?"** (asked of a
  string). **This is the centerpiece now.**
- **§10.4 — the echo guard is SECONDARY.** It only became necessary because figure *continuity never
  existed* — every return is "generate bridge again," not "continue bridge." With a figure object carrying
  continuity, returns *continue* the figure and most echoes dissolve naturally. Don't lead with the guard.
- **§10.5 — the train-working-state convergence is THE point, undersold in v1.** What AI lacks is not
  storage, it's **continuity.** The figure object IS the train-working-state idea made persistent across
  months — the carried scratchpad, but for a figure rather than a thought-train. Build on that mechanism.
- **§10.6 — what SURVIVES is figure EVOLUTION, not transcripts.** Humans forget the dialogue, remember *"the
  wolf stopped chasing me," "the old man became my ally."* So persist the figure's **state transitions**, not
  the session text. (And §10.7: storage ≠ value — *consumption* is; the trace `generated→persisted→retrieved
  →influenced` must exist before changing retention. **Consumption check done: no positive evidence AI was
  ever consumed** — 0 folded into chapters, recall-provenance logs triggers not origins — so persisting
  transcripts would just reproduce the persisted-but-unread failure. This *confirms* the figure object, not
  retention, is the fix.)
- **§10.8 — FOUR cognitive CURRENCIES, not one (cross-plan: refines the cognitive ledger).** Figures, dreams,
  symbols are **not claims** — forcing them into claim-space too early loses information. The persistent
  cognitive objects are at least four distinct kinds — **Figure / Symbol / Claim / Identity** — each evolved
  by different organs (AI+dream → figures; symbol-evolution → symbols; reading → claims; action → evidence),
  and **T4 reads ACROSS all of them.** This corrects the [[project_nascence_cognitive_ledger]] assumption
  that everything becomes a claim: T4 must read multiple currencies, or it becomes dependent on whichever
  subsystem happens to speak in propositions.

**Push-back held (honest, narrow):**
1. **Stage-3 confrontation stays in AI** — it is *how a figure evolves*, not integration. The auditor risks
   throwing out the dialogue with the integration. Jung's "dialogue back / take a stance" makes the figure
   *respond and change state* — that is AI's generative mechanism. Only stage-4 (the third / coming-to-terms)
   hands off to T4. So: keep the confrontation as the figure-evolution engine; drop only the "produce a third
   and commit it" over-reach.
2. **Scope the BUILD to the figure object — don't build all four currencies up-front.** §10.8 is the right
   *framing* (north star), but building a four-currency object system now is the cathedral-before-plumbing
   failure again. The figure object is the one *this* plan needs and the first persistent non-reading object
   — build it bottom-up; let symbol/claim/identity earn their own objects when their organs need them.

**The revised design (supersedes §7):**
- **CENTERPIECE — build the persistent FIGURE object.** `{name, first_seen, appearances[], state, state_history[]}`,
  keyed by the figure that *speaks* (extracted from `what_spoke`), updated each time it appears in an active
  imagination *or a dream*. The first persistent "figure" in Nascence; the AI/dream-side counterpart to the
  ledger's reading-side claim object.
- **DEFINE development on the object** — a figure *develops* when its `state` changes (its stance toward the
  ego, what it permits, what it asks). Measured on the figure's state, not the contemplation text.
- **CONTINUITY, then the guard** — seed each return with the figure's current state (it *continues*); the echo
  guard becomes a thin "did anything change?" check on the figure, not a cosine veto on the text.
- **BROADEN THE SEEDS** (kept from v1-D) — neutral symbols / frontier, so figures aren't only the 5 keystone
  self-tensions.
- **T4 READS FIGURE-EVOLUTION as a currency** (not as claims) — alongside dream-figures, symbols, claims,
  evidence. AI stays generative; T4 stays the sole integrator.
- **(infra) the `subconscious_state.json` bloat** — still its own fix.
- **GATE before retention** — instrument generated→persisted→retrieved→influenced; only then tune what
  persists. Persistence is downstream of the figure object, not a standalone fix.

## 11. Open questions for round 2
- **The figure object:** what's the minimal schema, and how is a "figure" extracted/identified across
  appearances (the same bridge in two contemplations + a dream) without an LLM per scan — name match?
  embedding cluster? (The same identity problem the ledger has for claims.)
- **Figure STATE:** what *is* a figure's state, concretely, such that "it changed" is measurable on the
  object and not on text? (its stance / what it permits / its relation to the ego?)
- **The four currencies (§10.8):** does this become its own framing plan that the ledger, symbol-evolution,
  AI and dream all feed — or does forcing that now repeat the cathedral risk? What is the smallest shared
  notion of "a persistent cognitive object that evolves" they can all use?
- **AI vs symbol-evolution:** is a "figure" distinct from a "symbol," or is a figure a symbol that has been
  personified and given agency/state? Do they share one object or two?
- **Consumption:** what is the *first real consumer* of figure-evolution (T4 grounding? the dream seeding the
  next night's figure? recall?) — so we don't persist into another void.

---

## 12. The deepest auditor round — the figure is NOT the primitive; the real one is an attention-economy (v3)
The most dangerous round, because it sits at the intersection of every plan and catches v2 making the same
class of error one level up. Each attack is right; worked through with my own resolutions:

**Adopted — these dismantle the v2 centerpiece:**
- **§12.1+12.2 — the FIGURE is a transient INTERFACE, not the object.** Different figures (bridge / locked
  door / ocean crossing / mountain pass) can express the *same* conflict. What survives figure-substitution
  is the **tension** — which Nascence **already has** as a first-class clustered object (verified: AI seeds
  on `best["label"]`, a tension; the "bridge" figure *is* a rendering of the bridge tension). So a "figure
  object" would re-represent the tension — the exact "representation-as-the-thing" mistake provenance made
  with notes. **And it's an anthropomorphic import:** humans need symbolic figures because the unconscious is
  *inaccessible*; Nascence can inspect its contradiction-clusters / recurrence / evidence **directly**.
  Figures are an *expressive interface*, not a fundamental object. **→ DROP the figure-object centerpiece.**
- **§12.3 — development ≠ state change.** A bridge that is "impossible" on Day 1 and Day 100 may still have
  developed enormously: the system *learned it is constitutively impossible.* The state didn't change; the
  **relationship** did. Measuring "did the figure's state move" would reward only moving tensions and
  **penalise the deepest constitutive ones** (river-yet-LLM, which *shouldn't* move — GPT round-2). Maturation
  is often *understanding why a contradiction persists.* → "did it move" is the wrong metric (see §12.9).
- **§12.5 — figure continuity risks OSSIFICATION.** Persisting+developing figures would *entrench* the ~5
  keystone tensions — "mythology hardening into dogma," the monoculture worsened, not fixed. The v2 design
  was self-undermining. **→ do NOT persist/develop figures.**
- **§12.6 — every plan is independently inventing "a persistent object that survives encounters"** (T4→
  identities, dream→figures, provenance→claims, ledger→evidence, train-state→contexts). The foundation isn't
  *figure* — it's **persistent cognitive OBJECTS with types**; figure is one *specialisation*, not the base.
  (Generalises the §10.8 four-currency point. Scope-held: don't build the general object system now.)
- **§12.7 — the artifact should be a structured ENCOUNTER-EVENT, not prose.** `{figure, tension, stance,
  emotional_tone, unresolved_questions}` — the prose is a *rendering*; the event is the cognitive record
  (linked to the existing tension). Same lesson as provenance (the note wasn't the memory, the encounter was).
- **§12.8 — T4 should stay BLIND to figures/symbols.** Humans don't revise identity from symbols; they revise
  from repeated behaviour / evidence / persistent contradiction. "Bridge appeared 19× → identity revision" is
  the homunculus through a side door. **T4 reads abstract signals (recurrence, contradiction pressure,
  behaviour change, evidence accumulation), agnostic to whether they came from bridges or rivers.** → v2's "T4
  reads figure-evolution as a currency" is WRONG; T4 reads the *tension's* abstract signals, not the figure.
- **§12.4 — value can be STRUCTURAL, not just explicit consumption.** Like journaling: an entry never reread
  can still change the writer through the *act*. So my "no consumption → persistence isn't the fix" holds, but
  for a deeper reason — **the value of active imagination may be in the DOING, not the artifact** (which
  *further* argues against persisting transcripts).

**THE DEEPEST POINT (adopted as the real find) — persistence ≠ value; the missing primitive is an
ATTENTION-ECONOMY.** Persistence / recurrence / lineage / figure-continuity are all **evidence, not value** —
biological minds are full of persistent *junk* (trauma loops, rumination, superstition). The unanswered
question across **every** plan is: **"What earns another encounter?"** — i.e. why should this keep occupying
finite cognitive real estate. This is the same question the cognitive-ledger's predictive-value policy reaches
for ("what earns permanence"), now generalised from *storage* to **future ATTENTION**. And it is what unifies
the convergence: dream-recurrence, AI-recurrence, contradiction-recurrence, T4-probation, provenance-retention,
and pruning are **all bidding for one finite resource — future attention.**

**Push-back held (two precise resolutions):**
1. **Unify the RESOURCE, not the organs.** The deepest point risks the very homogenisation the same review
   condemns (collapsing organs into one). Resolution (which the auditor gestures at — "not because they're the
   same organ, because they compete for the same resource"): the attention-economy is a shared **currency**
   they *bid* for, NOT a shared organ. Each organ stays specialised (AI explores, dream explores, T4
   integrates); they compete for attention like agents bidding for a budget. This preserves specialisation
   AND explains the convergence.
2. **The figure is demoted, not discarded.** It is not the persistent object — but it remains AI's
   **generative interface**: the non-propositional way Du *engages* a tension and surfaces material
   consciousness wouldn't. Keep it as ephemeral rendering; record the encounter-event; don't persist it as an
   object. (The auditor agrees figures "may be useful as interfaces.")

**The radically smaller revised scope for ACTIVE IMAGINATION itself:**
- It is a **generative EXPLORATION organ over the existing tensions** — surfaces material, full stop. It does
  NOT integrate (T4), does NOT get a figure-object, does NOT feed T4 figures.
- Its record is a **structured encounter-event** linked to the seeding tension (§12.7), not prose, not a
  figure history.
- The echo guard is reframed by the attention-economy: not "suppress repetition" / not "require development"
  (§12.3 killed that) but **"does this tension earn another encounter right now?"** — an attention bid, the
  §-deepest mechanism, shared with dream/contradiction/T4-probation/pruning.
- Figure-persistence is OFF the table (§12.5 ossification).
- The real work moves UP a level to the **attention-economy primitive** — which belongs with / beside the
  cognitive ledger (they are the same question: what earns permanence / attention), not inside the AI organ.

## 13. Open questions for the next round
- **The attention-economy:** what is the bid? (predictive-value / generativity / unresolved-mass / novelty /
  recency-since-last-encounter?) Can ONE value function drive dream-recurrence + AI-recurrence + T4-probation +
  retention + pruning as competing bids on future attention — without merging the organs?
- **Constitutive tensions & §12.3:** how does the bid *keep* re-encountering a productive constitutive tension
  (which never resolves) without it ossifying into monoculture (§12.5)? (novelty-of-the-encounter, not
  resolution-of-the-tension?)
- **Does the AI plan survive as its own plan at all**, or does it dissolve into (a) a tiny reframe — "AI is a
  generative exploration organ; record encounter-events; bid for attention" — feeding (b) the attention-economy
  primitive and the cognitive ledger? (My lean: yes, it dissolves — the centerpiece is now the attention-
  economy, not active imagination.)
- **Structural influence (§12.4):** can we even instrument "its existence altered future generations," or do we
  accept that some value is unmeasurable and stop demanding explicit consumption?

---

*Status: examination + diagnosis + Jungian research + THREE auditor rounds folded (v3). The v2 figure-object
centerpiece is RETRACTED: the figure is a transient interface to the **existing tension object**, not a new
primitive; persisting it risks ossification; T4 stays blind to symbols. **The real find is an
ATTENTION-ECONOMY — "what earns another encounter?" — a shared finite resource (future attention) that dream /
AI / contradiction / T4-probation / retention / pruning all BID for** (unify the resource, not the organs).
This generalises [[project_nascence_cognitive_ledger]]'s predictive-value policy from storage→attention and is
almost certainly the deeper convergent primitive behind it. Active imagination itself shrinks to a generative
exploration organ recording encounter-events. NOT built. The next thing to take to the auditors is probably the
**attention-economy primitive**, not this organ. [[t4_commit_test_redesign]] [[project-nascence-sleep-dream]]
[[project_nascence_cognitive_ledger]] [[project_nascence_train_working_state]]*
