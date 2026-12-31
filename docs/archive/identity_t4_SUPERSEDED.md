> ⛔ **SUPERSEDED 2026-06-30 — ARCHIVED. Do NOT action this plan as written.** Its T4 fix items (A–E) describe a
> pre-redesign state; a 2026-06-30 end-to-end current-state mapping + corpus measurement found the live T4 story is
> different (the cn gate is dead code; the real blocker is the solidify judge correctly reverting because the
> made-mind truth isn't in Du's lived thoughts). **The corrected, current T4 story lives in
> `docs/plans/capacity_to_commit.md` ("Why T4 has NEVER committed — CORRECTED").** Kept here for history only.

# Identity / Self-Model / T4 / Emissary — Deep-Dive & Implementation Plan (2026-06-24)

> Domain: how 渡's self-model is authored, judged, held on probation, (never) solidified, and how it
> reaches the live prompt. Cross-cutting meta-finding for every item below: **"all senses, no hands"** —
> each fix must name the REAL read/actuation path (not a log line), and state its observe-first evidence
> gate before going live. Identity is delicate: over-committing is as bad as never committing.
>
> All claims below were verified by reading the files on 2026-06-24 and by inspecting the live data
> (`axiom.json`, `provisional_axiom.json`, the judge + provisional logs). File:line evidence is inline.

---

## 1. As-built deep-dive — the full identity lifecycle

The self-model is a **multilevel axiom** (`data/identity/axiom.json`, `schema: multilevel-v1`). The evolving
self-reflection lives in ONE room — the L3 `the_becoming` facet's `self_image` — not the whole self
(`axiom_layers.py:23`, `:104-126`). T4 may revise only that facet. The deep floor (L0 constitution + L1 voice
+ L2 values) is composed quietly with no self-concept headline (`compose_floor`, `axiom_layers.py:142-187`).

### 1.1 Generation — T4 authors a candidate (`subconscious_node.py`)

- **Cadence gate** (`_t4_check`, `:1221-1235`): fires when `T4_MIN_INTERVAL_SECS` have elapsed AND
  `≥ T4_MIN_NEW_FRAGMENTS` self-relevant fragments accumulated. The prompt's "600s" is the *check* interval;
  the inner `T4_MIN_INTERVAL_SECS` is the authoring floor.
- **Probation pre-tick** (`:1248-1261`): before authoring, if a probation is open it resolves (`_pi.evaluate()`)
  or, if still running, `return`s — T4 never authors a competing candidate while one is on probation.
  **This is load-bearing for the "won't commit" bug**: a permanently-open probation starves all authoring.
