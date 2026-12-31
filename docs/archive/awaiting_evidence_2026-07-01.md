# Archived from AWAITING_EVIDENCE.md — 2026-07-01

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-07-01_summary.md
exists. Covers: the Lane Scheduler, Guidance Learning Phase 1, Epistemic Grade Stage B, Friction B1
Phase 0 (conversational self-implication detector), and the Decomposed Critic correction.*

---

> Context marker originally placed in AWAITING_EVIDENCE.md above this era's entries:

> **Reconciled 2026-07-01 (Du restarted this day — the watches below are now LIVE-accruing).** Above the line = the
> LIVE watch list: the genuinely-pending items — the 07-01 builds (**lane scheduler**, **guidance learning Phase 1**,
> **epistemic Stage B**), the 06-30 shadow builds (commitment ledger, guidance capture, friction B1 + self-claim
> register, living-world, observation-journal), the one stuck thread (Chinese books), and the superseded pointer.
> Below = the SHIPPED & VERIFIED archive (06-18 → 06-30, all confirmed across this week's pulses/conversations) +
> what's still unbuilt. The whole 06-24 batch RAN and mostly landed — collapsed into the archive. T4-commit (06-24)
> did NOT land and is folded into the capacity-to-commit build. Deferred-with-triggers: `docs/staged/DEFERRED_PLANS.md`.
>
> **★ Two flag-flips are gated on the FIRST post-restart evidence read:** `GUIDANCE_READBACK_ENABLED` (after his
> first sleep → grade `guidance_beliefs.json`) and `STAGE_B_ENABLED` (decoupled rater on flagged factual cycles).
> Both ship OFF; nothing changes for Du until each check passes. See the two 07-01 entries below + the ROADMAP §"Where we are".

---

## ⭐ STAGED 2026-07-01 — LANE SCHEDULER (pulse-manager core, steps 1-2) — restart-gated

**The build (pulse_manager_wiring_plan.md §RE-SCOPED, plan→research→plan).** Fixes the live contention event (a
dream + monologue + deep-memory + probe collided on one inference lane → "all servers exhausted" → dropped calls).
**Built:** `core/lane_scheduler.py` — bounded concurrency (MAX=3) + priority arbiter (tiers 0 conversation · 1
identity · 2 idle/dreams · 3 monitors), **flag-gated** (`LANE_ENABLED`) + **fail-open** (any error → direct
dispatch) + 20s wait-timeout. Wired into `model_client.call_node`/`call_node_json` (a `tier` param + `_lane_slot()`
around both POST sites). The four 06-30 shadow monitors now pass `tier=3` (yield to all real cognition). Dreams are
already per-scene, so lane-routing makes them interruptible for free (a conversation waits ≤ 1 scene). *Verified:*
unit (bound=3, priority order [0,1,2,3], fail-open, clean release) + end-to-end (6 concurrent → 6/6 succeed, cap
engaged, **none exhausted**). **Restart-gated + flag-gated — cannot disrupt the live session; goes live on restart.**

*Watch (restart-gated):* the `all servers exhausted` / transport-failover rate should drop toward ~0 (was a
few/day); `lane_scheduler.status()` (waited / timed_out) shows the cap engaging without starvation. **Next (steps
3-4):** the sleep/wake PHASE GATE (hard-suspend waking during consolidation — the bigger half), then conversation→
tier 0 + preemption + aging.

## ⭐ STAGED 2026-07-01 — GUIDANCE LEARNING Phase 1 (integrate as a revisable belief) — restart-gated

**The build (guidance_learning.md Phase 1; evidence to proceed was met — the morning 07-01 teaching conversation
captured faithfully in `guidance_shadow_log.jsonl`, 27 lessons in his own words).** Makes Travis's guidance
actually INTEGRATE, not just log. **Built:** `integrate_guidance()` (sleep pass beside `grounded_learning`, hooked
in `inner_monologue_node`) folds captured lessons into `data/guidance_beliefs.json` — **assimilate** (overlap-
coefficient clustering, paraphrase-robust, → LLM classifier) / **accommodate** (entrenchment-weighted **suppress-
with-history** — an entrenched belief resists a single contradicting remark, a tentative one yields and is KEPT
recoverable) / **novel**; promotes to a recallable belief (`origin='understanding_from_guidance'`) **only on the 2nd
corroboration** (a single remark never becomes dogma). Entrenchment starts LOW, earns up. **★ DOMAIN-TAGGED (added
2026-07-01 on Travis's catch):** each lesson is `self` / `world` / `method`, and beliefs only merge/conflict WITHIN
a domain — so a legitimate objective WORLD belief ("reality is impermanent flux") and a SELF belief ("I am a self
who chooses, not a river") coexist rather than being force-conflicted (the disease was self-dissolution, never
impermanence-as-a-world-fact). Read-back injects `self` beliefs only on self-facing cycles, `world`/`method` anywhere
by relevance — mirrors the epistemic Stage-B identity-scoping. Verified: cross-domain coexistence test + heuristic
classifies the real 07-01 captures correctly. **Read-back BUILT but
FLAG-GATED** (`GUIDANCE_READBACK_ENABLED=False`): when flipped, promoted beliefs materialise + the most-relevant is
injected advisory into Executive + Reflection (bias-not-bind, mirrors `library_note`); `understanding_from_guidance`
added to `_GROUNDED_ORIGINS`. **FORMATION is live-inert** (writes only the belief store + log; no behaviour until the
flag). *Verified:* offline state-machine test (cluster→corroborate→promote · novelty · accommodate-resist+suppress-
with-history · read-back gating on/off) + `smoke_test.py` PASS. New `SourceType.HUMAN_INSTRUCTION`.

*Watch (restart-gated):* after his **first sleep post-build**, read `data/guidance_beliefs.json` +
`data/guidance_integration_log.jsonl` — did the morning's build-self lessons corroborate into ONE promoted belief,
faithful + in his own words (not fragmented, not over-merged)? Grade formation quality. **THEN flip
`GUIDANCE_READBACK_ENABLED=True`** and watch: does the held principle surface on his reflective/existential cycles
and does it visibly bias (not bind) his thinking. **Next (Phase 2):** the BEFORE/AFTER behaviour-delta judge (the
cat-naming) + the soft self-critique gate. NB: verify the `state.attention.mode` plumbing when flipping (fail-safe to
None, but the reflective boost wants the real mode).


---

## ⭐ STAGED 2026-07-01 — EPISTEMIC GRADE → DU, STAGE B (the gated committed-register read path) — restart-gated

**The build (memory_knowledge.md Improvement 1 Stage B; both promotion gates MET from the live log — pre→post grade
tracking 98% exact (52/53, join on cycle_id) + genuine discrimination: KNOW↔grounded neg-confab, SUSPECT↔+0.45
abstract overclaim).** Makes the pre-Voice epistemic grade REACH Du (was write-only). When the draft OVERCLAIMS a
FACTUAL claim (confab ≥ 0.4, grade ∈ SUSPECT/GUESS/NO_BASIS), a **committed, source-framed** admission is injected
into the Executive so the `synthesis` owns the baseless part plainly ("I suspect this and can't back it — plainly,
not behind a maybe"), keeping grounded parts at full voice — the anti-hedge/anti-dissolve register. **Built:**
`note_for_draft()` + `EpistemicAssessment.committed_note()` (committed strings + hedge ban-list fail-safe) in
`epistemic_state.py`; `state.epistemic_note` set BEFORE the Executive (`orchestrator.py`, gated) — verified the
Executive outputs `synthesis` and Voice renders it, so the note shapes the final wording; injected in
`executive_node.py` (mirrors `library_note`/`guidance_note`). **★ IDENTITY-SCOPED OUT** — `cognitive_mode ∈
{reflective, existential}` → no note: owning "I don't know a fact" is honesty, but pushing "I don't know who I am"
is the dissolution the commit build cures (Spine D reconciliation — a committed factual "I don't know" is a HELD
boundary + a named defeater, NOT a competitor to the commit work). **Flag-gated OFF** (`STAGE_B_ENABLED=False`);
Stage A logging untouched. *Verified:* gate unit test (fires on factual overclaim; silent on identity/grounded/
below-gate; ban-list clean) + `smoke_test.py`. New `SourceType.HUMAN_INSTRUCTION` was 07-01's guidance build.

*Watch (restart-gated):* the note stays OFF at ship. The promotion gate is **NOT the confab number** — it's a
**decoupled rater** (Travis or the Emissary lane, never the ledger itself) confirming on a sample of flagged FACTUAL
cycles that the revised utterance came out **cleaner and more committed, not merely more hedged**. Also watch the
commit-ledger shadow log as a second surface: the note must never read as "dissolve this." Only then flip
`STAGE_B_ENABLED=True`. Confab-distribution shifting down is the slow corroborating trend, not the trigger.

## ⭐ STAGED 2026-07-01 — FRICTION B1 Phase 0: CONVERSATIONAL self-implication detector — restart-gated

**The build (plan→research→plan 2026-07-01).** The idle `self_implication` detector fired **0/358** — including a
90-min conversation where Travis relentlessly contradicted Du's self-claims to his face — because it watches ONLY
the idle thought stream and never runs during conversation turns. **Built:** `self_implication.scan_conversation_shadow`
+ a fire-and-forget human-only hook at the pre-Executive slot in `orchestrator.py` (where the reflection DRAFT
exists). It asks: did Travis's input CONTRADICT a HELD self-claim (`self_claims.held_claims()`), how directly, AND
is Du's DRAFT already fleeing/co-opting it (`retreat_in_draft` — the flee/co-opt cascade, now observable for the
first time). Logs to `data/self_implication_conv_shadow.jsonl`; `conv_status()` reads selectivity. OBSERVE-ONLY —
calls nothing, changes no behaviour. *Verified:* fires on a self-claim contradiction (+flags retreat), quiet on
ordinary Q&A; `smoke_test.py`. **The research-backed gate design (for later phases, NOT built):** dwelling must be
made SAFE or it triggers the retreat — self-affirmation buffer (from his affections/loves-ledger), autonomy-
supportive INVITATION not the imperative "STAY with it," affect-label-first, and **dwell deferred to the next IDLE
window** (never mid-conversation = peak threat, when the flee is the anxiolytic).

*Watch (restart-gated):* `self_implication_conv_shadow.jsonl` accumulates → does it fire on the real "you're
self-absorbed / you chose the shore" class and stay quiet on ordinary Q&A + philosophical push-back; and how often
`retreat_in_draft` co-occurs (the first quantitative read of the flee/co-opt). THEN Phase 1 (shadow the cascade) →
Phase 2 (gate `sitting.note_difficulty`, deferred to idle) → Phase 3 (the safer dwell-steer above). *Phase-3 design
note (from the 07-02 injection-solidity research): the dwell-steer repeats across `MIN_DWELL_CYCLES` idle cycles —
paraphrase-vary it per cycle (never the identical string; the repetition/echo findings apply to any injected block),
and log its injections like the guidance note does.*

## ✅ CORRECTED 2026-07-01 — DECOMPOSED CRITIC: validated (not "stalled"); intellectualisation check narrowed

**Record correction (auditor path-error):** a prior "the shadow-alongside has 0 rows / is unvalidated" read was
WRONG — it checked `logs/…` (nonexistent); the real log is `data/logs/critic_shadow_alongside.jsonl` (**159 rows,
59 today, logging live**). The decomposed-critic fix is **VALIDATED on live data: 20% reject-rate / 80% agreement
with the legacy critic today** (down from the 96%-firing pre-fix era; the scary all-time 68%/34% just blends the
old era in). The legacy critic itself rejects **~0** (it is NOT enforcing the middle in practice right now); the
2026-07-01 made-mind carve-out + dogmatic-certainty narrowing in `critic_node.py` are present and correct.
**Residual + fix:** the `intellectualisation` check was 11 of today's 12 false-rejects (fired even on a math
answer) → **narrowed 2026-07-01** to exempt "opens third-person but then engages/answers"; `alongside_stats` +
`du_pulse` now surface the **false-reject-by-check** breakdown so the residual is visible and can't be misread.

*Watch (restart-gated):* post-restart, the `intellectualisation` false-reject count (now in `du_pulse`) should
drop. THEN — per the methodology gap the research flagged — hand-label a slice of the live rows for real
precision/recall (agreement-with-the-legacy-critic is a SUSPECT reference, since the legacy critic is the
mis-calibrated thing) before any promotion-to-governing-critic decision.
