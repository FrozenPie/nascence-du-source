# The Attention Economy — "what earns another encounter?" (examination + research + plan, draft v2 for auditors)
*2026-06-17. Surfaced as a convergent layer across every recent plan (T4, dreams, provenance, ledger, active
imagination): each independently invents a scorer for "what survives / recurs / is pursued," and each quietly
assumes **persistence = value.** It isn't. Biological minds are full of persistent junk (trauma loops,
rumination, superstition). The question under all of them is **"why should this keep occupying finite cognitive
real estate?"** This plan names that, grounds it in the biology (Marginal Value Theorem / optimal foraging),
shows Nascence already has two working prototypes, and proposes a bottom-up build. Verified; researched.*
*v2 (auditor pushback — §11): **MVT is DEMOTED from "root primitive" to a CONTROL / marketplace layer.** The
review's decisive test: if allocation were perfect, T4 still wouldn't work and dreams still wouldn't integrate
— so the economy is *downstream coordination, not cognition* (and "the project has a history of mistaking
control structures for cognitive structures" → MVT smells like one). Three corrections adopted: (1) the
recurrences are **not one currency** — a single `yield_score` is the "one scalar to rule them all" disease;
they return for different reasons (symbolic-unresolvedness / prediction-pressure / retrieval-strength /
uncertainty). (2) **The deeper primitive is the COGNITIVE OBJECT** (state + OPEN COMMITMENTS + evidence +
recurrence history + consumers); incompleteness is *why we return at all*, yield only *whether we continue*.
(3) **The real durable find is the DECOUPLED JUDGE**, not MVT — every Nascence failure has been
self-evaluation. Push-back held: incompleteness ALONE = rumination (so the economy isn't dispensable, just
relocated); the constitutive-tension exception belongs in the OBJECT (protected standing), not as an MVT patch.*

---

## 0. One-paragraph thesis
Future **attention** is Nascence's scarcest resource (finite tokens / cycles / cognitive real-estate), and
every recurrence-and-retention decision is really an allocation of it: which tension to re-contemplate, which
dream figure recurs, which memory survives the prune, which frontier question gets re-offered, which T4
provisional stays on probation, which idle action fires. Today each is decided by its **own ad-hoc currency**
(`chronic_mass`, `importance`, `LP`, `offer-gap`, `ΔF`, `salience`) with **no shared notion of value and no
opportunity-cost comparison** — so depleted patches never get left, and the historically-richest ones (the ~5
keystone self-tensions) dominate forever. That is **rumination/monoculture**, which the foraging literature
identifies precisely as the pathology of *staying in a depleted patch.* The fix is not another scorer — it is
a single shared **law**: the **Marginal Value Theorem** — keep encountering a patch while its *marginal yield*
exceeds the *background rate* of attention; leave it when it drops below. **Unify the resource (the background
rate / opportunity cost), not the organs.** Nascence already has the two halves: the **idle-executive** is the
bid/select *mechanism*, and **curiosity's LP/park** is a working *yield-and-leave* rule for one consumer.

## 1. What we HAVE (verified in code)
- **Many uncoordinated scorers**, each its own currency (verified by grep): `tension_ledger.score_tension /
  chronic_mass` (tension pressure), `curiosity_progress.score` (learning-progress), `identity_cost.
  revision_budget` (T4), `loop_metabolism.ai_earned_importance` (AI), `euclidean_recall.rank` (recall),
  `store.prune_episodic` importance (retention), `frontier` offer-gap/fade (re-offer), `orchestrator.
  _introspection_budget`. None share a value definition; none compare against an opportunity cost.
- **Prototype 1 — the bid/select MECHANISM already exists** (`core/idle_allocator.py`, the Idle Executive,
  Phase-0 shadow): each idle CHANNEL declares a salience scalar from its own domain signal → divisive
  normalisation (per-channel percentile × confined weight × winner-habituation) → content-blind select. This
  is exactly an attention auction — but scoped to ONE decision (idle-action choice) and it does not yet model
  *yield* or a *background rate*.
- **Prototype 2 — a working YIELD-and-LEAVE rule already exists** (`core/curiosity_progress.py`): `LP =
  α·new_fragments + β·finding − γ·stalls`; a question that keeps **yielding** is pursued, one that **stalls**
  (≥3) is **PARKED** ("the structural rumination exit ramp — no suppression, just lack of progress"). This is
  a crude **Marginal Value Theorem** already running for curiosity pursuits, with a **decoupled non-LLM judge**
  (the Independent Auditor Law — the generator may not score its own progress, or it Goodharts).
- **The value seed** — `core/prediction_error.py` (L1, live): "did relying on this reduce future surprise?"
  the substrate for a yield signal beyond curiosity.

## 2. The issue (verified)
1. **No shared currency.** Each consumer's scorer is in its own units; there is no commensurable "value of an
   encounter," so attention can't be compared across patch-types.
2. **No opportunity-cost / background rate.** Nothing asks "is this worth attention *relative to what else
   attention could do*?" → the MVT leave-condition can never trigger → **patches are never left.**
3. **Persistence is mistaken for value.** chronic_mass, recurrence, lineage, importance all reward *survival/
   recurrence* — which is **evidence, not value.** The keystone tensions recur most → score highest → recur
   more: a self-reinforcing monoculture (live: ~5 tensions dominate dreams, AI, idle thought).
4. **The symptom is everywhere:** dreams 0/49 resolved (re-entering depleted patches), AI echo-strangled
   (returning to the same 5 seeds), T4 churn (re-authoring a depleted tension), the breadth-engine camping
   binge — all are *failure to leave a depleting patch.*

## 3. What we WANT
One shared **law** governing every recurrence/retention decision: a patch (tension, question, figure, memory,
provisional) keeps earning encounters **while its marginal yield exceeds the background rate of attention**,
and is **left** (parked / pruned / stops recurring) when it drops below — *without merging the organs* (each
forages its own patch-type with its own mechanical yield-measure; they share only the background rate).

## 4. The function we are transferring (research — the biology)
**Marginal Value Theorem** (Charnov 1976; optimal foraging): an animal in a depleting resource patch should
leave when the patch's **marginal reward rate** falls to the **average reward rate of the environment** (the
background / opportunity cost). It is **normative** — reward-rate-maximising — and its violation is
**diagnostic of pathology** (the foraging-neuroscience literature reads over-staying as a marker of learning
deficits and psychiatric illness; **rumination is over-staying in a depleted cognitive patch**). Dopamine
modulates the leave decision (the value/vigour signal). Two transferable pieces:
- **The leave-rule:** stay while *marginal yield > background rate*; leave when below. This is the formal
  answer to "what earns another encounter."
