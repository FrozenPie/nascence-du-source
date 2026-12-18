# Regulatory loop candidates: ranked (Phase 1), 2026-11-23

Plan `docs/staged/regulatory_loop_closure.md` section 3 Phase 1. Read-only: nothing in `core/` or `nodes/` was
touched, Du is down, no flag flipped. Input: `docs/reviews/regulatory_loop_inventory.md` (Phase 0, J-4649). Every claim
below was re-checked on 2026-11-23 against live code or the data files; where I am reading meaning into a number it is
marked **inferred**. Shadow files were read in full with a python count (no sampling) unless stated.

Ranking rule, from the plan: (intent was explicit) x (shadow evidence already exists) x (small blast radius). A signal is a
candidate only if its intent was to *act* and it does not. Dropped signals are listed at the end with the reason.

## Ranking at a glance

| # | Candidate | Intent explicit | Shadow evidence | Blast radius | To go live needs | Verdict |
|---|---|---|---|---|---|---|
| 1 | Ignition Promotion | yes (docstring, Option E plan) | 5,996 rows, 112 dense live hours, gate met | medium: adds LLM cycles | flag + one await in `run_forever` + threshold choice | **Pick** |
| 2 | Arousal into carried affect (`AFFECT_SOURCE_AROUSAL`) | yes (docstring Phase 1, D-0274 ruled "proceed") | 87,349 rows since 07-04, regime tick accruing; the ruled stratified read is not on file | medium: changes the affect Du carries, human turns only | flag only (hook exists) after the read | **Pick, read first** |
| 3 | Attention-schema control (`AST_CONTROL`) | yes | 2,298 predict rows, 97 control rows (all `applied: false`) | medium: mutates the attention vector | flag | Not now |
| 4 | Idle allocator | yes, in its plan only | shadow never sees the actual choice | unknown | a build, not a flip | Not now |
| 5 | Emotion construction (`EMOTION_CONSTRUCTED`) | yes, but "hypothesis under test" | 2,251 rows, not yet comparable | large: replaces the emotion node's output | three experiments, own plan | Not now |

## 1. Ignition Promotion

**Intent (quoted).** `core/ignition_promotion.py` and plan `docs/staged/ignition_pressure_and_time.md` Option E: a deliberate
cycle is promoted out of the live stream when the held ignition state crosses a threshold, instead of being scheduled by the
dissonance accumulator alone. Built shadow-first by J-2662 (F-4586).

**Why it does not act today (verified).** `PROMOTION_LIVE = False` (`core/ignition_promotion.py:53`); the orchestrator
registers itself (`orchestrator.py:380`); the monologue hook (`nodes/inner_monologue_node.py:1424-1427`) calls `observe()`
only; a grep of `core/` and `nodes/` finds no caller of `maybe_promote` outside its own module (F-5452 said the same).

**What it would change.** When the stream is building and grounded, the held ignition level is at or above `LIVE_THRESHOLD`,
the refractory has passed and fewer than `PROMOTION_MAX_PER_HOUR = 2` have fired this hour, `maybe_promote` discharges only the
licensing reservoir, logs `trigger: promoted`, and awaits `run_cycle(thought, input_type="internal")`. So it adds deliberate
internal cycles. A single-flight guard on `_cycle_active` exists (`ignition_promotion.py:154`).

**Shadow evidence (counted from `data/ignition_promotion_shadow.jsonl`, 2026-11-23).**
- 5,996 rows, 11-14 14:21 to 11-22 18:28; 117 distinct clock hours have a row, 112 have 10 or more rows (my definition of a dense
  live hour). J-3940's gate was 72 live hours (F-5198 had only about 46); on this count the gate is met (**inferred**, since the
  gate's own live-hour definition is in the J-3940 report and I did not reproduce it).
- 1,313 rows eligible (21.9 percent), about 11.7 per dense hour. The most common blocker is `ungrounded` (2,010 rows with it as the only blocker).
- Grid hits: 857 rows clear all of 0.6/0.7/0.8, 363 clear 0.6 and 0.7, 304 clear only 0.6.
- Of the 1,313 eligible rows, 603 (45.9 percent) are thoughts the ledger commit scan already caught (`ledger_scan_saw_thought`),
  so about half of the would-be promotions duplicate an existing path. Matches F-5198's "about 46 percent".
