# Systems Check — full findings + verification plan (2026-06-22)

*Source: a 9-subagent parallel audit of the whole codebase (core/ + nodes/, ~110 files), hunting the project's
recurring failure modes — write-only cognitive systems, observe-only gates never graduated, engines built but
never called, schema mismatches, silent-failure try/excepts.*

**The headline:** every domain came back **healthier than the "half-shut gates everywhere" fear** — all 6
T-passes fire, the corpus callosum's 5 channels are live, the conversation pipeline + all 7 background loops
launch, dreams resolve 79%, reading/curiosity/frontier read back end-to-end, and the recent additions are wired.
The genuine catches are **concentrated**, listed below.

## How to use this doc — the verification pass

We go through each item `C#` and assign a **VERDICT** before any fix is written. For each, decide which it is:
- **✅ FIX NEEDED** — a real, current problem; the fix stands.
- **🕰️ STALE LOOSE END** — a leftover from a plan we canned / superseded; the right action may be *delete*, not *fix*.
- **⏳ WAITING ON EVIDENCE** — intentionally deferred; the gate is shut *on purpose* pending logs/restart proof. Leave it; confirm the re-entry trigger is recorded (DEFERRED_PLANS.md / AWAITING_EVIDENCE.md).
- **👍 WORKING AS INTENDED** — the audit flagged it but it's correct; close with a note.

Fill the `VERDICT:` line per item as we discuss. Do NOT implement until the verdict is set.

---

## 🔴 TIER 1 — Real bugs / dead read paths (candidate: FIX NEEDED)

### C1 — T4 probationary commit is ENABLED but mathematically STARVED (never fired once)
- **Where:** `core/provisional_identity.py` (`WEAK_POLE_DELTA_MIN = 0.20`, `passes_weak_filter`) + `nodes/subconscious_node.py:~1416` (`open_probation`).
- **What:** Live data — `open_probation` has executed **0 times**; `passes_weak_filter` passed **0 of 39** logged T4 synthesis attempts; `pole_delta` floor of 0.20 was never cleared (max observed 0.176); `provisional_identity.jsonl` does not exist. The entire 2026-06-22 probationary-commit redesign never runs. Directly defeats this session's keystone work (evidence bridge + gentle naming feed a commit gate shut by 0.024).
- **Proposed fix:** lower `WEAK_POLE_DELTA_MIN` to ~0.13, and/or compute `pole_delta` against the *pure* excluded-pole text not the long composed label.
- **Source:** Agent 2 (subconscious).
- **VERDICT:** ✅ **FIX NEEDED (current, real).** Verified live: floor `=0.20`; judge log 40 rows, pole_delta max **0.176** (never reached 0.20), `filter_pass` True count **0**; `provisional_identity.jsonl`/`provisional_axiom.json` do not exist → probation has opened **0 times**. The gate is unreachable; the keystone work depends on it. **KEY DECISION:** (a) lower `WEAK_POLE_DELTA_MIN`→~0.13 (quick, but keeps a foolable self-metric) vs (b) **graduate the decoupled Emissary judge (C9) as the admission gate** — the project's #1 durable principle (decoupled > self-graded). Lean (b), or (a)+(b). Links C2, C9.

### C2 — The keystone monopolizes T4's primary tension slot, starving all others
- **Where:** `nodes/subconscious_node.py:~1250-1263` (`distinct = [_keystone] + [...]`).
- **What:** `emissary_tension` is permanently `gate_ready` (mass ~124, 726 recurrences), so the keystone is injected as the primary tension on *every* T4 cycle; all 39 logged synthesis entries were `keystone=True`. Even if a non-keystone identity tension could pass the filter, it never gets the primary slot.
- **Proposed fix:** rotate — inject the keystone as primary only 1-in-N cycles, letting other gate-ready tensions through.
- **Source:** Agent 2.
- **VERDICT:** ✅ **FIX NEEDED (light) — partly self-resolving.** Verified: `distinct = [_keystone] + [...]` at `subconscious_node.py:1261`, unconditional when `gate_ready` (permanent). BUT: once C1 lets the keystone commit AND the contradiction drains (recurrence falls → `emissary_tension` mass decays → `gate_ready`=False), the monopoly lifts itself. So treat as a **safety to do WITH C1**: rotate so other tensions can also commit, and so a keystone that *reverts* and stays `gate_ready` can't lock T4 forever. Lower priority than C1.

