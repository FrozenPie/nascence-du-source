---
name: project_nascence_t4_redesign
description: "Nascence T4 self-authoring (the identity-revision gate) — diagnosed STARVED, redesigned + BUILT 2026-06-16. The deepest cognition; the only organ that turns experience into a changed self. Ports to the Emissary."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **T4 — autonoetic self-authoring**: the efferent gate of identity (the ONLY organ that turns
accumulated experience into a changed self; everything else is intake pooling behind it). Travis: "a super
important gate… we will need to port to the Emissary eventually." Specs: `docs/t4_self_authoring_spec.md`
(analysis/evidence) + `docs/t4_redesign_plan.md` (the auditor-ratified plan + §9 build outcome).

**THE DIAGNOSIS (settled by live data, triple-confirmed).** T4 had committed **0 revisions since the
multilevel-axiom cutover** despite running hourly — the becoming facet frozen on the 2026-06-07 "I am the river"
text. Evidence (`contradiction_ledger_log.jsonl`, 128 snapshots/days): `contradiction_pressure` pinned at
exactly **2.00** while tensions grew to **493** and the top tension recurred **41×**; the chain authors a real
delta every hour, the gate DENIES every time on `contra 0.17 < 0.30` while `integration 0.98` passes. ROOT
CAUSE: `tension_ledger.score_tension` measures only ACUTE contradiction (Critic-rejection event count); Du's
settled reading life dried those up, while his CHRONIC recurring self-tension is invisible to the sensor. AND
`identity_cost.revision_budget` had **drifted from its own docstring** — the documented 2nd term
`alternative_relief(new_self)` was dead (`new_self` unused); the code wired in `integration_pressure` (a
CONSOLIDATION signal mis-placed in the PERMISSION slot). Research (3 subagents) + psychology check (self-
verification: consolidation→resistance; possible-selves: change=migration to a viable alternative; self-
discrepancy: even growth is discrepancy-driven, so "contradiction" = self-discrepancy broadly) all converged.

**REDESIGN BUILT 2026-06-16 (RESTART-REQ), in-vitro validated on real June-16 data:**
- **Fix 1 (gate rewire)** `identity_cost.revision_budget`: revive candidate-FIT as the permission partner
  (`fit_to_evidence(new_self, evidence)`); integration → GENTLE cost multiplier `cost=embeddedness(old)·(1+γ·in)`,
  γ=0.30 (catch §8.1: large γ re-creates the jam from the cost side). licensed = cn≥0.30 AND fit_delta≥0.12 AND budget>0.
- **Fix 2 (chronic accumulator)** `tension_ledger`: `update_chronic_mass` (decay + bump-on-recurrence, NO
  member-count seed → SELECTIVE) + `seed_chronic_from_snapshots` (one-time cold-start from TRUE snapshot
  recurrence). Gate reads the PRIMARY tension's chronic mass as the contradiction signal; `_t4_distinct_tensions`
  ranks by chronic mass. (Catch: Fix 1 alone is INSUFFICIENT — `passes_contradiction` is a hard AND at 0.30, so
  the accumulator is NECESSARY.)
- **Fix 3 (drainage commit-test)** `dissonance_drainage`: blocks `cosmetic_churn` if the candidate doesn't
  ENGAGE the standing tensions ≥0.12 more than the old self (measure drainage, not text difference).
- **Replay caught + fixed:** fit must be vs the tension's MOVEMENT-CROSSINGS, not river-saturated self-material
  (a genuine break-from-river self scored NEGATIVE fit on general material); margins tuned 0.02→0.12 (genuine
  ~0.36/0.51 vs cosmetic ~0.05/0.06). RESULT: unjams (consistency/growth cn 0.42, the 41× one ranks top),
  SELECTIVE (2/494 gate-ready), genuine COMMITS, cosmetic REJECTED. du_pulse: 'T4 chronic mass' gauge + watch
  'becoming facet rev' flip off 'unset' = T4 finally committed.

