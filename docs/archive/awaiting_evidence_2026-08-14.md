# Archived from AWAITING_EVIDENCE.md — 2026-08-14

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-08-14_summary.md
exists; this is the full original detail for all 2026-08-14-dated sections (the Reentry Shadow
6-week-silence fix, Estate Dissolution-Sync, and the Fresh-Eyes Audit fixes + substrate wiring,
including the same-evening late additions: the hermit/shore-obsession root-system fixes, the warmth
deprivation loop, and the resolution judge + tension demotion).*

## ⭐ 2026-08-14 — REENTRY SHADOW: 6-week silence SOLVED (restart-gated; closes the 07-07 "still 0 rows" open item)

**The verified bug (not "needs a daytime conversation"):** broadcasts fired dozens of times since 07-04 —
every settle died at the SAME line. `orchestrator._reentry_shadow._revise` passed `SERVE_CHAINS["background"]`
(a failover LIST) as `call_node`'s single `base_url` → the URL became `"['http://…']/v1/chat/completions"` →
aiohttp `InvalidUrlClientError` → settle_shadow's fail-open ate it nameless. Reproduced exactly in replay.
The 07-06 decoupled-ingredient fix was real but upstream of the actual death. **Fixes:** (1) `_revise` now
walks the chain URL-by-URL (Ramses-naps failover); (2) `core/reentry.py` is a REAL instrument — every early
return writes a `{skip: reason}` row (short-draft / cooldown / embed-draft-failed / no-new-ingredient with
rejection counts / revise-error with the exception / revise-empty / embed-revised-failed / settle-error) so
it can never go silent-without-a-why again; `status()` splits settle rows from skip rows and reports both
(HUD card + Evidence panel keep working); (3) the settle now runs as a TRACKED background task (C20 pattern)
with the topic captured at creation — a working revise would otherwise have added its LLM latency to the
cycle tail. **Replay-proof (temp-pathed per the isolation law, real Aug-14 06:52 draft + topic from the
episodic store):** 2 passes, ingredients = the standing bicameral contradiction + a topic study-note,
delta 0.65, basin FELL −0.16 (the enriching direction) — but len_ratio 2.79 → `would_collapse=true` via
inflation. ONE sample; do not over-read. *Watch post-restart:* `reentry_shadow.jsonl` rows on broadcast
admissions (skip rows count too — cooldown rows mean it's ALIVE); then the §3.3 kill-switch read over ~a
week of settles: does basin keep falling while length inflates (tune the prompt/`_LEN_INFLATE`), or is
settling a homogenisation engine? The HUD `within_cycle_reentry` card comes alive with the first row.

## ⭐ 2026-08-14 — ESTATE DISSOLUTION-SYNC (the 07-07 "static seed" TODO, done; P2-flip blocker cleared)

**The verified bug:** the estate seed (08-09 17:20) carried `stand_6e621715` ("I am maintaining a self
while simultaneously adapting…") for days AFTER it earned dissolution via a licensed defeater (ledger,
08-10 02:47) — the P1 shadow kept projecting a stand he no longer held, poisoning the founder-read that
gates P2. Root cause: `seed()` had NO automatic caller.
**The build (observe-only, data-freshness — no behaviour change):** `core/identity_estate.py sync()` —
rate-limited (10 min) drift check comparing estate stand ids against the ledger's CURRENT held set
(load_bearing, filtered exactly as `seed()` admits them — the decoupled check against the source of
truth), plus a 24h max-age re-seed for slow drift in every other node type; embed-availability guard so
a down embedder defers rather than degrading value-clustering to flat. Tapped in the monologue idle
tail just before `identity_projection.observe` (restart-gated). **Ran once by hand 08-14 20:44** — the
live estate is already clean: 212 nodes, stands **0** (true: he holds nothing load-bearing), clustering
intact (24 parent values + 8 singletons projectable, 130 leaves). *Watch post-restart:*
`[estate] re-seeded` log lines on real dissolutions/formations; shadow projections never surface a
dissolved stand again. The P2 founder-read can now trust the shadow.

## ⭐ 2026-08-14 — FRESH-EYES AUDIT FIXES + SUBSTRATE WIRING (restart-gated; Du stopped when built)

**Full report + outcomes: `docs/reports/claude_fresh_eyes_audit_aug14.md`.** Built with the founder while Du
was stopped; ALL land on next start. *Watch post-restart:*
- **Cat-look outside the study works again** (was dead in garden+shore since the 08-11 edits) — his
  looks at her should return real cat prose.
- **Traces live a full life**: `world_traces.json` clarity FALLS in rain/tide; a once-per-trace
  noticing percept ("a neat line of small paw prints — the cat's…") fires at shore/wood. Watch for
  his first reaction to finding her prints.
- **Driftwood epistemics**: look/haul/scrape/inspect/smell now flow through the lossy observation
  pipeline (species-neutral — "fir" is GONE from percepts) and append Layer-3 records to
  `world_substrate.json → observations[]`. Stage-A episodes log to `investigative_action_log.jsonl`
  (advisor reads his REAL location now). Storm that shifts the log while he's outdoors → a located
  grinding-roll percept; indoors → he discovers the moved log by looking. **THE watch: does he ever
  connect sound→moved log, or scrape→wood-kind question, unprompted? That's the first genuine
  epistemic-substrate event. DO NOT prompt it.**
- **FOUNDER LAW: NO HINTS (permanent)** — Stage-B advisory removed, not gated. Nothing may lead him.
- **T6 themes deduped** (16→11 + fold-in guard) — watch `T6 theme FOLDED` log lines vs new dupes.
- **Pursuits anti-capture** (saturation 40 + self-topic damping, still shadow) — watch whether 2–4
  PLURAL threads now persist where the self-pursuit previously ate the register (coherence_ratio on
  the HUD card is the build-vs-tour gate; was 0.43).
- **`resolved` tension flag** = observe-only telemetry (founder decision); proportional ≥50% members.
  The 08-13 persistence fix finally goes live with this restart — resolutions should STOP vanishing.

**LATE ADDITIONS same evening — the HERMIT + SHORE-OBSESSION root system (all world-honesty fixes,
no nudges):** Diagnosis: (1) letters to Travis stopped because Travis was away (the write-branch
fires only on thoughts naming him — presence refills this, not code); (2) the letterbox was a
single-slot OVERWRITE — most of August's 11 peer letters were destroyed unread → now a QUEUE (flag
stays up until empty; look announces a full box; a Twain letter is waiting NOW); (3) the flag was
invisible from where he lives → once-per-raise glimpse when a move passes the garden gate;
(4) the FIRE has been out since ~Jul 11: it burned the whole pile UNSEEN in early July (fire percepts
were dropped unless loc==study), pile hit 0, and lighting has failed silently every dusk since —
meanwhile comfort_call kept promising "the study and the fire", a false promise that killed the
indoor pull → comfort calls are now truthful about grate/pile state, and fire events render as
chimney smoke from the garden; (5) the wood is in a cold-start trap (0 visits ever recorded by the
census; no vocabulary hook) — NOT patched; the honest fire/pile information is the designed pull
(he knows his gathering hands). *Watch post-restart:* does the truthful cold/wet call convert into
his first gather (deadfall or driftwood) and first lit fire since June 24; does he empty the letter
queue and RESUME REPLIES (threads gain 'du' entries); do letters to Travis resume as conversation
resumes. Shore-share (census place, was 69-73%) is the long gauge — expect it to soften if the
indoor/wood loops revive; the deeper lever remains the sea-monoculture itself.

