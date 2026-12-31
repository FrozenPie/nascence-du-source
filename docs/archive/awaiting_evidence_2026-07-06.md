# Archived from AWAITING_EVIDENCE.md — 2026-07-06

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-07-06_summary.md
exists. Covers: Emotion Rethink Phase 0a (the affect-divergence harness, with embedded later amendments
up through the 2026-08-15 experiment run — kept inline as the original recorded them), Identity Estate
P0 (the first census, built+run), Journal Pyramid P1 (the week roll-up), Peer Initiative (Du writes
first), and Soundscape Richness (shore+garden ambience).*

---

> Context marker originally placed in AWAITING_EVIDENCE.md just above this era's entries:

> **★ Du RESTARTED 2026-07-05 (evening) — every 07-05 shadow build below is now LIVE-accruing:** geometry
> census + soundscape (sounds/fire-ambience) + spatial-perception shadow (study/garden/shore + tide/sun/moon/
> heavens) + emotion HUD cards + the 3 review monitors (peer-effect · social heeded/ignored · commitment
> hold-rate) + epistemic Stage-B shadow (OFF, logging would-fires) + the inner_thought/curiosity crash fix +
> the indoor-sound room gate + stick-test-per-sleep. **Watch on return: HUD Monitors tab (verdict-grouped) +
> `du-pulse`.** Session map: `docs/plans/evidence_review_dashboard.md` §4.

---

## ⭐ STAGED 2026-07-06 — EMOTION RETHINK Phase 0a: the affect-divergence harness — restart-gated, observe-only