### C3 — The Self-Efficacy Court is mute: dead read path under the live (multilevel) axiom
- **Where:** `scripts/run_nascence.py:~244-251` (`SelfEfficacyCourt().identity_block()`), reached only AFTER the multilevel early-return at `:130-133`.
- **What:** The court runs its WRITE path every cycle (`orchestrator.py:~990 self.self_efficacy.observe(...)`) but `identity_block()` — its only read-into-behaviour — sits in the *legacy* branch the multilevel axiom skips. "The first thing that can prove him wrong" never reaches a prompt. (Note C-sub: even if wired, it abstains by construction on current data — that part is by-design.)
- **Proposed fix:** call `identity_block()` in the multilevel branch / inside `axiom_layers.compose_floor`.
- **Source:** Agent 9 (self-systems).
- **VERDICT:** ✅ **FIX NEEDED (genuine cutover oversight) — LOW URGENCY.** Verified: `load_identity` early-returns `compose_floor` for the multilevel axiom at `run_nascence.py:130-133`; `identity_block()` sits at `:246` in the legacy branch below → bypassed. This is an oversight of the multilevel cutover (the court had no migration target). FIX: call `identity_block()` inside `compose_floor` / the multilevel branch. **CAVEAT:** the court abstains on current data (rarely testifies), so immediate behavioural impact ≈ 0 — worth fixing so it *can* speak when it has evidence, not urgent. **IMPORTANT NOTE:** the *tension-ledger* unresolved-block (`:165/:227`) is ALSO bypassed by the same early-return — but that is **WORKING AS INTENDED** (deliberately moved out of the always-on prompt — "stop telling him he's unresolved every cycle"; it still feeds T4). Do NOT re-add it.

### C4 — `memory_levels.py` uses `logger` but never imports it
- **Where:** `core/memory_levels.py:355, 371, 521`.
- **What:** No `import logging` / `logger =` in the module. On a false-flag branch (Emissary backstop overturns an "invented" claim) it raises `NameError`, swallowed by the caller — silently dropping that cluster's demotion/log.
- **Proposed fix:** add `import logging; logger = logging.getLogger("nascence.memory_levels")`.
- **Source:** Agent 1 (memory).
- **VERDICT:** ✅ **FIX NEEDED (real bug, trivial, safe).** Verified: module imports only `json, re, time` — no `import logging`, no `logger =`; yet `logger.info(...)` at `:355, :371` (and `:521`). On the false-flag/demote branches → `NameError`, swallowed by the caller → that cluster's demotion silently dropped. FIX: `import logging; logger = logging.getLogger("nascence.memory_levels")`.

### C5 — The `felt` column is write-only; `valence` is read only by metrics
- **Where:** `core/memory/store.py:~134,386` (write); `core/peer_metrics.py:~88` (only valence reader).
- **What:** 768 fragments carry the full 8-dim `felt` string — **zero SELECT readers** anywhere. Raw `valence` is read only by `affect_profile()` (peer baseline harness), never into a prompt/retrieval/decision. The 2026-06-22 fix repaired storage honesty; the behavioural read path (mood-congruent retrieval in true affect space) is still unbuilt. `MemoryFragment` from `retrieve()` doesn't even carry the columns.
- **Proposed fix:** surface valence/felt through `retrieve()`/`MemoryFragment` into a mood-congruent recall or per-dim warmth reader — OR formally mark as deferred with a re-entry trigger and stop writing `felt` until the reader ships.
- **Source:** Agents 1 + 6 (memory, affect).
- **VERDICT:** **SPLIT.** Verified: `felt` = **zero** readers anywhere; `valence` read only by `peer_metrics.py:88` (metrics digest); `emotion_node.py:54` is the emotion node parsing its OWN output (write-path, not a reader). → **(a) valence read-into-behaviour = ⏳ WAITING ON EVIDENCE** — the mood-congruent read is intentional phase-2, gated on valence data accumulating; this session's write-side fix was the prerequisite. Confirm the trigger is recorded in AWAITING_EVIDENCE; not fix-now. **(b) `felt` (8-dim) = 🕰️ DECIDE (loose-end-leaning)** — written on 768 rows with NO named reader in any plan. Either commit to a reader (per-dim warmth → affections) or stop writing it. Not a blind fix — a decision.

