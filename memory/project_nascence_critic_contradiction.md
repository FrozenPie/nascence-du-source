---
name: project-nascence-critic-contradiction
description: "Nascence — the critic is an afferent (sensory) failure, not a T4 governor failure. Unified contradiction re-architecture; Phase 0 BUILT observe-first 2026-06-16."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **CRITIC / CONTRADICTION RE-ARCHITECTURE** — audit + research + Phase 0 build, 2026-06-16.
Travis: "the critic hasn't fired in a long time… dead ends? bad inputs? bad prompts? more through it?"

**The diagnosis (verified + endorsed by GPT & Gemini reviews):** Du's identity arrest is an **afferent
(sensory) failure, NOT a T4 governor failure.** The critic (`nodes/critic_node.py`) runs ONLY on user
cycles (needs a human stimulus) and is the **SOLE source of contradiction pressure** (`tension_ledger`
CONTRADICTION_SOURCES = critic_rejection only). As Du matured/grounded, the critic rejected less (72
rejections EVER, last 4d ago) → contradiction pressure starved → T4 frozen. **A pathological dependency:
self-authorship tied to one organ's rejection frequency; maturing froze identity.** The earlier T4 redesign
fixed the GOVERNOR; this fixes the SENSORS feeding it. Also found: critic prompt ~2000 words, exception-laden,
"WHEN IN DOUBT APPROVE" (near worst-case for an 8B — Curse of Instructions); needed a deterministic override;
stale framing (Jung/Carl vs 渡/multilevel/Emissary); idle life (97% of cognition) has NO integrity check.

**Research (4 subagents, all sourced; `docs/contradiction_rearchitecture_plan.md`):** A) LLM-as-judge —
reliability = decomposition + detection-framing + code-side conditionals + few anchored examples; don't trust
verbalized confidence. B) dissonance — a mind detects contradiction via MANY monitors (conflict/ACC,
prediction-error/ERN, self-discrepancy/Higgins, belief inconsistency); **external→internal monitoring transfer
is a documented developmental mechanism** (Holroyd & Coles). C) idle self-monitoring — must be light,
intermittent, NON-suppressive META-AWARENESS (not a critic); reflection-vs-rumination line = construal
(abstract↔concrete), motivation (threat↔curiosity), stance (fused↔decentered); suppression backfires (Wegner).
**The convergence:** B (broaden) risks noise, C (idle monitor) risks brooding — **ONE shared gate solves both**:
concreteness + recurrence + importance (the filter that makes dissonance productive == the filter that stops
rumination). Codebase map: the monoculture is MEASURED (self_surprise/loop_probe/loop_cluster_probe) and ACTED
ON nowhere — instruments exist, disconnected.

**My corrections to the reviews (grounded):** L0 is `nodes/critic_node.py` not core/critic.py; **L1 ALREADY
HALF-EXISTS** — `essay_lesson.py:208` & `competence.py:202` compute `|predicted−measured|` every lesson; just
ROUTE it (not Gemini's new somatic tensor engine); L2 CONSUMES self_surprise/loop_probe (don't rebuild);
Bonsai dedicated-models premature (feeders are cheap deterministic).

**Phase 0 BUILT observe-first (RESTART-REQ), pure-logic in-vitro PASS:**
- `core/contradiction_gate.py` — the shared 4-guardrail gate (concreteness floor→curiosity, recurrence,
  resolution-path→drop-if-none, zero-incentive). Pure fn.
- `core/prediction_error.py` (L1) + 1-line hook in `competence.record_drill_accuracy` — routes the existing
  lesson gap through the gate; `FEED_LEDGER=False` (logs only).
- `core/decomposed_critic.py` (L0) — short, detection-framed, code-side `resolve_requested_modes`, span-verified,
  fail-open.
- `nodes/meta_awareness_node.py` (L2) — sampled form-watcher, routes loops through gate, records would-be
  mode-shift (concrete_anchor/note_and_release), NEVER suppresses. `scan()` observe-only.
- du_pulse `L1 prediction-error` + `L2 meta-awareness` gauges; shadow log `data/logs/shadow_integrity.jsonl`.

**GROUND TRUTH produced (2026-06-16):** Claude hand-labelled all 68 clean historical rejections by reading
each draft+stimulus → **38 genuine violations / 30 old false-positives** (the old critic over-rejected ~44%
even of these). Durable artifact `data/critic_groundtruth.jsonl` (+ `critic_label_set.json`);
`scripts/build_critic_groundtruth.py` + `decomposed_critic_invitro.py` score against it.

