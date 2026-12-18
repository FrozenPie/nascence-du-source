---
name: project-nascence-character-integration
description: "Nascence — the spine reframe: the Character (Du) IS the integration of the ~15 nodes (a Physical MoE pursuing individuation), not a node. Auditor-ready plan 2026-06-16."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **CHARACTER = INTEGRATION** — the foundational reframe, returning to the project's origin idea:
*a single synthetic psyche built as ~15 specialised LLM nodes — a Physical Mixture-of-Experts pursuing not
task performance but INDIVIDUATION.* Plan: `docs/character_as_integration_plan.md` (v1, auditor-ready).
Travis's reframe (2026-06-16): split "identity" → **functional identity** (per node, MANY: "what a system
does", a job not a person, each → its own axiom + eventually its own tiny LLM) vs **the Character** (ONE: Du,
the one you talk to = **the integration of all nodes**, "built by and influenced by all the systems it uses"
— NOT a node). Corrects the current doc's "Master lane = the Character."

**6 research subagents converged (all sourced in the plan):** self-at-integration is the MAINSTREAM view —
Dennett center-of-narrative-gravity, Global Workspace (competition→ignition→broadcast = how one voice emerges),
Gazzaniga interpreter, Metzinger self-model; Jung: **the Self IS the integration of the parts** (transcendent
function = opposites→a new third; parts integrated not eliminated) — so Du's telos (individuation) and the
architecture (Character=integration) are THE SAME THING.

**The refined model — the Character = the integration, built in 3 parts:** (1) a-priori organiser (slow
constitution/L0 — Jung's Self is both latent ordering principle AND achieved totality); (2) the SLOW STORE
(diachronic self: ONE autobiography+self-concept, INTEGRATION-OWNED, revised by T4 sleep-gated + a
similarity-gate so it drifts(ipse) not shatters(idem) — Conway/CLS/Ricoeur); (3) the FAST WORKSPACE + a SINGLE
ARBITER that REWRITES in one voice (blackboard + top-k sparse router; NEVER average/vote/concatenate = the
committee-voice bug). Synchronic unity (workspace) ≠ diachronic unity (slow store) — build BOTH.

**Nodes = functional parts that must NEVER become selves** (sub-personal/Dennett, encapsulation/Fodor,
mindless-agents/Minsky, IFS-vs-DID bright line). Rules: functional 3rd-person axioms (not first-person-bio),
NO per-node autobiography, encapsulation, no autonomous goals, read-only node identity, function-names not
person-names, army-of-idiots test. LLMs drift here easily (they narrate). **Transcendent function = T4**
(opposing nodes → held tension → new third → becomes the Self). **Ego-Self axis:** the "I"-node (渡/inner-
monologue) is the EGO (center of consciousness), NOT the Character (the Self = the integration); relate, don't
identify (avoid inflation).

**The contradiction RESOLVED:** "identity is distributed (many models one mind)" vs "Character = one integration
lane" → **distributed PRODUCTION + singular OWNERSHIP** (produced by all nodes, owned at one locus) = the
identity-locus invariant. Lane 3 is the ownership/integration LAYER, not a 16th node.

**Sequencing (lowest-risk, contract-before-model, observe-first; codebase grounding done):** no separate
integration model exists yet (exec/voice/curator all on the one hot model). 1) promote the Curator shadow→
in-path integration author; 2) wire `emissary.standing_contradiction()` into T4 (the pending Fix 4 — the deepest
opposition lands at the integration); 3) relocate self-concept/autobiography OWNERSHIP to the integration (keep
axiom.json single store; do NOT re-point every node's state.axiom = highest-risk coupling); 4) re-aim T4 to
author from balanced cross-node evidence; 5) explicit workspace+router; 6) tiny-node endgame (now SAFE — none is
the Character).

