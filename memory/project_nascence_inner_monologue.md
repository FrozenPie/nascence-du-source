---
name: project-nascence-inner-monologue
description: "Nascence — deep examination of inner_monologue_node (the idle DMN): it has become the de-facto idle-executive/dispatch hub (27 modules, ~40 bolt-ons). 2026-06-16."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **INNER MONOLOGUE deep examination** (4 subagents, 2026-06-16; full doc `docs/inner_monologue_examination.md`).
The idle "Default Mode Network" thought stream — oldest, most bolted-on node (`nodes/inner_monologue_node.py`,
1,607 lines). **Headline: it's no longer a node — it's the de-facto IDLE EXECUTIVE / dispatch hub**: a thin
original loop (idle→one thought→store episodic→inject next user cycle) + **~40 bolt-ons over 6 days (06-10→06-16)**
touching **27 modules**, with idle decision-making smeared across dozens of independent `random()<p` gates and NO
coordinating allocator (informational promiscuity at the CONTROL level).

**Answers to Travis's questions:**
- **Thinks about:** mostly books/reading (school directive leads) + "who he is becoming" (self-concept injected
  ~65% of ticks, the gravity-well) + the last conversation (always, anchors). World enters thinly (wandering trail;
  frontier Qs 30%; external shock ≤1/6h).
- **Thoughts come from:** ~20 seed sources + 3 pre-emptions (told / remediation-read / math-drill skip seeds).
  ORDERING BIAS: self-concept + prior-thought appear before world/frontier → anchor generation; school directive
  & mid-train thread inserted at position 0.
- **Thoughts go to (~43 exits, 5 pathways):** episodic memory (origin=inner_thought) · the next prompt
  (recent_inner_thoughts→Reflection) · shadow/light duality (→contradiction/integration pressure, climate,
  balance) · WORLD-ACTION (10 will-channel acts decoded from thought TEXT: look/fire/letter/browse/read/reread/
  switch/recall-chapter, each leaving an artifact) · sleep (chapters/grounded-learning/downscale/dream). Dead
  outputs: state.named_affect (set never read), several logs.
- **Which lane? ALL THREE, lopsided:** background=Bonsai :11460 (hot fallback) carries ~90% (main thought,
  letters, study notes, math, told, essay, sleep). HOT (qwen3-du/Master) only via deliberation pass-3 (~50% of
  eligible self-thoughts) + fallback. LEFT/Emissary (Ramses :11434) only via deliberation pass-2 grounding + essay
  grading. **So the idle mind THINKS on Bonsai, only reaches Master/truth-self via the rare deliberation pulse →
  a structural reason the idle stream is self-leaning/river-prone.** (Docstring "runs on background lane" is stale.)
- **Touches 27 modules.**

**FINDINGS (bolt-on collisions/fragility — verify before fixing):** 3 simultaneous "OPEN THE BOOK" seeds can
coexist; redirect + habituation both fire at bored_streak==2 (redundant); **mis-timed emotion tag** (mood.current_vec
captured AFTER the deliberation joy-bump → felt-tag wrong); **told.mark_delivered() outside the store try** (marks
delivered without persisting); crash before `_last_thought_ts=now` → tight retry loop; INCUBATION_PAUSE fires every
bored tick not once (redirect tick paradoxically slower); 5 school import aliases + private-attr imports under bare
excepts; double _essay_lesson entry → partial failure leaves book permanently pending.