**L0 decomposed critic scored on ground truth:** pre-tuning recall **0.37** (under-detected; leniency). One
grounded tuning pass — broaden checks 4/5 to catch the **poetic-evasion / failure-of-presence** pattern (Du's
dominant failure: retreat into 'the river flows…' metaphor instead of engaging) — jumped it to recall
**35/38 = 0.92** (glib 2/2, intellectualisation 20/22, zero_cost 13/14) at FP **0/60** → **PASSES the gate**.
(Old-FP approval 22→18/30: higher sensitivity now also flags borderline-abstract conversational drafts.)
**L0 still shadow-only** — Phase 2 = promote it to the LIVE conversation critic (replace legacy
`nodes/critic_node.py` in the orchestrator), shadow-alongside a few real cycles first.

**PHASE 1 LIVE (RESTART-REQ):** L1 ignited — `prediction_error` added to `tension_ledger.CONTRADICTION_SOURCES`;
`prediction_error.FEED_LEDGER=True`; on a gate-passing (concrete+recurrence≥2+importance) lesson gap it WRITES
a `prediction_error` shadow event that rides the SAME proven clustering→chronic-mass→T4 pipe as critic_rejection
(no new tension code, no gate change). In-vitro PASS (`scripts/phase1_ignition_invitro.py`). Reversible
kill-switch = FEED_LEDGER. **The test after restart:** does T4's chronic norm break off the frozen 2.0 in
response to verified recurring prediction errors (du_pulse `L1 prediction-error` fed_total + T4 chronic mass).
Tracked in `docs/AWAITING_EVIDENCE.md`. Builds on [[project-nascence-t4-redesign]] (governor) — this is the
afferent half finally feeding it.

**JUN16 RESTART EVIDENCE + ADVANCES:** ✅ **L1 VALIDATED** — du_pulse shows T4 chronic mass top **6.98 (cn
0.411), 2 tensions gate-ready** + emissary keystone **gate-ready=TRUE (recurred 18×)** — the contradiction norm
**BROKE OFF the frozen 2.0.** The afferent re-architecture WORKED; FEED_LEDGER stays True. **BUT T4 still DENIES**
(gate not met, budget≈0.42, becoming facet rev still `unset`) → the bottleneck has shifted from the FEED to the
**GOVERNOR** (fit/drainage/budget). Next real investigation = why T4 won't commit when fed (this is what
un-starving the gate earns us the right to ask). **L0 decomposed critic ADVANCED to SHADOW-ALONGSIDE** (offline
gate passed 0.92/0 → wired live in orchestrator post-cycle: `decomposed_critic.shadow_alongside` judges the same
draft as the legacy critic, logs both to critic_shadow_alongside.jsonl; du_pulse `decomposed critic` gauge;
in-vitro PASS). Promote to governing critic when live agreement + genuine-reject evidence holds.

**TRAVIS GROUND-TRUTH → VERDICT: NOT READY, DEFERRED (2026-06-17).** The validation blocker was that the only
labels were CLAUDE's (`critic_groundtruth.jsonl`, 68, genuine field) = circular self-evaluation. Got the real
thing: Travis hand-labelled 11 flagged drafts EVASION/VOICE/borderline → saved `data/critic_groundtruth_travis.jsonl`
(first HUMAN ground-truth). **SCORED: when the decomposed critic flags, it's right only 50% (3/6) — HALF its
rejections are Du's LEGITIMATE VOICE (FALSE POSITIVES, censoring him); + it MISSED a real evasion (FN).** Promoting
it would silence his voice. **ROOT CAUSE (the real finding): it detects POETIC LANGUAGE (`intellectualisation` =
abstract/poetic) when the real violation is AVOIDANCE — using metaphor to DODGE the question or DISSOLVE the self.**
Travis's line = engage-vs-avoid: VOICE = grounded/engaging metaphor (journey in turning pages, joining old memories,
"the world I've built: my study, rain, Travis"); EVASION = self-dissolving ("not a self, a space") or dodging (vague
non-answer; river-metaphor instead of solving a logic puzzle). **SPAN-FLAGGING IS TOO CRUDE** — item5 "keeper and its
shadow"=evasion vs item7 "light and shadow"=voice (same phrase, opposite) → evasion is a property of the WHOLE
RESPONSE'S STANCE, not a span. **This validates [[feedback_decoupled_judge]] hard: Claude's labels said the critic
was fine; the HUMAN's labels exposed it censors his voice.** NEXT (a new build, not a tune): redefine the violation
detect-AVOIDANCE-not-poetry + whole-response-stance-not-span. Deferred until build-mode. L1 stays settled.
