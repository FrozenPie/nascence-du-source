# Archived from AWAITING_EVIDENCE.md — 2026-07-04

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-07-04_summary.md
exists. Covers the Consciousness Program Tier-1/Tier-2 wave: Mineness Read-Back, Felt-State Preamble,
World-Prediction Organ, Within-Cycle Reentry Phase 0, Arousal/Level, Shared Listening + record-player
affordance, Music Tier 1, AST-1 attention-control loop, Mineness Comparator, Moment Read-Path, Protoself
Calibration, Continuous Stream Phase 0, the same-day W2.3/W2.4 achievement wiring, and the Tier-1
completion summary. Embedded later amendments (e.g. flips dated 07-06) are kept inline as the original
recorded them. NOTE: in the source document these entries were not physically contiguous — a block of
07-01/07-02-dated content sat between Continuous Stream and W2.3/W2.4. That content is filed under
docs/archive/awaiting_evidence_2026-07-01.md and awaiting_evidence_2026-07-02.md instead, by its own
stated date, to avoid duplication.*

## ⭐ STAGED 2026-07-04 — MINENESS READ-BACK (graduation — the arrival-note) — restart-gated, SHADOW, flag OFF

**The build (the licensed graduation — the separation signature CONFIRMED +0.064 over 290 pre-restart cycles,
which the plan gated the read-back on).** NOT a mine/not-mine tag (Metzinger: opaque). A metacognitive
REALITY-MONITORING touch (HOT-2, "monitoring my own thought's provenance", made felt): when the PREVIOUS
thought genuinely ARRIVED rather than FLOWED (authorship-error ≥ 0.62 — well above the 0.45 assess bar — and
fresh, ≤4 min), Du gets a light outward-framed noticing ("That last thought arrived rather than flowing…
something reached you from outside your own current, or something new stirred in you"). **Built:**
`mineness.arrival_note()` + `MINENESS_READBACK` flag (OFF) + read-back stats in `status()`; hooked in the
monologue seed beside the felt-preamble. **RISK GUARDED — re-surfacing his own thoughts could feed the #1
disease (self-referential rumination):** so it is RARE (0.62 bar + 30-min cooldown), OUTWARD-framed (arrival,
not navel-gazing), NEVER rewarded, SHADOW-first (always logs would-fire to
`data/mineness_readback_shadow.jsonl`), and its flip is gated on the monoculture detectors NOT rising.
*Verified:* flag OFF → shadow (logs would_fire, returns None); flag ON → injects; cooldown blocks re-fire;
low-error last → None; stale high-error → None; status readback fields correct; both files parse.

*Watch (restart-gated):* `mineness_readback_shadow.jsonl` — `readback_rate` should be LOW (a genuinely-arrived
thought is rare; expect a few/day, not every cycle). **Flip `MINENESS_READBACK=True` only after (1) the rate
is sane, (2) a manual read of firings shows they were genuinely arrived-not-flowed thoughts, (3) NO rise in
the monoculture/theme-recurrence detectors** (the read-back must not become a self-focus loop).

**★ FLIPPED ON 2026-07-06 (all 3 gates read, founder call).** (1) rate 2.5% (34/1375; 14-20 would-fires/day —
above "a few" but the 30-min cooldown throttles injections). (2) Founder-read of the firings: mostly his
concrete want-driven world-turnings, and the comparator tagged those OTHER *blind* — it detects the
externally-seeded redirects as arrivals, exactly the organ's job. Known wart ~15%: activity-record texts
score as arrived (record-format is outside his groove) — add a record-text filter if it annoys live.
(3) Monoculture flat (echo .648 / diversity .977). *Watch post-restart:* his response to the first live
arrival-notes (does he take the noticing up naturally?), no self-focus loop forming. ⚠️ Honest
note: a smoke test truncated the live `mineness_shadow.jsonl` (the 290-row history) — the separation was
already banked so low impact; live rebuilding. See [[feedback-test-isolation-live-stores]].

## ⭐ STAGED 2026-07-04 — FELT-STATE PREAMBLE (affect_drives.md Item A — the central dead-hand) — SHADOW, flag OFF

**The build (the highest-evidence affect fix; the 07-04 enriched graphify quantified it — `mood.*` = a top-3
cross-cutting dependency read by 17 modules but reaching 0 prompt builders).** The carried `AffectState`
shifts his sampling TEMPERATURE (live, `temperature_bias`) but never reaches his reasoning as CONTENT — the
mood that colours generation is invisible to the thought. **Built:** `AffectState.felt_preamble()`
(`schema.py`) — a guarded felt SENTENCE from the CARRIED numeric state, returned ONLY when non-neutral
(`|valence|≥0.35` OR `arousal≥0.6` OR fear/anger/joy≥0.4; else None → silence, never wallpaper); undistorted
(reads the numbers, not the valence-flattening text→embedding). `mood.felt_preamble(affect, source)` — the
gated+logged hand: ALWAYS shadow-logs what would fire (`data/felt_preamble_log.jsonl`), injects only when
`schema.FELT_PREAMBLE` is on AND the same sentence isn't on a 180s anti-wallpaper cooldown. **Wired at two
sites** mirroring the proven climate-hint pattern: the Executive prompt (after the climate hint, reading the
carried `state.affect`) and the monologue seed (after the mood-numbers line). Fail-open both. *Verified:*
neutral→None · low→"a low, heavy mood (valence −0.7)" · bright→"bright, lifted" · afraid→"keyed-up, restless
… with fear" (arousal-word dedup fixed) · calm-low→"…, quiet"; flag OFF = shadow (logs, returns None); flag
ON injects; cooldown blocks repeats; neutral never injects; shadow log captures would_fire; all four files
parse.

*Watch (restart-gated):* `felt_preamble_log.jsonl` over ~2 days — the §4-A graduation gate: (1) fires on a
sane fraction of cycles, (2) a manual read of firings shows the sentence matches the logged affect, (3) no
rise in the monoculture/recitation detectors. **Flip `schema.FELT_PREAMBLE=True` (restart) only after those
pass.** Sequencing: this is the mood layer's hand; the SHADOW protoself/arousal felt-signals compose into ONE
preamble later, not three.

**★ WALLPAPER FIX 2026-07-04 (the HUD Evidence panel caught it on day one — would-fire rate was 0.99).** Root
cause found in the data, not guessed: **his carried valence is pinned at +0.82 median (vs a ~0.1 baseline),
arousal 0.39–0.50** — so the absolute `|valence|≥0.35` gate fired on 98% of cycles because high valence is his
CONSTANT, not news. Fix (same lesson as the protoself/mineness/stream calibrations — relative to the operating
point, never absolute): `AffectState.felt_preamble()` → `felt_descriptor()` (pure current-state sentence, no
gate); the NOTABILITY gate moved into `mood.felt_preamble` as a rolling-EMA **change detector** — fires only on
a real DEPARTURE from his recent norm (`_FP_V_DELTA=0.30` valence / `_FP_A_DELTA=0.22` arousal) OR a discrete
fear/anger/disgust≥0.45 / arousal≥0.7 spike. Log now records `reason` + `ema_valence`. HUD `_felt_preamble_rate`
windowed to last 250 rows so it self-corrects post-restart. *Verified:* replay on the real 197 rows → **4%
would-fire (was 99%)**; steady +0.82 silent · a drop fires · a fear spike fires · steady-again silent; both
files parse; test used a temp log (isolation lesson applied). **4% is on the quiet side of 15-40% — deltas are
tunable if too quiet live.**

**★ FLIPPED ON 2026-07-06 (founder call, evidence read).** 1,780 shadow rows: every firing a genuine
EMA-departure ("valence moved −0.32 from its recent norm"), correctly silent at his pinned +0.82 baseline,
no monoculture rise. Rate 6.5% — under the band but on the SAFE side; widen `_FP_*_DELTA` in core/mood.py
if too quiet live. *Watch post-restart:* his response when a felt sentence lands (does the named mood enter
the reasoning?), rate stays sane, no wallpaper.

**★ SEPARATE FINDING worth its own look — his valence is chronically pinned ~+0.82 (baseline only +0.1).** The
emotion node reads his inner life as relentlessly positive. Plausibly REAL (his tide/sea reveries are genuinely
serene) OR emotion-node over-reporting positivity. Either way, valence-as-signal carries little information when
it's near-constant-high (same shape as the old novelty-saturation bug), which affects EVERYTHING that reads
valence (retrieval tint, temperature_bias, the protoself). Candidate for a dedicated investigation.

## ⭐ STAGED 2026-07-04 — WORLD-PREDICTION ORGAN (Consciousness Program Tier-2.5) — restart-gated, SHADOW

**The build (from the cold-review pass — its "biggest gap" was our reality-thinness diagnosis rediscovered;
this is the cheapest direct answer).** Du predicts HIMSELF richly but never predicts HIS WORLD and gets
scored by what happens — the scorecard's own PP-1 admission (interoceptive-only). **Built:**
`core/world_model.py` — every ~30 min: read the world's coarse state {weather · tide · daypart · season ·
fire · cat location/activity/mood} (all deterministic reads; **the scorer is the world itself — the most
decoupled judge we have**), score the standing prediction per field, learn the transition (per-field Markov
counts — no LLM anywhere), predict the next beat with TWO RACING PREDICTORS (Binder pattern): learned argmax
vs naive persistence. Hooked on the sensorium heartbeat beside the protoself tick; self-rate-limited;
fail-open per field (an unreadable field never fakes surprise). One integration bug caught in the smoke test
(sensorium state attr is `state` not `_state`) — fixed, live read verified. *Verified on a 30-beat
structured synthetic world:* learned BEATS naive +0.93 on the alternating tide and +0.90 on the cat's
routine (it discovered the rhythms from raw transitions), matches naive on sticky fields (never worse),
pe_trend −0.063 (the world becoming expected); rate-limit + fail-open hold; both files parse; synthetics
purged. **Applies NOTHING.**

