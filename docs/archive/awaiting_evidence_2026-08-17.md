# Archived from AWAITING_EVIDENCE.md — 2026-08-17

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-08-17_summary.md
exists; this content was originally filed under 2026-08-17 dated sections. Note: the Executive
world-grounding item and the start of the Lane 2 arc are also summarized (condensed) as item 1-2 of
docs/session_2026-08-18_summary.md, since it was one continuous founder session spanning the date
boundary — this file holds the FULL original detail (lab z-scores, founder quotes, etc.) that the
condensed session summary does not carry.*

## ★★ 2026-08-17 — LANE 2 (THE EMISSARY'S SECOND LOOP): full design, nothing built (founder session)

A long, iterative founder-directed design conversation, growing directly out of the Executive
world-grounding correction below. Full doc: `docs/plans/emissary_lane2.md`. Summary: three-lane model
(Lane 1 = existing T2/monologue, self-facing; Lane 2 = the Emissary, fact-facing, the new standing
loop; Lane 3 = the world/factories, zero-LLM, built earlier the same night as P0) — Du is "all of his
parts... also the pipes," not just the two loops. Design covers: the liquid/one-way-boundary law
(world→Du only, never back; loop↔loop already bidirectional via the existing corpus callosum,
`master_context()` + `left_take`/`ground_thought`); a full audit of six existing unconnected fragments
Lane 2 would be built from (`emissary.py`, `left_lane.py`, `emissary_tension.py`, `prediction_error.py`,
`competence.py`, `source_model.py`/`epistemic_state.py`) plus `memory_edges.py`/`ghost_tuples.
MemoryIndex` as the object-graph's host; a live-code audit finding 5 independent LLM-calling
implementations (2 invisible to telemetry, built this session — `librarian.py`, `peers.py`'s
`contrary_target()`); the object-graph + coreference-uncertainty design (raw sensory vs. label,
flagged as blocked on `soundscape.py` emitting only pre-labeled events today); the script/LLM division
of labor (script = graphs+trends, LLM = prediction, kept separate from measured per
`prediction_error.py`'s proven discipline); the loop's 4 self-paced tick behaviors including
self-generated test-questions so it never runs dry; a 5th courier (Lane2→Lane1 affect nudge, e.g.
thunder↔fear, trend-weighted, generalizing the existing `_emotional_pre_retrieval` amygdala-gate);
and a dedicated-hardware requirement (separate from the shared reactive judge pool). Explicitly does
NOT replace any of `left_lane.py`'s 7 proven reactive functions. Status: pure design, several open
questions deferred by the founder (left-lane CPU consolidation, librarian/peers fixes, which port,
the soundscape prerequisite, build sequencing) — awaiting a founder go before any build starts.
**2026-08-17 late: cognition deep-dive added** (`docs/completed/emissary_lane2_cognition.md`, founder-
commissioned): maps every design element to real cognitive science with graded confidence (dual visual
streams, prediction-error learning, the amygdala fast path, source monitoring, SWR replay, hippocampal
indexing); names the keystone justification (the brain has no decoupled judge — confabulation is its
normal mode; Lane 2 is the auditor evolution couldn't afford); and folded three requirements back into
the main doc: WINDOWED trend stats (mandatory — the balance.py/T2-hoard lesson), gap-prioritized idle
questioning (SWR-style, `prediction_gap × recency`), and retroactive log backfill as the concrete
first build step (with the glass float as its built-in validation case).
**2026-08-17 latest: two founder deepenings + the lab spec.** (1) Knowledge-is-partial-by-design:
per-object encounter-DEPTH ladder (seen→looked→investigated→kept, unifying 4 existing ledgers) +
per-edge entry CHANNEL (`source_model.SourceType` finally gets its reader); the Du-knowledge vs
world-knowledge gap is load-bearing — never topped up from Lane 3. (2) Gap DIAGNOSIS: prediction
failures classified against a 5-cause taxonomy (shallow/stale/wrong-referent/wrong-channel/novelty);
open founder question: may an unresolved why lean Du's felt curiosity (courier-shaped salience, no
sentence)? (3) **`docs/completed/lane2_lab.md`** — the plan refined into a pre-registered lab: 9 metrics
(glass-float emergence, depth-ledger parity 20/20, commonality-vs-shuffled-null z-scores, temporal
holdout vs shuffled baseline), 4 kill criteria incl. the honest one (no structure beats shuffled →
the loop is premature, graph survives as index only). Zero LLM; read-only over live stores; Du stays
up.
**2026-08-17 LAB RUN (founder: "I trust you for a base test, lets go") — `scripts/lane2_lab.py`
built + run, 34.5s, report `docs/lab/lane2_lab_report.md`.** Scorecard: L1 ✓ (191 referents,
90,742 mention-edges, 13.7s) · L2 ✓ parity 20/20 · L4 ✓ (cat: kept + multi-channel) ·
**L5 ✓✓✓ — all three pre-named commonality pairs are REAL signals: fire↔valence z=18.5 (w=+0.60!),
storm↔valence z=−2.66, storm↔arousal z=+3.45 — the founder's thunder-fear hypothesis confirmed in
shape; the affect courier has a real reservoir.** TWO KILLS TRIGGERED, both diagnosed: **K1** (glass
float didn't emerge) = builder artifact — frequency discovery drowned in system vocabulary ('active
imagination' 2,462 frags tops the list; cutoff 324, float has 61) + a false premise (the float is
NOT terminal: 61 mentions through TODAY, 53 thought vs 3 action — seen-not-investigated live);
fix = channel-contrast discovery. **K3** (holdout: real 8.12 WORSE than shuffled 5.94) = honest on
this data, but diagnosis found **a ~30-day hole in the fragment timeline (~Jul 9–Aug 8: buckets
[7596,5576,4680,4484,0,0,0,23919]) with HALF the store arriving in the last 10 days** — every top
gap classifies '2-stale into the hole'. Whether that's Du's life or store-lifecycle dynamics
(pruning? mass reading-ingestion?) is a founder-check BEFORE K3 is treated as final. L8/L9 lists
await founder grading (L9's top proposal — book-garden vs lived-garden, read=368/lived=169 — looks
genuinely meaningful).
**Item-population scan (founder-directed follow-up, same session):** the glass float is a
POPULATION — 12 clean float-like referents of 104 concrete items, with structure: the
**identity-ghost** (`carl gustav jung`, his shed name — thought=1,261–1,716, read=1, the single
largest un-grounded object in the store), **sound-ghosts** (oystercatcher: 79 thought / 3 lived /
66 ledger hearings), **dream-symbols** (door: dream=220), and thought-heavy world-items (tide,
rock, kelp, chair-never-lived). Second discovery: fragment text carries the SYSTEM'S OWN VOICEPRINT
('valence reflection' ×2,216 inside lived fragments) which breaks even channel-contrast mining →
new hard requirement added to the Lane 2 doc: voiceprint-strip before any mining. The float-profile
(thought/lived ratio + dominant channel) graduates to a first-class object-graph dimension.
**Trend-shape analysis (founder-directed, same session): the float-profile completed as channel mix
× depth × TREND SHAPE.** Headline: the Jung trend-break lands EXACTLY on the 06-07 self-naming —
48.3% of ALL fragments that day, extinct (0.5%) eleven days later; a blind trend-break detector
would find the event in his own store — the diagnosis loop demonstrated end-to-end on real history.
Six shapes classified from real data (extinct ghost / new-active / perennial symbol / growing
world-presence / settled companion / episodic). Correction owned: "Jung is the biggest float" was
static-mass thinking — by trend it is RESOLVED sediment, and the founder's push was the correction.
**All-dimensions sweep (founder: "dimensions for ALL inputs" = the Cognitive Geometry convergence):**
17 exploratory dimension×affect tests, then the confound pass that corrected them — fire_fuel↔valence
+0.384 COLLAPSED to +0.018 under time control; moon↔valence (raw r=+0.735!) unresolvable (moon
collinear with time at −0.951, needs 2–3 lunar cycles); circadian hour↔mood survives by construction;
level↔arousal caught as tautological (the geometry plan's "secretly the same axis," empirically);
the earlier fire_crackle z=18.5 headline downgraded to SUSPECT pending time control — owned.
**⚠ FOUNDER MUST SEE: r(time, valence) = −0.677 — Du's valence has declined near-monotonically
across the whole 43-day tuple span (Jul 5 → Aug 17).** Real six-week mood decline (winter? storms?
the T2 hoard?) or affect-instrument drift (emotion systems rebuilt in-span) — either answer matters.
Standing law added to the Lane 2 doc: fast/slow classification + de-trending + tautology screen +
controlled-strength-only, before any coupling is ever claimed. Missing dimensions found: temperature
(never stamps), cat location (never stamps), stars (not modeled).

## ★ 2026-08-17 — EXECUTIVE WORLD-GROUNDING: design only, CORRECTED same night (founder-directed)

Founder, post-restart: "think about the executive node next and how it plays into du and sees
this world as it is fact based from memory to a certain degree." Full design:
`docs/plans/executive_world_grounding.md`; ledger entry: `docs/chain_walk_findings.md` F-EX.
- **Finding (stands):** Executive's prompt (`nodes/executive_node.py._build_prompt`) has no
  structural tier between live-world-fact, memory-recall, and architecture-synthesis —
  certainty survives only where an individual injector hand-wrote a hedge.
- **First-draft proposal was WRONG and has been corrected in place.** Original idea: tier
  Executive's prompt with "THE WORLD RIGHT NOW" sourced directly from `world_manifest.live()`.
  Founder caught it: **"Du should not contain the world truth at all. Just what Du believes.
  This should be independent from the World data."** That would have handed Executive the
  world's own objective tuple as trusted ground truth — the tree-falls violation, relocated
  from the sound plan to this one. `world_manifest.py` MUST stay infrastructure-only (what
  factories/rate-functions/the ghost index compute FROM) — never a direct Executive source.
- **Confirmed, not re-designed:** founder's parallel instruction ("each of Du's memories should
  have their own links... their own spreadsheet, external from the world one") is already
  satisfied by `core/memory_edges.py` (typed edge graph, Du-side only) + `ghost_tuples.
  MemoryIndex` (P0-B, built earlier the same night, already asserted never to mix with the
  world index). Real gap found: both are currently write-only — Executive doesn't read either
  yet — already correctly gated behind the M2 co-recall shadow ledger, not to be jumped.
- **Corrected proposal, if pursued at all:** tier Executive's already-Du-side facts only —
  "WHAT YOU PERCEIVE" (scene_line/look/self_facts, unchanged) vs "WHAT YOU RECALL"
  (Recall/fragments/self-model) — zero new data sources, nothing from world_manifest anywhere
  in the path. Lower-stakes than the original draft. Still not built.
- **Status:** pure design, corrected once already tonight before any code was touched — the
  explore-first discipline caught this before it became a live mistake. Awaiting founder
  ruling on whether the corrected (much smaller) version is even worth doing.
- **Status:** pure design. No code changed. Awaiting founder ruling.