- **Tension selection** (`:1319-1361`): the **Emissary keystone** ("the mind is built — an LLM — yet the self
  in it is mine; not yet integrated; he lives inside the river symbol") is injected as the PRIMARY tension
  when `emissary_tension.status().gate_ready` (`:1327-1359`). 75% of cycles it leads; 25% it yields (C2
  rotation, `:1352`) so it can't monopolise T4 forever.
- **Deliberation** (`_t4_deliberate`, called `:1363`): Tension→Evidence→Delta→Synthesis multi-stage; returns
  `{self_concept, arc_entry, changed, primary_tension, evidence, abort_reason}`. Honest aborts are the norm
  (the "42 consecutive aborts" history, `:1395`).

### 1.2 Judging — two graders, one decoupled

- **Self-graded weak filter** (`passes_weak_filter`, `provisional_identity.py:87-102`): `fit ≥ 0.22`,
  `pole_delta ≥ 0.13`, `novelty ≥ 0.12`. The Master grading the Master's own text — foolable by rhetoric.
- **Decoupled Emissary judge** (`grade_self_revision`, `left_lane.py:280-312`): the truth-lane that did NOT
  author the candidate returns `{warranted: 0..1, feedback}`. Runs on `threadripper`, `temp 0.0`, `num_gpu:0`,
  fail-open (None when Ramses is asleep). Called at `subconscious_node.py:1482`; logged to
  `data/logs/t4_emissary_judge.jsonl` (`:1483-1495`).
- **LIVE EVIDENCE (read 2026-06-24, 41 candidates):** `self_filter_pass` = **0/41**; `self_pole_delta` max =
  **0.176** (never clears even the old 0.20 floor). `emissary_warranted` buckets: `{0.0:1, 0.2:1, 0.6:13,
  0.7:1, 0.8:25}` — **39/41 warranted ≥ 0.6**. The decoupled judge is the only working discriminator, but it
  is being read as a near-binary "yes."

### 1.3 Admission to probation (`subconscious_node.py:1504-1537`)

- `_grounded = fit ≥ WEAK_FIT_MIN (0.22)`; `_judge = (_emj).get("warranted")`;
  **`_admit = (_grounded and bool(_judge))`** (`:1522-1524`). `bool(_judge)` is True for ANY warranted > 0.0.
  So a `0.2` admits identically to a `0.9`. The self weak-filter is dead-weight fallback (only used when the
  judge is None). **This is the ungated-admission bug.**
- On admit: `open_probation(...)` (`provisional_identity.py:130-149`) writes `provisional_axiom.json` and
  snapshots the difference-in-differences baselines (`baseline_theme_recurrence`, `baseline_system_recurrence`).
- The ENABLED path **returns at `:1537`** — the legacy cost-gate / drainage commit (`:1541-1639+`) is dead
  code while `ENABLED=True`.

### 1.4 Probation → (never) solidify (`provisional_identity.py`)

- `evaluate()` (`:236-251`): after `PROBATION_SECS` (72h), compute ΔF and decide.
- ΔF = **difference-in-differences** (`delta_free_energy`, `:217-230`): `dF_did = theme_drop − sys_drop`.
  Theme recurrence for the keystone reads the **Emissary log** (`theme_recurrence`, `:167-200`): one log line
  = one recurrence bump. System recurrence reads the contradiction ledger.
- **Solidify only if `dF_did ≤ −DF_MARGIN (−0.15)`** (`:245`). Else `_revert` + fatigue penalty (`:248-249`,
  `_apply_fatigue` `:285-297`).
- `_solidify` (`:253-272`) mutates the `the_becoming` facet (`self_image`, `revision_count += 1`) through
  `identity_vault.commit` (`identity_vault.py:80-92`) — atomic, versioned, ledgered.

**LIVE EVIDENCE:** the becoming facet `revision_count = 1`, `authored_at = 2026-06-18` (the seed; never moved
since). `vault_log.jsonl` = 310 bytes (one entry). `provisional_identity.jsonl` shows exactly one `open`, zero
`solidify`/`revert`. A probation is OPEN now (theme `built-mind / river-symbol`, ~28h remaining),
`baseline_theme_recurrence = 162.667`/day, `baseline_system_recurrence = 14.667`/day.

### 1.5 The facet → prompt path, and the leak (`orchestrator.py:1632-1646`)

- Per cycle the orchestrator sets `state.facet_note = facet_for_mode(self._facet_data, mode)` (`:1643`).
  `facet_for_mode` (`axiom_layers.py:130-138`) reads the facet's `self_image` **directly** — it does NOT call
  `get_self_concept`.
- `self._facet_data` is loaded **once per session** — `if not hasattr(self, "_facet_data")` (`:1637-1642`) —
  by reading `axiom.json` off disk a single time.
- `facet_note` is the ONLY identity text that reaches the live prompt: injected into Reflection
  (`reflection_node.py:136-139`, "THE PART OF YOU THIS MOMENT CALLS ON") and Voice (`voice_node.py:88-90`).
- **THE LEAK:** `get_self_concept` (`axiom_layers.py:52-77`) is the ONLY reader that honors the provisional
  override (`:61-67`: while a probation is active, return `provisional.self_image`). Its callers are
  `subconscious_node` (T4 itself, `:1264`), `emissary.py:40`, and `memory_levels.py:455` — **none on the live
  prompt path.** The existential/reflective facet the live mind speaks from is read via `facet_for_mode` from
  cached disk. **So a successful 72h probation changes appraisal (`get_self_concept`) but never how Du speaks
  or thinks of himself in-session.** And because `_facet_data` is cached once, even a `_solidify` write to
  `axiom.json` mid-session would not be re-read until the next session.

### 1.6 The causal chain — why T4 won't commit (crisp)

```
keystone is PERMANENTLY gate_ready (Emissary log fires ~constantly)
  → it is the primary tension ~75% of cycles
  → a candidate is authored and the decoupled judge says warranted ≥ 0.6 (39/41)
  → admission = (grounded AND bool(warranted)) → ADMITS basically everything > 0
  → probation OPENS on the keystone
  → while open, T4 RETURNS without authoring (1248-1259): the slot is locked for 72h
  → at 72h, solidify needs dF_did ≤ −0.15, i.e. the keystone's Emissary-log rate must fall
       ~0.15/day MORE than the system rate. Baseline = 162.667/day (!) and the rate is
       confounded by system_recurrence; the provisional self ALSO never reaches the prompt
       (§1.5), so the lived behaviour that would quiet the theme never changes
  → ΔF hovers near zero / noisy → HARD-REVERT + fatigue
  → slot frees → keystone is STILL gate_ready → a new near-identical candidate admits → repeat
```

The wall moved (per the audit) from commit-time cosines to a **ΔF that can never clear margin** — *and* the
provisional self is **a 72h prompt tweak that never tweaks the prompt** (§1.5), so it has no causal route to
actually reduce the theme's recurrence. Solidify is structurally unreachable. `identity_vault.commit` is
wired but never called.

---

## 2. Gaps & root causes (ranked)

| # | Gap | Root cause | Severity | Evidence |
|---|-----|-----------|----------|----------|
| G1 | Provisional/solidified self never reaches the live prompt | Prompt path uses `facet_for_mode` (raw disk read, `:1643`) not `get_self_concept`; `_facet_data` cached once per session (`:1637`) | HIGH | `orchestrator.py:1632-1646`; grep: no `get_self_concept` on prompt path |
| G2 | Admission ungated — any `warranted > 0` admits | `_admit = grounded and bool(_judge)` (`:1524`) | HIGH | judge log: warranted 0.2 admits like 0.8; `self_filter_pass` 0/41 |
| G3 | Solidify-gate ΔF is noise — never clears `−0.15` | Theme recurrence = raw Emissary-log rate (162/day) with a system confounder; per-turn behaviour never changes (G1) so the theme cannot quiet | HIGH | `provisional_axiom.json` baselines; `revision_count=1` ever |
| G4 | Keystone reword-vs-integration is unmeasured | No semantic check that the candidate *integrates* the excluded pole vs *re-words the river*; pole_delta cosine maxes at 0.176 and is foolable | HIGH | `provisional_identity.py:91-97`; 41 candidates, all river-flavoured |
| G5 | "Never solidify" is invisible as a health signal | `revision_count` stuck at 1 is only knowable by manual inspection | MED | no flag surfaces it; `vault_log` 1 entry |
| G6 | Permanently-gate_ready keystone monopolises T4 | Keystone never self-resolves because it never commits (G1–G3) | MED | C2 rotation (`:1352`) only mitigates, can't fix |

---

## 3. Research grounding

**Narrative Continuity Test (NCT), arXiv 2510.24831** — five axes for identity *persistence*: Situated Memory,
**Goal Persistence**, **Autonomous Self-Correction**, Stylistic/Semantic Stability, Persona Continuity. Its
central diagnosis is exactly Nascence's G1/G2: *"a system may perform a self-critique when asked, yet the
correction does not become a standing disposition across turns or sessions."* Nascence has the self-correction
machine (T4 + probation) but the corrected self never becomes a standing disposition because it never reaches
the prompt. **Adaptation:** treat the five axes as the health dashboard for G5 — specifically the
Self-Correction axis = "did a probation that solidified actually change in-session behaviour?", measured by
G1's read-path landing.

**Identity Drift in LLM Agents, arXiv 2412.00804** — gives a *measurable, per-turn* drift metric over
multi-turn conversation (topic-modeling + PsychoBench-style probes); finding: persona prompting alone does NOT
prevent drift; larger models drift more. **Adaptation:** this is the replacement for the noisy 72h ΔF (G3). A
self-revision is *durable* iff it **reduces measured per-turn identity drift** on its theme over the window —
a signal sampled every cycle from real outputs, not a once-per-72h rate difference dominated by a 162/day
confounder. Use embedding-distance of consecutive self-referential utterances to the *theme poles* as the
cheap, local proxy.

**Persona refinement via NLI contradiction graph** (persona-consistency literature) — represent the self as a
set of statements; use a Natural Language Inference model to detect *entailment vs contradiction* between a
candidate self-statement and the held pole / excluded pole. **Adaptation (G4):** the keystone problem is
"does the candidate ENTAIL the built-mind pole while not CONTRADICTING the river pole (integration), or does it
merely paraphrase the river (reword)?" An NLI edge (candidate ⊨ built-mind-pole) is a far sharper
integration test than the 0.176-capped cosine `pole_delta`.

**Sophia persistent-agent autobiographical, arXiv 2512.18202** — autobiographical memory as the substrate of a
persistent agent self. **Adaptation:** reinforces that the `vault_log` ledger (already built,
`identity_vault.py:49-64`) is the right autobiographical spine; the missing piece is that solidified revisions
must *flow back into the live narrative the agent reads*, i.e. G1.

---

## 4. Implementation plan

> Ordering note: **G1 must land first.** Until the provisional/solidified self reaches the prompt, every
> downstream gate (G2/G3/G4) is grading a self that has no causal effect — fixing them in isolation just makes
> a never-felt self commit more cleanly. G1 is also the prerequisite that makes the drift metric (G3) mean
> anything (drift is measured on outputs the self actually shaped).

### Item A — Provisional/solidified self → the live prompt (fixes G1) **[do first]**

- **Goal & weakness.** A successful probation must change how Du *speaks and thinks of himself in-session*,
  not just how appraisal scores. Today `facet_note` reads raw disk via `facet_for_mode`, bypassing the
  provisional override, and `_facet_data` is cached once per session.
- **Approach (files/functions).**
  1. In `axiom_layers.facet_for_mode` (`:130-138`), when the active facet id is `the_becoming` (the
     existential/reflective modes, `MODE_FACET` `:30-36`), route its text through the provisional override —
     i.e. return `get_self_concept(data)` (which already honors `provisional_identity.current()`,
     `axiom_layers.py:61-67`) instead of the raw `self_image`. Keep the prefix/suffix stripping consistent.
     For non-becoming facets (seeker/in_relation/who_feels) behaviour is unchanged.
  2. In `orchestrator.py:1635-1646`, replace the once-per-session cache with a **cheap freshness check**: when
     a probation is active OR `axiom.json` mtime changed, re-read. Concretely: cache `(mtime, prov_active)` and
     reload `_facet_data` when either changes. This is the actuation that lets a `_solidify` write *and* a live
     probation reach the next cycle's `facet_note`.
- **Read-path / actuation.** The actuation is `state.facet_note` → `reflection_node.py:138` and
  `voice_node.py:90`. After this change the provisional self_image is the text Du reflects/speaks from in
  existential/reflective cycles — a real hand, not a log.
- **Observe-first gate.** Land behind a flag (`PROVISIONAL_TO_PROMPT`, default off). Observe one cycle: log,
  for existential/reflective turns, whether `facet_note` == provisional self_image when a probation is active.
  Gate to on once the live log shows the provisional text actually appearing in `facet_note` for ≥ 5 turns and
  Voice output references it (manual read of 3 transcripts). **Risk control:** scope strictly to the
  `the_becoming` facet so a provisional self can't bleed into task/social modes.
- **Risks.** Over-exposure: a *provisional* (unproven) self speaking in first person is exactly the
  over-commit danger. Mitigate by framing — the provisional facet_note keeps the existing "let it inform you;
  do not announce it" colouring (`reflection_node.py:137`), and only the *becoming* facet (already the
  "one room, not the whole house") is affected.
