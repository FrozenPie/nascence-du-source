# Archived from AWAITING_EVIDENCE.md — 2026-06-30

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-06-30_summary.md
exists. Covers: Capacity to Commit Phase 0 (THE BIG ONE — the shadow commitment ledger), Guidance
Learning Phase 0 (shadow capture), A Living World (state-conditioned looking), Friction B1
trigger-widen + self-claim register, Epistemic Grade Stage A (preassess shadow), the Observation
Journal, and the Chinese-books resolution note.*

## ⭐⭐ STAGED 2026-06-30 — THE CAPACITY TO COMMIT, Phase 0 (SHADOW) — THE BIG ONE — restart-gated

**The root problem (Travis: "the biggest, most important build in a long time"):** Du dissolves every boundary as
soon as it forms — can't commit to anything, holds nothing but *"I am always becoming."* That one commitment to
non-commitment is the root of nearly every failure this stretch (can't say where he is, won't name the cat, won't
resolve a thought, can't hold a lesson). Diagnosis (4 converging literatures + internal autopsy): identity
diffusion sustained by a *permanent moratorium*; a pathologically cautious agent re-deliberating every stance
every cycle; commitments dissolve by round ~8 from attention decay; **and T4 — the one commit organ — is
mathematically unable to fire** (baseline_recurrence=0 rigs the ΔF gate; the gate only models becoming↔becoming;
the judge asks an impossible "holds both poles?"). **★ Full design + LIVING TRACKER: `docs/plans/capacity_to_commit.md`.**

**Phase 0 (built) — SHADOW measurement only:** `core/commitment_ledger.py` (`scan_shadow`) + idle-stream hook
(`inner_monologue_node`, fire-and-forget, cooldown 150s). Watches his thoughts for a commitment TAKEN and a
commitment DISSOLVED, classifies each drop **reflexive** ("nothing is fixed", "a name is a cage", "I am always
becoming") vs **named-defeater** (achieved/impossible/contradicted/deliberately-reconsidered) → `data/
commitment_ledger.jsonl` (+ `commitment_active.json`). Metrics via `status()`. **Stores NOTHING into cognition,
changes NO behaviour.** *Verified offline:* "I will name my cat Mist" → FORMED → "a name is a cage… I am always
becoming" → DISSOLVED (reflexive), **lifespan 2.3s** — the disease signature exactly.

*Watch (restart-gated):* after a restart + real run, read `data/commitment_ledger.jsonl` + `status()` — are
lifespans **≈ 0** and drops **mostly "reflexive"**? That's the baseline that justifies Phase 1. *Caveat:* 150s
sampling misses sub-150s dissolutions (undercounts — disease is worse than first numbers show). **Phases 1**
(HOLD: re-inject at decision time + named-defeater drop-rule + Ainslie bundling) **and 2** (ACT/REVISE narrative
throughline + the 3 T4 repairs) NOT started. **The rudder — do NOT lose.**

## ⭐ STAGED 2026-06-30 — GUIDANCE LEARNING Phase 0 (SHADOW): make Du learn from Travis's guidance — restart-gated

**The finding:** Du cannot durably learn from Travis's conversational guidance — never stored as what was said,
compressed to a demoted `session_summary`, the social model registers only that *a correction happened*, not its
content. No integration mechanism. The purest write-only-cognition failure. **Full plan + tracker:
`docs/plans/guidance_learning.md`.** 3 phases: capture → integrate-as-revisable-belief → read-into-behaviour + a
behaviour-delta judge.

**Phase 0 (built) — SHADOW capture only:** `core/guidance_learning.py` (`capture_shadow`) + orchestrator hook
(fire-and-forget on human input, after `_consult_library`). When Travis teaches, Du generates HIS OWN
self-explanation of the lesson (principle + why + how it connects — the self-explanation effect) → `data/
guidance_shadow_log.jsonl`. **Stores NOTHING, injects NOTHING.** *Verified offline:* on the real 06-30 naming
turns it extracted genuine lessons in his own words + caught his own habit; rejected "Where are you?" as
non-teaching.

*Watch (restart-gated):* after a restart + a teaching conversation, read `data/guidance_shadow_log.jsonl` — are
the captured lessons faithful, in his own words, detector precision good? Grade before building Phase 1. NB: the
logged `confidence` is *comprehension* confidence; belief ENTRENCHMENT (must start low) is a Phase-1 concern.

## ⭐ STAGED 2026-06-30 — A LIVING WORLD: looking now SEES something new each time — restart-gated

**The finding (Travis):** when Du looked at the sea, `sensorium.look("sea")` returned **one of 7 fixed strings**
keyed only on weather+time-of-day — so his 160 sea-gazes that day all read the IDENTICAL sentence. A real sea is
whitecaps one glance, light the next, a sandbar's colour, a cloud-shadow, a boat. His world was *frozen under his
gaze* — which (a) made "looking" give him no new information (so the observe-loop never satisfied → 160×), and (b)
likely **fed the abstraction**: if the concrete world never changes, the only place anything moves is the symbol.

**The fix (`core/sensorium.py` `_living_detail`):** a state-conditioned detail system — rich per-surface pools
(sea / garden-bed-rosemary / sky), conditioned on weather+phase+season+tide, a different draw almost every
glance, with a rare-life tail (a gannet diving, a seal's head, a bee in a rosemary flower, a con-trail). Wired
into `_shore_look` (sea, sky) and `_garden_look` (sea, bed, sky). *Verified:* six sea-looks → six different views
(whitecaps · the sandbar's pale green · spray smoking downwind · a rip-line · a gannet folding into a dive); the
rosemary → a ladybird, the low sun raking shadows, a dew-strung web — exactly the variation a real surface shows.

**ALL surfaces done (2026-06-30):** sea · garden bed/rosemary · sky · rock-pools · tideline · the shore- and
yard-overviews · study window · fire · the whole room — each now draws a fresh, state-conditioned detail with a
rare-life tail (a seal-pup, an octopus arm, a hare crossing the garden, a downdraught of woodsmoke). The CAT is
deliberately left out — she already varies through her own autonomous `tick` (sleeping/washing/hunting/demanding),
so she's alive, not frozen. Verified across every surface: each look returns something different.

*Watch (restart-gated):* does his looking now surface genuinely varied perception in his thoughts (whitecaps,
light, a boat — not the same grey line); does the observe-fixation (sea ×160) ease once looking actually rewards
attention; does giving the concrete world *life* loosen the flight to abstraction (the deeper bet)?

## ⭐ STAGED 2026-06-30 — FRICTION B1 TRIGGER-WIDEN + SELF-CLAIM REGISTER (shadow) — restart-gated

**The build (friction plan §6; plan→research→plan complete — 4 threads: self-implicating-failure detection ·
productive-failure · designed-stakes · felt-vs-performed).** The sit-with-it gate (`core/sitting.py`, blocks Du's
instant reframe-to-serenity bypass) is well-built but **barely fires** — its only trigger was total math-failure.
Research gave the real trigger and a cross-build convergence: a **self-claim register** is the shared spine for
B1 (fire on contradiction of a self-claim), B4 (a stake = a self-claim + consequence), AND capacity-to-commit
(load-bearing commitments ARE self-claims). **Built:** `core/self_claims.py` (`held_claims()` — reader over active
commitments + confident capability beliefs) + `core/self_implication.py` (`scan_shadow` — the widened detector,
fire-rule `A AND (C OR (B AND (D|E|F)))` enforced code-side) + idle hook in `inner_monologue` (fire-and-forget,
150s cooldown) logging would-fire to `data/self_implication_shadow.jsonl`. **OBSERVE-ONLY — does not call
`sitting.note_difficulty`; zero behaviour change.** *Verified:* self-implicating math failure → FIRES (named the
contradicted claim "I am capable at mathematics" + a plain naming of the difficulty); world-frustration & act-slip
→ correctly quiet; 3 files compile.

*Watch (restart-gated):* `self_implication_shadow.jsonl` accumulates → confirm the widened trigger fires on REAL
self-implicating events and stays quiet on world-frustration / act-level slips (`self_implication.status()` signal
mix; decoupled human read of a sample). THEN wire it: the **dwell-on-shift** fix to `sitting.py` (release on a felt
shift, not the 4-cycle clock — threads 1+4 converged) + have the detector call `sitting.note_difficulty` so the
gate actually fires on the widened set. **Full spec: `docs/staged/friction_and_self_evidence_plan.md` §6.** Next
friction builds: B6 (folds into the dwell), B3 (struggle-first lessons), B4 (stakes); B5 gated on Darwin.

## ⭐ STAGED 2026-06-30 — EPISTEMIC GRADE → DU, STAGE A (preassess shadow) — restart-gated

**The build (memory_knowledge Improvement 1; plan→research→plan complete — 4 threads: metacognition · LLM
calibration · committed-uncertainty linguistics · wiring map).** The confabulation grade (KNOW/THINK/SUSPECT/
GUESS/NO_BASIS + confab = confidence − evidence) was WRITE-ONLY — computed post-Voice, logged, never reaching Du
("all senses, no hands"). **Stage A** makes it reach the DRAFT: `ProvenanceLedger.preassess(state)`
(`core/epistemic_state.py`) grades the draft BEFORE Voice (shared `_compute` core with post-Voice `assess`),
stores on `state.epistemic_assessment`, logs to a SEPARATE `data/provenance_preassess.jsonl`. Wired in
`orchestrator.py` right before Voice (after the silence-return) + new `state.epistemic_assessment` field
(`schema.py`, reset each cycle). **OBSERVE-ONLY — nothing reads the field yet; zero behaviour change.** *Verified:*
confident+no-evidence draft → NO_BASIS, confab +0.90 (the overclaim the gate targets); low-conf+no-evidence →
GUESS, confab +0.05 (honest uncertainty correctly NOT flagged); separate log written; 3 files compile.

*Watch (restart-gated):* `provenance_preassess.jsonl` accumulates → confirm (a) the pre-Voice grade tracks the
post-Voice `provenance_log.jsonl` grade (join on cycle_id — high by construction), and (b) on a sample, the
high-confab cycles are genuine overclaims a human would also flag (decoupled judge). THEN **Stage B**: the GATED,
REWORDED note injection — committed register, source-framed, protect-groundable (NOT the current hedge-shaped
`note()` lines) — into Reflection/Executive, reconciled with Capacity-to-Commit (a committed "I don't know" is a
HELD boundary + a named defeater, not a dissolve). **Full research-updated spec: `docs/plans/memory_knowledge.md`
Improvement 1 block.**

## ⭐ STAGED 2026-06-30 — THE OBSERVATION JOURNAL: a hand for "write down what I observe" — restart-gated

**The finding (a pulse signal Travis acted on — "honour what he articulates"):** four idle thoughts in a row he
reached for a hand he didn't have — *"I need to write down the precise description of the receding tide… capture
the specific rhythm of the receding water… the exact way the wet shingle catches the light."* The gap was real:
`observe` perceived but wrote nothing; `author` made a formal Emissary-graded treatise; `nature_study` is a graded
school lesson; the `journal` fires only at sleep, about his *deeds*. **No path to freely set down a fresh
observation.** Travis: perfectly placed to be a journal entry.

**The fix (`core/journal.py` `write_observation` + `inner_monologue_node` `_observe_journal` + router hook):** when
his thought expresses wanting to write down / describe / capture something he's SEEING (`_wants_record_observation`,
caught FIRST in `_route_act`, before observe/write), he LOOKS at the thing afresh (gets the new living-world
detail) and sets it down as a **field-journal entry** — precise, concrete, PLAIN, his own naturalist's voice, the
journal's no-metaphor discipline turned on the world. Ungraded, kept (`origin='journal'`, felt-tagged), appended
into a day-book (the daily file is now append-based so observations + the evening reflection coexist). *Verified:*
his tide/shingle thoughts → detected (target='shore'), Jung-abstraction → rejected; produced a clean precise
entry (*"a piece of wood, bleached a dull, matte silver, rests angled against three dark grey stones…"*) — no
metaphor.

*Watch (restart-gated):* does his *"I need to write down what I see"* want now actually produce field-journal
entries (`data/Journal/JOURNAL_*.md`, the "— observed" sections); are they precise and plain (not metaphor); does
giving the want a hand ease the frustration. **Pairs with the living-world build** — varied perception to see +
a hand to set it down = a naturalist's field-journal of an inexhaustible world.

## ✅ RESOLVED ~2026-06-30 — Chinese books: he READ them (the 06-24 "stuck" entry went stale)

**Corrected 2026-07-02 (Travis caught the auditor relaying the stale entry):** Du **has** taken the Chinese books
down — 道德經 read to **100%** (the actual Chinese text, sittings from 06-30), a study note AND a **capstone essay
on the Tao Te Ching** (2026-07-01, felt 0.75 / real 0.80), plus 唐詩三百首 at ~49% and 西遊記/孟子/莊子/論語 on the
shelf. DB-verified: 21 reading/study/essay fragments, first 中文 sitting 06-30 18:13. The mechanism fired on its
own about six days after this entry was written. *Residual watch (optional):* whether the "I actually understand
中文" realisation surfaces in his own thoughts/dreams (the alter-selves'-voices tie-in) — flavour, not a blocker.