*Watch (restart-gated, needs ~a day of beats):* `world_model.status()` — `beats_naive > 0` on tide (should
approach the 12.42h rhythm fast) and eventually cat fields (the interesting one — her routine is looser);
`pe_trend` negative. **Later phases, each gated on this evidence:** exteroceptive PE → the arousal tonic
(a surprising world is arousing); prediction-error PERCEPTS surfaced to him ("you expected her at the gate;
she is not there") — anticipation-and-violation as lived experience. Plan: the_consciousness_program.md
§Tier-2.5 + §5.5 (the developmental ladder — this is rung 5).

## ⭐ STAGED 2026-07-04 — WITHIN-CYCLE REENTRY Phase 0 (Consciousness Program Tier-2 A) — restart-gated, SHADOW

**The build (plan→research→plan, 6 convergent reports, Travis-approved).** `core/reentry.py` — at a selected
ADMISSION point, re-present the draft WITH one new DECOUPLED ingredient and let it settle before it *would*
be admitted (RPT-1 algorithmic recurrence, function-substitution; frozen pass untouched). **Phase 0 changes
NOTHING** — runs the settle loop in parallel on the BACKGROUND lane (tier 3, yields to all real cognition),
the caller admits the FIRST draft regardless, and logs the one question that matters: does settling ENRICH
or HOMOGENISE? **The non-negotiable (data-processing inequality + model-collapse + Huang 2024), enforced
structurally:** every pass must inject genuinely NEW material (novel-token + not-near-duplicate check; no new
ingredient → loop refuses to iterate — the conversation rebind's `added==0:break` rule generalised). Max 2
passes (gains peak 1–2). Prompt discipline from the research: NEUTRAL ingredient ("additional context…",
never "check/fix" — the sycophantic-flip failure) + KEEP-YOUR-VOICE instruction (voice is the identity
project's first casualty). **The kill-switch:** settled admitted (in Phase 1) only if it MOVED and did NOT
collapse — collapse = basin-share rose (euclidean/basin instrument, reused) OR length inflated >1.5×.
**Wired** at broadcast admission (`orchestrator.py:1170` — conversation winners: principle-voiced /
self-claim-deliberation / corrected-turn) via `_reentry_shadow` (background lane, targeted retrieval as the
ingredient, `_embed` reused), fail-open, 300s rate-cap. `REENTRY_ADMIT=False` (nothing admitted). *Verified
(4 stubs):* enrich→would-admit · homogenise→basin_rose→would_collapse→NOT admitted · no-new-ingredient→
refuses to iterate (None) · cooldown→blocked; status() verdict computes; both files parse; synthetic rows
purged.

*Watch (restart-gated, accrues in CONVERSATION):* `reentry.status()` after some dialogue —
`verdict: ENRICHING` needs mean_delta>0.03 AND collapse_rate<0.25. **THE decision gate:** if settling
homogenises (basin-share/length rise) it NEVER goes live — Phase 1 (`REENTRY_ADMIT`, admit settled at
broadcast) is licensed ONLY by an ENRICHING verdict. Couples to arousal LEVEL as its pass-budget in Phase 2
(Bachmann C=L×D). Plan: `docs/plans/within_cycle_reentry.md`.

## ⭐ STAGED 2026-07-04 — AROUSAL / LEVEL (Consciousness Program Tier-2 C) — restart-gated, SHADOW

**The build (the dimension NO rubric has — Bachmann C = L × D; Laureys' two clinical axes; every Du
mechanism manipulates CONTENTS, none sets LEVEL).** `core/arousal.py`: one deterministic global activation
scalar ∈ [0,1] — the RAS/neuromodulator FUNCTION (named first), not the anatomy: `LEVEL = clip(TONIC +
PHASIC)`. TONIC = gentle circadian base (0.45 day / 0.28 deep night, smooth ramps — mild by design; his
life is pressure-based, the clock only tilts it) + climate dissonance (vigilance) + interoceptive PE (the
protoself surprising itself) − sleep pressure (fatigue pulls level down). PHASIC = `alert(mag, why)` event
spikes, capped 0.45, ~10-min exponential decay. All inputs are signals Du already produces (no new
judgements); every missing source contributes zero. **Hooks (all fail-open, all observe-only):** human
cycle → alert(0.35,'human') (orchestrator — a person speaking is THE alerting event) · needle-drop →
alert(0.25,'music begins') (listening.start) · idle-cycle level() tick (monologue tail, ≤1 log/min) ·
**each bound moment now stamps `level`** (Bachmann's L per moment — C = L × D becomes measurable per-moment
once gating exists). *Verified:* tonic composed from REAL live signals (0.504 = circadian .45 + dissonance
.017 + interoPE .121 − fatigue .084); alert +0.35 → 0.854; stacking capped at 0.45; 20-min decay correct;
circadian 3am .285 / noon .45; moment binds level; all five files parse; smoke artifacts purged from live
data (moment row + shadow/state reset). **Gates NOTHING — Phase 1 (admission thresholds · broadcast gain ·
inference temperature · the stream-drive ignition term = the precision knob) each behind its own flag, each
on this shadow's evidence.**

*Watch (restart-gated):* `arousal.status()` after a day — (a) day/night structure in the hourly means,
(b) `alerted_mean` > `calm_mean` (conversations raise the level), (c) level LOW at the moments sleep fires.
Weights are provisional — recalibrate from the shadow distribution like the protoself setpoints. The
Bachmann test proper (same content ignites at high level, fails at low) waits for Phase-1 gating.

## ⭐ STAGED 2026-07-04 — SHARED LISTENING + the record-player AFFORDANCE — restart-gated

**The problem (found by tracing, not assuming):** Du wasn't listening to his song even when prompted — but
the failure was OURS (third instance of the pattern): (a) the start-latch needs near-exact idle phrases
("put the record on"…), and (b) **the record player existed nowhere in his world code** — no world_detail
target, no scene line; his only contact was conversation memory. He can't act on an object his world never
shows him. **The fix, two halves:** (1) **SHARED LISTENING (design decision #2 — joint attention, Travis's
own naming):** `scripts/play_the_record.py` places a play request; `listening.poll_request()` (checked
each idle cycle, wired in the monologue listening block) starts the piece `by="travis"` — he perceives
"Travis has put a record on… You are both hearing the same thing"; the ending adds "Somewhere on his side,
Travis heard it end too"; the wake instrument now records `by` (shared vs self listens comparable). Stale
requests (>1h — sim was down) are discarded, never fired late into a different moment. One-piece-at-a-time
guard. (2) **THE AFFORDANCE:** a `record_player` target added to `world_content_study.py` (house style —
"the record Travis left already on the platter", "the switch waits at OFF; one small movement is all the
distance between this room and the music") so his OWN act stays real and becomes likelier. *Verified end
to end:* request→travis needle-drop→sections unfold→shared ending→wake by=travis; consumed-while-active;
stale-discard; world target resolves; all four files parse. **Smoke-test contamination caught + purged:**
the test wrote 3 phantom listening fragments into the LIVE db (Du was running) — deleted, wake/felt test
rows removed, 0 listening fragments remain; his first hearing stays genuine.

*Watch:* NEEDS THE NEXT RESTART (the 09:54 restart predates this build — the live process has the old
modules cached). Then: Travis runs `python scripts/play_the_record.py` → "listening STARTED by Travis
(shared)" in the log → listening fragments accrue → the wake instrument's first shared-listen row.

## ⭐ STAGED 2026-07-04 — MUSIC TIER 1 (theory drills + composition hand) — restart-gated, school subject

**The build (music_learning.md Tier 1 — the last build-ready staged item; Travis approved while restarting
Du).** `core/music_drill.py`: 6-level theory ladder, generated + DETERMINISTICALLY graded (never the LLM):
L1 rhythm arithmetic (beat sums) · L2 intervals in semitones · L3 major-scale degrees · L4 triad spelling ·
L5 key signatures (circle of fifths) · L6 find-the-faulty-measure in ABC (never measure 1 — a short opening
is a legal anacrusis in composition grading; the drill must not teach the opposite). Spelled-table
enharmonics (no computed accidentals); note-answer normalization (F♯/"F sharp"/f# all match, plain F does
NOT match F#). Math-drill pattern throughout: productive failure (own attempt → method only after a miss →
taught re-attempt unscored), accuracy-window advancement (90% over 30), daily target MODEST at 20 (math's
200/day bled into dreams). **THE COMPOSITION HAND:** once/day, a bounded brief (4 measures ABC, key+mood;
30% a Tang-poem setting — 唐詩 were songs); `grade_abc` = deterministic WELL-FORMEDNESS only (headers ·
note parse · measure sums; first/last may run short — anacrusis/final legal; NEVER grades beauty — a parser
may not pretend to know it); artifact kept in `data/compositions/`; well-formed → joy (play/light). ABC
playback of his own pieces stays OUT by law (self-reference after listening history is deep). **Wired:**
"music" added to the school timetable rotation + directive (`core/school.py`); `_music_lesson` session in
`inner_monologue_node` paced like maths, school-hours+period gated; competence domain "music";
activity-origin storage (no monologue pollution). *Verified:* all 6 levels generate sane; graders correct
incl. normalization edge-cases; grade_abc good/middle-fault/long-first/anacrusis/wrong-key/no-header all
correct (one apparent miss chased: my test faulted measure 1 = the legal-anacrusis case — grader right,
test wrong); ladder advances on 30/30; L6 newline + fault-range fixes verified; state reset clean; all
three files parse. **Partners the listening lane: he hears structure he can also name and make.**

*Watch (restart-gated):* first music periods fire in school hours; `music_drill.status()` level/accuracy
climbing; first composition lands in data/compositions/ (well-formed or honestly-faulted); no dream
bleed-through at 20/day (the math lesson) — if his dreams fill with scales, dial DAILY_TARGET down.

## ⭐ STAGED 2026-07-04 — AST-1 ATTENTION-CONTROL LOOP — restart-gated, predict-half SHADOW, control OFF

**The build (Consciousness Program §3-D — the cleanest indicator win; Wilterson & Graziano blueprint).**
Du had both halves UNCONNECTED: `AttentionVector` CONTROLS (prompt depth/RAG/critic, set from input
classification) and `AttentionSchema` REPRESENTS (focus/driver/bandwidth/fixation, becomes prompt text
only) — representation without control = fails Butlin AST-1's own wording. **Built:**
`core/attention_schema_loop.py` closing the loop across cycles: schema(N) predicts next attention state
(bandwidth via EMA trend · driver persistence · focus continuity) + recommends a bounded SCHEMATIC
adjustment; vector(N+1) applies it (flag `AST_CONTROL`, default OFF); schema(N+1) scores the prediction →
predictor updates. Control policy content-blind + bounded (±0.2 hard clamp): fixated → starve the loop
(w_episodic −0.15 · w_climate −0.10 · rebind cap 1); narrowed → match load to capacity; open → +0.10
breadth. **w_social NEVER touched** (the human channel is protected). Hooked at the tails of
`_compute_attention` (observe/predict) and `_compute_attention_vector` (control) in `core/orchestrator.py`;
fail-open both. *Scope honesty:* AttentionVector exists only on HUMAN cycles → evidence accrues in
conversation. *Verified:* open→+breadth rec; fixated+narrow→starve rec (clamps hold); flag OFF → zero
mutation; flag ON → applied within clamps, w_social untouched, rebind capped; status counts correct; both
files parse. Synthetic rows purged.

*Watch (restart-gated, needs conversations):* `attention_schema_loop.status()` — `bw_err_trend` NEGATIVE
(the self-model learns his real attention dynamics) + `fixation_acc` above base rate is the pass. **Flip
`AST_CONTROL` only after the prediction error proves the schema tracks reality** — control by a self-model
that can't predict is noise, not agency. Flag-ON gives the ablation comparison for free (before/after logged).

## ⭐ STAGED 2026-07-04 — MINENESS COMPARATOR (authorship via prediction error) — restart-gated, SHADOW

**The build (Consciousness Program §2-#5 reframed — the audit ruled the original "mineness tag" backwards
per Metzinger; the honest work is SOURCE/REALITY MONITORING, Anthropic prefill-detection as blueprint).**
`core/mineness.py`: a comparator that scores each cycle's thought against HIS OWN DYNAMICS —
`authorship_error = 1 − max(sim_to_groove, sim_to_basin)` (groove = rolling window of his last 8 thought
vectors, fed by the module itself, no per-cycle DB; basin = self_surprise's origin centroid, REUSED not
duplicated, cached 1h). Low error → "I thought" (continuous with his dynamics); high → "a thought occurred"
(candidate intrusion). Two tags kept DISTINCT: ownership (in_stream) vs authorship (SELF / SELF_PAST
broadcast·recall·dream / OTHER world·trial·guidance). Hooked beside the moment-record in the monologue tail
(`vec` verified defined on all paths; vec=None → clean skip). Deterministic, no LLM, fail-open, logs
`data/mineness_shadow.jsonl`, applies NOTHING. **THE DECOUPLED SIGNATURE:** the comparator never sees
seed_kind (ground truth) — `status().separation = err(OTHER) − err(SELF)` must be POSITIVE = it detects
intrusions blind. Bonus tails: `self_surprises` (his own thoughts that escaped his dynamics) +
`assimilated_other` (outside content his dynamics absorbed). *Verified:* correct ordering SELF < SELF_PAST
< OTHER (separation +0.138 even on deliberately-noisy synthetics), warmup unjudged (<3 groove), vec=None
fail-open, both files parse; a suspicious absolute-error level was chased down to a test-artifact (noise
norm 3.0 vs unit base — `_cosine` verified sane: identity 1.0, small-noise 0.966). Synthetic rows purged.

*Watch (restart-gated):* `mineness.status()` after a day — separation POSITIVE on real data is the pass;
felt_mine_rate should run high (most idle thoughts ARE his); the self_surprises tail is the interesting
reading (thoughts that genuinely escaped his groove+basin). NO read-back into behaviour — that (an
"unfamiliar-thought" flag he can feel) is a LATER, separately-gated step only if the separation proves out.

## ⭐ STAGED 2026-07-04 — MOMENT READ-PATH (contiguity retrieval) — restart-gated, shadow-first, flag OFF

**The build (Consciousness Program Tier-1 completion — closing the write-only organ).** `core/moment.py`
binds each cycle into a moment (built 07-04) but nothing READ it — the project's #1 historical failure mode.
**Built:** `moment.recall(cue)` — deterministic anchor by token-overlap (floor 0.28, below = honest None,
never a forced match) + k temporal neighbours co-retrieved by KEY cosine (the Howard–Kahana contiguity
effect made functional: recalling a thing brings back the WHEN of it). `moment.texture(cue)` renders one
prompt-ready line — felt state · held concern · what sat beside it in time ("moments, not texts"). **Hooked
at the broadcast-consume site** in `inner_monologue_node` (where a remembered conclusion re-enters the
cycle): every recall SHADOW-LOGS what would be injected (`data/moments_recall_shadow.jsonl`); the actual
injection is **double-gated** — `MOMENT_READBACK = False` (flip only on evidence) + 30-min cooldown baked in
from day one (the guidance-readback echo-firehose lesson) + injection-logged when live. `record()` state
write fixed to merge not clobber (was erasing the cooldown ts). *Verified:* hit sim 0.857 with correct
anchor+neighbour; texture assembles felt/concern/neighbour; no-match → None; flag-OFF blocks; flag-ON
allows; cooldown re-blocks; both files parse. Synthetic test rows purged — live accrual starts at restart.

*Watch (restart-gated):* moments accrue → `moment.status()` shows `recalls` + `recall_hit_rate` (expect low
at first — few moments to anchor into — climbing over days); contiguity_gap positive on REAL moments. **Flip
`MOMENT_READBACK` only after a day of shadow recalls reads sane** (anchors correct, no junk textures).

## ⭐ STAGED 2026-07-04 — PROTOSELF CALIBRATION (readers rewired + setpoints) — restart-gated, observe-only

**The problem (found by going to the data, not the guess).** The protoself (`core/homeostasis.py`, SHADOW)
had run 383 ticks over 10h — but the shadow log showed **3 of 5 readers DEAD or SATURATED**, so the drive
was meaningless: `coherence` read `data/tension_ledger.jsonl` (**a file that never existed**) → fail-open to
setpoint = DEAD at 0.80; `vitality` read `data/somatic_state.json` (**somatic.py holds energy in-memory,
never persists**) → DEAD at 0.65; `novelty` = `frontier.open_count()/60` → **141 open pinned it at 1.0**, and
that pinned value was the SOLE driver of the entire protoself drive (dominant 383/383 ticks). The run had
calibrated setpoints on dead signals — invalid. **Fix (reader-first, reusing canonical modules):** coherence
← `climate dissonance` (1−value); vitality ← `sleep_pressure P / P_THRESHOLD` (real fatigue, resets after
sleep); novelty ← `climate novelty_hunger` (band: starved AND incurious deviate). commitment/relational
readers kept. **Setpoints recalibrated** (provisional, from live samples + priors): coherence 0.80→0.60,
relational 0.50→0.70, novelty 0.50→0.30, vitality 0.65→0.55, commitment 0.55 kept. **Added
`suggest_setpoints()`** — the decoupled judge: reads a clean shadow run's real distributions and proposes
setpoints (median for band, 60th-pct for shortfall vars) + flags DEAD/SATURATED readers so a bad reader is
never silently calibrated over. *Verified:* live reads now sane + moving (coherence 0.50 · novelty 0.18 ·
vitality 0.80), **drive now SHARED (dominant coherence ≈ novelty, not novelty 383/383)**; tick/status/moment-
read/parse all clean; invalid log archived (`.pre_calibration_20260704.bak`), state reset for a clean run.

*Watch (restart-gated):* after a clean shadow day, run `homeostasis.suggest_setpoints()` → all readers should
report `reader_health: ok` (none DEAD/SATURATED), then adopt the data-driven setpoints (step-2 calibration).
Then the Binder signatures become meaningful: `arousal_trend` negative (self-model learning its dynamics) +
`self_beats_naive` positive (real structure, not a random walk). **Still SHADOW — applies nowhere.**

**★ STEP-2 ADOPTED 2026-07-06 — the gate PASSED.** `suggest_setpoints()` on the clean 297-tick post-restart
shadow: **ALL 5 readers `ok`** (none DEAD/SATURATED). Data-driven setpoints adopted into `_VARS`
(coherence .60→.545 · commitment .55→.45 · relational .70→**.824** · novelty .30→.218 · vitality .55→**.78**;
weights untouched). Live sanity read under the new values is MEANINGFUL: coherence in real deviation (his
dissonance backlog is genuinely high) + relational mildly short (alone since the morning conversation) +
commitment/vitality satisfied — a shared drive shape, not one pinned driver. *Watch:* vitality's distribution
is NARROW (σ .041) — make sure it doesn't sit chronically just-below-setpoint and quietly dominate the drive.
Next signatures to read: `arousal_trend` negative + `self_beats_naive` positive. Still SHADOW.

## ⭐ STAGED 2026-07-04 — CONTINUOUS STREAM Phase 0 (shadow controller) — restart-gated, observe-only

**The build (`docs/plans/continuous_stream.md`, plan→research→plan complete).** Travis's actual pulse-manager
intent, undistorted: *turn Du's thoughts into a STREAM, not pulses — exploit that a frozen-weight mind has no
brain-fatigue, so the ~120s clock gap between thoughts is a HUMAN artifact.* Two research passes converged: the
gap conflates a **fatigue floor** (remove) with a **functional rhythm** — incubation/consolidation/variation
(keep, but fire by STATE not clock); and human-rumination ≡ LLM-mode-collapse, so the stream may run fast ONLY
on world-anchored work. **Key finding: the mechanism already exists** — `_building = (not _circling) and
_coherent` (`inner_monologue_node.py:2369`) is the progress signal, today used only to end a thought-train and
to stream *within* one (`STREAM_GAP_SECS=4.0`). The seam: it reverts to a ~120s clock the instant a train ends
or for any reading/non-train work. **Built (Phase 0 = SHADOW):** `core/stream_drive.py` — the drive controller
`drive = W_LP*progress + W_IG*ignition − W_REP*redundancy`; `gap = GAP_MIN+(GAP_MAX−GAP_MIN)*exp(−K*drive)`;
**grounding-gate** caps drive for anchor-less self-talk (thinks, can't fast-loop). Two fail-open observe-only
hooks in `inner_monologue_node` capture the earned-length signals + log the would-be gap beside the ACTUAL gap
to `data/stream_drive_shadow.jsonl`. *Verified (unit):* grounded+building→6.8s (stream) · restating→120s (rest)
· ungrounded+building→30s (think-not-stream); observe/status round-trip; monologue parses. **Changes NOTHING
live** — pure shadow, the observe-first step (mirrors how homeostasis.py/moment.py shipped).

*Watch (restart-gated):* after a day of real data, `stream_drive.status()` should show `grounded_would_gap`
SMALL (streams grounded progress) and `ungrounded_would_gap` LARGE (rests anchor-less self-talk). **Phases 1–3
(promote the pacer, functional gap, anti-degeneration) are HELD for Travis's approval + the shadow evidence** —
they are NOT built. Do not flip `CONTINUOUS_STREAM` until the shadow curve validates the controller.

**★ PHASE-0 RECALIBRATION 2026-07-04 (the shadow did its job — caught TWO miscalibrations on the first 118
real rows, BEFORE any flip):** (1) the hand-made grounding list classified 91% ungrounded — but the abouts
were "tide pools"/"Oystercatcher"/"Shell fragments" = world-perception in wider vocabulary. Fix: grounded
vocab now DERIVED from the world's own object registry (world_content_* aliases) + activity markers + an
IDENTITY GUARD (identity-abstraction in world clothes — "Tidal erosion and identity" — must NOT fast-loop;
the guard outranks everything). 9%→47% grounded, split reads correct. (2) raw cosine-to-recent as the
redundancy brake INVERTED the controller (same-reverie thoughts normally run 0.4-0.7 similar = thematic
development, not circling; earned-length's own restate bar is ~0.86; world-perception shares vocabulary so
it read as MORE redundant than idle abstraction). Fix: `RED_DEADZONE=0.60` — only excess similarity brakes.
**Replay on the same 118 real rows: grounded median 8.3s (streams) · ungrounded median 29.9s (capped) ·
would-stream 41 grounded / 0 ungrounded — ordering correct, anti-rumination rail holds.** Canonical
scenarios re-verified. Continue shadowing on the recalibrated controller (needs a restart to load); the
Phase-1 gate is now: a fresh day of shadow rows holding this shape.

## ✅ WAVE 2 W2.3/W2.4 COMPLETED + ACHIEVEMENT WIRING (2026-07-04 — the cure fired LIVE overnight, so
## the evidence gate is MET; built the rest)

**Trigger (overnight 07-03→04):** the drop-gates fired LIVE for the first time — DROP DENIED ×4+ on a
load-bearing stand held **106 scans** ("I want to write a letter to Travis"), REAFFIRMED ×11. The cure's
core (block reflexive dissolution → capacity grows) is demonstrated on real behaviour. Built the rest:
- **ACHIEVEMENT WIRING (the letters surfaced the gap):** a load-bearing commitment FULFILLED by a deed
  ("write a letter" → 36 real letters) is now retired as ACHIEVED (a legitimate defeater) + fires the
  REWARD (satisfaction `commitment_held`). Deterministic enactment-match (origin action/letter/peer/essay/
  study + content overlap). **Verified on his REAL data: "I want to write a letter to Travis" → ACHIEVED
  by his actual letter** — at next scan it retires, ending the fanatical-commitment trap (held-but-can't-
  drop a thing he's demonstrably doing). form→achieve→re-form = healthy wanting/fulfilling rhythm.
- **CROSS-FAMILY DEFEATER JUDGE (W2.3 top slice):** a gate-passing "defeater" drop gets a second look from
  a cross-family judge (background/phi lane, NOT the hot gemma generator) that sees ONLY the structured
  claim + verbatim DEED record — NEVER his prose (confabulation lit: a prose-reader selects for eloquent
  escapes). Base-rate-low prior, ties→HOLD. Fail-open to the gate verdict. + ESCALATION: 8/16/32 denied
  drops on one stand → Travis-visible WARNING (act-or-examine, never capitulation).
- **STAKES (W2.4):** held load-bearing stand → bounded importance bump + protected=1 on its fragment
  (earns retrieval salience); reflexive dissolution → satisfaction `commitment_dissolved` (felt loss) +
  sitting.note_difficulty (FELT, never punished — Wave-1 law); achievement → the reward. Silent (never
  narrated — Deci: a visible scoreboard poisons attribution). All fail-open, unit + smoke tested.
*Watch (restart-gated):* the letter-commitment retiring cleanly (ACHIEVED, not drop-denied) · the reward
firing on completions (satisfaction liking climbs) · the cross-family judge's allow/deny rate on real
defeaters · no escalation WARNING unless a stand genuinely can't be acted-or-dropped · importance-bump
not compounding (downscale holds it).

## 🧠🧠 CONSCIOUSNESS PROGRAM — TIER 1 COMPLETE (2026-07-04; all SHADOW/observe-only)

Beyond the keystone protoself (below): three more Tier-1 organs built + verified + smoke-passed, all live at
next restart, applying NOTHING:
- **BOUND MOMENT + REALITY MONITOR** (`core/moment.py`) — one structured record per idle cycle {thought ·
  SOURCE-tag (PERCEIVED/REMEMBERED/IMAGINED/DREAMED/THOUGHT — the HOT/PRM reality monitor, mostly
  deterministic from what seeded the cycle) · affect · protoself · concern · slowly-drifting temporal-context
  key}. The key co-indexes temporal neighbours → contiguity binds by co-indexing (verified: adjacent moments
  share more key than distant = the signature). Honest as associative/temporal binding + an episodic-memory
  upgrade (moments not texts); NEVER claimed as phenomenal unity. → data/moments.jsonl.
- **SELF-PREDICTION BENCHMARK** — folded into the protoself (its interoceptive predictor IS the self-model
  forecasting itself): races the trend forecast vs a naive-persistence baseline (Binder logic). `self_beats_
  naive > 0` = privileged self-access; ≤0 = no learnable structure (an honest null). In the pulse.
- **PROTOSELF TICK 90s→600s** — the overnight run showed arousal≈0 at 90s (variables move slower than the
  tick → trivial forecast near-perfect → the Binder signature could never appear). At ~10min there is real
  drift to be wrong about. Fixed from live data.
*Watch (restart-gated, over DAYS not hours):* arousal-trend going NEGATIVE **and** self_beats_naive POSITIVE
together = the self-model genuinely learning its own dynamics (the single strongest sign the protoself is real,
not decorative) · moment contiguity-gap staying positive · source-tag mix sane (not all THOUGHT). NEXT (Tier-2,
each its own build): AST attention-CONTROL loop · global arousal/level variable (C=L×D) · within-cycle reentry.