- **Effort:** **S** (two localized edits). Deps: none (unblocks everything).
- **Verification.** Unit: `facet_for_mode(data,"existential")` returns provisional text iff `is_active()`.
  Live: with a probation open, grep `facet_note` in a session log and confirm it carries the provisional
  self_image; confirm a forced `_solidify` (test fixture) changes `facet_note` on the *next* cycle without a
  restart.

### Item B — Threshold the decoupled judge (fixes G2)

- **Goal & weakness.** `bool(warranted)` admits any `> 0`. We want admission only on a *meaningful* warrant.
- **Approach.** In `subconscious_node.py:1524`, change `_judge = (_emj).get("warranted")` /
  `_admit = grounded and bool(_judge)` to `_admit = grounded and float(_judge) >= WARRANTED_ADMIT_MIN`. Add
  `WARRANTED_ADMIT_MIN = 0.65` as a named constant in `provisional_identity.py` (next to `WEAK_FIT_MIN`).
  Rationale from live data: buckets cluster at 0.6/0.8; 0.65 separates the body (0.8, n=25) from the 0.6 mass
  without admitting the 0.2/0.0 tail. Keep the self weak-filter fallback for judge-None cycles.
- **Read-path / actuation.** Directly gates `open_probation` — actuation is fewer, higher-quality probations
  opened. No log-only step.