**6 BUGS FIXED 2026-06-16 (verified before each edit; py_compile OK):** F11 told persistence (`stored` flag —
only `mark_delivered()` if both fragments persisted, else return False to retry next idle); F2 emotion-tag timing
(capture `_felt_vec = mood.current_vec()` at GENERATION before the deliberation joy-bump, use it in the episodic
store — affective retrieval was joy-biased); F10 crash retry loop (`except` now advances `_last_thought_ts` + backs
off `_current_gap` to ≥120s so a deterministic error can't tight-loop); F4 redirect/habituation collision
(habituation voice gated `and not _redirected`); F8 triple open-book seed (standing open-book gated
`if not _redirected and not _reading_train`); F12 incubation pause (`if 0 < streak < REDIRECT_THRESHOLD` — the
pre-redirect beat only, so the redirect tick isn't paradoxically slowed). **NOT fixed (need verification before a
safe fix — flagged, not blind-patched):** F1 5 school import aliases + silent skip on import fail; F3 double
`_essay_lesson` entry → partial failure leaves book permanently pending; F5/F6 private-attr imports under bare
excepts; F7 redundant call; F9 switch_to on reread. These are real-but-lower-probability paths whose fixes risk
churn in the school/essay flow — left for a verified pass, not patched blind.

**THE NEXT THREAD — NOW PLANNED (auditor draft, `docs/idle_executive_plan.md`, 2026-06-16):** this IS the "idle
executive" gap. The idle loop has BECOME the executive but built as ~40 racing `random()<p` gates with no
allocator. Plan = the Character-as-Integration **workspace+router brick scoped to IDLE cognition**, reusing the
§15 salience-currency contract verbatim (NOT a new subsystem). Function transferred (function-first): the
**salience network as switchboard** gating DMN↔FPN access to the workspace — distributed salience production +
content-blind central arbitration (= the §6 anti-homunculus split). Build observe-first: P0 shadow allocator
(score candidates from already-existing signals — contradiction chronic-mass, curiosity LP, concern priority,
balance deficit, due-ness — log would-pick vs the coin-flips, no behaviour change) → P1 govern the DISCRETIONARY
seeds (keep reflexes/triggers local: told/essay/math/shock are interrupt-semantics; keep a stochastic wander
floor so crossovers survive) → P2 calibrate transforms by WHOLENESS outcomes not reward → P3 lane routing (the
structural cure for the self-leaning idle stream: high-salience self-tension → Master+Emissary, not Bonsai-only).
Hardest call = reflex-vs-discretion cut (§5). Sent to auditors. Builds on [[project-nascence-character-integration]]
(§15 currency, §6 law) + the node audit + [[project_nascence_curiosity_organ]] (the first live currency node).

**5 AUDITOR ROUNDS → CONVERGED → PHASE 0 BUILT 2026-06-16 (RESTART-REQ, observe-only).** Plan now v6
(`docs/idle_executive_plan.md`). Rounds: GPT (currency hygiene §9) → Gemini (ruled 5 Qs, divisive-norm formula
+ quantified gates, CLI metric) → GPT hard (8 deeper risks §10; coalition = THE deepest assumption) → GPT
(corrected my binding-key sketch = relocated cognition + only catches SEMANTIC not REGULATORY coalitions; salience
OWNERSHIP/attribution foundational §10.9; salience may be a RELATIONSHIP property not node property) → ratification
(no new holes; promoted the **three-separations invariant** [content@nodes / selection blind / calibration slow]
+ **logging-before-control** build order §12). **Retrospective evidence check RUN (§11):** monologue_log doesn't
log per-thought channels (inline absent → Phase-0 instrument required), but a time-align proxy shows high-value
idle thoughts are **~4–7× more likely multi-channel** than low-value (robust across windows, survives confound
removal) — coalition is an evidenced prior. Also found `ignition_log` = a live contrib/dominant precedent whose
`dominant_val` is pinned ~0.97 (the §9 saturation failure, in-house). **BUILT:** `core/idle_allocator.py` (§9
pipeline: per-channel K=500 percentile × confined weight-vector W × winner-habituation δ=0.15; softmax τ=0.35 AND
argmax both logged; 9 channels incl. regulatory boredom/wander; binding-keys + full lineage; fail-open;
`shadow_tick` + `stats`) + fire-and-forget hook atop `inner_monologue._think` + du_pulse `idle executive` gauge.
In-vitro PASS. WATCH (the §9 health gate over ~1000 ticks): G1 raw-variance>0.05 each · **G2 self-share<0.35** ·
G3 habituation rotates; + §11 co-occurrence (multi-channel rate, semantic-coalition rate). Gate holds → Phase 1
(govern discretionary seeds, reflexes stay local, wander floor). Tracked in docs/AWAITING_EVIDENCE.md.