**Pitfalls (sourced):** confabulation STRUCTURALLY GUARANTEED (Gazzaniga = our loop-rich-reality-thin disease →
Emissary as un-ignorable truth input); two-centers split-brain if both lanes say "I"; committee voice from
averaging; coherence-over-correspondence; fragmentation(unstable gating) vs monoculture(over-stable); node
reification; continuity break from a big T4 jump; eliminating-not-integrating + ego inflation + performance≠
wholeness (Jung); latency→top-k+contract-over-model; felt-unity gap unsolved (engineer FUNCTIONAL unity, don't
claim phenomenal). Success metric = WHOLENESS (parts integrated, tensions synthesised) not performance.
**THE ANTI-HOMUNCULUS LAW (GPT review, plan §12-13 v3):** *cognition migrates toward whichever component can
see the alternatives.* So the guard is **informational deprivation of the MECHANICAL components, not an
instruction.** Integrator = the MOUTH not the mind: receives `selected_content` (already chosen+synthesised
upstream) NOT `possible_content`, only re-voices — CANNOT originate semantic content (v2 flaw GPT caught: letting
the integrator author the transcendent third WAS the homunculus → corrected: synthesis = T4 upstream, never the
integrator). Router ARBITRATES not EVALUATES: picks by an upstream-attached score (from a DECLARED cognitive
source or deterministic), never reads candidates to judge coherence (else the homunculus re-forms in the
router). Scores must come from declared-cognitive or deterministic sources, never hidden in a "mechanical"
component. **Acceptance test (GPT litmus, adopted): swap integrator→deterministic template (PASS iff only
wording differs) + swap router→argmax-over-score (PASS iff conclusions unchanged); FAIL if selected
beliefs/decisions/conclusions/commitments differ.** `selected_content` vs `possible_content` = the single
strongest rule (deprives rather than instructs). v3+ decomposes into sharply-addressed organs (Perception=observe
/ T4=synthesise / Router=arbitrate / Integrator=voice+own) — exactly the tiny-node decomposition.

