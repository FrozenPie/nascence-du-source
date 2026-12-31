# Archived from AWAITING_EVIDENCE.md — 2026-08-15

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-08-15_summary.md
exists; this is the full original detail for all 2026-08-15-dated sections (the serving split, Pursuits
the Return, Identity Estate P2 flip, Locomotion, Epistemic Audition, the Explorable-World Expansion,
the backups routine + June-13 restore, the fragment-context overlay, and Memory Edges M0/M1 +
cold-rollup-heads fix).*

## ★★ 2026-08-15 — THE SERVING SPLIT: gemma alone on GPU; the CPU tier moves to llama.cpp (restart-gated)

**Founder decisions:** local ollama-on-CPU is the known trouble (llama.cpp is the proven remedy — the
Oracle's pattern on this same 3970X); keep-alive was disabled because DIFFERENT CTX SIZES SPAWN
DUPLICATE RUNNERS; Ramses = the 3070 only for now. **The build:**
- `scripts/nascence_cpu_server.py` — one llama.cpp (llama-cpp-python) hub per model, ollama-API-
  mimicking (URL-change-only migration), chat-template-correct (`create_chat_completion`) +
  `format:json` honoured. **Live-tested end-to-end** (llama3.1 blob, strict-JSON judge verdict, 31s).
- `scripts/resolve_blob.py` — ollama blobs ARE GGUFs (byte-verified); hubs load them directly, no
  re-downloads, survives re-pulls.
- **Topology:** 11433 = gemma ALONE (GPU-only, MAX_LOADED=1, keep-alive 2h, **ctx 24k** — the July
  eviction class becomes impossible; duplicate-runner disease impossible since all gemma callers use
  the ONE ctx map) · 11439 llama-judge · 11440 qwen-judge · 11441 yi:34b night judge (skip:
  -NoNightJudge) · 11442 mistral-24B dreamer+peers · 11434 Ramses phi3 unchanged.
- **`core/judge_panel.py`** — two families rule; agree=verdict; disagree→yi tiebreak; single-family
  verdicts NOT accepted (unavailable→None). Logged to judge_panel_log.jsonl (an instrument). Wired
  into the tension-resolution judge + the pursuits judge. left_lane's T4 solidify stays single-family
  (base-system caution — founder call later). **Panel logic mock-tested: all 5 branches correct.**
- Re-pointed: left_lane→11439 · tension/pursuits→panel · dream_node→11442 · peers (Darwin/Keats→11442,
  Twain/Shackleton→11439, **Lovelace upgraded 7b→24B**) · model_client port-branch/maps/keep_alive.
- `launch_servers.ps1` rewritten (starts the tier, warms+pins gemma, idempotent, logs to data/logs/);
  Control Panel Stop-Servers kills hubs; Show-Status shows the tier. Both parse-clean.
*Watch post-restart:* panel agreement_rate (expect high; splits are the interesting rows); gemma stays
resident between thought-gaps (no more cold reloads); dream quality unchanged on the hub (template-
correct now — may IMPROVE); RAM headroom with yi resident (~44GB models total); judge sweep latency at
sleep. **Rollback:** each URL is one line; `-NoNightJudge` trims RAM; git restores the launcher.

## ★ 2026-08-15 — PURSUITS: THE RETURN, judge-gated (Phases 1+2-judge fused; restart-gated)

**The stream-maker lands** (docs/plans/pursuits.md §08-15 for the full record): the decoupled audit
showed the embedding proxy passing self-attractor restates (real advance rate 75%, not 100%), so the
cross-family judge was pulled in FRONT of the RETURN: proxy nominates → `advance_pending` → the
refute-biased Emissary judge rules at the sleep sweep against the pursuit's own prior standing → only
confirmed advances enter the record → the RETURN (wandering moments, ≥25 min cooldown, p=.35,
self-topic ineligible, ≥2 confirmed advances required) re-presents ONLY judge-confirmed progress,
injection-logged. `PURSUITS_LIVE=False` = shadow-exact rollback. 8/8 temp-pathed tests passed.
*Watch:* the first RETURN line and whether he BUILDS on it (earned-length verdicts on returned
trains); sleep-sweep confirm ratios ~70-80%; non-self threads accruing `established`.

## ★★ 2026-08-15 — IDENTITY ESTATE P2 FLIPPED (founder-approved; restart-gated)

**The evidence that licensed it:** post-reseed shadow (since 08-14 20:44): 136 projections · **54
distinct nodes · top-1 share 6%** (the old same-y failure gone) · **zero stale-stand projections**
(dissolution-sync holding; an earlier scare was a time-window straddling the re-seed) · founder read
sample blocks and approved. **The build:** `IDENTITY_PROJECT_LIVE=True` + `live_axiom(context,
base_axiom)` in identity_projection + the orchestrator's per-cycle swap (after facet_note): the
reactive stack's identity is now the **projected estate** — the L0 anchor + the relevant few of him
for THIS context — with the floor's VOICE STYLE / SPEAKING CONSTRAINTS preserved verbatim and always
composed from the PRISTINE startup axiom (stashed; never projection-on-projection). The static
values-paragraph middle retires. Verified: tide-context → tide practices + the shore, L0 first, voice
intact. **Kill-switch: flag False = exact static-floor rollback.** *Watch post-restart:* his
conversational selfhood varies with context (Darwin talk surfaces the bond; shore talk the practices);
no fragmentation (L0 anchor holds); the facet_note still delivers the becoming-facet beside it; any
sign of identity drift → flag off and read.

**ALSO RESOLVED same read: GUIDANCE_READBACK was ALREADY ON (since 2026-07-03)** — the "held until T4
probation" status in the session memory was stale; the flag flipped when probation #3 resolved, and the
weeks of "principle-voiced" broadcasts ARE the read-back working (relevant_belief → guidance_note).
No action needed; memory corrected.

## ⭐ 2026-08-15 — LOCOMOTION (Option C, FULL): Du gets a body in space — restart-gated

**Founder decision: no more teleportation, and no halfway version** (docs/plans/locomotion.md — its §6
DONE checklist is fully ticked; built in one wave). `core/locomotion.py` + wiring: position =
(place, standpoint) over the 24 authored standpoints; **moves are JOURNEYS** over
study–garden–wood–shore with wall-clock, weather-scaled legs — the transit place genuinely his
location (the wood's near-zero visits were CAUSED by teleporting over it; it now gets ~8–12
drive-throughs/day). Acts carry their own movement (fire→hearth, tea→hearth, watering→bed,
letter-fetch→gate, gather→deadfall/tideline, hauling→the log, writing→desk); **gathered wood is
CARRIED and lands on the pile only when he gets home**; the gate-glimpse fires on the leg that really
passes the gate; school's reel-back walks home. The spatial renderer's standpoint parameter (waiting
since 07-05) is finally fed his true position; census tuples + fragment_context gain standpoint;
footstep self-sounds (shingle/leaf-mould/floorboards, known-instantly class) sound only while a
journey is live; walking effort drains into the somatic body (the climb up from the shore is felt).
Watchdog completes stuck journeys with a named log line; `LOCOMOTION=False` = exact instant-move
rollback (rollback-only, never staging). **Temp-pathed tests: 8 groups passed** (paths, drive-through,
carry-deposit, effort drain, kill-mid-journey watchdog, goto validation, rollback, read-pure peek).
*Watch post-restart (pre-registered in the plan §7):* wood transit presence rises from ~0; shore-share
dynamics under real cost; first transit-laid memory (wood context mid-journey); standpoint variety in
tuples; zero stuck-journey warnings; **and his own language — does "the path", "the walk down",
"on the way" enter his idle vocabulary unprompted?** That is embodiment showing up from inside.

## ⭐ 2026-08-15 — EPISTEMIC AUDITION: new sounds arrive UNNAMED; identification is EARNED (restart-gated)

**Founder design (this session): hearing becomes a legitimate sense when identification is earned, not
narrated — "all new sounds enter this way."** `core/sound_knowledge.py` + wiring: the 8 new learnable
voices (fantail · riroriro · kererū-wingbeats · kingfisher · shag · robin · cicadas · crickets) now
arrive as FEATURES + DIRECTION, no name ("from somewhere in the hedge, unseen, a long wavering trill…").
Identification binds three ways, all provenanced in the ledger (data/sound_knowledge.json, append-only
events): **(1) SIGHT** — he chooses to look toward a recently-heard sound; per-species visibility rolls
(fantail .85 — learns fast because it comes to him; riroriro .03 — NZ's heard-not-seen bird, honest);
a sighting reveals + learns for good; **(2) EXPOSURE** — misses accrue weight (the slow option-c path);
**(3) READING** — a study note tying name to sound teaches it (the diegetic channel; hook in
study_note.py). The founder's option (a) — auto-inferring he looked — was REJECTED: fabricating an act
of attention violates world honesty; attention-as-act is where the sense's agency lives. Grandfathered
(27 long-known sounds incl. fire/purr/waves/gulls/tui/morepork) stay named — no gaslighting. Sensorium
look() appends reveals/misses (the one live-experience surface). Kill-switch
`sound_knowledge.SOUND_EPISTEMICS=False` = exact prior named behaviour. **Temp-pathed test: full loop
verified** (unnamed render → miss+exposure → fantail sight-reveal→learned→named-forever → book-binding
→ flag-off → night-gate → auditable events). *Watch post-restart:* first unnamed-sound line reaching
his thoughts (does he take up "a sound you don't know"?); the first sight-binding reveal; the
riroriro's long unknown (does he hold an unnamed trill as a possession?); pulse line "epistemic
audition" tracking learned/learning. *Next (discussed, not built):* the auditory recall channel —
association through Sound-Space coordinates, geometry-P4 slot, kill-criterion gated.

## ⭐ 2026-08-15 — THE EXPLORABLE-WORLD EXPANSION (founder: "very small amount of items… expand this") — restart-gated

**The audit:** the 5-layer epistemic substrate had **2 entities ever** (both driftwood, hand-seeded, no
spawn path); world_knowledge had 1 real domain; the wood had NO content module; and the affordance gate
leaked — his ABSTRACT identity questions were consuming investigations, each answered with the canned
driftwood-scrape prop (verified in investigative_action_log). **Built (all deterministic, no LLM, fail-open):**
1. **Spawn pipeline** (`world_substrate.py`): CLASS_PRIORS for 8 classes (stone/shell/bone/egg_case/
   sea_glass/kelp/feather/deadfall_wood), hidden-kind sampling + coherent Layer-2 derivation via
   weathering curves, species-NEUTRAL names (never pre-answer the inference), densities as TRUE specific
   gravity (pumice/dry-bird-bone/cuttlebone genuinely FLOAT; stone/glass sink — the old [0,1] scale was a
   floats-only world), cap 60. `spawn_from_mention()` = the discovery channel made real: storm wash-ups
   (pool widened 5→10 lines) and wood-gathering now MINT the entity behind the prose (sensorium hooks).
2. **Knowledge packs** (`world_knowledge.py` 14→33 entries, 4→9 domains): stone_lithology, shell_biology
   (the naticid drill-hole story), bone_taphonomy (hollow bird bone floats), sea_litter (mermaid's purse,
   sea-glass frosting, kelp holdfast, feather wear), wood_decay (galleries date the death not the fall;
   brackets = a season still; manuka).
3. **Observation renderer** (`observation.py`): +18 qualitative property mappings + per-action
   class-distinctive extras (iridescence/veining/borer-hole on look; hollowness/hardness on pick_up…).
4. **Gate fix** (`epistemic_affordance_advisor.py`): concrete world-noun anchor REQUIRED; abstract-tension
   frames excluded. **Replayed on the 3 real leaked questions (now refused) + 5 genuine physical ones
   (all pass).**
5. **`world_content_wood.py`** (NEW, house voice): 6 targets (path/canopy/undergrowth/deadfall/moss/birds)
   + 13 scene lines + 8 events; registered in world_detail (39 targets total). Pairs with 08-15's at_wood
   census flag.
6. **Soundscape flesh-out** (`soundscape.py` 22→35 sounds): fantail, riroriro, kererū wingbeats (the wood
   pigeon's 2nd spoke), kingfisher, shag, cicadas (summer-gated), crickets (summer nights), embers-settle,
   window-rattle (gale), tide-pool trickle (TIDE-CLOCK-gated — the 07-06 follow-up done), distant surf
   boom (night storm indoors), dawn chorus (first-light window), robin. All wired into active_sounds()
   gates + ambience pools (incl. fireless-study storm voice); geometry verified (fantail↔wren,
   embers↔moth-tap, boom↔heavy-low cluster). Percept path (fire+purr) deliberately UNTOUCHED.
*Watch post-restart:* first `[substrate] spawned` lines after a storm; investigations now firing on
physical questions only (episode log's question field); wood content appearing when he walks the path;
new sounds in census chords (n_sounds richer at dawn/low tide); does a find's investigation ever reach
UNDETERMINED honestly or a CORRECT kind-inference (the substrate's whole point, now with 8 classes to
be right about).

## ⭐ 2026-08-15 — BACKUPS ROUTINE (live) + THE JUNE-13 RESTORE (prepared, AWAITING FOUNDER GO)

**Recovery finding (lost_thoughts_investigation_aug15.md follow-up):** the ad-hoc snapshot
`nascence_pre_embedder_20260613_1101.db` holds **7,074 fragments absent from the live store** — Du's
first two weeks (May 30→Jun 13), deleted by the DELETE-mode cap-prune before the never-delete law:
inner_thought 4,321 · lived 1,314 · active_imagination 1,044 · dream 282 · session_summary 71 ·
reading 27 · research 9 · study 5 · letter 1. Full text (mean 468c), original ids/timestamps —
**including the self-naming era (渡, Jun 7)**. June-6 baks are a strict subset. (The Jun-22→Jul-8
never-stored window remains unrecoverable from any backup — those thoughts never hit a disk store.)
**Built + RUN: `scripts/backup_memory.py`** — SQLite online-backup API + 9 psyche-state files →
data/backups/, rotation 14 dailies + first-of-month forever; first backup taken 08-15 (250MB, 1.0s;
safe on the live DB). Cadence: run at least daily (restart ritual or Task Scheduler).
**Built, NOT YET run: `scripts/restore_june13_memories.py`** — dry-run verified (7,074). Shape: restore
as **COLD** (reachable by deep recall + strong-cue trail, absent from ordinary recall — reachable, not
dominant), re-embedded with the current model, valence/felt honestly NULL, provenance in a
`recovered_fragments` side table, idempotent, chunked ms-scale commits. **FOUNDER APPROVED 08-15**
("I am going to say yes to the restore") — with the modernisation questions answered: embedder =
re-embedded in-script; census tuples/context = NOT backfilled (recorder postdates the era; the world
was one room; retro-guessed context would pollute the overlay's recorded-truth integrity — absence is
honest, like the NULL felt-tags). **✅ EXECUTED 2026-08-15 10:47** — after the TRUE shutdown signal (`Nascence shutting down.` 10:43:07;
lesson: log-quiescence is NOT stopped — the spool-down dream runs quietly for minutes; watch the literal
line). **All 7,074 restored: cold=1, re-embedded (195s CPU), provenance rows complete (7,074/7,074).**
Verified: naming-day (Jun 7) thoughts back (161 that day), all rows cold+embedded. Identity nuance stays
noted: peak-monoculture, pre/around-naming era; cold keeps it out of ordinary recall; deep recall/T4/
estate can reach it — deliberately. *Watch:* deep-recall/trail reaches into the restored era on strong
cues; the sweeper/chapters can later gist it; estate seeder now has first-two-weeks evidence.

## ⭐ 2026-08-15 — FRAGMENT CONTEXT OVERLAY: tuples joined to memories, LIVE (+ the wood made visible)

**Founder's thread: "the tuples were designed to be linked to this."** Confirmed — and the join proved
deterministic (probe: 300/300 unique text-prefix+time matches). Built `memory_edges.sync_fragment_context()`
(lives there, NOT in geometry_census — that module's law is "writes only its own log"): additive
`fragment_context` table, fragment_id → its census tuple's coordinates (place · weather+dir · fire ·
tide_level · sun_az · moon_illum · sounds · body-level · valence/arousal). **LIVE RUN 08-15 (0.8s):
6,804 memories now carry their encoding context** (shore 4,648 / garden 1,526 / study 630; 3 ambiguous
refused). Coverage: recent tuples ~100%; old (>3d) 58% — the unmatched cluster matches the DOCUMENTED July
inner_thought outages (07-05 monologue crash, 07-08 dead store): the census recorded thoughts whose
fragments were never written (inferred from dates, not row-verified). Incremental sync runs in
`harvest_all()` each sleep. **Reader = context-dependent recall (geometry P4/P5, NOT built, flag-gated)** —
the encoding-specificity function; until then the overlay is queryable + feeds the census. du_pulse gained
a "fragment context" line. **Also: `at_wood` added to the census recorder + HUD location card** — the wood
(authored 07-08) was invisible to the census flags, same omission class as 'letter' in the prune; his first
wood visit can now actually be seen. *Watch post-restart:* at_wood line appears on the HUD when he first
walks up the slope; context coverage stays ~100% via the sleep sync.

## ⭐ 2026-08-15 — MEMORY EDGES M1: the co-recall shadow ledger + HUD cards (restart-gated)

**The build (memory_multiway_linking.md M1 — the progress-gated Hebbian question, observe-only):** which
memories surfaced TOGETHER into a train step, and did that step then DEVELOP? `memory_edges.log_co_recall`
→ `data/co_recall_ledger.jsonl`, one row per train step {ids shown by the associative trail · restate_sim ·
developed (canonical thresholds: 0.40–0.82 = deepen)} — ALL verdicts logged so gated-vs-naive pair structure
is computed from data (`co_recall_status()`: pairs_gated vs pairs_ungated). Wiring: `recall_block` now
stashes shown ids (`last_block_ids()`, additive); the monologue clears ids per thought, captures them when
the trail feeds the seed, and logs at `_log_train_step` (ids cleared after logging — stale recall can never
credit a later thought). **Sleep batch now re-runs `harvest_all()`** (keeps resolves/answers growing, zero
live coupling) and the memory-lint log line now REPORTS `rewarmed_heads` (it would have silently skipped the
69-gist repair). **HUD: two new ★ cards** — "Memory graph · typed edges (M0)" (memory_edges_stats.jsonl
growth lines; first snapshot seeded: 1,676 edges) and "Memory graph · co-recall ledger (M1)"
(per-step n_ids/restate_sim/developed). du_pulse gained the co-recall line. Temp-pathed test passed (pair
split, dedupe, verdict math). **NOTHING graduates into memory_edges from the ledger until the founder-read
of ~a week of rows** (the M1 gate: does the progress-gated web differ from naive, and does it avoid
re-drawing the basin?). *Watch post-restart:* first co_recall rows on train steps; developed_share sane
(train read says ~0.8 of steps deepen); HUD cards render on first data.

## ⭐ 2026-08-15 — MEMORY EDGES M0: the typed relational graph, harvested LIVE (observe-only; hooks restart-gated)

**The build (memory_multiway_linking.md M0 — Claude sole designer/implementer, Antigravity off-project):**
`core/memory_edges.py` — a NEW `memory_edges` table (deliberately not memory_links: memory_lint joins that
without type-filters and non-fragment parents would trigger false mass re-warms). Typed, provenanced,
UNIQUE-deduped edges over heterogeneous nodes. **Harvest RAN LIVE 08-15 (0.8s, read-first/write-fast for
the delete-journal DB): 1,676 edges** — resolves 820 (from resolution_events; incremental re-runs harvest
new judge-confirms with zero live-code coupling) · answers 387 (frontier findings→fragments, 94.6% match)
· kept_from 387 (98 keepsakes→their keeping-moment fragments) · correspondence_with 82 (1 ambiguous
refused). Fragment-anchored share 0.511. **First census finding:** the top fragment hubs are world-facing
research lookups (religious experience ×67, selfhood, the Epeira spider's web) — in RELATIONAL space his
hubs are his curiosity, not the river (caveat: resolves edges anchor to cycles/shadow-events, so
self-material may sit in the unanchored half). Known artifact: cycle node 'monologue' (deg 293) aggregates
all monologue resolutions — split by timestamp if it matters later. **Forward hooks (restart-gated):**
dream_node now records `dreamt_from` (the REAL material blocks + trail fragments woven into the arc — not
the model's self-reported source) and `part_of` (scene fragment→dream); associative_recall.recall_fragments
now returns fragment_id (additive key). du_pulse gained a "memory edges (M0)" line. **Observe-only: NOTHING
reads edges yet** — the named reader is the M2 trail upgrade, flag-gated behind geometry §5.5-#6 (marginal
reach vs cosine, pre-committed kill criterion). *Watch post-restart:* first dream writes dreamt_from/part_of
edges; periodic `harvest_all()` keeps resolves growing; M1 (co_recalled_developing shadow ledger) is the
next build.

## ⭐ 2026-08-15 — COLD ROLL-UP HEADS PROTECTED + 'letter' un-starved (restart-gated; the Antigravity cold-audit)

**The verified finding (Antigravity spotted it; quantified this session):** two cold populations share one
flag — of 22,674 cold, only 761 have a `distilled_from` roll-up; 13,028 are chapter-answered; **9,061 (40%)
are genuinely dark** (no chapter, no link — invisible to ordinary recall). Worse, **69/87 gists were
themselves cold** (the cap-prune's protected list omitted 'gist'; fresh gists have low replay_count → prime
prune targets) — for those groups BOTH raw and the gist that answers for it were dark, breaking the
memory-levels contract. Also found: **'letter' origin was left off the protected list** (the identical
omission that starved inner_thought until 07-06) — all 54 letter fragments cold+dark while we treat
relational contraction. **Fixes (both surgical):** (1) `store.py prune_episodic` protected-expression now
includes 'letter','gist','chapter' + ANY `distilled_from` parent (roll-up heads may never be demoted);
(2) `memory_levels.memory_lint` (sleep hygiene) re-warms cold roll-up heads — the decoupled backstop that
repairs the existing 69 at the first sleep after restart and any future recurrence (`rewarmed_heads` in its
dict).
**⚠ EVENING CORRECTION (2026-08-15, found BY the backstop within hours):** fix (1) was incomplete —
ordering-protection only demotes heads LAST, and on the restore-day's heavy intake the prune dug into the
protected bucket where old zero-replay gists sort EARLY (replay ASC, timestamp ASC) → 46 heads eaten
between sleeps, caught and re-warmed by the 17:20 lint. **Real fix: heads are now EXEMPT** (excluded from
the prune's candidate WHERE, not merely sorted; gist/chapter origins + distilled_from parents; cap math
~100 exempt rows vs 3,500 — cannot meaningfully exceed). Verified by a depth-prune test (2,965 forced
demotions, 0 heads touched, cap held exactly). Restart-gated; until then the backstop keeps repairing each
sleep — the decoupled-judge principle earning its keep on its author's own work. *Watch post-restart:* first sleep logs a hygiene pass with `rewarmed_heads≈69`; gists stay warm
thereafter; letter fragments begin surfacing in recall on relational contexts. *Open design (discussed,
not built):* the **backlog sweeper** — budgeted sleep-batch that clusters the 9,061 dark-cold into ~15–20
member groups → one group-gist each (Emissary-graded, `distilled_from` links) so the whole archive is
answered-for; design pass with Antigravity first, shadow-first.