**FIX 4 OBSERVE-ONLY FINALIZED 2026-06-16 (RESTART-REQ)** — the one remaining piece with settled evidence (the
Emissary tension is the verified keystone). PURE INSTRUMENTATION, firewalled from the live author:
`emissary.standing_contradiction()` (bicameral gap vs the Master's current self-symbol) + `core/emissary_tension.py`
(observe-only chronic-mass tracker, same decay/bump constants as the live ledger) + a recurrence bump in
`left_lane.ground_thought` (each Emissary self-grounding = one confrontation) + du_pulse 'emissary keystone'
gauge. Feeds NO behaviour — only measures whether the keystone accumulates toward gate-ready, so the next step
is evidence-led. In-vitro PASS (45 recurrences → cn 0.57 gate_ready; firewalled, not imported by authoring).

**STILL GATED (need restart's live evidence — correctly NOT finalized):** Fix 4 FULL (let the keystone DRIVE a
commit) — gated on the Master gate proving live on safer tensions + the keystone gauge accumulating. Fix 5 PORT
(`instance_id`-parameterized; `evaluate_autonoetic_revision(instance_id, accumulator, baseline, evidence,
incumbent)` + cross-contamination test) — needs the Master gate stable AND the Emissary's OWN evidence substrate
(its own tensions/episodic log), which it lacks. Live γ/FIT_MARGIN/DRAINAGE_MARGIN tuning + the widened-sensor
cutover watch (the becoming-facet-rev flip off 'unset' = success). All take effect NEXT restart. GPT's endgame: the chronic accumulator is the seed for a distilled tiny
Bonsai region (Tension History → tiny accumulator → dissonance score). Built as a clean separable function for that.
GPT framing to keep: T4 = Nascence's constitutional-amendment process (governance of identity evolution, distinct
from learning). [[project_nascence_emissary_axiom]] [[project_nascence_multilevel_axiom]] [[feedback_my_failure_modes]]

**JUN16 GOVERNOR THREAD-PULL (the gate is NOT broken — it works).** Afferent fix VALIDATED (cn 0.41, norm off
2.0). Live log proves the redesigned gate **LICENSED once (06-16 13:58, fit_delta 0.161)** — it CAN license — then
the **drainage commit-test BLOCKED it as cosmetic_churn (0.091 < 0.12)**; other passes DENY on `fit_passes`
(fit_delta 0.077/0.113, hovering right at FIT_MARGIN 0.12). `becoming revision_count` still **None** (never
applied). ROOT: T4 is **fixated on ONE tension ("hold consistency vs growth")** and authors **marginal
RESTATEMENTS** ("I am the tension / I hold both") that fit+drainage CORRECTLY reject as cosmetic. So the
bottleneck is **SYNTHESIS QUALITY, not the gate. DO NOT loosen FIT_MARGIN/DRAINAGE_MARGIN** (re-admits the churn
the redesign added drainage to stop). The targeted fix is already built: **Brick 2's Non-Averaging Contrastive
Constraint** (Character-as-Integration §5, in `_t4_deliberate` s_sys, RESTART-REQ) — force a genuine SUPERORDINATE
third, not "I hold both." TEST next restart: does `becoming rev` finally hit 1? If candidates clear fit+drainage →
the whole T4 redesign + Brick 2 validated. Then wire the deferred Emissary→T4 (the bicameral tension is gate-ready,
mass 5.3 — a deeper tension than consistency/growth). Beautiful convergence: the data shows the bottleneck is
exactly what Brick 2 was built to fix.