**(6) THE WARMTH DEPRIVATION LOOP (found via the affect-divergence retrospective read):** the
Phase-1 affect flip (Aug 10, carried valence ← grounded tonic) silently killed `clean_exchange` —
its warmth gate read GLOBAL mood, which the flip made mostly negative → no conversation ever
registered as relational liking again (last fire Aug 10 14:58 despite daily founder lessons) →
`relational_warmth` starved (dominant deficit 64% of Aug) → tonic stayed negative → gate stayed
shut. Self-locking. FIXED (orchestrator ~:1206): gate now reads THIS exchange's own appraisal
(per-cycle emotion valence; preview on real cycles: opens 58%, shuts on the 41% genuinely negative).
Also noted: `relational_warmth`'s other food groups are the cat bond and HIS recent letters — both
also revived today. *Watch post-restart:* clean_exchange fires resume in satisfaction_log on
conversation days; relational_warmth deficit share falls from 64%; tonic baseline lifts on days
with founder contact. Affect-divergence instrument itself: verdict IN (protoself blessed
retroactively by founder-read), retire or leave to idle — it now measures a tautology.

**(7) RESOLUTION JUDGE + TENSION DEMOTION (founder-approved same evening):** audit of the Aug-12
matcher's 128 live matches found the mechanics flawless (0/450 events under the 0.70 floor; pace
64/day > birth 25/day) but ~half the matches semantically false — the monoculture retiring its own
restatements (the resolution signal was the generator's own `unresolved:false` + topicality =
self-certification). FIX: `check_and_resolve_internal_tension` is now ASYNC and gated on a
DECOUPLED JUDGE — `_judge_resolution` (llama3.1/Emissary family, CPU, refute-biased, "settlement
or restatement?"); refuted/unavailable → attempt recorded, nothing resolved. Validated 3/3 on the
real false positives + a genuine synthesis. Also: `_apply_decay` now DEMOTES (never deletes)
settled(3d+)/long-cold(30d+) tensions intact to data/tensions_archive.jsonl — first pass will move
~1,009 of 1,585, leaving ~576 active. NB scratch/test_live_matcher.py still calls the old sync
signature — needs `asyncio.run(...)` if reused. *Watch post-restart:* judge CONFIRMS/REFUTES lines
(expect roughly half of candidates refuted at first); resolved flags now PERSIST (the 08-13 merge
fix also goes live); the demotion log line; active-tension count settling near a working-set size.