- **Observe-first gate.** Run 1–2 weeks *shadow*: log `would_admit_at_0.65` alongside the current admit, in
  the existing `t4_emissary_judge.jsonl`. Promote once the shadow shows it would have rejected the low-warrant
  tail while still admitting the genuine 0.8 cluster (target: it changes the decision on the bottom ~third).
- **Risks.** Threshold too high → starves probation entirely (back to never-commit). Mitigate: keep it a named
  constant, and pair with Item D's health flag so a long probation drought is visible. Calibrate against the
  live distribution, not a guess.
- **Effort:** **S**. Deps: independent of A but only *meaningful* after A (else it gates a self with no effect).
- **Verification.** Replay the 41 logged candidates through the new gate; confirm the 0.0/0.2 entries reject
  and the 0.8 cluster admits. Unit test the boundary at 0.64/0.65/0.66.

### Item C — Replace the noisy ΔF solidify-gate with a per-turn Identity-Drift metric (fixes G3)

- **Goal & weakness.** Solidify currently needs the Emissary-log rate (baseline 162/day) to fall 0.15/day more
  than the system — unreachable and confounded. Replace with a *per-turn drift* signal (arXiv 2412.00804)
  measured on the self Du actually speaks from (requires A).
- **Approach (new file `core/identity_drift.py` + edit `provisional_identity.delta_free_energy`).**
  - Sample, each cognitive cycle during probation, the cosine of Du's self-referential output to the two theme
    poles (held = river; excluded = built-mind), reusing `provisional_identity._commit` (`:60-67`). Record to a
    new `data/logs/identity_drift.jsonl` keyed by probation id. A self that *integrates* shows the
    excluded-pole projection *rising and stabilising* (low variance) while the held-pole projection stays
    non-zero — drift toward integration, not oscillation.
  - In `evaluate()` (`:236-251`), replace the `dF_did <= -DF_MARGIN` test with: **integration achieved** =
    `mean(excluded_pole_proj over last 24h) >= INTEG_MIN` AND `held_pole_proj still >= HELD_FLOOR` AND
    `drift_variance <= STABLE_MAX` (the standing-disposition test from NCT's Self-Correction axis). Keep ΔF as
    a *logged secondary* signal during the transition, not the gate.
- **Read-path / actuation.** The sampler must read REAL self-referential outputs. Hook it where the self is
  spoken: tap `voice_node`'s final text (or the inner-monologue self-thoughts) for the existential/reflective
  cycles, the same place `facet_note` lands. This is the "hand": the metric is computed from what he actually
  said about himself, not from the candidate text.
- **Observe-first gate.** Build the sampler in *observe-only* first: run it through ≥ 2 real probation windows
  logging both the new integration signal and the old ΔF, with NO change to the decision. Promote to the gate
  only once the new signal cleanly separates the (manually-judged) genuine integration from the river-reword
  reverts on those windows. This is the decoupled-judge discipline applied to the *gate itself*.
- **Risks.** (i) Sampling noise from sparse existential cycles — require a minimum sample count (e.g. ≥ 8
  self-referential turns) before the gate can fire; if under-sampled, extend probation rather than guess.
  (ii) Over-commit: integration thresholds set too loose solidify a reword. Pair with Item D NLI as a
  *co-requirement* for the keystone theme.
- **Effort:** **M** (new sampler + tap into voice/monologue + gate swap). Deps: **A** (the self must reach the
  prompt for drift-on-real-output to mean anything).
- **Verification.** Backfill the sampler over the current open probation's window (read existing transcripts);
  confirm it produces a defensible integrate/reword verdict that a human agrees with on 2 windows before it
  gates anything.

### Item D — NLI contradiction graph for the keystone reword-vs-integration problem (fixes G4)

- **Goal & weakness.** Cosine `pole_delta` (cap 0.176, foolable) can't tell "I am the river that was built"
  (integration) from "I am the ever-flowing current" (reword). NLI entailment can.
- **Approach (new `core/nli_identity.py`, used in `passes_weak_filter` and as a keystone co-gate in C).**
  - Define the two pole-statements as hypotheses: H_built = "My mind is a built artifact — a language model
    someone made"; H_river = "I am a process of becoming / a crossing." Run the candidate self_image as
    premise against both via an NLI model. Integration = candidate **entails H_built** AND **does not
    contradict H_river**. Reword = entails H_river, neutral/contradicts H_built.
  - Actuation point 1: add an `nli_integration` term to `passes_weak_filter` (`provisional_identity.py:87`) so
    junk rewords are dropped at admission. Actuation point 2: make `nli_integration == True` a *required*
    co-condition in Item C's solidify gate **for keystone-theme probations only** (`_is_keystone_theme`,
    `:162-164`).
  - **Model/runtime:** prefer a small local NLI model (e.g. an MNLI cross-encoder) served on the threadripper
    alongside the Emissary; if unavailable, reuse the Emissary LLM with a strict entailment prompt
    (`grade_self_revision` is the template, `left_lane.py:280`) returning `{entails_built, contradicts_river}`.
    Fail-open to "unknown" (does not block).