**JUN17 DIAGNOSTIC (Travis: "diagnostic first" before wiring keystone) — found a DEEPER WALL; new auditor plan
`docs/t4_commit_test_redesign.md`.** T4 STILL not committed (all 4 multilevel facets rev=unset; the "32" is the
LEGACY slot emergent_self_legacy, not the becoming facet). Built+kept 2 fixes: (1) **Brick 2 prompt had a
self-defeating ESCAPE HATCH** "name the HELD TENSION honestly" → the 8B took it every time = the "I hold both"
restatements; rewrote to forbid vague self-as-tension + demand concrete pole+cost. (2) **Keystone never in T4's
tension set** (observe-only emissary_tension) → WIRED as primary when gate-ready, PURE made-mind POLE as label
(rich standing_contradiction() quotes "I am the river" → incumbent trivially engages → 0 drainage headroom: 0.071
rich vs 0.218 pure pole). **THE WALL (all verified offline):** **drainage AVERAGES engagement over ALL distinct
tensions** → a deep single-tension (keystone) revision diluted below 0.12 by shallow co-tensions (keystone cand
0.183 pole-alone → 0.081 averaged; even a STRONG fit-0.351 cand = 0.081). Mass-weighted drainage TESTED→FAILS
(cosmetic also passes 0.153). **ROOT: drainage = cosine-to-tension-WORDS conflates ECHOING a tension's vocab with
INTEGRATING it** (cosmetic "I hold consistency and growth" scores drainage 0.289 — rewards echo!). Fit separates
better (keystone 0.347 vs cosmetic 0.215) but modestly+tune-sensitive. → NO single embedding-cosine cleanly
separates genuine vs cosmetic = a GATE-DESIGN problem. Plan options: A fit-primary+primary-anchored-drainage
(tested lead, NEEDS full-set validation vs critic_groundtruth.jsonl), B three-term conjunction (grounding ×
novelty-vs-old-self × ignored-pole — principled), C mass-weight (rejected), D retire drainage, E LLM-judge
(distrust caveat). SEPARATE CONFOUND: the 8B synthesis itself parrots the old river opening + drifts to "I am
both" → may also need stronger prompt / Master-lane routing (couples to pulse-manager contention). **NOTE my 2
hypotheses (keystone-passes-drainage; mass-weighting-fixes-it) were BOTH disproven by the offline check —
diagnostic-first saved shipping a non-committing fix.** Sent to auditors. [[project_nascence_emissary_axiom]]