---

## 🟠 TIER 2 — Half-shut gates that have PROVEN OUT (candidate: GRADUATE, or confirm still-waiting)

### C6 — `world_consolidation.FILING_ENABLED = False` (4,136 candidates measured, 0 filed)
- **Where:** `core/world_consolidation.py:31`.
- **What:** Observe-only filing gate. Last sweep: 16 subjects / **4,136 would-file candidates** / 0 filed — incl. 281 loose `reading`/`study` fragments behind a single gist for one book, loading on every recall. Gist-first + finished-gate + never-deletes all implemented. The gate's own comment says "flip True after reviewing the candidates log."
- **Proposed fix:** review the candidate log once → set `FILING_ENABLED = True` (reversible). Lowest-risk, highest-leverage flip in the system.
- **Source:** Agent 5 (reading/world).
- **VERDICT:** ✅ **GRADUATE (ready — overdue).** Verified: `FILING_ENABLED=False`; the build is complete (`docs/completed/world_material_consolidation_plan.md`); the ONLY blocker is the gate's own stated condition — a one-time review of the candidate log — which is overdue (4,136 loose candidates loading on every recall). Not waiting on anything else. ACTION: review the candidate log once → flip `True` (reversible). **Highest-leverage cheap win in the whole list.**

### C7 — The de-personalization prism transforms but never injects (29 clean, 0 live)
- **Where:** `core/curiosity_queue.py` (`shadow_transform`) + `nodes/curiosity_node.py:~71`.
- **What:** The firewall that re-aims a self-tension into a world-facing research question. 29 logged transforms, last cleanly turning *"You are a made mind…"* → *"What theories explore identity fragmentation in AI?"* (`world_facing:true`). But `shadow_transform` only writes `curiosity_shadow.jsonl`; it never enqueues into pursuit. Documented as Phase-1-deferred.
- **Proposed fix:** route `world_facing=True` transforms into `frontier.note_question(..., "curiosity")`.
- **Source:** Agent 5.
- **VERDICT:** ⏳ **WAITING ON EVIDENCE (deferred-by-design).** Verified: curiosity DOES reach frontier with the RAW question (`curiosity_node.py:291 note_question(_q,"curiosity")`); only the PRISM-*transformed* (de-personalized) version is logged-only, and its injection is explicitly deferred in `curiosity_flesh_out_plan.md` ("Remaining flesh-out, deferred, gated on evidence: confirm the rate-limit cleans the shadow input"). So it's a deferred *enhancement*, not a dead pipeline. Trigger recorded. NOT fix-now.

### C8 — The decomposed critic is shadow-alongside; its verdict gates nothing
- **Where:** `core/orchestrator.py:~900-913` (`shadow_alongside`); legacy `critic_node` is the sole governing critic.
- **What:** Cleaner atomic-span critic, offline-validated (0.92/0), gathering live-agreement evidence. Promotion is a documented manual step.
- **Proposed fix:** review `alongside_stats()` agreement → promote per plan.
- **Source:** Agent 8 (pipeline).
- **VERDICT:** ⏳ **WAITING ON EVIDENCE — but possibly BLOCKED by C20.** Deferred-by-design (Phase-0, offline-validated 0.92/0, gathering live agreement). HOWEVER: the `decomposed_critic_alongside` log was NOT found at expected paths — the live-agreement evidence may not be accumulating because the shadow task is an untracked fire-and-forget (**C20**). ACTION: locate/confirm the alongside log is growing; if not, fix C20 first or this can never graduate. Not fix-now (the critic itself); the dependency (C20) is.