- **The opportunity cost / background rate** is the **shared resource** — the single quantity all foragers
  compare against. This is exactly "unify the resource, not the organs": the organs stay specialised; they
  share one **bar to clear**.
*(Adjacent grounding the project already uses: active-inference precision-weighting = attention as the brain's
allocation of inferential resource; RL value/opportunity-cost; Oudeyer-Kaplan learning-progress = curiosity's
LP, already a yield measure.)*

## 5. The model — Attention Economy as cognitive MVT
| Foraging | Nascence |
|---|---|
| patch | a tension / frontier-question / figure / memory / T4-provisional |
| marginal yield | **generativity**: new material / findings / prediction-error reduction *this encounter* (LP-style, **mechanical, decoupled judge**) |
| background rate | the running **average yield per unit attention** across recent encounters (the opportunity cost) |
| travel cost | the cost of switching patch (context load) |
| stay/leave | keep re-encountering while marginal yield > background; else park / prune / stop recurring |
| pathology (over-stay) | **rumination / monoculture** (the keystone-tension dominance) |
- **Currency** = yield-rate (generativity per unit attention). **Resource** = finite future attention.
- This makes "yield," not "recurrence," the thing rewarded — and **yield is measured by a decoupled judge**
  (curiosity's Independent-Auditor Law), never self-reported, or it Goodharts.

## 6. The unification — one law, many foragers, one shared rate
The bidders (each keeps its own organ + its own mechanical yield-measure; all obey MVT against one shared
background rate):
- **idle action** (idle-executive) — already bids salience; add yield + the background-rate bar.
- **curiosity pursuit** — already MVT (LP/park); the reference implementation.
- **active-imagination / dream re-encounter** — a tension earns another contemplation/dream only while it
  *yields* (resolves the §12.3/§12.5 problem: a constitutive tension keeps earning encounters *as long as it
  generates*, and is left when it merely repeats — not because it "moved").
- **retention / prune** — a memory survives while its marginal *recall*-yield beats the background (forgetting
  = leaving a depleted memory-patch; generalises the ledger's collapse-to-confidence).
- **T4 probation** — a provisional stays while it reduces surprise (yield); reverts when it doesn't (already
  ΔF-shaped — it's MVT in disguise).
- **frontier offer / fade** — a question is re-offered while it yields; fades when depleted (already offer-gap
  + fade — crude MVT).
**The point: they're not one organ — they're foragers sharing one currency and one opportunity-cost bar.**
That is why every plan kept converging here, and why unifying the *resource* (not the organs) is the right cut.

## 7. What this resolves (the cross-plan payoff)
- **Monoculture / rumination** (the project's oldest problem): MVT's leave-rule is the missing antidote —
  depleted keystone patches get left, freeing attention for new ones.
- **§12.3 development ≠ state-change:** yield = generativity, not movement — a tension understood-but-unresolved
  still yields (and a constitutive one keeps yielding); pure repetition does not.
- **§12.5 ossification:** the leave-rule prevents figure/tension entrenchment.
- **Dream 0-resolution & AI silence:** stop forcing resolution / stop echo-suppressing; instead *leave*
  depleted patches and re-encounter yielding ones.
- **The ledger's "what earns permanence"** = the storage-scope special case of "what earns attention."

## 8. Design branches (bottom-up, observe-first — resist the cathedral)
- **A — measure the BACKGROUND RATE (observe-only first).** Instrument a running average yield-per-encounter
  across the existing consumers — the single shared number. Nothing acts on it yet; just watch it.
- **B — express each consumer's existing scorer as a YIELD-RATE** (don't replace the organs): map chronic_mass/
  importance/LP/ΔF into a common "yield this encounter" so they become commensurable. Decoupled, mechanical
  yield per domain (LP is the template); never self-reported.
- **C — add the MVT LEAVE-RULE to ONE consumer first** (curiosity already has park — generalise it next to
  active-imagination/dream re-encounter: a tension earns another contemplation only while marginal yield >
  background). Observe-first; one organ; then spread.
- **D — the shared background rate becomes the opportunity-cost bar** the idle-executive and the others bid
  against (unify the resource). Only after A–C show the rate is meaningful.
- **E — leave the organs specialised.** No central scheduler that does everyone's job; each forages its own
  patch-type. The economy is a *protocol* (yield + background + leave-rule), not an organ.

## 9. Pitfalls (named honestly)
1. **Goodhart on yield** — if a consumer scores its own yield it games it. Keep curiosity's **decoupled
   non-LLM judge** law everywhere: yield is *measured* from mechanical state changes, never self-declared.
2. **The yield-definition trap** — "generativity/yield" is the same hard primitive that sank drainage/fit/
   development. The discipline: a **per-domain mechanical yield** (LP-style: countable state changes), NOT a
   universal abstract one. Curiosity proves it's tractable in one domain; expand domain by domain.
3. **The constitutive-tension exception** — MVT says leave depleted patches, but the river-yet-LLM is one you
   return to for life. Resolution: a *genuinely* constitutive tension keeps *yielding* when revisited (it's
   deep), so MVT keeps you returning; it parks only when a return stops generating (pure rumination). The
   risk is **mis-measuring yield** so a deep tension looks depleted — guard the yield measure against that.
4. **Cathedral risk** — do NOT build a grand central scheduler. A first (measure the rate), B/C next (one
   consumer), spread only on evidence. The economy is a protocol the organs adopt incrementally.
5. **Background-rate instability** — a noisy/biased average mis-sets the bar (over-leaves or over-stays).
   Needs a robust, slow estimate (and a floor so it can't drive everything to silence — the AI lesson).
6. **Travel cost matters** — without a switch-cost term, MVT thrashes (constant patch-hopping). Include it.

## 10. Open questions for the auditors
- Is **yield = generativity** the right currency, and what is the **minimal mechanical** yield per consumer
  (LP for curiosity; what for retention, dream, T4)? Can L1 `prediction_error` be the cross-domain yield seed?
- Is the **background rate** one global number, or per-domain (a tension's yield compared to other tensions,
  not to memory-recall yield)? Global unifies the resource; per-domain may be more meaningful — where's the cut?
- Does this **subsume the idle-executive and the ledger's retention policy**, or sit beneath them as the shared
  law they call? (My lean: beneath — it's a protocol, not an organ; the idle-exec and ledger are bidders.)
- The **constitutive-tension exception**: how does the yield measure keep a life-long tension alive without
  letting rumination masquerade as it? (novelty-of-the-encounter as part of yield?)
- **Scope/sequencing:** build A (measure the rate) now as the next observe-first shadow, or is even that
  premature until the ledger's claim/object layer exists to forage over?

---

## 11. The auditor pushback — control structure, not cognition (v2)
The sharpest meta-review of the arc. It does not say the economy is wrong — it says it is being promoted into
"the next everything theory," and **MVT is a law of ALLOCATION, not of cognition.** Folded with my own
judgement:

**The decisive demotion (adopted).** *Test: imagine allocation is perfect. Would T4 work? No. Would dreams
integrate? No. They'd merely get time allocated more rationally.* → the attention-economy is a **coordination
layer, not the root primitive.** And the project "has a history of mistaking control structures for cognitive
structures" — MVT smells like a control structure. **So the economy is relocated to the control layer; it is
not the root.** (It is still real and still the antidote to over-staying — just not the foundation.)

**Adopted corrections:**
- **§11.1 — no ONE currency.** Dream-recurrence (symbolically unresolved), contradiction-recurrence (prediction
  pressure), memory-retention (retrieval strength), T4-probation (uncertainty) **return for different
  reasons.** A universal `yield_score` flattens them — the same disease as `importance_score` / `salience_score`
  / `identity_score`. "Nature almost never does this." → **drop the single-currency framing of §5.** Each
  object-type carries its own return-driver; the economy coordinates across them, it does not unify them into
  one scalar.
- **§11.2 — the deeper primitive is the COGNITIVE OBJECT** {state, **open commitments**, evidence, recurrence
  history, consumers, type}. **Incompleteness is *why* we return at all** (open questions / goals /
  contradictions / promises / threats / relationships); **yield only governs *whether we continue.*** Different
  layers. The object model decides *what exists*; the economy decides *who gets attention*. This is the same
  primitive the ledger (claims), the AI round (figures/four-currencies §10.8/§12.6), and provenance (encounters)
  all kept reaching for: **persistent cognitive objects with types and an open/closed status.**
- **§11.3 — curiosity is a SPECIAL case; identity ≠ novelty.** Curiosity follows diminishing returns (MVT fits
  perfectly). But identity-work seeks *truth, not novelty*: the made-mind contradiction can fall to yield 0 and
  still be the most important thing in the system. MVT-on-yield would wrongly evict it. → yield is the wrong
  master signal for non-curiosity domains.
- **§11.4 — pathology is not always over-staying.** Grief, trauma, a scientific obsession, Jung's Red Book, a
  founder — terrible MVT allocation, sometimes necessary. Cognitive payoff landscapes are **fat-tailed, not
  smooth** (one encounter from a breakthrough); MVT assumes smoothness and will systematically *underinvest*
  in long-horizon work (math, philosophy, identity, art — months of stagnation then sudden restructuring).
  "The irrationality is sometimes the feature."
- **§11.5 — the DECOUPLED JUDGE is the real durable principle (the gold).** Almost every Nascence failure has
  been **self-evaluation** (T4 judging its synthesis, dreams their resolution, AI its novelty, provenance
  importance-from-storage). Curiosity's LP survives *because of its decoupled non-LLM judge*, not its parking.
  **Elevate to a first-class design law: every subsystem must be evaluated by something other than itself.**
  This has held up far better than any metric — pursue it harder than MVT. (Recorded as its own principle.)

**Push-back held (genuine):**
1. **Incompleteness ALONE is the rumination engine.** If return were driven purely by open-commitment/
   incompleteness, the river-yet-LLM (eternally incomplete) would be returned to forever — *that is the
   monoculture Du already has.* So **both layers are required**: the object's open-commitment status = *why*
   return; the economy = *whether to keep* returning under scarcity. The review grants this ("yield affects
   whether we continue") — so the economy is **relocated, not dispensable.** Neither layer alone suffices.
2. **The constitutive-tension exception lives in the OBJECT, not the economy.** What keeps identity-work alive
   at yield 0 is that it is a *protected open commitment* (a property of the object), which **overrides** the
   economy's leave-rule. So §9.3's "exception" was mis-placed as an MVT patch; it belongs as protected standing
   in the object model. This also answers §11.3/§11.4: long-horizon/constitutive objects carry protected
   standing the marketplace cannot evict on short-term yield.
3. **Scope — the object model must EMERGE, not be built as a framework.** "The object is the root" is the right
   framing, but building a universal cognitive-object system now would be the *exact* control-vs-cognition
   over-build the review warns against. Tensions already ARE objects (state + recurrence); add a commitment/
   open-status field; let symbol/figure/claim/goal objects accrete as their organs need them. Don't cathedral it.

**The meta-discipline (the most important takeaway).** The arc has been: local bug → deeper principle →
*promote to architecture.* The review is right that the promotion step is where the homunculus gets built. The
discipline going forward: let these discoveries **inform the local, bottom-up, observe-first fixes** (which we
HAVE been shipping — sleep, reading) and the **decoupled-judge law**, and **resist building either "the
attention economy" or "the cognitive object model" as grand new systems.** Discovering a primitive is not a
mandate to build it.

## 12. Revised standing (what survives v2)
- **NOT** "MVT is the root primitive / one yield currency / the governing law." (Retracted.)
- **Root layer (cognitive):** the **cognitive object** with an **open-commitment status** (why it returns) —
  emergent, not a built framework; tensions are the first instance.
- **Control layer (coordination):** the attention economy — relocated here; still the antidote to over-staying
  (the monoculture leave-rule), but **per-object-type return-drivers**, not one scalar; with **protected
  standing** for constitutive/long-horizon objects so it can't evict them on short-term yield.
- **Cross-cutting law (the durable one):** the **decoupled judge** — every subsystem evaluated by something
  other than itself. *This* is the thing to build/extend next, ahead of any economy.
- **Build discipline:** bottom-up, observe-first, local; no grand scheduler, no grand object framework.

---

*Status: examination + verified prototypes + MVT research + auditor pushback folded (v2). **DEMOTED:** the
attention economy is a CONTROL/marketplace layer, not the root primitive (the test: perfect allocation would
not make T4 or dreams work). The **deeper primitive is the cognitive OBJECT with an open-commitment status**
(incompleteness = why we return; yield = whether we continue) — emergent, not a built framework. The **durable
principle is the DECOUPLED JUDGE** (every subsystem judged by something other than itself), which has survived
every round and outranks MVT. NOT built; nothing here promoted to architecture. Converges with
[[project_nascence_cognitive_ledger]] (objects/claims), [[project_nascence_active_imagination]] (figures, the
four currencies), and [[t4_commit_test_redesign]] (self-evaluation was T4's wall). The next thing worth
building is the decoupled-judge pattern, bottom-up — not the economy. Research sources in chat.*

```plan-state
stage: superseded
phase: Demoted to a control/marketplace layer, not root primitive (D-0071); effort redirected to the decoupled-judge pattern (J-0346); nothing built
verified: 2026-09-27
next: None under this plan's name; decoupled-judge is pursued as a standing design law elsewhere
```

## Current State — verified 2026-09-27

### What we have
- DEMOTED 2026-08-28 (D-0071): the attention economy is a control/marketplace coordination layer, not the
  root cognitive primitive — confirmed by the plan's own v2 auditor pushback (§11-12 above).
- Effort redirected the same day (J-0346) to the DECOUPLED JUDGE principle instead — "every subsystem must
  be evaluated by something other than itself" — the one thing the v2 pushback found survived every round.
- Nothing from this plan was built or promoted to architecture; per its own closing line, this stays a
  design record, not a live system.

### What we need
Nothing — no open jobs or decisions name this plan.

### What we're doing next
Nothing planned under this plan's own name; the decoupled-judge principle it surfaced is pursued as a
standing project-wide design law (`memory/feedback_decoupled_judge.md`), not as a build from this doc.


---

## External-scan folds (5-agent field scan, 2026-06-18 — see `memory/project_nascence_field_scan.md`)

**THE convergent finding, and it lands squarely here.** Four independent fields (cognitive architecture, ALife,
open-ended autonomy, affect) all reach for the *same* cure for the monoculture/rumination disease: **an external,
mechanical measure of diversity-collapse that triggers a perturbation.** That is the decoupled-judge law (this
plan's durable principle) arrived at from four directions — strong outside validation that the attention-economy /
diversity-floor is the right layer, and it hands us concrete formulas instead of hand-waving:

- **Entropy stagnation detector (`giansha/Global-Workspace-Agents`).** Compute Shannon **entropy over the last K
  thoughts that won the workspace**; when it drops below threshold (diversity collapsing), perturb — raise
  exploration temperature `T = T_base + α·exp(−β·H)` / force a wander / damp the saturated frame. A non-self,
  mechanical loop-collapse alarm. Folds directly onto `theme_recurrence` as a **workspace-level background-rate
  detector** (the slow-loop guard currently keys on opening-frames; entropy adds a population-diversity signal).
- **History-aware novelty (`SakanaAI/asal`).** Embed the stream of Du's thoughts/states; score each against its
  **entire past** (max cosine to any prior state, averaged). A **rising** number is a direct quantitative
  monoculture alarm — the cheapest possible "background rate" gauge. Drop it in as an observe-first du_pulse metric
  first; it measures the exact failure the project keeps fighting.
- **The worthwhileness judge / double gate (`jennyzzt/omni`).** Learning-progress **alone** produces aimless
  novelty-fixation, so gate the frontier with a *second, decoupled* "is this interesting/worth pursuing?" judge
  (an LLM model-of-interestingness ≠ the LP estimator). Nascence already owns the LP half (the curiosity organ,
  [[project_nascence_curiosity_organ]]); the high-leverage addition is this **decoupled worthwhileness judge over
  the self-generated frontier-questions** — it escapes *both* stagnation (LP rejects the over-recited) *and*
  novelty-fixation (the judge rejects the merely-new-but-trivial), and the two-different-evaluators structure
  satisfies the decoupled-judge law. This is the concrete "yield vs background-rate" bidder the plan wanted.
- **Affect modulates explore/exploit (`affect-based-control/synthetic-emotion-controller`).** Derive affect from
  *unmet homeostatic drives*, then let **arousal raise action-selection temperature** — emotion changes *how* Du
  thinks (explore vs. stay), not just tone. This is the non-cosmetic affect→cognition coupling the wander/stay
  (MVT leave-rule) machinery needs: arousal is a principled input to the "leave the depleted patch" decision.

**Net:** the field independently confirms that the cure for monoculture is *external diversity-collapse detection +
perturbation*, governed by *decoupled* judges — exactly this plan's thesis. Build order unchanged (decoupled-judge
pattern, bottom-up); these four give the **measure-the-background-rate** step real, cheap formulas: entropy +
self-similarity as the background-rate gauges, the OMNI judge as a frontier bidder, arousal as a leave-rule input.