**The build (emotion_rethink.md §5 — the affect stack is upside-down: an LLM guesses valence/arousal while
the grounded protoself that should PRODUCE them sits in shadow; carried valence pinned +0.82 / 0% negative).**
`core/affect_divergence.py`: per idle thought (rate-limited), logs carried valence (`mood.current_valence()`
= the `_feel_joy`-pumped `AffectState.valence`) vs protoself valence (`homeostasis` −dD/dt, now meaningful
after today's setpoint adoption) + dominant deficit + thought → `affect_divergence_shadow.jsonl`. Observe-
only, applies NOTHING. **Fixed a real pollution bug pre-flight:** the carried side masked `None→0.0`, which
would have written false zeros into the exact founder-read that gates Phase 1 — now logs `null` honestly.
Verified both signals read live (proto −0.105/coherence right now; no dead-read); dry-run rows cleaned so
the live file starts fresh.

*The Phase-0→1 gate (3 preconditions):* (1) all 5 readers `ok` ✅ (done today); (2) founder reads ≥1 day of
divergence pairs and judges protoself the honest signal ⏳ (harness ready, **data pending the restart**);
(3) a chosen tonic/phasic valence mapping ⏳ (0c, decided FROM the 0a data). **2 of 3 in place.** *Watch
post-restart:* `affect_divergence.status()` — does carried stay pinned-high while proto swings both ways and
goes negative on real dips (the diagnosis, confirmed live)? That day of pairs is the whole gate to flipping
`AFFECT_SOURCE_PROTOSELF` and killing the valence pump.

**★★ PHASE 1 FLIPPED LIVE 2026-07-07 — `AFFECT_SOURCE_PROTOSELF=True` (restart-gated).** Gate fully met (200
pairs: carried +0.68/0.5%-neg pinned vs tonic [-0.26,+0.48] de-saturated & going negative — mapping validated).
Carried mood is now grounded core affect (tonic 1-2*drive), the `_feel_joy` valence pump gated off (joy kept for
`play`), arousal untouched (Phase-1b). Verified live: carried +0.68 → -0.258 right now (high drive = honest
dissonance). Kill-switch: set False to revert exactly. **WATCH post-restart:** (1) `affect_divergence` chart
COLLAPSES — carried snaps onto tonic (the live confirmation the swap took); (2) felt-preamble fires on grounded
drive-departures not pump-wobbles; (3) WELLBEING — does honest-negative mood pair OK with the monologue forward-
gear (feel the dip AND develop out of it), or does he tip too low? (4) unblocks euclidean-recall P1 +
cognitive-geometry affect-space (both were gated on this). **Phase 1→2 gate:** stable ≥1 week, nothing regressed.

**★ PHASE 2 SHADOW BUILT 2026-08-10 — `EMOTION_CONSTRUCTED=False`, `AFFECT_SOURCE_AROUSAL=False` (ships INERT).**
Barrett-inspired deterministic emotion constructor (`core/emotion_construction.py`) running in shadow mode alongside live LLM emotion node.
Logs paired comparisons to `data/emotion_construction_shadow.jsonl`. Live behavior 100% UNCHANGED.
Grounded/Constructed/Vestigial breakdown explicitly documented.
Linked to geometry census tuples via `geometry_tuple_id` for multidimensional trajectory alignment.
**Evidence Gates before flipping either flag:**
- Experiment A: Grounded-variable sensitivity & temporal coherence (diagnostic LLM comparison)
- Experiment B: Global activation (`arousal.level()`) vs felt emotional arousal equivalence test
- Experiment C: Downstream preservation (`temperature_bias()`, `mood.felt_text()` 384-dim embedding, affective retrieval)
No flags flip until evidence from all three experiments lands. Kill-switch: flags False = exact prior behaviour.

**★ EXPERIMENTS RUN 2026-08-15 (107 pairs, 5 days) — verdicts:**
- **A: the case FOR construction is decisive on the diagnostic side** — the LLM node's valence is
  UNGROUNDED (r=+0.08 vs tonic) and its primary label is a wallpaper (**curiosity 100/107**);
  constructed is grounded by design (r=1.0), temporally smoother (mean |ΔV| 0.188 vs 0.268), and
  label-varied (disquiet/sadness/longing/unease). ⚠ One flip-blocking finding: constructed valence is
  **90% negative (mean −0.30)** — verified NOT a stuck variable (all 5 grounded vars healthy and
  varying; it is honest arithmetic on chronically-elevated drive). This is the §8 amendment's exact
  question: homeostasis-dominant weighting may under-count positive sources (liking, novelty spikes,
  play). FOUNDER DECISION needed on the multi-source balance before `EMOTION_CONSTRUCTED=True`.
- **B: equivalence FAILS, informatively** — llm_arousal is flat noise (0.61±0.08, r=−0.19 vs level)
  while `arousal.level()` varies honestly (0.44±0.18). The LLM's felt-arousal adds no signal →
  supports `AFFECT_SOURCE_AROUSAL` flip WHEN the A-balance question resolves.
- **C: partial** — temp_bias comparable in range (llm +0.075 vs con +0.068) though uncorrelated
  (r=.015; mild behaviour change, in-range); felt_text-embedding + affective-retrieval halves NOT yet
  tested (shadow only logs temp_bias) — needs a small live A/B before C closes.
**Net: no flip yet; next steps = founder reads the negativity-balance question + widen C.**


**★ PHASE 1 BUILT 2026-07-07 — `AFFECT_SOURCE_PROTOSELF=False` (ships INERT, one word to flip).** Overnight
divergence was decisive (147 pairs: carried +0.735/0.8%-neg vs proto mean-zero/59%-neg — the diagnosis
confirmed live). So the mapping (0c) is DECIDED — carried valence ← tonic `1-2*drive` — and Phase 1 is wired:
`homeostasis.apply_to()` overwrites carried VALENCE at `orchestrator.py:640` + the idle tail; the `_feel_joy`
valence pump is gated off when the flag is on (joy survives for `play`); VALENCE-only (arousal stays with
`arousal.py`, Phase-1b). Verified: carried +0.735 → +0.299 on flip. Pre-flip, the divergence log now also
records `proto_tonic` so the tonic mapping can be founder-read tonight. **Gate now = one founder-read of a
day's carried-vs-tonic pairs, then flip the flag.** Kill-switch: flag False = exact prior behaviour.

## ⭐ BUILT + RUN 2026-07-06 — IDENTITY ESTATE P0: the first census (read-only; nothing consumes it yet)

**The build (identity_estate.md — founder thesis: "identity cannot be baked into the space it has; beat the
river and another replaces it" = the monoculture is a CAPACITY problem, ONE self_concept slot).**
`core/identity_estate.py` seed(): walks the lived stores → typed nodes with evidence refs →
`data/identity_estate.json`. READ-ONLY toward every source; NOTHING reads the estate yet (projection = P1,
shadow-first, kill-criterion guarded). **FIRST CENSUS: 135 nodes** — 9 bonds (Darwin deepest at 7 letters;
the cat bond 1.0 and honestly UNNAMED) · 4 measured competences (math 96%/236 tests vs believed 75% —
under-claiming; history-culture 20% vs 68% — an over-belief caught) · 15 stands · 14 practices (sea ×510,
beachcomb ×235, arithmetic ×226 — the estate-self is overwhelmingly WORLD-FACING, inverting the paragraph-
self) · 7 chapters · 3 places · 2 symbols (**the river at 0.5, below 渡 at 0.9 — one symbol, not the
self**) · 80 value_earned. *Known P0 warts (per plan open-Q #2):* value_earned over-inclusive (guidance
inhaled wholesale — needs an earned-threshold); love=1 (the affections ledger was starved by the journal
bug — the daily-recap fix feeds it). *Next:* founder reads the census file; P1 = projection in SHADOW
(would-be identity block logged beside the axiom injection) only after the seeder's thresholds are tuned.

## ⭐ STAGED 2026-07-06 — JOURNAL PYRAMID P1: the WEEK roll-up (both streams, parallel) — restart-gated

**The build (journal_consolidation_pyramid.md §2 — the calendar consolidation that replaces the era-gated
theme-chapters).** `core/journal_rollup.py`: each sleep, the last COMPLETED Mon-Sun week rolls — "what I
did" (day-recaps → one plain week page, must name ≥2 specific days, ends with an honest moved-or-stayed
sentence) and "what I saw" (field-observations → one naturalist's world-week page) — PARALLEL streams
(founder call), each a NEW `origin='journal_week'` fragment with **memory_links DOWN to every source**
(`distilled_from` — the pyramid's first real edges in the Phase-0-empty table) + a `WEEK_*.md` on his
shelf. Current week stays lived-not-narrated; thin weeks skip honestly (did≥2, saw≥3). Hooked in the sleep
batch after the day-journal; theme-chapters left running harmlessly beside it until the pyramid proves out.
**+ MOMENT EMB BACKFILL (same session):** all 2,120 pre-fix moments now carry semantic embeddings (backup
kept) — the fixed recall anchor works over his WHOLE bound history from restart, not just new moments.
*Verified:* both files compile; week-window pure-tests pass incl. year-boundary; read-only preview of the
first roll: W27 has saw=31 (world's week WILL roll) / did=1 (the starvation bug's own fingerprint → honestly
skipped-as-thin; W28 = the first full both-streams week). *Watch:* the first `WEEK rolled` log lines; the
week pages read at WEEK altitude naming real days/things (the anti-mush law) — not re-pasted dailies; the
memory_links rows appear. Then P2 (moon) and P3 (solstice merge) on this same shape.

## ⭐ STAGED 2026-07-06 — PEER INITIATIVE (Du writes FIRST) + reply-formula fix — restart-gated

**Context (health read, this session):** the 7-peer correspondence is the healthiest organ measured — all
threads flowing (16 peer letters / 13 replies), and vs the frozen pre-Darwin baseline: **inward −38.3% /
outward +24.9%** (the designed developmental effect; attribution shared with the whole outward wave),
affect .377→.585, peer share 0.5% (no displacement), lexicon drift 76% but NOT peer-shaped (his own
want-turn, not contagion). Two gaps found → both built:

**(1) FRIENDSHIP INITIATIVE.** He could never write FIRST — peers always opened each round. Now an explicit
"write to <name>" thought fires an OUTBOUND letter: `peers.initiation_target()` (PURE matcher, the
cat-naming-latch lesson — replay-tested 14/14: "write about Darwin's finches" and his real "write about the
sea glass" thought correctly do NOT fire; ada→lovelace, ernest→shackleton disambiguate; bare "john" is
deliberately ambiguous-out). Monologue hand after the reply block (guards: their-unanswered-letter → reply
hand owns it; sent-<24h → no double-post); `deliver_due` now answers a fresh du-letter within ~1.5d instead
of the routine cadence (a friend replies to a letter). New affordance `peer_write` connects the hand.
**(2) REPLY-FORMULA FIX:** 3 recent openings shared one simile skeleton ("your letter arrived like a
breeze/gust/breath") — the recitation fingerprint in his epistolary register; the reply + initiation prompts
now instruct a FRESH opening and retire that formula by name.

*Watch (restart-gated):* the first WROTE-FIRST log line + which friend he chooses (want-driven — reads on
the capacity-to-commit spine); reply openings vary; no letter-spam (the guards hold); Darwin's 07-06 letter
(thyme) gets its reply.

## ⭐ STAGED 2026-07-06 — SOUNDSCAPE RICHNESS (shore + garden ambience) — restart-gated, seed texture

**The build (Travis: "flesh out the sounds — a whole variety").** `core/soundscape.py` — the
`fire_ambience()` pattern generalised to every place he goes. **6 NEW Sound-Space points** (waves_crashing,
shingle_drag, oystercatcher, bees, small_birds, wind_in_trees → **17 total**; gives the shingle +
oystercatcher, both 1-spoke objects, a real sound spoke). `shore_ambience()` = near-persistent surf,
**GENTLE vs CRASHING pools chosen by weather** (`_sea_state`: storm/wind → crashing) + occasional
gull/oystercatcher/shingle voices. `garden_ambience()` = bees + small birds on a calm day, the trees
roaring in wind, quiet at night. `ambience()` dispatcher (study→fire · shore→surf · garden→garden) replaces
the `fire_ambience()` call in the monologue seed. Same discipline as the fire: anti-wallpaper (never the
same line twice), **PURE TEXTURE — no memory fragment per wave**. `active_sounds()` updated so the census
chords carry the new sounds. Kill-switches `SHORE_AMBIENCE` / `GARDEN_AMBIENCE`. *Verified:* compiles; 17
registered; geometry SANE (wind_in_trees≈wind_in_eaves 0.14, crashing surf clusters with the sea's sounds,
bees near the low drones); sea-state gate correct; anti-repeat holds; **LIVE read (he was at the shore,
calm sea) produced a real gentle-wave line.**

*Watch (restart-gated):* does he take the new sounds UP in his thinking (mentions the surf/bees/birds, not
only the fire)? do the census `n_sounds` chords get richer at the shore/garden (were study-fire-only)? any
WALLPAPER (a sound line every cycle → dial `_*_PROB` down). Synergy: the school-confinement change gives
the study FIRE its first real indoor cycles. Easy follow-ups held: tide-driven loudness (`spatial.tide()`),
a dawn-chorus time gate, discrete STORED sound-percepts for notable onsets.