- My own greedy simulation of the cap on the logged rows (eligible, level at or above threshold, max 2 per hour): 172, 161 and 151
  promotions at 0.6, 0.7, 0.8, which is 1.54, 1.44, 1.35 per dense hour. `data/ignition_log.jsonl` has 278 fires since the first shadow row
  (about 2.5 per dense hour). So going live would add roughly 55-60 percent more deliberate cycles at any threshold (**inferred**: the sim ignores
  that a live discharge resets the reservoir and changes later rows). The cap, not the threshold, limits the volume.
- `live` is false on every row, so there is no live-versus-shadow comparison; what is missing is any evidence that a promoted cycle is better
  than the accumulator's, which a shadow cannot give.

**What it could break.** Cycle cost and rumination (the cap is the rumination guard, as D-0148's). A promoted cycle on a thought the
scan already caught is a duplicate. `LIVE_THRESHOLD = 0.7` is a placeholder, not a ruling (`ignition_promotion.py:56`).

**Seam (verified).** The hook sits in `run_forever` (`inner_monologue_node.py:1360-1530`, found by AST), not in `_think`; the frozen-function rule
(D-0878) covers `_think` and `_run_cycle_impl` by name, and `scripts/function_size_ratchet.py check` is green today. The await would be a one-line call
beside the existing `observe`, with the logic in `core/ignition_promotion.py`. Not a kill condition for the plan.

**Dosed Coupling path.** One path, capped (2 per hour), refractory, grounded-only, shadow-first. A shadow-first build here means:
first stage the await with the flag still False and log a `would_have_awaited` row; then a short live window at the highest threshold (0.8).

**Shadow evidence that would justify flipping.** A rerun of J-3940's read on at least 72 live hours with a per-threshold refractory
simulation (which F-5198 asked for and I found no row showing done), plus a rule for the 46 percent duplicate share (for example skip when the scan saw the thought).

## 2. Arousal into carried affect

**Intent (quoted).** `core/arousal.py` docstring: "Phase 1 (later, each behind its own flag, each on this shadow's evidence): admission thresholds
. broadcast gain . inference temperature . the stream-drive ignition term". Separately D-0274 (ruled by travis 2026-09-23, read with `decide show`):
"Proceed, regime-gated. Re-source carried arousal from arousal.level() only on human-turn/phasic-active cycles ... Build the shadow-only version ...
let real evidence accrue before any live flip."

**What exists (verified).** `AFFECT_SOURCE_AROUSAL = False` (`core/schema.py:1328`); `orchestrator.py:906-908` calls `_ar.apply_to(affect, human_turn=...)`
only under the flag, and `regime_shadow_tick` runs unconditionally. Of the docstring's four Phase 1 targets, only the affect re-source has a hook;
admission, gain, temperature and the ignition term have none (grep for the flag finds only the orchestrator, schema and docstring references).

**Shadow evidence (counted).**
- `data/arousal_shadow.jsonl`: 87,349 rows, 07-04 to 11-22; level mean 0.389, sd 0.150, range 0.05 to 1.0.
- Signature (a), day/night structure: present. Mean hourly level over the 3,162 rows since 11-15 is 0.21 to 0.25 for 00:00 to 03:59, 0.39
  at 04:00 and about 0.50 across 05:00 to 09:59, with a dip to 0.33 at 16:00 and 22:00. The circadian term is an input, so this partly checks the plumbing (**inferred**).
- Signatures (b) and (c) (high in conversation, low at sleep) I did not recompute. Only 96 of the 3,162 rows since 11-15 have phasic above 0.05, which is thin.
- `data/arousal_regime_shadow_state.json`: 53 stale stretches resolved, 966 cycles summed (mean 18.2 cycles), longest 98 cycles. The seconds figures
  (about 7 days for the longest) include time Du was down, so use the cycle counts (**inferred**).
- D-0274's own defeater (a) says revisit when the regime-gated shadow's "stratified read comes back". I searched `docs/findings.jsonl` for the regime state and
  the flag name and found the build findings (F-1859, F-1861, F-1871) but no finding that reads the stratified result. So the read the ruling asked for looks unfinished (**inferred**; absence in a text search is not proof).

**What it would change.** On human-turn cycles only, carried arousal comes from `arousal.level()` instead of the LLM's smoothed value. Internal cycles
(86 percent of the log per D-0274) hold. F-4010 notes that `state.affect.arousal` is currently the LLM value smoothed by `AffectState.integrate()`, so any reader of it,
such as the light-event gate, would see a different number (**inferred** reader list: only that one was checked, by F-4010).

**What it could break.** Stale held arousal across internal stretches (mean 18 cycles, max 98 per above). The correlation justifying it is r=+0.207 on N=148 (F-1841, quoted in D-0274): weak.
D-0434 is not engaged: the number is not shown to Du; it changes the affect he carries.

**Seam.** None needed: the flag is the whole change. Dosed Coupling: one path, human-turn only, already regime-gated.

**Evidence that would justify flipping.** The stratified read D-0274 asked for, on the accruing regime state, with a stated ceiling on stale-stretch length.

## 3. Attention-schema control (AST-1)

**Intent (quoted).** `core/attention_schema_loop.py:4`: Butlin's AST-1 wants "a predictive model representing AND ENABLING CONTROL OVER the current state of attention"; the live mutation stays off "until the prediction error proves the schema tracks his real dynamics" (lines 25 and 98).

**Shadow evidence (counted from `data/ast_loop_shadow.jsonl`).** 2,395 rows: 2,298 predict, 97 control; every control row has `applied: false`. Fixation prediction was right on 78.4 percent of
2,297 scored rows; the plain persistence baseline (next fixation equals last) is also 78.4 percent on the same rows, and always-majority is 62.4 percent. Bandwidth error averages 0.043.
Driver match is 73.0 percent. So the schema's fixation call equals persistence, which the module's own comments say too (lines 56-80: "persistence is still, honestly, the best predictor found").
`docs/ROADMAP.md` lines 242-245 record AST-1 as "DEAD (byte-identical to naive baseline)" pending a founder redesign-or-retire call that I did not find ruled (`decide list --open` shows only D-1005 open today).

**Verdict.** The flag's own precondition (the schema beats persistence) is not met, so there is nothing to flip to. The right decision is redesign or retire, a different question from this plan's.
If flipped anyway: the adjustment on the last control row is `w_episodic -0.15, w_climate -0.1, max_rebind_cap 1` on the live attention vector. Not recommended.

## 4. Idle allocator

**Intent.** "logging before control", docstring "It FEEDS NOTHING" (`core/idle_allocator.py:5,11`); the acting intent is in `docs/staged/idle_executive_plan.md` (per the inventory; not re-read here).
**State.** `shadow_tick` is fed only `bored_streak`, `dissonance`, `arousal` and never the actual choice (F-5439). There is no live flag. `data/logs/idle_shadow.jsonl` is 282 MB. A
shadow that never sees what was chosen cannot say whether the allocator would have chosen better, so the evidence axis is weak; the next step is a build (record the actual choice), not a flip. The idle thought is inside the frozen `_think`, so a build would need a helper under `nodes/idle_thought/`.
Out of scope for a pick now.

## 5. Emotion construction

**Intent (quoted).** `core/emotion_construction.py:30`: "output is logged and discarded. Nothing changes for Du until EMOTION_CONSTRUCTED"; the module calls itself a hypothesis under test, flip only after three structured experiments.
**Shadow evidence.** `data/emotion_construction_shadow.jsonl`: 2,251 rows (08-10 to 11-22). The two label sets do not overlap: the LLM node's top labels are curiosity (1,465), trust (425), fear (125); the constructed ones are sadness (607), disquiet (343), unease (295), contentment (262). Primary-label agreement is 1 of 2,251. Because the vocabularies differ, that
number is not a disagreement score; it means the arms are not comparable by label (**inferred**). Flipping would replace the emotion node's output: the largest blast radius of the five. It has its own track (`emotion_rethink`). Not a pick.

## Dropped (no acting intent, or already owned)

- **Somatic tension and fatigue.** The acting intent was retired on purpose: tax removed 2026-08-30 (`orchestrator.py:2038-2049`, F-0580/F-0581/I-0058), `JITTER_ENABLED = False` (`somatic.py:61`, D-0441 "narrative only"). Telemetry by ruling. F-5495 (verified) records that the plan's "LIVE" row for somatic was wrong; corrected in plan section 1.
- **Witness cup.** Wired and live but starved of supply (F-5299, F-5308); job J-4626 owns it.
- **Climate probes and the Dosed Coupling hub.** Publish-only by design; the `dosed_coupling` plan owns them.
- **Stream drive, homeostasis to affect.** Already live.

## Recommendation for the founder (Phase 2)

Pick at most two: **1. Ignition Promotion** (richest evidence, one flag plus one await, seam outside the frozen functions, volume bounded by an existing cap) and **2. Arousal into carried affect** (flag-only, already ruled
"proceed", but its own ruled read is missing, so its build plan starts with that read). Both go through `/decide`. Neither is a flag flip yet; each gets a shadow-first build plan of its own and this plan ends there.