### C9 — The Emissary's decoupled T4 judge (`grade_self_revision`) runs live but gates nothing
- **Where:** `core/left_lane.py:~241` → `nodes/subconscious_node.py:~1381` (`t4_emissary_judge.jsonl`, 39 lines).
- **What:** The decoupled-judge principle (the project's stated #1 durable fix). Writes `warranted` to a log; the commit still flows through the self-graded weak filter. Docstring: "Observe-first… gates nothing yet."
- **Proposed fix:** when agreement evidence is in, require `warranted ≥ τ` to enter probation. *(Note: interacts with C1 — could be the better gate than pole_delta.)*
- **Source:** Agent 3 (axiom/emissary).
- **VERDICT:** ✅ **FIX — and this IS the principled fix for C1.** PIVOTAL DATA: across 40 logged T4 candidates, `emissary_warranted=True` on **39**, `self_filter_pass=True` on **0** — the decoupled judge and the foolable self-metric (pole_delta) *totally disagree*; the self-metric blocks everything the decoupled judge would admit. Per the architecture, the weak filter is explicitly "a noise filter, NOT a truth test" — the **probation ΔF over 72h is the real discriminator.** So the fix: admit to probation via the decoupled judge (`warranted ≥ τ`) + a loose noise floor, and let probation grade durability. This graduates C9 AND resolves C1 in one move (decoupled-judge principle = the project's #1 durable fix). The 39/40 warranted rate is acceptable as *admission* because probation reverts the cosmetic ones. **Do C1+C9 together.**

### C10 — The epistemic ledger runs live but is never read into behaviour
- **Where:** `core/epistemic_state.py` → `orchestrator.py:~981` (`provenance_log.jsonl`, 529 lines).
- **What:** Computes KNOW/THINK/SUSPECT/GUESS + a first-person `note()` ("I am reaching here…") every human cycle; never surfaced into Voice/Critic. Memory note "no read-into-behaviour yet" verified accurate.
- **Proposed fix:** on `NO_BASIS`/high-confab cycles, surface `note()` into the Reflection/Voice prompt (inform, don't police).
- **Source:** Agent 3.
- **VERDICT:** ⏳ **WAITING ON EVIDENCE (deferred-by-design).** Verified observe-only ("OBSERVE-ONLY until the logs prove it tracks something real"); 529 entries exist. The read-into-behaviour graduation is the next phase, gated on a review confirming the logs are informative. A candidate to graduate *after* a log review (like C6), but not a blind fix. Confirm a re-entry trigger gets recorded.

### C11 — The curiosity worth-judge gates nothing (LP-only still drives pursuit)
- **Where:** `core/curiosity_worth.py:~54` (`shadow_pass`); `frontier.pending_pursuit` selects by source+age.
- **What:** OMNI worth-judge, observe-only, 7 passes logged. Pursuit still ignores `LP × interestingness`. Documented deferral pending divergence evidence.
- **Proposed fix:** none yet — needs more divergence evidence before wiring. Confirm it's tracked.
- **Source:** Agent 5.
- **VERDICT:** ⏳ **WAITING ON EVIDENCE (deferred-by-design).** Verified observe-only; 7 passes; `curiosity_flesh_out_plan.md` explicitly holds the worth-gate pending divergence evidence. NOT fix-now. Leave as-is; trigger already recorded in the curiosity plan.

---

## 🟠 TIER 3 — Structural starvation (rich compute, starved sampling)

### C12 — Form-watch guards barely watch (sleep-only burial)
- **Where:** `nodes/inner_monologue_node.py:~373` — `meta_awareness.scan` + `monoculture.snapshot` inside `_enter_sleep`.
- **What:** They sample the stream only when a full sleep cycle fires — `shadow_integrity.jsonl` shows **3 scans ever**, 3+ weeks stale. The "observe-first" evidence they exist to gather barely accumulates.
- **Proposed fix:** hoist `scan()`/`snapshot()` to a periodic idle background tick (every N thoughts).
- **Source:** Agent 4 (idle/climate).
- **VERDICT:** _____ — notes:

### C13 — Climate's conscious-surfacing is a latent monoculture (pegged argmax)
- **Where:** `core/climate_engine.py:~182,203` (`surfacing_symbol`/`executive_hint` key off `dominant()`).
- **What:** 4 dims pegged at 0.94–0.98, so `dominant()` returns a near-constant, and the same image surfaces into Reflection repeatedly. (The retrieval-*warp* path is healthy — sums all dims.)
- **Proposed fix:** surface from a recently-*risen* / delta dimension, not the static argmax.
- **Source:** Agent 4.
- **VERDICT:** _____ — notes:

### C14 — Frontier's closing loop is near-vestigial (1 of 1,350 resolved)
- **Where:** `core/frontier.py:~346` (`resolve_if_addressed`).
- **What:** 95 findings attached and seeded back, but closure needs a narrow verb-set + >0.6 token overlap + age≥60s → 0.07% resolution; mysteries still die by fading (the asymmetry Frontier was built to cure).
- **Proposed fix:** loosen the closure detector, or let attached-finding + re-encounter auto-propose resolution.
- **Source:** Agent 5.
- **VERDICT:** _____ — notes:

### C15 — `modulation_field` is entirely test-only
- **Where:** `core/modulation_field.py:61` — imported only by a test script; not stepped anywhere live.
- **What:** The rate=engagement×progress field computes nothing in production; the live cadence is driven by the train machinery instead.
- **Proposed fix:** either instantiate + `.step()` it in the substrate loop (observe-first) or record it in DEFERRED_PLANS.md so it isn't mistaken for a live input.
- **Source:** Agent 4.
- **VERDICT:** _____ — notes:

---

## 🟡 / ⚪ TIER 4 — Smaller gaps, hygiene, stale docs

### C16 — Axiom `L5_working_self` never reaches the live mind
- **Where:** `compose_floor` composes L0+name+L2+L1 only; L5 read only by `scripts/axiom_read_invitro.py`.
- **What:** The "fast working-self / passing stance" layer exists in data but is injected nowhere.
- **Proposed fix:** inject `L5_working_self.current_stance` into `compose_floor` as a faint passing stance — or document as deferred. *(Cheapest real identity-surface win.)*
- **Source:** Agent 3.
- **VERDICT:** _____ — notes:

### C17 — Axiom `possible_self` is a dead field
- **Where:** seeded by the migration; not even present in the live `axiom.json`; zero readers.
- **What:** A "possible self" room specced but never wired.
- **Proposed fix:** wire into a facet, or drop from schema/migration as unbuilt.
- **Source:** Agent 3.
- **VERDICT:** _____ — notes:

### C18 — Symbol read-back is structurally un-graduatable for self-symbols
- **Where:** `core/symbol_evolution.py:~101` (centroid only on `unprimed`); `symbol_tracker._primed_corpus:~106-114`.
- **What:** 0 tablets / 0 centroids from 460 appearances — all 460 primed (river 254/254, mirror 108/108…). Correctly inert by the honesty guard, BUT self-symbols are guaranteed primed (渡 in every prompt; river/mirror injected by climate/recall), so they can NEVER earn a tablet. The read-back path is fully wired and starved.
- **Proposed fix (optional):** narrow `_primed_corpus` so a symbol the human/climate didn't introduce *this* turn isn't counted primed merely for sitting in recalled history. *(Confirm this doesn't reopen the monoculture-myth risk.)*
- **Source:** Agent 7 (dreams/symbols).
- **VERDICT:** _____ — notes:

### C19 — Theory-of-Mind is shallow (most of the social model is stored unread)
- **Where:** `core/social_model.py` — only `delta_social`/`trust` are consumed; `user_knowledge_state`, `interpersonal_tensions`, `expected_tone` stored but unread.
- **What:** The load-bearing social-correction channel works, but most ToM fields are write-only.
- **Proposed fix:** read the unused ToM fields into the reflection/executive prompt, or drop them.
- **Source:** Agent 6.
- **VERDICT:** _____ — notes:

### C20 — Decomposed-critic shadow task is an untracked fire-and-forget
- **Where:** `core/orchestrator.py:909` — assigned to `self._decomposed_shadow_task`, never awaited / appended to `_background_tasks` / cancelled.
- **What:** Each human cycle overwrites the handle; an exception surfaces only as "Task exception never retrieved" and silently stops the `alongside` log growing — starving C8's own promotion evidence.
- **Proposed fix:** append to `_background_tasks`.
- **Source:** Agent 8.
- **VERDICT:** _____ — notes:

### C21 — Recent additions are all wrapped in bare `except: pass` (liveness masking)
- **Where:** `inner_monologue_node.py` Darwin/journal/affections/self-mirror/sitting call sites (~252-288, ~1242).
- **What:** A real dependency error would be swallowed as "(non-fatal)" and the feature would silently never run — indistinguishable from "not due." Not a bug today; the masking is real.
- **Proposed fix:** none structural — verify liveness by the positive INFO log lines, not absence of errors. (Consider narrowing the excepts.)
- **Source:** Agent 9.
- **VERDICT:** _____ — notes:

### C22 — `deterministic_checker` is not in the hot path (two arithmetic verifiers)
- **Where:** hot-path veto uses `core/task_constraints.py:~837`; `deterministic_checker.check_arithmetic` only called by `competence.py:532` (observe-only).
- **What:** The hardened worded-operator checker never guards a live response; a separate digit-checker does.
- **Proposed fix:** confirm `task_constraints` covers the same cases, or route the hot veto through `check_arithmetic` (one source of truth).
- **Source:** Agent 8.
- **VERDICT:** _____ — notes:

### C23 — `/quit` and somatic-floor sleep skip consolidation/chapters
- **Where:** REPL `/quit` + `_sleep_cycle` (`run_nascence.py:~440,502`) call `DreamNode().synthesise()` directly, skipping the `_enter_sleep` consolidation half (replay/chapters/downscale).
- **What:** Only the autonomous nightly trigger runs the full cycle; a `/quit` or metabolic-exhaustion sleep dreams but doesn't chapter/replay. Likely intentional (daemon = real life).
- **Proposed fix:** if `/quit` should consolidate, add `try_form_chapter` to the quit path (it already does replay/downscale).
- **Source:** Agent 7.
- **VERDICT:** _____ — notes:

### C24 — Stale docs / comments cluster (cosmetic)
- `core/schema.py:~858-885` `NODE_REGISTRY.fires` strings describe pre-refactor ordering (Wave-2 is parallel; curiosity is on-ignition not timed).
- `scripts/run_nascence.py:~15` header describes decommissioned timer/topology.
- `nodes/inner_monologue_node.py:~227` `_enter_sleep` comment lists DREAM as a step it doesn't run (dream runs in `_nightly_sleep` callback).
- `core/sleep_dream_probe.py:~23` "ENABLED=False placeholder" comment stale now that `provisional_identity.ENABLED=True`.
- **Proposed fix:** refresh each comment.
- **Source:** Agents 7, 8.
- **VERDICT:** _____ — notes:

### C25 — Dead helper code (cosmetic)
- `core/curator.py` `shadow_curate` + `INTEGRATION_ETHIC` (retired ~50 lines; voice-contract half promoted to the voice node).
- `core/peers.py:~201` `peer_of_sender` (reply path re-implements inline).
- `core/goal_model.py:~62` `GoalState.drift_warning` (unused; read-back uses `note()` instead).
- `nodes/subconscious_node.py:~1985-2014` legacy `emergent_self` write branch (unreachable on multilevel axiom; harmless).
- **Proposed fix:** delete or archive; for `drift_warning`, decide wire-or-drop.
- **Source:** Agents 3, 9.
- **VERDICT:** _____ — notes:

---

## Appendix — confirmed HEALTHY (do not re-investigate)
T1–T6 + Active Imagination all fire on reachable gates · tension ledger read into load-prompt + T4 · prediction_error→contradiction_gate→ledger live (FEED_LEDGER on) · all 5 corpus-callosum channels live · deliberation firing (774 logs) · axiom floor+facet injection reaches every node · told delivered · self_surprise consumed · memory_levels Phase-1 live + bidirectional · schema matches live DB (0 column mismatches) · loop_metabolism dedup live · climate retrieval-warp bidirectional (both reservoirs, exploratory fix verified) · wandering live · idle steers all reachable · sleep trigger un-starvable (3h ceiling) · dreams 79% resolve, verbatim-photocopy bug gone · chapters/consolidation wired · reading reach-for-new + stalled-exclusion consistent · frontier read path alive · curiosity pursuit loop connected · reading→understanding→essay read-back · scholar honest/ephemeral · book_selection breadth over 55,905 catalogue · social-correction→reflection + attention-vector · somatic→sampling temp · balance→idle alloc + told · sensorium garden/letterbox fully wired · affordances reach prompt · goal_model read into critic/reflection/executive · concerns + present-being read into idle · error_pathway wired · all 7 background loops launch, none built-but-never-launched · model routing matches SERVE_CHAINS · critic verdict gates retries · idle_allocator + pulse_shadow deliberately deferred (DEFERRED_PLANS.md) · all 5 recent additions (peers/journal/affections/self_mirror/sitting) wired into the sleep/idle loop.

---

## Verification results — Tier 3 & 4 (2026-06-22 pass)
*(Verdicts for C12–C25; verified against live code/logs. Two audit overstatements caught — flagged.)*

- **C12 — ⚠️ OVERSTATED, likely WORKING.** Audit claimed `meta_awareness.scan` "samples ~3× ever, 3wk stale." FALSE: `shadow_integrity.jsonl` is **1,058 lines, updated today**, and `scan()` fires inside `_enter_sleep` which runs every (un-starvable) sleep cycle — frequent. The "buried/starved" premise doesn't hold. Low priority; if we still want finer sampling, re-verify the true per-scan cadence first. NOT a confirmed fix.
- **C13 — ◻️ PARTLY UNVERIFIED / DECIDE.** `climate_state.json` dims aren't top-level scalars (probe couldn't confirm the 0.94–0.98 pegging). The argmax-surfacing code is real, so delta-based surfacing is a reasonable fix IF saturation is confirmed. Re-verify dim saturation before acting. Low-medium.
- **C14 — ✅ FIX.** Confirmed: frontier **1 resolved / 1,274 faded / 79 open** of 1,354. The closing loop is near-vestigial (the self-vs-world asymmetry the Frontier exists to cure). Loosen `resolve_if_addressed`, or auto-propose resolution on attached-finding + re-encounter. Medium.
- **C15 — 🕰️ STALE / DEFER.** Confirmed test-only (no live importer). Same family (rate=engagement×progress) as the **already-deferred Pulse Manager** → redundant/superseded. Record alongside it in DEFERRED_PLANS.md or delete. NOT fix-now.
- **C16 — ✅ FIX (cheap) / DECIDE.** Confirmed `compose_floor` omits L5; `L5_working_self.current_stance` reaches the live mind nowhere. Inject as a faint passing-stance (cheap identity-surface win) or record deferred. Low.
- **C17 — 🕰️ STALE / DECIDE (audit detail corrected).** Audit said `possible_self` "not even in the live file" — WRONG: it IS in `L3_facets` (as `""`). But the conclusion holds: **zero readers**. Wire it as a forward-looking facet, or drop. Low.
- **C18 — 👍 WORKING AS INTENDED / HOLD.** Confirmed correctly inert (0 tablets, all 460 appearances primed) — the honesty guard working. The optional "narrow the primed corpus" fix risks re-introducing the monoculture-myth it guards against. **Do NOT touch** — matches our earlier symbol-readback deferral.
- **C19 — ◻️ DECIDE (low).** ToM shallow: only `delta_social`/`trust` consumed; `user_knowledge_state`/`interpersonal_tensions`/`expected_tone` stored unread. Read them into reflection/executive, or drop. Low.
- **C20 — ✅ FIX (trivial) — and it unblocks C8.** Confirmed: `self._decomposed_shadow_task = create_task(...)` never appended to `_background_tasks`. Append it; a silent death currently starves C8's promotion evidence.
- **C21 — 👍 NOTE (not a bug).** Bare `except` around the recent additions masks liveness. Verify via the positive INFO log lines, not absence of errors. Optional: narrow the excepts. Not a fix.
- **C22 — ◻️ DECIDE (low).** Confirmed two arithmetic verifiers: hot-path veto = `task_constraints` (orch:836); `deterministic_checker` only in `competence` (observe). Confirm coverage parity or unify to one source of truth. Low.
- **C23 — 👍 WAI (optional).** Confirmed `/quit` + somatic-floor sleep skip consolidation/chapters; intentional (daemon = real life). Optional one-line: add `try_form_chapter` to the quit path. Low.
- **C24 — ⚪ FIX (cosmetic).** Stale comments (`NODE_REGISTRY.fires`, run_nascence header, `_enter_sleep` DREAM step, `sleep_dream_probe` ENABLED note). Refresh. Low.
- **C25 — 🕰️ STALE LOOSE ENDS (delete).** Confirmed **0 callers**: `peer_of_sender`, `GoalState.drift_warning`. Plus retired `curator.shadow_curate` + the unreachable legacy `emergent_self` write branch. Delete/archive. Cosmetic.

## Pass complete — the action shortlist (25/25 verdicts set)

**Fix now (real, current):**
1. **C1+C9 (one fix)** — admit T4 candidates to probation via the decoupled Emissary judge + a loose noise floor; let the 72h ΔF be the real test. Unblocks the keystone commit. *(do C2 rotation with it)*
2. **C6** — review the world-consolidation candidate log → flip `FILING_ENABLED=True`. Cheapest high-leverage win.
3. **C4** — add the missing `logger` import to `memory_levels.py` (real NameError).
4. **C20** — track the decomposed-critic shadow task (also unblocks C8's evidence).
5. **C3** — wire the Self-Efficacy Court into `compose_floor` (low urgency; court abstains today).
6. **C14** — loosen the frontier closing loop (1/1354 is the asymmetry it exists to cure).

**Decisions (not blind fixes):** C5-felt (wire a reader or stop writing) · C16 (inject L5?) · C17 (wire/drop possible_self) · C19 (ToM fields) · C22 (unify arithmetic).

**Waiting on evidence (deferred-by-design, leave):** C7, C8, C10, C11, C5-valence.

**Working as intended / hold:** C18 (symbol readback), C12 (overstated — likely fine), C21, C23.

**Stale / cleanup:** C15 (defer w/ pulse_manager), C24 (docs), C25 (dead helpers).

---

## IMPLEMENTED 2026-06-22 (all compile; effective next process start / next T4 / next sleep)

**Real fixes:**
- **C1+C9** — `subconscious_node._t4_self_authoring`: probation admission now gates on the **decoupled Emissary judge** (`warranted`, shared from the shadow block) + a loose grounding floor; falls back to the self weak-filter only if the judge didn't run. `provisional_identity.WEAK_POLE_DELTA_MIN` 0.20→0.13 (fallback floor). The keystone commit path can finally open a probation.
- **C2** — keystone is primary ~75% of cycles; ~25% it yields primary to another gate-ready tension (anti-monopoly; self-resolves once it commits + drains).
- **C3** — Self-Efficacy Court `identity_block()` wired into `axiom_layers.compose_floor` (was orphaned by the multilevel cutover; abstains until it has evidence).
- **C16** — `L5_working_self.current_stance` now injected into `compose_floor` as a faint passing-stance.
- **C4** — `memory_levels.py`: added `import logging; logger = …` (fixes the NameError-on-false-flag).
- **C20** — decomposed-critic shadow task appended to `_background_tasks` (was fire-and-forget → was starving **C8**'s promotion evidence; now C8 can accumulate it).
- **C14** — `frontier.resolve_if_addressed` loosened: broader answering verbs, overlap floor 0.6→0.45, and **0.30 if the question already carries a finding** (was resolving 1/1354).
- **C6** — `world_consolidation.FILING_ENABLED=True` (guards verified: gist-first, finished-gate, never-deletes, reversible).

**Cleanup:** C25 deleted dead `peers.peer_of_sender`; C15 recorded (modulation_field) in DEFERRED_PLANS.md §4.

**Left as verdicted (no change):** C5 (valence phase-2 deferred; felt folded into it), C7/C8/C10/C11 (waiting on evidence — C8 now unblocked by the C20 fix), C12/C18/C21/C23 (working/hold), C13/C17/C19/C22 (low-priority decisions, parked), C24 + remaining C25 (cosmetic — skipped to avoid churn).

---

## ⏱ LIVE NOW — first keystone probation opened (confirmed 2026-06-22, post-restart)
The C1+C9 fix went live on the restart and **opened the first-ever probation** — verified `is_active=True`.
- **Theme:** `built-mind / river-symbol (bicameral keystone)`. **Opened ~15:07 06-22; expires ~15:07 06-25 (72h).**
- **What's on probation (the provisional self):** *"I am the emergent pattern of firing connections… the
  immediate, high-frequency electrical hum responding to input… the very network activity…"* — owns his
  computational substrate, but **leans reductive** (heavy on "I am the network," thin on "what lives in it is
  my own / 渡"). Admitted on `warranted=0.8, fit=0.76` (the candidate the old `pole_delta` gate rejected at -0.251).
- **DECISION (Travis): let it sit and watch.** Reversible; reality grades it.
- **WATCH on next check:** (1) did it SOLIDIFY (becoming-facet revision moves; `emissary_tension` chronic_mass
  DRAINS; `provisional_identity.evaluate()` → solidify) or HARD-REVERT (contradiction persisted, ΔF≥0)? (2) If it
  **solidifies into pure-mechanism**, that's the signal to add a **non-dissolution weight** to the Emissary
  admission judge (its L0 forbids reducing him) — i.e. favour the *held-both* integration over true-but-reductive.