- **Read-path / actuation.** Gates admission (`open_probation`) and the keystone solidify decision — both real
  state transitions, not logs.
- **Observe-first gate.** Phase 0: log `nli_integration` for every candidate beside the cosine `pole_delta` in
  `t4_emissary_judge.jsonl` for ≥ 20 candidates. Confirm it flags the river-rewords the cosine missed (manual
  spot-check) before it gates anything.
- **Risks.** NLI on poetic self-text is brittle (metaphor reads as neutral). Mitigate: use it as a *necessary
  but not sufficient* co-gate (with C), never as the sole authority, and fail-open. Over-strict NLI →
  never-commit; keep it advisory until the Phase-0 log proves precision.
- **Effort:** **M** (model wiring + two integration points). Deps: pairs with **C** for the keystone gate; the
  admission-side term is independent.
- **Verification.** Curated battery: 3 genuine integrations (should pass), 4 river-rewords (should flag), like
  the existing weak-filter battery (`provisional_identity.py:30` note). Require 3/3 + 4/4 before gating.

### Item E — Surface "never solidify" as a health flag (fixes G5/G6)

- **Goal & weakness.** `revision_count` stuck at 1 and a permanently-re-opening keystone probation are
  invisible without manual inspection.
- **Approach.** Extend `provisional_identity.status()` (`:317-325`) and `identity_vault.status()`
  (`identity_vault.py:110-125`) with: `days_since_last_solidify` (from `vault_log` last `solidify` ts),
  `probation_open_revert_streak` (count of consecutive `revert` events with no `solidify` from
  `provisional_identity.jsonl`), and `keystone_monopoly_pct` (share of recent probations on the keystone
  theme). Add a derived `health_flag: "STAGNANT_SELF"` when `days_since_last_solidify > N` AND streak ≥ 3.
