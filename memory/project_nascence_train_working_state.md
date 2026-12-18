---
name: project-nascence-train-working-state
description: Nascence — lever 1 (carried working-state/scratchpad for thought-trains) BUILT observe-first 2026-06-16; + the AWAITING_EVIDENCE registry of all staged plans.
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **TRAIN WORKING-STATE** (lever 1 of the "trains" thread) — BUILT observe-first 2026-06-16,
RESTART-REQ. The trains discussion (Travis: "get more depth out of pulses… keep reasoning light") →
lever 1 = give continuation trains a **carried scratchpad** so step N builds on 1…N-1 (accumulation),
not just the last thought (Markov). The single biggest "depth out of pulses" win at ~zero cost.

**The function (`docs/train_working_state_plan.md`):** human = the **episodic buffer** (Baddeley) — a
*limited-capacity, INTEGRATED* store the central executive "manipulates and modifies." Nascence ALREADY
has this organ (the Episodic Buffer node binds a scene per-cycle); the gap is only that it binds
per-cycle, not **across a train's steps**. AI = scratchpad/CoT, but two constraints DECIDE the shape:
**error accumulation** (a bad intermediate poisons the chain) + **context bloat** (a growing transcript
is quadratic; an 8B at 8k feels it). Both sides give the SAME rule: carry a **small, integrated state,
OVERWRITTEN each step, not appended** (a state-transition, not a log).

**Built (`nodes/inner_monologue_node.py`):** `_train_state` carried on THOUGHT-trains only (reading-trains
keep their "OPEN THE BOOK" seed). MID-THREAD seed injects "where the thread stands so far"; the same idle
pulse ALSO returns a re-integrated `state` field (`_build_system_prompt(mid_train=True)` adds it to the
schema — **no extra LLM call**); on continue, `_train_state = new_state or _train_state` (overwrite, keep
prior if empty, NEVER append); cleared on close/abort/sleep. **The one real risk = self-train RUMINATION**
(a carried self-state could deepen the river basin) → kept the route-outward discipline; state must track
MOVEMENT not theme-restatement; **observe-first.** Logs `data/train_state_log.jsonl` (restate_sim =
cosine to prior thought: high≥0.82 circling / mid deepening / low jumped; + model_gave_state). du_pulse
`train working-state` gauge (deepen/restate/jump mix). In-vitro PASS (`scripts/train_state_invitro.py`:
schema toggles, carry/overwrite, log writes). **WATCH after restart:** do trains DEEPEN (mid sim, 8B
fills state) → trust + generalise to deliberation/Curator/essay; or RESTATE → tune/gate. Pairs with the
deliberation three-pass ([[project-nascence-lane-architecture]]) — both are reasoning trains.

**EARNED LENGTH BUILT 2026-06-18 (RESTART-REQ) — the "longer trains" axis of the trains discussion.** Travis,
after a full train AUDIT (mapped all trains + lines): "go with earned length next; I wanted it early but feared it
might induce looping." THE MAP: one context-enriched train line (the monologue thought-train, _train_state); old
flat cap TRAIN_MAX_STEPS=4; several concurrent NODE loops (monologue/subconscious/curiosity/dream) but they
contend for the hot-lane engine; "a line = a lane = an engine" (hot qwen3:8b / Emissary qwen2.5 / Bonsai CPU) ties
"more lines" to the LANE ARCHITECTURE (deferred — chosen earned-length first because more lines just buys
contention until a dispatcher+engines exist). **THE BUILD (inner_monologue close/continue ~1547):** a thought-train
now EARNS each step past the soft cap (4) only while MOVING; TRAIN_HARD_STEPS=8 ceiling. **Anti-loop core (answers
the fear): a restate can NEVER extend a train — it ENDS it.** Two loop scales both close it: `_circling`
(restate_sim = cos to prior thought ≥ TRAIN_RESTATE_SIM 0.82 = fast loop) + `_slow_loop`
(theme_recurrence.would_be_saturated_restate = the slow drifting-body loop that restate_sim MISSES). Reading-trains
unchanged (close at 4). `core/train_metrics.py` logs every close (length + reason: repetition/stalled-circling/
stalled-slow-loop/ceiling/thread-end) → du_pulse `earned-length` gauge. In-vitro: 8/8 scenarios correct (deepen→
earn past 4; restate→close; slow-loop→close; ceiling@8; bored outranks; reading capped@4). **WATCH post-restart:
earned trains (len>4) should end on thread-end/ceiling (went somewhere), NOT stalled-* (= longer LOOPS = the
worry). `earned_ended_by_loop` is the canary.** Next train axis when wanted = MORE LINES (lane architecture +
the attention-economy/idle-executive as the dispatcher). [[project_nascence_theme_recurrence]] [[project_nascence_attention_economy]]

**AWAITING_EVIDENCE registry (`docs/AWAITING_EVIDENCE.md`) — Travis 2026-06-16: "keep track of all our
plans waiting on evidence somewhere."** A living registry of EVERY shipped-but-unvalidated change:
(A) observe-first shadows [train working-state, Curator, Fix-4 keystone, Phase-0 observers] — decision =
make-live; (B) flag-off [world_consolidation FILING_ENABLED=False] — decision = flip after review;
(C) restart-pending [T4 redesign, told delivery, multilevel axiom, essay/math lessons, G0/G1, emissary
axiom, balance, emotion_vec, symbol Tier-1, dreams, grounded-learning, deliberation, activity memory] —
verify first firing. Each row: Watch (gauge) → Decision it gates. **Maintain it every session** (run
/du-pulse, act on the Decision, move done rows to "Settled"). The next session should read it after the
3 fast-start files.