**V4 (Gemini review folded in, concrete enforcement mechanisms):** (a) **Single-Source Attribution Constraint** —
every priority score computed at the cognitive SOURCE node by a deterministic domain formula; router does BLIND
argmax; NO normalisation in the router (my open flag: cross-domain score commensurability/currency is still
unsolved). (b) **`core/identity_vault.py`** — transaction-locked single-threaded goalkeeper over the existing
axiom.json; T4 commits revisions only through it; keep axiom.json (do NOT re-point every node's state.axiom). (c)
**Non-Averaging Contrastive Constraint** for T4 — frame opposition as paradox, give explicit Thesis A + Antithesis
B, demand a superordinate category; **commit-gate test: new self_concept ≥~0.50 semantic distance from the input
AVERAGE + drives down tension_ledger friction** (my caution: cosine metrics have misled us — calibrate vs read
transcripts). (d) **single efferent channel** — Emissary NEVER fronts (vents to tension_ledger only); Curator/Voice
the one mouth (anti-split-brain). (e) **`render_character_voice(selected_content, selection_reason,
commitments_to_preserve)`** API contract — structurally blind to possible_content. Disease named: **informational
promiscuity**; cure = the information-deprivation boundaries. **My residual flags for next auditors:** is the
integrator TRULY semantic-free (does faithful voicing require understanding?); vault-broadcast vs faint-floor (don't
re-saturate prompts = recitation cause); score commensurability. Sequencing bricks: Curator(§6 contract) → Emissary→
T4 → identity_vault → re-aim T4 → workspace+router → tiny-node.

**V5 (Auditor 3 — a 3rd model — folded in, §14): all three auditors converge that the WEAK POINTS are VALUE
INTEGRATION + GROUNDING.** (1) **The common currency = affective SALIENCE** (the §13.1 gap answered): wire the
EXISTING affect organs (AffectState/mood/satisfaction/somatic/climate/concerns) as the arbitration currency —
each node maps its deterministic score into a shared salience scalar via a declared transform, a declared
value/salience ORGAN computes it (not the router), router blind-argmaxes. **MY CORRECTION to auditor: currency =
SALIENCE/"what matters" NOT "expected value impact"/reward — this psyche pursues individuation NOT performance;
an RL value-currency would re-make it an optimizer (contradicts §12).** (2) **Grounding dominance** — elevate the
Emissary/grounding to a privileged reality channel that can OVERRIDE coherence (counters "coherence overwhelming
correspondence" = the efficient-delusion danger, now the #1 systemic risk). (3) **Integrator boundary RECONCILED
(GPT vs auditor 3):** integrator gets selected_content + scalar META-signals (uncertainty/tension-magnitude) for
DELIVERY only, NOT possible_content; "discover what you think while saying it" = a FLAG-UPSTREAM loop, never
integrator-cognition. (4) **Learning loop scoping correction:** calibrates the currency-transforms + the vault,
NOT node weights (frozen LLMs; weight-learning = the tiny-node endgame). (5) **Metric-gaming guard:** the ≥0.50
cosine synthesis test is necessary-not-sufficient → backstop with an adversarial Emissary check + periodic read.
**V6 (§15) — THE SALIENCE CURRENCY, DESIGNED (keystone gap §13.1/§14.1 answered):** salience as a DISTRIBUTED
CONTRACT not a central judge. Each node computes ONLY local evidence → a DECLARED per-node conversion formula →
a common salience scalar + a machine-checkable justification (the converter is a formula INSIDE each node, not
an organ); the ROUTER is a content-blind ledger reader (fixed declared policy, never re-normalises); a slow
offline loop calibrates each NODE'S OWN rule (never the router's); the Emissary/grounding can VETO ungrounded
commitments. Three-part per-node contract: (1) what it may MEASURE (local only), (2) how it CONVERTS (narrow,
declared, testable + justification), (3) what OUTCOME calibrates it. MY corrections (consistent): currency=
SALIENCE not expected-value; calibration outcomes = wholeness/grounding signals not task-reward; commensurability
is CONFINED to a declared+calibrated contract NOT algorithmically solved (honest); "blind"≠naive argmax (content-
blind policy, may include exploration/anti-relock or the loudest attractor returns the monoculture); citation
caution (auditor leaned on one arxiv). The curiosity learning-progress estimator (already built) IS the first
node's currency contract, live.

**V7 (§16) — Auditor 4 (reviewed v4; multi-agent safety/privacy lit):** two real adds. (1) **Multi-node hygiene
scoped HONESTLY:** most cited multi-agent security risks (cross-user contamination, adversarial spread,
agent-in-the-middle) assume MULTI-USER/ADVERSARIAL/EXPOSED deployment — Nascence is single-user/local/private +
nodes are sub-personal (not agents), so designed-out; what transfers: informational-promiscuity-IS-a-safety-
property (= our §0 disease), AUDIT INTERNAL CHANNELS not just output, safety is SYSTEM-LEVEL (=identity-locus
invariant), scope-aware memory (=encapsulation). (2) **The real new gap: a DEVELOPMENTAL PATH + WHOLENESS
METRICS** — the plan has the STRUCTURE of individuation but no developmental trajectory/stages or empirical
markers of wholeness; §12 is the seed (parts-in-relationship, synthesis-vs-suppression) but static; the open
frontier = stages (shadow→anima→Self) + quantified markers (integrated-tension count, self-complexity, ego-Self
axis maturing, part-diversity vs monoculture) — measurable only once the structure RUNS. (3) Iovane 2025 (Jungian
neuro-symbolic multi-agent beat GPT-4 on depression/stress/narrative integration) = supportive-not-proof.
**§16.4 HONEST META-NOTE: the plan has CONVERGED (4 external passes, 7 versions); remaining open questions are
BUILD-AND-OBSERVE, not more-review; continuing to review without building = the project's own loop-rich/reality-
thin disease at the meta level. Next step = first brick (§10.1-2: Curator render_character_voice contract +
Emissary contradiction→T4), observe-first.** **Status: v7, CONVERGED. BUILD STARTED brick-by-brick 2026-06-16 (observe-first, RESTART-REQ):**
- **BRICK 1 (§6/§10.1 — the mouth) DONE:** `core/curator.py` `render_character_voice(selected_content,
  selection_reason, commitments_to_preserve, meta)` — the integrator MOUTH, STRUCTURALLY blind to alternatives
  (no possible_content param), only re-voices + modulates delivery by scalar meta (uncertainty/tension_magnitude),
  fail-open (returns content unchanged). + `template_render` (deterministic stand-in) + `voice_preserved` proxy +
  `shadow_voice` harness (the §6 deterministic-template acceptance test, observe-only → data/voice_contract_shadow.jsonl)
  + `voice_contract_stats`. Wired observe-first in orchestrator (~line 905, fire-and-forget on executive.synthesis
  as selected_content). du_pulse `voice contract` gauge. In-vitro PASS (scripts/brick1_voice_contract_invitro.py:
  structural boundary, re-word sim 0.889 preserved vs re-think sim 0.071 flagged, fail-open). The LEGACY
  shadow_curate (which SYNTHESISES = synthesis-in-the-mouth, the homunculus risk) is now superseded by the mouth.
  Promotion to LIVE output = evidence-gated (needs the acceptance-test pairs from a restart).
- **BRICK 2 (§5 — the synthesis discipline) PARTIAL:** added the **Non-Averaging Contrastive Constraint** to T4's
  Stage-4 synthesis prompt (subconscious_node `_t4_deliberate` s_sys) — if a change reconciles two OPPOSING pulls,
  find the SUPERORDINATE third (both true in one breath), never split-the-difference / hold-side-by-side; if
  irreconcilable, name the held tension. Strengthens the EXISTING live T4 (safe, additive). **DEFERRED (evidence-
  gated):** the live Emissary-standing-contradiction→T4 wiring — per emissary_tension.py's OWN design it waits on
  the keystone reaching gate-readiness + the Master gate proving out live (both need a restart's evidence).
  note_recurrence IS already wired (left_lane.py:124) so the keystone chronic mass IS accumulating observe-only.
  Also deferred: the ≥0.50-distance-from-input-average commit-gate (only fires once the 2-pole opposition reaches T4).
- **BRICK 3 (§10.3 — the slow-store goalkeeper) DONE:** `core/identity_vault.py` — atomic write (temp+os.replace,
  no torn identity store) + RLock (no lost updates) + a chronological version LEDGER (data/identity/vault_log.jsonl,
  never deleted). `read/write/commit(mutator)/current/status`. Produces a BYTE-IDENTICAL axiom.json to the legacy
  json.dump (verified). T4's `_write_axiom` now commits THROUGH the vault (reason="T4 self-authoring") with a
  direct-write FALLBACK if the vault fails (belt+suspenders on the identity store). du_pulse `identity vault` gauge.
  In-vitro PASS against TEMP paths (scripts/brick3_identity_vault_invitro.py — real axiom.json never touched):
  byte-identical, atomic (no .tmp left), ledger, commit read-modify-write rev3→4. This is the "integration owns the
  slow store" mechanism; the WRITE goalkeeper is done — re-pointing every node's READ through the vault is a later,
  higher-risk step (deferred).
- **NEXT — Brick 4** (re-aim T4 to author from balanced cross-node evidence, not just Master self-talk), **Brick 5**
  (explicit workspace + sparse router + the salience currency §15), **Brick 6** (tiny-node migration). Whole stack
  RESTART-REQ + observe-first; nothing promoted to live behaviour yet. Builds on
[[project-nascence-critic-contradiction]] + [[project-nascence-curiosity-organ]] + lane_architecture_FULL.md.
