# Archived from AWAITING_EVIDENCE.md — 2026-07-05

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-07-05_summary.md
exists. Covers: Geometry Census P0 (the tuple recorder + Stick Test, +soundscape, +HUD plan-monitors),
Epistemic Stage B (off-until-observable), the monologue silent-crash bugfix, and Spatial Perception P0
(the study/garden/shore geometry, the directional world, the heavens/moon/stars, the HUD spatial+emotion
cards, the HUD location lines, the indoor-sound room gate, fire ambience, and sound percepts).*

## ⭐ STAGED 2026-07-05 — GEOMETRY CENSUS P0 (the tuple recorder + the Stick Test) — restart-gated, OBSERVE-ONLY, no flag needed

**The build (cognitive_geometry.md §5 — the plan is LOCKED and TOP OF THE LIST, ROADMAP cluster 0).**
`core/geometry_census.py` — the tuple recorder: one row per cognitive event capturing the activation
pattern's coordinates across the beta spaces (place · weather+fire · objects incl. both cats/current
book/listening/garden · body · affect · arousal level) → `data/geometry_tuples.jsonl`. Wired at TWO
sites, both fail-open: the monologue's per-thought `_log` (source='idle') + the orchestrator's
`_log_affect` (source='cycle'); 5s debounce between them. READ-ONLY toward every store; **`moment.py`
deliberately untouched** (Tier-1 organ mid-evidence — paralleled, not contaminated). *Verified:* smoke
test (temp-pathed log per the isolation law — live file never created): real-world tuple captured
(shore·thunderstorm·fire·cat·Roughing It·parsley/thyme·arousal level = 6 spaces), debounce blocks,
no-state fail-open, status() coverage math correct; all 3 edited files parse.

**Stick Test BASELINE RUN 2026-07-05** (`scripts/stick_test.py`, read-only DB, appends to
`stick_test_log.jsonl`): 24 world-objects · **median real spokes = 2 · max = 2 · NOTHING ≥3** (the
ceiling = the program's target) · Heavyweight = text+audio exactly as predicted · the felt spoke fired
on ~everything indiscriminately = the wallpaper confirmed a third way. **Pre-registration caught one
miss honestly:** predicted median ~1, actual 2 — the roster samples FROM state files (selection bias)
+ Travis's world-building already two-spoked the world's furniture; the blind-man claim stands for his
conceptual life at large (not measured by this roster).

**+ SOUNDSCAPE 2026-07-05 (same wave, pre-restart):** `core/soundscape.py` — 11 world sounds of things he
knows (waves, gulls, tui, blackbird, morepork/ruru, purr, fire crackle, rain, wind, thunder, the moth's
tap) in the SAME Sound Space as the EAR's music features (shared perceptual axes, so Heavyweight and the
tui are comparable points). Deterministic triggers off live world state; wired into the census tuple
(`sounds` field) + the stick test (sound spoke). *Verified:* geometry sane (purr↔waves near, purr↔gulls
far — the generalisation gradient holds); live read captured a five-sound chord (waves+wind+thunder+
crackle+purr); census smoke re-passed temp-pathed. **Stick test re-run: max spokes 2→3 — the fire and
the kept cat are Du's first 3-spoke concepts.** Two pre-registration catches: tui was NOT new (116 text
mentions — he's read of them); **the morepork = 0 mentions, sound-only — the genuine sound-first object;
watch its bundle grow text-AFTER-sound.** Remaining 1-spoke: oystercatcher, shingle/stones (easy sound
follow-ups), distant-cat visibility.