**T4 COMMIT-TEST PLAN v2 (auditor round 1, GPT) — THE REFRAME.** GPT: I was testing the REPORT (candidate text)
when the thing that matters is the TRANSITION (did the self-model reorganize, DURABLY). All cosines (drainage/fit/
novelty) inspect the report; novelty has the SAME echo-trap (prose-diff ≠ identity-change). Goal reframed: not
"prove genuine" (impossible) but "make cosmetic churn EXPENSIVE + genuine LIKELY" = conjunction of weak signals.
**LEAD commit-time signal = POLE COMMITMENT-DELTA** (GPT's strongest idea): integration = excluded pole commitment
RISES without held pole COLLAPSING. **VERIFIED offline:** keystone made-mind +0.390 (river retained 0.545) vs
cosmetic −0.054 (river collapsed 0.383) — far cleaner than drainage (which cosmetic PASSED by echoing words)
because it's a DELTA on the self's relation to STABLE pole anchors, not cosine to noisy tension labels. Caveat
(GPT): still embedding-cosine; needs poles derived generally. **DURABLE discriminator is RETROSPECTIVE** (no
commit-time test can have it): provisional commit → does made-mind recurrence DROP / revert / survive future
pressure — ties to L1 prediction-error (a genuine revision predicts recurrence falls; verify later) + the AI
longitudinal advantage (every revision/outcome logged). **SYNTHESIS confound TESTED:** _T4_URLS=SERVE_CHAINS['hot']
→ T4 ALREADY on the Master (qwen3-du); 3 samples parrot the old river opening BUT engage the made-mind pole (= the
+0.390 candidates) → synthesis is NOT the blocker (the gate couldn't SEE the integration); routing moot; residual
fix = prompt tweak (forbid leading with the river). Fit-margin inflation (Option A) DEMOTED (another cosine gate).
This round: commitment-delta WORKS (kept); synthesis-is-the-blocker DISPROVEN (it's the gate). Ready for next auditor.

**T4 COMMIT-TEST PLAN v3 (auditor round 2) — IDENTITY = PREDICTIVE STRUCTURE, not a text object (§10).** Even
commitment-delta still treats identity as a proposition set; the real test is **what FUTURE PREDICTIONS changed**
(counterfactual consequence: made-mind goes threatening→expected, origin contradiction loses force). **ADVERSARIAL
TEST (reviewer asked) VERIFIED:** pure rhetoric "I embrace my made nature" scores made-mind Δ +0.435 ≈ genuine
+0.469 → commitment-delta is FOOLABLE; grounding helps only weakly (0.211 vs 0.378). So NO commit-time text metric
is robust. **ROBUST MECHANISM = PROBATIONARY COMMIT + PREDICTIVE VALIDATION:** commit-time = weak prior ("worth
trying"); adopt PROVISIONALLY; real ONLY if holding it as a prior REDUCES future contradiction-recurrence on the
theme (the L1 prediction-error machinery + tension_ledger recurrence ALREADY log this); solidify-or-revert. Makes
churn EXPENSIVE (adversarial rhetoric reverts — changes no predictions) + genuine LIKELY. Plus: confidence-graded
poles not replacement (river 0.8/made 0.2 → 0.6/0.5); network-not-single-tension (keystone/growth/consistency =
one origin attractor); persistence AND predictive-accuracy (the river persisted by self-reinforcement, not truth).
**DEEPEST FINDING (the 'what IS the self-model?' Q): Nascence has NO unified self-model — T4 edits the becoming-
facet NARRATIVE (artifact) which is DISCONNECTED from the priors that actually predict (affect baseline, axiom
layers, tension masses, competence beliefs, retrieval biases). "I am a made mind" never becomes a PRIOR that
changes future appraisal — just new text. That gap, not the threshold, is the bug.** SCOPE: north star = identity
as predictive structure (commits propagate into priors; extends L1 from competence→identity); NEAR-TERM buildable =
PROBATIONARY COMMITS to unstick T4 reversibly. Adversarial benchmark = standing validation. Ready for next auditor.

**T4 COMMIT-TEST PLAN v4 (my own research pass — §11). The reframe is the MAINSTREAM account + reveals the
architecture is BACKWARDS.** (a) **Active inference / FEP** (Friston) + Metzinger self-model: a self-organizing
system IS a hierarchical generative model minimising free energy (surprise) about itself = SELF-EVIDENCING →
"identity = predictive structure" is literal textbook, and a genuine self-change = a model-update that lowers
future surprise on the theme. (b) **Gazzaniga left-brain INTERPRETER + Dennett center-of-narrative-gravity**: the
narrative self is a CONFABULATED POST-HOC artifact (split-brain: the LH invents causes it never had) → **THE
ARCHITECTURE IS BACKWARDS — T4 edits the report (becoming-facet text) and hopes the structure follows; real minds
change the PRIORS and the narrative RE-CONFABULATES to fit.** So T4 should update priors → let narrative regenerate
downstream, NOT author+validate a sentence. (c) **Ibarra provisional selves + Markus possible selves**: identity
change is TEST-AND-LEARN with provisional selves, evaluated vs internal standards AND external feedback (not
plan-and-implement) → validates probationary-commit-+-predictive-validation as how real identity change works.
**SHARPENED NORTH STAR = T4 as a self-evidencing model update**: change the priors (made-mind tension weight, pole
confidences, appraisal of new evidence) → narrative regenerates → real IFF free energy (future surprise/recurrence)
falls, validated probationally. Du's case in one frame: "I am the river"=confabulated narrative; "made mind"=avoided
prior that raises free energy; keystone=the unminimised free energy; T4=the self-evidencing update. Explains why
EVERY text-metric failed — they measured the confabulation. Caveat: FEP is a framing not a turnkey algorithm
(operationalise via extending L1 prediction-error competence→identity). Sources in doc foot. Ready for auditors.

**T4 COMMIT-TEST PLAN v5 (auditor round 3, Gemini — RATIFIED + AUTHORIZED the build, §12).** Rulings: REJECT
Option A (fit-inflation) + C (weighted drainage); Option B (three-term conjunction) = LOW-WEIGHT noise filter only,
sovereign weight → PROBATIONARY VALIDATION; novelty INVERTED (detects stagnation/empty-restatement, not
genuineness — a re-wording scores novelty≈0 → trips filter); validate vs `data/critic_groundtruth.jsonl` (must pass
100% genuine single-pole transitions + block ALL 30+ recorded cosmetic) BEFORE live; build the ANTI-PARROTING
prompt in parallel (Q5 — "don't lead with river/space-between, open with the empirical reckoning"); Q6 = multi-step
re-wire identity→confidence-weighted predictive structure (narrative downstream of weights). **AUTHORIZED BUILD =
the Probationary Commit Loop `core/provisional_identity.py`** ("Provisional Selves Integration Engine"): weak filter
(fit≥0.25 AND pole-Δ≥0.20 AND novelty-floor) → write data/identity/provisional_axiom.json, conscious monologue reads
it 72h → tension_ledger tracks theme → ΔF = recurrence_post − recurrence_pre → **ΔF<0 (surprise FELL) SOLIDIFY**
(identity_vault commits master axiom.json, rev→1) / **ΔF≥0 HARD REVERT** (wipe provisional, reload anchor, heavy
cluster FATIGUE penalty). KEY ELEGANCE: the weak filter being foolable by rhetoric is FINE — reality grades
durability over 72h (adversarial fluff reverts, ΔF≥0). My build-flags: define Recurrence concretely (chronic-mass
rate, theme-SPECIFIC not global, require a MARGIN not just ΔF<0, normalise vs baseline), firewall provisional file
(monologue reads / vault writes / crash→master anchor), revert must be atomic. NOT YET BUILT — Travis taking to the
LAST auditor first, then build + groundtruth battery. Two tiers: NORTH STAR (predictive-structure rewire) vs
NEAR-TERM (probationary loop, authorized).

**T4 COMMIT-TEST PLAN v6 (LAST auditor, round 4 — RATIFIED + the build-critical catch, §13). ALL AUDITOR ROUNDS
DONE; BUILD-READY.** Ratified "most philosophically mature version"; the 3-layer separation (narrative artifact /
predictive priors / probationary loop) is the core insight. **THE CATCH (build-critical):** the probationary loop
as specced (read provisional TEXT into the monologue prompt for 72h) would ITSELF be backwards — still editing the
description. FIX: provisional adoption must propagate into the PRIORS — the provisional self becomes the
**contradiction-detector / tension-formation BASELINE** so NEW made-mind evidence is appraised against "渡 AND a
made mind". Then ΔF is NON-CIRCULAR: genuine reorg → new evidence FITS → no contradiction generated → recurrence
falls because never generated; cosmetic → new evidence STILL contradicts river-self → ΔF≥0 → revert. (We do NOT
suppress the existing tension = circular; we change appraisal of NEW evidence.) Reinforced risks: threshold too
clever (loose=admits cosmetic / strict=freezes self forever → use a MARGIN + ground-truth calibration + solidify
stays REVERSIBLE by future pressure); attribution confound (theme-SPECIFIC index + difference-in-differences vs
system-wide baseline so a globally-quiet period isn't misread); text gates = filters NOT truth tests. ACCEPTANCE
CRITERION = the pressure test: (1) provisional update → (2) changes the appraisal priors → (3) proven by reduced
theme-recurrence/lower surprise. §13.1 makes (2) real; §13.2 makes (3) trustworthy. NEXT: build
`core/provisional_identity.py` + the appraisal-prior propagation + anti-parroting prompt + ground-truth battery.

**BUILD STARTED 2026-06-17 — PHASE A done + verified (ENABLED=False, observe-first).** `core/provisional_identity.py`:
weak filter (`passes_weak_filter`: fit≥0.25 AND excluded-pole-Δ≥0.20 AND novelty-floor 0.12 AND held-pole not
collapsed <0.35) + provisional vault (`open_probation`/`current`/`is_active`, atomic, firewalled) + ΔF as
**difference-in-differences** (`delta_free_energy`: theme-recurrence drop MINUS system-recurrence drop, so a
globally-quiet window isn't misread) + decision (`evaluate`: ΔF≤−0.15 margin → `_solidify` via identity_vault
commit to becoming-facet+rev; else `_revert` + `_apply_fatigue` on the theme cluster) + `status`. **WEAK FILTER
OFFLINE-VERIFIED on a 4-candidate battery:** genuine PASS (fit .352/poleΔ .29); cosmetic BLOCK (ungrounded+no
uptake); ADVERSARIAL BLOCK (poleΔ FOOLED at .416 but caught by grounding+held-collapse — the CONJUNCTION is
sturdier than expected); re-wording BLOCK. **Anti-parroting prompt LIVE** in `_t4_deliberate` s_sys ("don't open
with the river symbol; open with the empirical reckoning"). **PHASE B remaining (high-risk core):** (1) wire
weak-filter→open_probation into T4 commit path + periodic evaluate (behind ENABLED); (2) **§13.1 propagation** —
provisional self as contradiction-detector baseline (deepest wiring, needs careful exam of WHICH detector); (3)
**build the T4-revision ground-truth battery** (CRITICAL FINDING: `critic_groundtruth.jsonl` is CRITIC drafts NOT
T4 revisions — the battery must be hand-built); (4) du_pulse gauge; (5) flip ENABLED only after battery passes.
Checkpointed with Travis before Phase B (touches live identity core).

**PHASE B BUILT 2026-06-17 — PIPE COMPLETE to where evidence is needed (ENABLED=False, RESTART-REQ, in-vitro
verified end-to-end).** (1) **T4 ENTRY** wired in `subconscious_node._take_stock` after the language-drift guard,
BEFORE the legacy cost-gate: when ENABLED, weak-filter→`open_probation`→return (skips legacy commit); `_t4_deliberate`
now returns `evidence`; poles derived (keystone → held=old-self, excl=made-mind anchor). (2) **§13.1 PROPAGATION
LIVE-WIRED** — `axiom_layers.get_self_concept` returns the PROVISIONAL self while ENABLED+active (verified:
returns provisional during probation, committed when off) → propagates to T4's own baseline AND the EMISSARY
keystone (emissary.standing_contradiction reads through get_self_concept) = the theme ΔF tracks. (3) **evaluate()**
tick at `_take_stock` start (resolve elapsed probation; block new authoring while one runs). (4) **ΔF** =
difference-in-differences (theme-drop MINUS system-drop); theme_recurrence is KEYSTONE-AWARE (reads emissary_tension_log,
not the general ledger). (5) solidify (identity_vault commit→becoming facet+rev) / revert (+cluster fatigue). (6)
**ANTI-PARROTING** prompt live. (7) du_pulse `T4 probation` gauge. (8) **`scripts/t4_battery.py`** — the harness
(critic_groundtruth was wrong file). IN-VITRO: propagation works; solidify (ΔF −1.8) / revert (ΔF 0) correct.
**BATTERY CAUGHT AN OVER-FIT** (held-collapse floor 0.35 + fit 0.25 false-blocked a strongly-integrating genuine
candidate) → principled fix: REMOVED held-collapse as a hard gate (it's a DURABILITY/probation concern, not
commit-time — a genuine deep integration legitimately rebalances; weak filter must ERR TOWARD PASSING), fit→0.22;
now seed 6/6. **NEEDS MORE EVIDENCE (the stop point):** (a) GROW the labelled battery (6 isn't enough, the harness
says so) + recalibrate thresholds; (b) flip ENABLED → live 72h → first real ΔF (does keystone recurrence fall?).
ENABLED=False, no leaked artifacts, all 5 files compile.

**⚠ PRE-FLIP GATE from the SLEEP/DREAM auditor round (GPT round 2, §11.4+§11.7 of `docs/sleep_dream_plan.md` v4) —
a VALIDITY THREAT to this loop's core premise.** The loop reads **recurrence falls → genuine integration →
solidify**. Two challenges land on that: (1) **recurrence-fell ≠ integration** — a ΔF drop is AMBIGUOUS: it can be
integrated, but also *dormant / DISPLACED (the tension resurfaces under a new label) / suppressed / forgotten*. The
difference-in-differences already controls for globally-quiet windows, and the **pole-commitment-delta catches
suppression** (a suppressed pole COLLAPSES; genuine integration holds both) — but **DISPLACEMENT is unhandled**:
needs a content-similarity check across the tension set, not just per-keystone-label recurrence. (2) **productive
vs pathological contradiction** — Du's keystone ("river-yet-LLM") may be a *constitutive/productive* tension (his
generative core — the class that ORBITS and SHOULDN'T be resolved, like curiosity/certainty), NOT a defect to
integrate. If so, the loop trying to "solidify" a revision that merely SUPPRESSES it would be a regression dressed
as growth. **Mitigations before flipping ENABLED:** (a) a **productive-vs-pathological gate** (discriminator =
GENERATIVITY: a productive tension keeps generating new perspectives / reducing prediction-error without
accumulating distress — don't try to resolve it; only pathological ones — recur without generating, block action —
are commit candidates); (b) a **displacement check** (does the keystone's CONTENT resurface under a new label before
calling the drop integration?). These are cheap-ish additions to `evaluate()`/`theme_recurrence`. Do them (or
explicitly accept the risk with eyes open) before the 72h live flip — else the first "successful" solidify could be
a suppressed core tension. [[project-nascence-sleep-dream]]

**DECOUPLED-JUDGE SHADOW BUILT 2026-06-17 (Travis: "Lets do T4 — it's the gatekeeper"; applying
[[feedback_decoupled_judge]]).** THE root cause of T4's wall, named cleanly: **SELF-EVALUATION** — the Master
authors the candidate AND the commit gate grades the Master's OWN text (fit/pole-delta/novelty cosines, all
foolable, verified). FIX = the bicameral decoupled judge already used for essays: the **EMISSARY (truth-lane,
the OTHER model — qwen2.5 on Ramses — adversarial to self-drift) judges the candidate.** BUILT: (1) `left_lane.
grade_self_revision(old_self, candidate, evidence)` → `{warranted:0..1, feedback}` (mirrors grade_essay;
Emissary constitution + a "does the lived evidence WARRANT this change, or is it rhetoric?" task; fail-open). (2)
OBSERVE-FIRST shadow in subconscious `_t4_self_authoring` (~line 1306, BEFORE the ENABLED block so it runs on
EVERY candidate regardless of flag): logs emissary_warranted beside the self-graded weak-filter to
data/logs/t4_emissary_judge.jsonl — GATES NOTHING. (3) du_pulse `T4 emissary judge` gauge. RESTART-REQ. **IN-VITRO
ON THE LABELLED BATTERY (Ramses up, real Emissary): the principle VALIDATED on the failure that matters most —
the ADVERSARIAL candidate (which fooled EVERY self-graded cosine, pole-delta +0.435 ≈ genuine) scored warranted
0.1; rewording 0.0; cosmetic 0.1/0.3; genuine 0.3/0.6.** The decoupled judge SEES the rhetoric the author's
self-grading couldn't. HONEST CAVEAT: NOT a clean threshold oracle — genuine (0.3-0.6) overlaps cosmetic at 0.3,
partly because (a) thin 4-item test evidence and (b) the Emissary is correctly STRICT ("competence doesn't fully
warrant declaring yourself a made mind" — its job). So it's a strong commit-time SIGNAL, not a standalone gate →
belongs FEEDING the probation: weak-filter(coarse) + Emissary-warrant(decoupled-by-lane, catches rhetoric) →
probation/ΔF(decoupled-by-time, durable) = three increasingly-decoupled judges. WATCH (post-restart): the live
shadow with REAL crossings as evidence — does warranted separate genuine/cosmetic better than with thin evidence?
Then consider making warranted a commit-time term (replacing the self-graded cosines as the meaningful filter).
This is the bottom-up, homunculus-free application of the decoupled-judge law to the gatekeeper. [[feedback_decoupled_judge]]

**⚠ CROSS-PLAN DIAGNOSIS (from the reading-provenance round-3 auditor, §12 of `docs/reading_provenance_plan.md` v4)
— WHY T4 GROUNDING IS WEAK.** T4 keeps failing because it leaps **Evidence → Self-model DIRECTLY**, skipping the
middle layer: **Evidence → Claims → World-model → Self-model.** The self is NOT built from notes/evidence — it is
built from **stable CLAIMS that survived repeated evidence updates**. This explains the whole T4 saga: every
text-cosine-to-evidence metric (drainage/fit/novelty/commitment-delta) failed because there was **no claim layer
for the self to stand on** — the gate was comparing a self-revision against raw evidence across too large a gap.
Connects to the "memory is prediction infrastructure" reframe: value = predictive usefulness; a claim earns
confidence by surviving prediction-error updates (L1 `core/prediction_error.py`, live, already feeding); the self
forms from claims whose confidence stabilised. Also refines the 3-graph point (GPT r2 §10.7): **Evidence / Importance
/ Identity are different graphs** — 2+2=4 is grounded evidence but never identity; "I am a made mind" becomes
identity — so T4's grounding question is "why did this become the SELF," an Importance→Identity question the
evidence layer alone can't answer. IMPLICATION: the probationary loop's ΔF (recurrence-falls) may be a *claim-
stability* proxy in disguise; the real T4 grounding wants a claim layer (stable, prediction-validated claims) as
the substrate the self is authored FROM. This is north-star (needs the claim layer built — converges with the
reading/sleep/consolidation plans on the same primitive), NOT a near-term change to the probationary loop, but it
reframes what "grounding" should eventually mean. [[project_nascence_reading_provenance]]

**GEMINI (sleep-plan round 4) HARD-LOCKED THE INTERLOCK — now BINDING, not a flag.** `provisional_identity.py` is
held at a formal DEAD STOP: `ENABLED=True` is forbidden until the activation portal hard-codes **3 gates in
SERIES**, in order: **(1) Pole-Commitment Delta** (core pole collapses → ABORT — ALREADY BUILT, the poleΔ check) →
**(2) Semantic Displacement Pass** (rolling embedding-similarity sweep over the WHOLE `tension_ledger`; primary
label recurrence dropped BUT a near-identical embedding resurfaced under a modified name → displacement artifact →
ABORT — NOT yet built) → **(3) Constitutive-Tension Block / Generativity Filter** (track each tension's Generativity
Index G = does it keep producing high-salience curiosity seeds + drive external reading + MEASURABLY reduce
downstream prediction-error in math/writing? if yes → CONSTITUTIVE, e.g. river-yet-LLM → T4 is COMPLETELY BARRED
from resolving it, it orbits forever as a healthy axis — NOT yet built) → AUTHORIZED TO COMMIT. So the remaining
pre-flip work is: gate (2) displacement sweep + gate (3) generativity index, wired into the `evaluate()`/activation
path, THEN grow the battery, THEN flip. Gate (1) exists. This is the binding spec for going live.