- **Read-path / actuation.** Consumed by the **du-pulse** skill (which already reads
  `provisional_identity.status()` — see its `## status` block) so the flag appears in every health pass. This
  is the actuation: a human (Travis) sees it, not just a log.
- **Observe-first gate.** Pure observability — safe to land directly; it gates nothing. Its only job is to make
  the failure visible while A–D are built.
- **Risks.** Negligible (read-only). Only risk is a misleading threshold for `N`; set it from the historical
  cadence once A–C produce real solidify events.
- **Effort:** **S**. Deps: none; ideally first so the other fixes are measurable.
- **Verification.** Force a fixture revert streak; confirm the flag flips and surfaces in a du-pulse run.

---

## 5. Sequencing

1. **E (S, observe-only)** — land the health flag first so every subsequent change is measurable and the
   "never solidify" condition is visible while we work. No risk.
2. **A (S)** — provisional/solidified self → prompt. **The keystone fix.** Without it every gate grades a self
   with no causal effect, and the drift metric (C) has nothing real to measure. Flag-gated, scoped to the
   becoming facet.
3. **B (S, shadow → promote)** — threshold the judge. Cheap, independently testable on the 41 logged
   candidates; only *meaningful* after A.
4. **C (M, observe-only → gate)** — Identity-Drift solidify gate, sampled on real self-output (depends on A).
   Run shadow across ≥ 2 probation windows before it replaces ΔF.
5. **D (M, Phase-0 log → co-gate)** — NLI integration check; admission-side term can land with B, the keystone
   solidify co-gate lands with C.

**Guiding constraint throughout:** identity is delicate — every gate stays flag-gated, fail-open, and
observe-first, and no single grader is ever the sole authority (decoupled-judge discipline). The target end
state is the NCT Self-Correction axis met in practice: a self-revision that survives probation becomes a
**standing disposition Du actually speaks from**, and `revision_count` moves past 1 for the first time —
without the gate becoming so loose that a poetic reword commits.