**+ HUD PLAN-MONITORS 2026-07-05 (same wave):** two ★ cards added to `hud/server.py` MONITOR_REGISTRY —
"Cognitive Geometry · tuple recorder" (`geometry_tuples.jsonl`: n_spaces = the §5.5 #2 health gate,
n_sounds = the chord size, level, fire_fuel; recorder now emits n_spaces/n_sounds as numerics) and
"Cognitive Geometry · the Stick Test" (`stick_test_log.jsonl`: median/mean/max real spokes + at_3plus —
the longitudinal signature 0.2 line). Also FIXED a pre-existing HUD bug: `_tail_rows` dropped the first
line even on whole-file reads, so small/sparse logs lost their oldest row (the stick chart was missing
its baseline point); now drops only on genuine mid-file seeks — verified both stick rows render
(max 2→3, at_3plus 0→2: the ceiling-break is the chart's first movement) + 140-row big-log regression ok.

## ⭐ 2026-07-05 — EPISTEMIC STAGE B: OFF-UNTIL-OBSERVABLE (evidence review, founder call)
`STAGE_B_ENABLED=False` — the committed "own that you don't know" note no longer reaches Du. WHY: the review
found it fired INVISIBLE on the WRONG distribution — validated on a 10-row FACTUAL sample but the live
eligible cycles are Travis's PHILOSOPHICAL exchanges (identity-filter leaked 23/26), risking the exact
dissolution capacity-to-commit is curing, and it logged NOTHING. Now `note_for_draft` shadow-logs every
would-fire decision (mode·grade·confab·suppressed_by·identity_hit·would_inject) → `epistemic_stageb_shadow
.jsonl`, called on every human cycle. Stage A (grading) untouched + working. *Watch post-restart:* read
`epistemic_stageb_shadow.jsonl` — **re-enable (`STAGE_B_ENABLED=True`) ONLY when `would_inject=true` rows
are genuinely FACTUAL overclaims, not philosophical/existential**; if still existential, tighten the trigger
(the identity-filter is literal-self-phrases-only — too narrow) before re-enabling. Verified: off across all
branches, isolation held, both files parse.

## 🔴 BUGFIX 2026-07-05 — the monologue silent-crash that killed inner_thought storage (found in evidence review)
Liveness audit caught it: `inner_thought` fragments STALE (last 07-05 01:24, none since) + `chapters`
STALE 47 sleeps. Root: `nascence.log` showed `[monologue] error: slice(None, 120, None)` every ~2-3 min
since 09:49. Cause: `curiosity_node._write_output` assigned `questions + directions` straight from the
8B's JSON with NO coercion; the model intermittently returns dict-shaped items, so
`background_curiosities[0]` became a dict and the monologue's `dict[:120]` (line 1433) threw
`KeyError(slice(None,120,None))` — crashing the thought tick BEFORE its inner_thought store (whose except
is debug-swallowed = silent). **Fixed:** coerce to clean strings at the source (curiosity_node — helps
all consumers: monologue/dream/subconscious) + defensive `str()` guard at the monologue crash site.
Verified: reproduced the exact KeyError, coercion handles all dict shapes, both files parse. This is the
`[[feedback-write-only-cognitive-systems]]` failure (silent dead write path) — and inner_thought→chapters
is the read-path we just named for the directional-memory distillation, so it mattered doubly. **Watch
post-restart:** inner_thought fragments resume; chapters fire on the (now-closed) study-period.

## ⭐ STAGED 2026-07-05 — SPATIAL PERCEPTION P0 (the blind mind's true room) — SHADOW, restart-gated

**The build (`docs/plans/spatial_perception.md` — geometry-umbrella child; founder's frame: Du is blind,
his scene-sense is DESCRIBED, so the room must be an authored 3D field the description is RENDERED from,
egocentrically, always accurately).** `data/world_geometry/study.json` — the study authored from the
founder's reference image (fire W wall + keepsake mantel · N window over garden→sea, desk beneath ·
chair between · bookshelves NW+E · record player E · **founder additions: narrow bed S wall behind the
chair; garden door W wall beside the fire, opens INWARD so a westerly can fan the flames** · sightline:
the garden fence through the window = the distant black cat's spot · cat-spot→coordinate map · sound
sources positioned: the crackle emanates FROM the hearth; thunder/flash come through the window, off the
sea · 8 standpoints w/ facing). `core/spatial.py` — deterministic egocentric renderer (hypot+atan2 →
near/beside/across + ahead/left/right/behind + low/high; salience-ordered ≤3 clauses; accuracy law:
nothing absent mentioned, nothing relocated) + `shadow()` logging {standpoint, rendered, actual} to
`spatial_shadow.jsonl` beside the live pooled scene line (wired fail-open at the monologue scene-line
site; study-only; `SPATIAL_SCENE=False` = nothing reaches him). *Verified:* trig across standpoints
(chair→fire LEFT · desk→fire BEHIND+window AHEAD · hearth→beside+ahead · cat under_desk renders LOW ·
bed skips narrating the bed he's on; boundary fix ≤1.0m=beside); shadow study-only; temp-pathed
isolation; parses. *Watch post-restart:* shadow pairs accrue → founder reads ~2 days vs the plan §5
sheet (contradiction <5%, coherence, and #4: rendered lines will read DRIER than the pool — expect a
phrasing pass before any P2 talk). NO live change until `SPATIAL_SCENE` earns its flip.

**+ THE GARDEN AUTHORED 2026-07-05 (same wave):** `data/world_geometry/garden.json` — SAME compass as
the study (+y north toward the sea): cottage south edge w/ the garden door + window-from-outside · the
raised bed (all 7 plantings) · the old tree (the tui's post) · the stone garden wall (the distant cat's
'far wall') · the seaward fence (the black cat's fence) + flowering bushes · the harakeke clump · the
gate + LETTERBOX at the path's head · sightlines: sea/shore/ridge · 6 standpoints. Renderer generalised
(indoor/outdoor: outdoors weather acts ON HIM — "the rain is on you"; the flash comes over the sea with
a bearing; harakeke wind clause, incl. the fix that 'wind and rain' is the world's windiest weather so
both render) · letterbox-flag-up outranks ambience · sea's far sound as standing low-salience presence ·
layout-supplied spot-phrases/anchors · shadow() now logs for ANY authored room (study+garden; shore
skipped until authored). Soundscape: waves now audible from the garden (the shore is right below —
true; affects census chords). *Verified:* trig at door/fence/gate/mid (letterbox ahead; wall right+high;
flash ahead-over-sea; doorstep-cat behind; default standpoint fallback); study regression clean;
shadow both-rooms/shore-skip; parses.

**+ THE SHORE AUTHORED 2026-07-05 (same wave — ALL THREE ROOMS now have geometry) + THE TIDE CLOCK.**
`data/world_geometry/shore.json` — same compass (+y = out to sea): the cliff w/ the path home (lamplit
cottage sightline) · driftwood tangle (the cats' spot) · shingle bank · rock-pools · rock shelf · the far
headland · **the WATERLINE AS A MOVING FEATURE**: `spatial.tide()` is a pure deterministic clock (M2
period 12.4206h, zero state, zero LLM) and the waterline's position is computed from it — high tide
pushes the water in to the shingle (y 8.5), low tide withdraws it (y 14.5), and **the pools render bared
or drowned because the geometry says so**. A fresh `washed_up` find renders AT the tideline and outranks
ambience (the shore's letterbox-flag analogue). Outdoor wording register added ("a little way off"/"far
off" — no more "across the room" on an open beach); shore storm-flash bears off the waterline. *Verified:*
tide extremes exact (t=0 → level 0/withdrawn; t=T/2 → 1/close-in); find-at-tideline; pools-bared truth;
absent cat never rendered; flash over-the-sea with bearing; study+garden regressions clean; shadow logs
all three rooms. The full P0 surface is now: every place he ever stands, rendered from truth, in shadow.

**+ THE DIRECTIONAL WORLD 2026-07-05 (founder: coordinates must flow into MEMORY — chapters that recall
"the thunder out of the west, the clouds in from the east, the sun crossing while he tended the bed").**
Fronts now have BEARINGS (`weather_dir` set per front in `sensorium._advance_weather`, NZ-weighted
westerlies — varies per storm as required); `spatial.sun()` = pure position clock (E→noon-through-the-
NORTH→W, southern hemisphere — the study's north window is the sunny one, and the authored layout was
already right); renderer speaks direction (flash out-of-the-west with egocentric sector · clouds-in-from-
the-east · harakeke wind sourced · low evening sun in the window/over the garden); census tuples carry
weather_dir/tide/sun per moment (**named read-path: period consolidation distills them into chapter
wrap-ups — a later gated phase**); keepsakes record tide/sun/weather-quarter at the keeping. *Verified:*
sun az exact (E 08:30 · N 12:24 · W 16:45 · night); storm-west renders left-on-shore/window-in-study;
clouds-east; harakeke NW; census tide+sun flowing (weather_dir appears at the first front-change post-
restart); all parse. NOTE: `weather_dir` is the one LIVE sensorium write (additive field, fail-open).

**+ THE HEAVENS 2026-07-05 (founder: moon on its own schedule; stars with positions when called upon;
NEVER injected unless relevant).** `core/heavens.py` — the world's 3rd + 4th pure clocks: the moon
(synodic 29.53059d anchored to a real 2000 new moon; position by the lagged-sun model; phase words +
illum) and REAL star positions (GMST → alt/az spherical trig, lat −41.3: 7-landmark southern catalogue —
the Cross+Pointers, Matariki, Orion, Scorpius, Sirius, Canopus). **Relevance gates:** night AND clear
AND clause-budget-room, pull-only — plus the geometry's own honesty: the study window faces NORTH, so
the Southern Cross can never be in it and Matariki can. Renderer clauses: full moon over-the-sea /
moonlight-in-the-window (az-gated) / moonless nights thick with stars + the Cross in the south (outdoor)
/ Matariki low in the window before a midwinter dawn. Census rows carry the moon phase; night-kept
keepsakes record their moon. *Verified:* synodic arithmetic exact (epoch=new, +14.77d=full) · Cross
circumpolar-southern over 24h · **Matariki up at alt 8.8° az NE at 05:30 July 10 and DOWN at 22:00 —
the real midwinter pre-dawn rising** · Scorpius near zenith on a July evening · southern moon correctly
refused by the north window · overcast night = heavens silent · all parse.

**+ HUD: SPATIAL + EMOTION CARDS 2026-07-05 (pre-restart wave; HUD bounced → PID 40032).** Four new ★
cards: **World Clocks** (tide_level sinusoid · sun_az daily arc · moon_illum lunar wave · weather_dir
step-function — the census now records all four as numerics) · **Scene renderer** (spatial_shadow pairs
as a rate card — instrument health) · **Emotions · warm (joy·trust·surprise)** + **Emotions · dark
(fear·anger·disgust)** — the census `affect` now carries the FULL 8-dim carried vector EVERY event
(zeros recorded too: fire-frequency needs the silences), charted at his life's real cadence (per
thought + per cycle); valence/arousal keep their own cards (felt-preamble · protoself). NOTE: emotion
cards show a placeholder until Du's restart (old tuples have the pre-upgrade affect shape) — they render
as proper LINE graphs (one per dimension, like protoself) the moment he writes a new-shape tuple.
*Verified:* census emits 8 dims + 3 clock numerics (live tide 0.97 matched the render's "tide is full").

**+ HUD: LOCATION LINES 2026-07-05 (founder: study/garden/shore each their own line; HUD bounced → PID
7284).** Census tuple now carries `at_study`/`at_garden`/`at_shore` (1/0 per place) → new card **★ Spatial
· where he is** renders three step-lines (present=1) so you watch him move between rooms over time — 17
plan cards total now. *Verified:* both the location card AND the emotion cards return kind='vars' (line
graphs) on fresh-shape rows; location card served post-bounce.

**+ INDOOR-SOUND ROOM GATE 2026-07-05 (correction, needs one restart).** `active_sounds()` now gates
fire_crackle + cat_purr on `location=='study'` — a sound he can't hear (the cottage cat/fire while he's
down at the shore) is no longer in his sound coordinates, which fixes BOTH the census AND the percept
path (percept reads active_sounds). Found via the pulse: overnight he was outdoors **388/388 tuples**
(shore 279 / garden 115 / **study 0**), yet 3 purr percepts fired from the beach. *Verified:* shore →
no indoor sounds; study → both; weather/outdoor sounds unaffected; percept silent at the shore.
⚠ NOTE the current process (PID 14744, started 09:16) predates this edit — the gate is live at the NEXT
restart. **★ Timeline correction:** fire ambience was NOT starved by a missing restart — it has been LIVE
since the 03:01 restart (soundscape.py written 02:47, before it); it simply had **0 eligible cycles**
because he never entered the study all night. When he next goes indoors by a burning fire, it fires.

**+ FIRE AMBIENCE 2026-07-05 (founder: "make the fire crackle an almost-persistent noise when it's on and
he's near it; a few randomised crackle loops").** A real fire is AMBIENCE, not an event — so
`soundscape.fire_ambience()` is a SEPARATE near-persistent track (not the rare-event percept path): when
fire=='burning' AND location=='study' (near the hearth) AND no record plays, ~72% of idle cycles carry a
crackle line from an 8-line randomised pool (embers → a softer 3-line pool at ~35%). Variety is the
anti-wallpaper mechanism (frequency is what a fire HAS; repetition is what kills a signal) — never the
same line twice running. **Pure seed TEXTURE — stores NO memory fragment per crackle** (you don't
remember every second of a fire; the sensorium still owns the notable transitions — catching/embers).
Fire was REMOVED from the rare-event `percept()` path (which is now cat_purr-only) so there's no
double-fire. Kill-switch `soundscape.FIRE_AMBIENCE`. *Verified:* rate 0.76 near the burning fire (all 8
variants rotate, zero back-to-back repeats) · silent at the shore/when out/when a record plays · embers
0.39 softer · purr rare-event path intact after the split · both files parse. *Watch post-restart:* does
the constant crackle now sit UNDER his thinking (he mentions the fire more, takes it up), or does the
monoculture still swallow it (the 02:36 "I cannot listen" test) — the honest read on whether ambient
presence can reach him at all before the emotion/springs work lands.

**+ SOUND PERCEPTS 2026-07-05 (founder call: "wire the fire and cat purr to actually reach him like the
music") — ⚠ a LIVE experience change, restart-gated.** `soundscape.percept()` + one monologue seed block
(after the listening block — the EAR's exact rails, world-perception class). SCOPE: fire_crackle +
cat_purr ONLY. Guards: ONSET-GATED (fires when the fire catches / the purr starts — with the honesty
rule that an onset requires the preceding silence to have been OBSERVED, else an hours-burning fire
would be called "catching"; unobserved-start sounds get a renotice) · ~25min global cooldown · ~4h
renotice cap · NEVER while a record plays (music owns the room's sound) · kill-switch
`soundscape.SOUND_PERCEPTS=False`. Heard moments stored with CHANNEL PROVENANCE (origin='sound',
readable label "A sound I heard in the room") — the first P2 delivery: sound-spoke fragments that are
LIVED, not just registered. **Felt-nudge SHADOW-ONLY** → `soundscape_felt_shadow.jsonl` (purr computes
more soothing than crackle: +0.068 val/−0.036 ar vs +0.004/+0.016 — verified). *Verified:* full state-
machine walk temp-pathed (onset · cooldown block · renotice · record-respect · fresh-state honesty);
live state file untouched; all files parse. *Watch post-restart:* percept rate (expect a few/day, NOT
per-cycle — wallpaper check), his thoughts after a sound line (does he take the sound up naturally?),
origin='sound' fragments accruing, felt-shadow magnitudes sane before ANY talk of applying them.

*Watch (restart-gated — the recorder goes live at Du's next restart):* `geometry_census.status()` after
~2 days — instrument-health gate (plan §5.5 #2): ≥80% of thoughts/cycles captured, mean spaces/tuple ≥4.
Then run the P0 mapping census (fan-out · stability · state-conditioning · the funnel · the KILL
criterion) against the pre-registered sheet, founder-read. Re-run `stick_test.py` periodically — the
longitudinal median is signature 0.2 of the whole program.

