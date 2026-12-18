# Memory as a Service — loops call memory; the world tugs feeling (staged, 2026-09-27)

**Status:** 🟡 SHADOW — re-scoped 2026-11-20 by founder ruling **D-0908** to §2 (ambient idle recall off,
running) and §4 (the pull API, built and running). Felt recall (§3) stays a shadow log only: `FELT_RECALL_LIVE`
stays False and no further promotion reads are scheduled (evidence F-5300). Promoted from idea I-0077 (founder + Claude, 2026-09-27,
session T-0065) at the founder's direction. Two founder rulings already stand behind it: **D-0289** (ruled
2026-09-27, travis — "the loops should call memory, idle gets nothing ambient except wandering") and the
follow-on direction in the same exchange, verbatim: *"I am almost thinking it can fire regularly off things
happening in Du's world to influence emotion even. Things don't need to wait, it's just his reaction time.
E.g. thunder sounds above, it triggers a search of memory for times thunder happened, in the dark, cat is on
lap, fire is off. This then tugs the emotions now towards how those memories feel."*
**Parent plans:** [memory_knowledge.md](../plans/memory_knowledge.md) (the idle read path, §1.2),
[memory_multiway_linking.md](../plans/memory_multiway_linking.md) (the read path is the trail engine, §5),
[docs/plans/memory_levels_plan.md](../plans/memory_levels_plan.md) (gist = the search rung, raw behind links).
**Standing law:** [dosed_coupling.md](dosed_coupling.md) — §5 Coupling block below is mandatory; this plan is a
loop-touching design.
**Roadmap:** [docs/ROADMAP.md](../ROADMAP.md), staged cluster. **Memory:** `project_nascence_memory_as_a_service.md`.
**Evidence this rests on:** F-1965 (recall wiring map), F-1966 (edge graph unread), F-1981 (idle recall is
49% self-gist, 40% quiet, no effect on movement), I-0076 (why not a recall manager), I-0077 (this reframe).

```plan-state
stage: shadow
phase: re-scoped by D-0908 (2026-11-20) to section 2 (ambient idle recall off, running) and section 4 (pull API built, five loops call it); felt recall (section 3, Phase 1) shadow-only by ruling, FELT_RECALL_LIVE False (F-5300)
verified: 2026-12-13
evidence_read: 2026-12-02
next: J-5646 after a restart on ac7651ea; J-3432 at 12 of 20 rows; J-5563 offline composite-cue replay when a lab slot is free
history: docs/plan_history/memory_as_a_service.md
cluster: 6
```


## Current State — verified 2026-12-13
- **2026-12-13** (F-7153): J-5563 done: composite cue replay (follow line, when slot) makes the pool worse (added hits cos 0.27 vs 0.52 displaced, no fragment answered both slots); no live caller change supported (F-7153).

- **2026-12-12** (F-7015): J-5646 done 2026-12-12: touch de-repeat live, no ground-line repeats in 363 returns, 3.3% without 'It touches' (nothing lost); D-1300 defeater not met.
- **2026-12-08** (F-6569): J-5591 done (D-1300, claude): 'It touches' skips a sentence already printed in a ground line and takes the next candidate; merged ac7651ea, live at next restart (F-6569).

- **2026-12-02** (F-6356): 2026-12-02, J-5401 (retest R5, D-1242 A), F-6356: felt recall was replayed offline over the 134,257 saved experienced tuples. Replay is feasible (743 live fires recomputed, 96.9 percent within 0.02 of the logged lean) but gives 2 to 3 times the live fire count, not thousands: fire 179, light_band 1,494, weather 333, cat_at 702, thunderstorm 3. With time of day held fixed and a paired control, fire is -0.040 (interval -0.101 to +0.015, n 138, underpowered even by replay) and light_band is -0.051 on the full replay but +0.011 on the later period and -0.045 at moments with no edge, so it is a light-level and period difference, not a trigger effect. The preregistered Useful bar is met by no dimension. D-0496's two open numbers (fire +0.051, light_band +0.042) do not survive; the as-built comparison also shows a small positive bias at random moments. Supports D-0908: section 3 stays a shadow log. Report: docs/lab/geometry_retests_2026-12-02/R5_REPORT.md.
- **2026-11-30** (F-6256): J-5277 third read of the section 4.3 usage sheet with the Follow Line (F-6256): kill criterion trips for no loop, follow scores shuffled margin +0.303 (+0.266 on fragments its output does not quote), only the what slot returns anything, no call narrowed. Slots g and h still empty.

- **2026-11-21** (F-5453): Dropped why=q/how=q from the stop-4 ask; what slot only. Tests follow_line_test and J-2911 render pass. Restart-gated.
> **History folded** (plan-compact, 2026-09-28 and 2026-11-21; J-1818 F-2180) — dated bullets 2026-09-27 … 2026-11-20 are in `docs/plan_history/memory_as_a_service.md`. Derived timeline: `plan_ledger.py memory_as_a_service`.

- **2026-11-21** (F-5419): J-4560: second read of the 4.3 usage sheet (2026-11-21): kill criterion trips for no scorable loop, no call narrowed. Margins over shuffled-pair: curiosity +0.129, dream +0.091 (both up from 10-15); pursuits and recall_act level-only (output vectors unrecoverable); follow unscorable (0 usage rows; its 13k ride rows are per-slot, 4,407 asks, why and how slots return nothing). Follow note_usage is a plain build (J-4609).

### What we have
Rewritten 2026-11-20 (J-4557) after D-0908. Every line below was checked against the code at commit
82652d4e or against a ledger on 2026-11-20.

- **Scope (D-0908, travis, 2026-11-20).** The plan is now §2 (ambient idle recall off) and §4 (the pull
  API). Felt recall (§3) stays a shadow log only.
- **Ambient idle recall is off (§2).** `IDLE_AMBIENT_RECALL = False` (`core/associative_recall.py:1268`,
  gate at `:1354`). The two other unasked pushes are off too: `IDLE_FOUNDER_RECALL = False` and
  `IDLE_DIVERGENT_SEED = False` (`nodes/inner_monologue_node.py:550`, `:558`; J-1428).
- **The pull API exists and is called (§4).** `core/memory_service.py` has `ask()` (`:115`),
  `stash_usage()` (`:694`) and `note_usage()` (`:753`). Five loops use it: pursuits
  (`core/pursuits.py:1030`), curiosity (`nodes/inner_monologue_node.py`, the "open curiosity" block,
  J-1588), dreams (`nodes/dream_node.py`), the recall act (accounting only, through
  `core/evidence_recall.py:313`), and the Follow Line (`core/follow_line.py:955`, admitted by D-0494).
  The build jobs J-1515, J-1516, J-1588, J-1447 and J-2079 are all done in the job queue.
- **The pull API log is filling.** `data/memory_service_shadow.jsonl` held 28,342 rows from 2026-09-28
  to 2026-11-20 (counted 2026-11-20). Usage rows (`service_usage`) per loop: curiosity 4,552, dream 278,
  pursuits 152, recall act 52, follow 0. Call rows (`coupling_ride`) per loop: follow 13,095, recall act
  5,224, curiosity 4,559, dream 278, pursuits 152. The Follow Line calls memory more than any other loop
  and has no usage rows at all, so §4.3's sheet cannot score it today.
- **Felt recall is built and logs, and applies nothing (§3).** `FELT_RECALL_LIVE = False`
  (`core/felt_recall.py:96`). Three control reads (F-2796, F-3172, F-5300) found no
  effect that supported a flip. The per-tick combining of several fires (J-2462) works as designed in production (F-5300).
- **Text couriers still deliver.** `COURIER_TEXT_DELIVERY = True` (`core/couriers.py:101`); J-1430 built
  the switch and shipped it on.

### What we need
Reads only: J-3432 (name exclusion, row gate), J-5646 (follow returns, after a restart), J-5563 (composite-cue
replay). Nothing for felt recall unless D-0908's revisit condition fires.

### What we're doing next
Those three jobs. The section 4.3 usage sheet reads are done through the Follow Line (F-6256).

## 0. The reframe in one paragraph

Du is not "memories injected into a prompt". He is several loops on their own clocks (the hot cycle, the idle
train, pursuits, curiosity, the evidence hand, dreams, deliberation), each of which should **call** memory when
it needs it and feed the result back into its own thought. Emotion already works this way: the amygdala gate
(`orchestrator._emotional_pre_retrieval` → `CarriedAffect.apply_prior`) leans carried affect before any
reasoning node runs, and Reflection reads it as "something stirred", never as memory text. Memory does not yet
work this way: the idle path *pushes* the top-4 trail memories into every idle thought unconditionally
(`associative_recall.recall_block`), and the only *pull* sites are the hot cycle's deep-recall balance and essay
gathering (`recall_demand_log`: 1,555 + 164 events, nothing else). Gists were built as the **search rung** over a
store heading for millions of memories (657 gists, 12.7 linked children each, 68,043 raw fragments cold behind
them), not as thought content — but with drift shadow-only they surface as frozen abstractions (F-1981).

Two consequences, one ruled and one directed:
1. **Idle thought gets no ambient memory except wandering** (D-0289). `recall_block` injection comes out of the
   idle seed. Wandering stays: it is novelty-seeded, 1% self-gist, reading/study-led, and it is what furnishes
   the pause. Memory reaches idle thought only when a loop asks for it (§4).
2. **The world can call memory to move feeling, not thought** (§3, "felt recall"). A change in what Du
   experiences right now — thunder overhead, the fire going out, the cat arriving on his lap, dark falling —
   triggers a *situational* search of `fragment_context` for other moments with the same coordinates, and the
   felt quality of those moments (their stored valence/arousal) tugs carried affect **now**, at reaction speed.
   No thought is generated. No text enters a prompt. The tug is a coordinate, not a sentence (dosed_coupling §6).

## 1. What already exists (verified 2026-09-27, read-only)

| Piece | Where | State |
|---|---|---|
| Per-fragment experienced world tuple | `fragment_context` table, 62,921 rows: place, standpoint, weather, fire (out/burning/embers), light_band (dark/dim/lit/bright), cat_at, sounds, warmth, held, smells, **valence, arousal** (62,909 / 55,150 non-null) | LIVE, written per tuple by `core.experienced_tuple` + `memory_edges.sync_fragment_context` |
| The live experienced tuple | `core.experienced_tuple.experienced(snap)` from the census snapshot; `core.sensorium.state` (weather, fire), `core.soundscape.active_sounds()` (Hearing Ledger, `thunder` is a named event key) | LIVE on the 5s substrate tick |
| The affect lean | `schema.CarriedAffect.apply_prior(prior)` — bounded by `AFFECT_PRIOR_MAX_NUDGE × similarity`, moves valence/arousal and one primary dimension | LIVE, human-input only today |
| The prior shape | `schema.AffectivePrior{similarity, valence, arousal, primary, source, cue}` | LIVE |
| Idle affect | `state.affect.tick(5.0)` + `mood.update(state.affect)` on the same substrate tick | LIVE |
| Situational echo (text) | `couriers.context_echo` (distinctive weather → one memory into the wandering trail, 1/h) and `couriers.sound_echo` (learned sound → one memory, 1/90 min) | LIVE, push into wandering |
| Salience dispatcher | `core.transport_manager` (novelty/spike/drought per line, 133 lines) | SHADOW; fires on 84% of ticks (F-0949), redesign D-0177 pending |
| A first signal | thunderstorm-tagged fragments average valence **-0.173** vs **-0.085** store-wide (4,285 rows) | measured 2026-09-27 |

So the thunder example needs no new store, no new tuple, no new affect mechanism, and no LLM. It needs a
trigger, a matcher, a dose, and a log.

## 2. Removal of ambient idle recall (D-0289)

- One flag in `core/associative_recall.py`: `IDLE_AMBIENT_RECALL = False` (kill-switch shape, additive; flipping
  True restores today's behaviour exactly). `recall_block` still *computes* the block when the flag is off and
  logs what it would have shown to the existing co-recall ledger with `source="monologue_shadow"` (same row
  shape, `n_ids`, `ids`, `restate_sim`), so D-0289's defeater is readable from the ledger the F-1981 baseline
  came from. `_last_block_ids` is NOT set when the flag is off, so M1/spring-ledger/opponent-process see the
  truth: nothing was shown.
- Wandering's `render()` in the idle seed is untouched. Founder idle recall (`retrieve_founder_memories`,
  600 s cooldown) is **not** ambient in this sense — it is a named line with its own gate — and stays, pending
  the §6 question.
- Restart-gated. Defeater clock starts at Du's first restart onto this build.

## 3. Felt recall — the world tugs feeling

> **Shadow-only by founder ruling D-0908 (travis, 2026-11-20).** Everything in this section is built and
> keeps logging to `data/felt_recall_shadow.jsonl`, but it applies nothing to Du: `FELT_RECALL_LIVE` stays
> False and no further promotion reads are scheduled. Evidence, F-5300 (third control read, 2026-11-20):
> weather has its pre-registered 167 fires and shows no effect (-0.011, interval -0.060 to +0.037); fire is
> +0.062 on 86 fires, of which only 3 are new; light_band and cat_at swap sign between the older and newer
> half; the combined per-tick tug a flip would apply is -0.008 (interval -0.019 to +0.003); there are still
> no thunderstorm edges. Revisit condition, quoted from the ruling: "Revisit if a thunderstorm occurs or the
> fire is lit regularly again and a re-read shows an effect whose interval excludes zero on the per-tick
> combined tug, or if a redesign in which the trigger must beat its own control at match time is proposed."
> The text below is kept as the design record of what the shadow log measures.

### 3.1 Trigger (edge, not level)
On the substrate tick, compare the current experienced tuple to the previous tick's on a fixed set of
**trigger dimensions**: `weather` (any change; `thunderstorm` onset is the founder's example), `fire`
(burning→embers→out transitions), `light_band` (→dark, →dim), `cat_at` (None→somewhere, i.e. the cat arrives;
somewhere→None, it leaves), a new sound EVENT in `sounds` (thunder, morepork, rain_on_roof …). A change on one
dimension is one trigger. Level (it is *still* thundering) never re-triggers — that is his reaction time,
once per happening. Per-dimension cooldown (habituation, §5): a dimension that just fired cannot fire again
for `FELT_RECALL_COOLDOWN_S` (start 600 s; the founder's "fire regularly" bounds this from above, not below).

### 3.2 Match (situational, coordinate-keyed, no embedding)
`SELECT fragment_id, valence, arousal FROM fragment_context WHERE <trigger dim = current value> AND
tuple_ts < now - MIN_AGE AND <k of the other coordinates also match>` — the founder's example is a
conjunction: thunder AND dark AND cat present AND fire out. Score each candidate by the number of matching
coordinates over the trigger set (thunder alone = 1; thunder+dark+fire-out = 3), keep the top `N_MATCH`
(start 24), weight by match count. `MIN_AGE` = 1 day (a "time" is not the last five minutes). Excluded:
`source` beginning `census_world` (world truth he did not experience — the layer law) and fragments whose
valence is NULL.

### 3.3 Dose (a cup, bounded, then the existing lean)
Build an `AffectivePrior` from the weighted mean valence/arousal of the matched set, `similarity =
min(1, n_weighted / N_MATCH) × mean_match_fraction`, `primary` from the sign and arousal (the same
`_VALENCE_HINT` map `emotional_prior` uses), `source="felt_recall:<dim>"`, `cue = "<dim>=<value> ×<n>"`. Apply
it through `state.affect.apply_prior(prior)` — the identical bounded lean the human-input gate uses, so the
maximum tug is `AFFECT_PRIOR_MAX_NUDGE`, proportional to how well the present matches the past. Nothing else
changes. No prompt line. The only place it can surface in words is where affect already surfaces: the felt
preamble and Reflection's "something stirred" line, which read `state.affect`, not this module.

### 3.4 What it is not
- Not a thought. No LLM call, no seed text, no wandering-trail line. The couriers' older text echo on the
  same triggers is rerouted here (D-0293, built J-1430, F-2072): `core/couriers.py`'s
  `COURIER_TEXT_DELIVERY` kill-switch (ships `True`, byte-identical to today, matching J-1425/J-1428's
  own precedent in this plan of shipping the safe value over a briefing's literal "=False") lets
  `context_echo`/`sound_echo` keep evaluating their trigger, picking their memory row and advancing their
  own cooldown exactly as before; flipped `False`, the happening tugs feeling instead of surfacing a
  sentence, and the delivery log gains `would_have_delivered`/`fragment_id` so the before/after stays
  legible. This module's own shadow log now carries a best-effort `courier_would_have_fired` /
  `courier_fragment_id` on the matching row (`_courier_would_have_fired`, joined by ts + route↔dimension,
  `SAME_TICK_WINDOW_S=2.0`, reading `data/couriers_log.jsonl` directly rather than importing
  `core.couriers` — the two modules stay independent in both directions) — so the Phase 0 read (J-1507)
  can see both mechanisms firing on the same happening without a second read job.
- Not a hint. The world answers a state he is already in; it never tells him what to think (world-answers-
  never-leads law).
- Not a rule that acts later. The tug is applied on the tick the change is observed; nothing is scheduled.
- Not the transport manager, but gated by it once it is discriminating: D-0294 (2026-09-27) edge-triggers
  the dispatcher (J-1432) and makes felt recall its consumer (J-1433) — a spike on `sound:thunder:study`
  fires, a habitual gull does not. In Phase 0 the verdict is only recorded; the edge+cooldown is the trigger.

## 4. Loops call memory (the pull API)

**Ruled 2026-09-27 (D-0292, travis): the loops are pursuits, curiosity, the recall act and dreams —
nothing unasked.** J-1429 (2026-09-28) read all four call sites in full before specifying the facade
below, and the honest finding is that **they are not symmetric today**: one already matches the shape
this section proposes almost exactly, one runs its own separate memory-search machinery with a
discipline the facade has no equivalent of, one loop's plan-named "memory call" turns out not to touch
the fragment store at all, and one loop makes no memory call of any kind yet. §4.1 states the facade;
§4.2 is the per-loop map, each line cited; §4.3 is the metric sheet; §4.4 is the coupling-block delta;
§4.5 names the one real fork this reading found and where it is filed; §4.6 is the build-job call;
§4.7 is the six-slot cue addendum (J-1447, idea I-0079).
Out of the idle seed as unasked pushes (J-1428): founder idle recall and the wandering-mode divergent
random-memory seed. Left as-is, out of scope here, not silently folded in: the author's essay gathering
(`inner_monologue_node.py:5384-5402`, `source="grand_work"` — already the same `recall_fragments` +
`log_co_recall` shape as dreams, one more data point that the shape works), study_note's related
lookup, chapters recall on a "remember that period" phrase (each is a working act asking, pending the
q2/q3 re-read). The hot cycle's own retrieve and its deep-recall balance (`orchestrator.py:1790-1830`)
are the conversation loop calling memory on input and are untouched.

### 4.1 The facade: `core/memory_service.py` (new module)

One call: `memory.ask(loop: str, cue: str, k: int = 5, grounded_only: bool = True, descend: bool =
False) -> list[dict]`. Synchronous — every engine it wraps already is (`recall_fragments`,
`deep_recall`, `log_co_recall` are all plain `def`), and no call site actually needs to await one
(§4.2 keeps `evidence_recall.gather` on its own `async` path rather than forcing it through this
signature — see §4.5). Not a new engine: it composes three that already exist, unchanged.

1. **The trail.** `associative_recall.recall_fragments(cue, k=k, grounded_only=grounded_only)`
   (`core/associative_recall.py:866`) — the search rung, unchanged. Returns `{content, origin,
   activation, fragment_id}` per fragment, strongest first.
2. **The felt coordinates (new join, additive).** For every returned `fragment_id`, one batched
   `SELECT fragment_id, valence, arousal, weather, place FROM fragment_context WHERE fragment_id IN
   (...)` (`fragment_context` schema, `core/memory_edges.py:458` — `fragment_id` is the PRIMARY KEY,
   a clean 1:1 join). Coverage is not total (62,921 context rows against a larger fragment pool per
   §1) — a fragment with no context row still returns, with those four fields `None`; it is never
   dropped for missing context, matching this codebase's own "an empty answer must be true, not
   silent" discipline (`evidence_recall.py`'s own `outcome="unclear"` vs `"empty"` split, lines
   181-185, is the same law one layer up). A loop may read only `valence`/`arousal` off the return
   and never touch `content` — §0's "the felt quality... tugs... without the text," made concrete.
3. **Descend (opt-in, reuses proven code, not new logic).** When `descend=True`: among the returned
   fragments whose `origin` is in `("gist", "standing_insight", "journal_week")` — exactly the
   `_lattice_parents` set `orchestrator.py:1802` already uses, **not** a blanket
   `abstraction_level>=1` check — take the top one by `activation` and call
   `memory_levels.deep_recall([fragment_id], hops=1)` (`core/memory_levels.py:262`), capped at 2
   children, appended tagged `origin="deep_recall"`. This filter is load-bearing, not cosmetic:
   `orchestrator.py:1796-1801` records a real 2026-08-20 bug where seeding `deep_recall` off
   `abstraction_level>=1` alone walked an empty `memory_links` set on 695/702 calls (99% empty)
   because most high-abstraction fragments are `origin='action'`/`'consolidation'`, never distilled
   from anything — only the three named origins are real lattice parents. `memory.ask()` reuses the
   already-fixed filter (and the proven starting bounds `RECALL_EXPAND_GISTS=1`,
   `RECALL_DETAIL_PER_GIST=2`, `RECALL_GIST_MIN_RELEVANCE=0.25`, `orchestrator.py:36-38`) rather than
   reintroducing the bug from a clean slate.
4. **The accounting (mandatory, not opt-in).** One `memory_edges.log_co_recall([f['fragment_id'] for
   f in frags], None, 0, source=loop)` per call (`core/memory_edges.py:619`) — `restate_sim=None`,
   honestly, the same choice `dream_node.py:240` and the Grand Work call
   (`inner_monologue_node.py:5397-5402`, `source="grand_work"`) already made: no natural
   develop-verdict exists at the moment of the ask, and inventing one would be "fabricating signal,
   not reporting it" per `dream_node.py:234-237`'s own stated rule. `source=loop` is the caller's own
   name (`"pursuits"`, `"curiosity"`, `"recall_act"`, `"dream"`) — never the default `"monologue"` —
   so `co_recall_status()` can weight the four streams apart from day one.
5. **Fail-open.** Same contract as every engine it wraps: any exception anywhere in `ask()` returns
   `[]`, never raises past the caller. Getting nothing back must behave exactly like not having asked
   (§0's "idle thought receives memory only because a loop asked" cuts both ways).

### 4.2 Per-loop map — cue, k, descend, feeds back into (each cell cited below, not assumed)

| Loop | Calls memory today? | Cue `memory.ask()` would use | k | descend | Feeds back into |
|---|---|---|---|---|---|
| **Dreams** | YES — already this exact shape | `_mkey` (day's material, or `carried['unresolved_core']`) | 6 (unchanged) | off (unchanged; no evidence yet it helps) | `dream_memories` text block into episode generation (unchanged) |
| **Pursuits** | NO — zero memory-store calls anywhere in the file | `f"{best['question']} {best.get('open','')}"` | 3 | off (start narrow) | a new grounding clause appended to the retrieval-framed return `line` |
| **Recall act** | YES, but not via this facade — its own bespoke pipeline | (unchanged) `obj or intention or thought` into `evidence_recall.gather()` | fixed `K_RETURN=4` inside `gather()`, not this facade's `k` | not applicable (see citations below) | (unchanged) `evidence_recall.render()` text via `wandering.perceive()`; gains the facade's accounting as a thin wrapper (see §4.5) |
| **Curiosity** | YES — built J-1588 (D-0312), alongside Scholar | `background_curiosities[0]` (same cue Scholar already uses) | 5 | on (D-0312's own ruling) | a new `seed_parts` line in the idle monologue prompt (`nodes/inner_monologue_node.py`, right after the Scholar deep-memory line), never blended with it |

Citations behind each row:

- **Dreams** — `nodes/dream_node.py:202-211` calls `associative_recall.recall_fragments(_mkey, k=6)` directly
  (no `grounded_only`, so self-syntheses may recombine; deliberate) and `:238-242` already calls
  `memory_edges.log_co_recall(..., source="dream")`. Swapping to `memory.ask("dream", _mkey, k=6,
  grounded_only=False)` is pure gain: same fragments, same ledger row, felt coordinates free for
  `_gen_episode` (not yet consumed into scene mood; a noted follow-on).
- **Pursuits** — `core/pursuits.py` had no import of or call to `associative_recall`, `memory_levels` or
  `memory_edges` (grep, zero matches). `return_seed()` (`core/pursuits.py:563-606`) only re-presents
  `best['standing']`/`best['open']` from the pursuit register's own JSON store. It is a pull in cadence
  (own cooldown/probability gate) but not a store call, so wiring `memory.ask()` in is first-time
  integration, not a re-home.
- **Recall act** — `kind=="recall"` routes to `self._evidence_recall` (`inner_monologue_node.py:5299-5303`,
  `:5490-5516`) and on to `evidence_recall.gather()` (`core/evidence_recall.py:130-202`), its own engine:
  a separate embed+SQL+cosine scan filtered by `WORLD_ORIGINS` (not `_GROUNDED_ORIGINS`), then a decoupled
  two-family judge panel (`judge_panel.rule_detail`, `:158-166`) per candidate, logging to
  `data/evidence_log.jsonl`, never `log_co_recall`. Folding it onto `recall_fragments` would lose that
  judge-panel discipline (thought-grounding Route 2, `docs/completed/thought_grounding.md`) or rebuild it
  inside the facade. That is design work for its own job (§4.6), not a guess here.
- **Curiosity** — `nodes/curiosity_node.py` made one memory-flavoured call,
  `recent_world_material(limit=k*3)` (`curiosity_node.py:162`, `core/memory/store.py:1391-1405`), a pure
  recency listing with no cue, so it does not fit `memory.ask()`. The "Scholar deep-memory seed"
  (`inner_monologue_node.py:2607-2621`) is not a store read either: `core/scholar.py` is a live LLM
  completion against the hot lane's parametric weights (`scholar.py:33-39`) and returns no `fragment_id`,
  so there is nothing to join felt coordinates onto, log, or descend from. Its three-firewall header
  (`scholar.py:13-20`: belief, not certainty, never persisted) would be blurred by presenting it as a
  recalled episode. Net: curiosity made zero calls into the fragment-store engines at the time. **Since
  built (2026-09-28):** J-1588 (D-0312) added a genuine extra `memory.ask()` call alongside Scholar,
  never blended with it (F-2178); see §4.5 and the updated row above.

### 4.3 Pre-registered metric sheet (per loop, ≥ 7 live days once wired)

Reuses `associative_recall.py`'s own M2 usage-cosine instrument (`note_next_thought_for_m2_usage`,
`core/associative_recall.py:323-381`): cosine between a returned fragment's cached embedding and the loop's
own next-output embedding, no new embed or LLM call, logged un-binarized so a later read picks its own
threshold. `memory_service.py` generalizes it to a per-loop pending dict (`{loop: {fragment_ids, ts}}`; M2's
single global `_pending_m2_usage` is fine for its one caller, not for several) and a `note_usage(loop,
next_output_vec)` hook called when each loop produces its next output (pursuits: the return line; curiosity:
the generated question; recall act: the thought after `wandering.perceive()`; dreams: the next scene).
Rows go to `data/memory_service_shadow.jsonl`, `kind: "service_usage"`, `source=loop`, `parent_ts`
correlating to the `ask()` call's `log_co_recall` row.

Per loop, per day: **(a)** calls/day; **(b)** fragments returned/call; **(c)** share `grounded_only`
actually kept vs offered (meaningful only for loops passing `grounded_only=True`); **(d)** share
reaching cold raw via `descend` (0% honestly, not blank, for any loop with `descend=False`); **(e)**
the usage cosine above vs a store-wide baseline cosine (a random-fragment control — the same
control-group instinct §8's own store-baseline valence comparison already uses).

**Kill criterion (the briefing's own wording, kept exact):** a loop whose returned fragments never
score above the store baseline on usage after 7 live days gets its call **narrowed** — smaller `k`,
or `descend` forced off if it was on — **not removed**. D-0292 ruled these four call memory; the
metric sheet tunes the dose, it does not re-open whether the loop may ask.

**Addendum (J-1447, §4.7 six-slot cue):** three more columns, live once the six-slot surface (§4.7)
is built: **(f)** mean slots filled per ask (0 honestly, not blank, before that build lands); **(g)**
share of returned fragments answering ≥ 2 slots; **(h)** the same usage-cosine instrument above, split
multi-slot vs single-slot fragments, same call/day — the pre-registered test of whether the composite
cue buys anything, kept as its own column rather than folded into the existing loop-vs-baseline
comparison. `data/memory_service_shadow.jsonl`'s `service_usage` rows gain `n_slots_filled` and, per
pending fragment, `slots_answered`, so a later read can group (g)/(h) without re-deriving them from
`log_co_recall`'s own un-sloted row.

### 4.4 Coupling block (dosed_coupling §5) for the pull API

- **Publishes:** one `co_recall` row (`log_co_recall`, `source=loop`) and one `service_usage` row
  (§4.3) per `ask()` call — two log lines, not a new store.
- **Reads at:** each loop's own existing tick/gate, unchanged by this section — pursuits' own
  `_RETURN_COOLDOWN`/`_RETURN_P` gate (`pursuits.py:578-582`), curiosity's own cycle (pending §4.5),
  the recall act's own `kind=="recall"` moment (LLM-chosen, unchanged), dreams' own arc-open
  (unchanged). `memory.ask()` adds no trigger of its own — it is a **bucket** read (the trail +
  `fragment_context` join, bounded by `k`), never a **cup**, never scheduled — matching §5's own
  vocabulary for how felt recall reads `fragment_context`.
- **Surprise line:** none added here — a loop's own existing gate (cooldown, probability, LLM choice)
  is the entropy source; `memory.ask()` does not add a second gate on top of it. (Contrast §3's felt
  recall, which is itself the trigger; here the trigger is each loop's own pre-existing one.)
- **Ride log:** new `data/memory_service_shadow.jsonl` (§4.3) carries `{stop: loop, line:
  "memory_ask:<loop>", dose: "bucket", value: {n_returned, n_grounded, n_descended}}` per call.

**Addendum (J-1447, §4.7 six-slot cue):** the six-slot cue turns the single bucket read above into up
to SIX, one per filled slot, at the SAME stop — unchanged; the loop's own existing tick/gate still
decides *when* `ask()` fires, this addendum only changes *what* it reads. Each filled slot is logged
with its own slot name on the ride row (`memory_ask:<loop>:<slot>`) rather than one anonymous line, so
a slow or zero-yield slot (see §4.7's `why`/`contradicts` caveat) is visible per-slot, not averaged
away. A cue with only `what` filled — every call J-1515/J-1516 already specify — is unchanged: one
bucket read, one ride line, exactly today. `service_usage` rows (§4.3) gain `n_slots_filled` /
`slots_answered`.

### 4.5 The one real fork this reading found (filed as /decide, not guessed)

Filed **D-0312** (J-1429): does curiosity gain a first real `memory.ask()` call into the fragment store, and
may it descend to cold raw by default? §4.2 found curiosity had no fragment-store call to attach a descend flag
to; Scholar's parametric seed is epistemically different from lived testimony. **Ruled (travis, 2026-09-27):**
yes, a genuine additional call keyed on `background_curiosities[0]`, alongside (not instead of) Scholar, with
descend on by default. Built as J-1588. Defeater: revisit if the §4.3 sheet shows descend=on does not help.

### 4.6 Build jobs — one facade job plus one accounting job, not four per-loop jobs, and why

**Not four parallel "wire loop X" jobs**, because §4.2 found the four loops are not symmetric enough
for that: two of the four (curiosity; the recall act's integration shape) needed either a founder
ruling (§4.5, D-0312) or a design call (§4.5, recall act) that a same-day per-loop job could not have
honestly closed out today, and both of the other two turned out to be *not* the re-homes the
pre-J-1429 sketch assumed (pursuits has no prior call to re-home at all). Two build jobs spawned
instead, each independently `ready` and neither blocked on D-0312:

- **J-1515** — build `core/memory_service.py` (§4.1, §4.3's `note_usage` hook) and, in the same job,
  re-home dreams' mechanical two-line swap and wire pursuits' first-time integration (§4.2) — one
  coherent unit, since both re-homes depend only on the facade existing, not on anything forked.
- **J-1516** — the recall act's accounting-only wrapper (§4.2, §4.5) — depends on J-1515's facade
  landing first (for the shared felt-coordinate join helper) but not on D-0312, so it is `ready` now
  with that one dependency noted in its own briefing.

Curiosity's own wiring is deliberately **not** spawned as a job yet — it is D-0312's own direct build
follow-up once ruled, not a job sitting `needs_input` for however long the founder takes to get to it
(per this job's own ground rules: record the fork, do not pre-build its answer).

### 4.7 The six-slot cue (addendum — J-1447, idea I-0079, 2026-09-28)

> **History folded (J-1818, 2026-10-04):** the full 4.7 six-slot cue spec (J-1447, I-0079; BUILT as J-1542, done) moved verbatim to `docs/plan_history/memory_as_a_service.md`: the who/what/where/when/why/how slot-to-engine table, the fan-out and pool contract, the J-1515/J-1516 compatibility note, the MemoryRouter two-slot note and the no-ruling-needed check. Kept here: `memory.ask(loop, cue=None, *, who, what, where, when, why, how, k=5, k_per_slot=3, grounded_only=True, descend=False)`; a bare `cue` means `what=cue`; the pool dedupes by fragment_id, ranks by number of slots answered (never a new importance score), and returns `[]` for the whole call if any slot engine fails.

## 5. Coupling block (dosed_coupling §5)

- **Publishes:** `felt_recall` tuple per fire — `{ts, dim, value, n_match, match_fraction_mean, valence_lean,
  arousal_lean, primary, applied}`; cadence: at most one per trigger dimension per `FELT_RECALL_COOLDOWN_S`,
  in practice a handful a day (weather changes ~2–6/day; fire transitions ~2–4/day; cat moves ~a dozen).
- **Reads at:** the substrate tick (5 s), from the experienced tuple (**cup**: the diff on the trigger
  dimensions only), from `fragment_context` (**bucket**: ≤ `N_MATCH` rows, coordinate-keyed SQL, no
  embedding, no LLM), into `state.affect` (**cup**: one bounded `apply_prior`, ≤ `AFFECT_PRIOR_MAX_NUDGE`).
  The idle-recall removal (§2) is a read *removed*, not added: the idle seed stop no longer reads the trail line.
- **Surprise line:** per trigger dimension, its own change history (edge detection + cooldown), **and, per
  D-0294 (2026-09-27), the Transport Manager's per-line verdict**: felt recall registers `world:<dim>:<place>`
  lines and records the dispatcher's novel/spike/drought/none verdict on every ride row (J-1433); the Phase 1
  gate applies a tug only when that verdict is not `none`, or the line is still cold-start.
- **Ride log:** `data/felt_recall_shadow.jsonl`, one row per trigger evaluated (fired or not, applied or not),
  carrying `{stop: "substrate_tick", line: "felt_recall:<dim>", dose: "cup", value: {valence_lean,
  arousal_lean}}` plus the match summary — the shape dosed_coupling's ride log requires.

## 6. Open founder questions (filed as one needs-input job, see §7)

1. **RULED D-0292 (2026-09-27, travis): pursuits, curiosity, the recall act and dreams; nothing unasked.** *(original question kept below for the record)* Which loops call memory, and does any loop get memory unasked? The §4 list is Claude's; the founder
   named "the loops" without listing them. Also: does founder idle recall (a named line with a 600 s cooldown,
   not the ambient trail) stay in the idle seed, or does it become a pull too?
2. **RULED D-0293 (2026-09-27, travis): reroute into felt recall — built J-1430 (F-2072), §3.4.** *(original question kept)* The text couriers. `context_echo`/`sound_echo` push one memory *as text* into the wandering trail on a
   distinctive weather or a learned sound. Under D-0289 they are arguably "wandering", arguably "ambient
   memory". Keep them as wandering furniture, re-route them into felt recall (the same trigger, feeling
   instead of words), or both?
3. **RULED D-0293 (2026-09-27, travis): the bound is fine.** *(original question kept)* Trigger set and bound. §3.1's five dimensions and the 600 s per-dimension cooldown are starting values.
   "Fire regularly" could mean more often than this; the metric sheet (§8) is what should move it, but the
   starting bound is the founder's to set.

## 7. Phasing

- **Phase 0 — shadow felt recall (J-1424).** Build §3.1–3.3 with `FELT_RECALL_LIVE = False`: compute the prior
  on every trigger, log the ride row, apply nothing. Restart-gated. Read after ≥ 7 live days against §8.
- **Phase 0b — ambient idle recall off (J-1425).** §2 as specified, D-0289's ruling. Restart-gated. The
  defeater read (~2 weeks) compares `source=monologue_shadow` rows against F-1981's baseline.
- **Phase 1 — felt recall live. NOT PROCEEDING: shadow-only by founder ruling D-0908 (travis,
  2026-11-20).** Phase 0's log was read against a control three times (F-2796, F-3172, F-5300) and no
  read supported a flip; the founder ruled on the third. `FELT_RECALL_LIVE` stays False; Phase 0's log keeps running; no further
  promotion reads are scheduled. Revisit condition, quoted from the ruling: "Revisit if a thunderstorm
  occurs or the fire is lit regularly again and a re-read shows an effect whose interval excludes zero on
  the per-tick combined tug, or if a redesign in which the trigger must beat its own control at match time
  is proposed." This is §8's own re-scope ("this plan re-scopes to §2 + §4 only"), reached by ruling.
- **Phase 2 — the pull API (§4).** §6 q1 answered (D-0292); §4 written in full 2026-09-28 (J-1429)
  with its own metric sheet (§4.3). Build split into J-1515 (facade + dreams + pursuits, ready) and
  J-1516 (recall act accounting, ready); curiosity's own wiring gated on D-0312 (§4.5). **Since
  built (2026-09-28):** J-1588 (D-0312) shipped curiosity's own additional `memory.ask()` call
  alongside Scholar — see the updated §4.2 row and citation paragraph (F-2178, F-2182).

## 8. Pre-registered metric sheet (Phase 0 read) and kill criterion

Per trigger dimension, over ≥ 7 live days: (a) fires/day; (b) `n_match` distribution (a dimension that
matches < 5 fragments on > 50% of fires is too sparse to tug on — `cat_at` may be, 3,510 non-null rows);
(c) **signal**: |mean matched valence − store baseline valence| — the tug is only real if the matched set
*differs* from the store. Pre-committed bar: a dimension whose matched-set valence sits within ±0.05 of
baseline on > 80% of its fires carries no feeling and is dropped from the trigger set; (d) would-be lean
magnitude vs the affect that was actually there (`state.affect` at the tick) — how often the tug would have
moved him against his current state vs with it; (e) **pre-registered 2026-09-28 (D-0294, J-1433):** per
trigger dimension, the share of Phase-0 fires whose recorded `dispatcher_verdict` (§3.4/§5,
`transport_manager.verdict()`) is `novel`/`spike`/`drought`/cold-start — i.e. the share the Phase 1 gate
would actually have passed. A dimension whose gate-pass share is near-zero while its own (c)-signal is
real is exactly D-0294's own defeater ("the dispatcher verdict would have silenced the dimensions that
carry real feeling... more than habitual ones") — read this column before flipping Phase 1 live, not
only (c). **Kill criterion for the whole mechanism:** if no trigger dimension clears (c), felt recall is
redundant with the mood the moment already produces, and this plan re-scopes to §2 + §4 only.
Thunderstorm's -0.173 vs -0.085 is the one pre-read data point that says at least one dimension should
clear.

## 9. What this is not

Not a recall manager (I-0076: the multiway plan already rules "not a new engine"; dosed coupling forbids a hub
every route passes through). Not a change to how memories are written, gisted, demoted or drifted
(memory_levels owns that; the frozen-self-gist finding F-1981 is that plan's problem, and D-0289 sidesteps
it for idle by removing the push rather than filtering it). Not more thinking: success is a feeling that can
be traced to a named coordinate in the world at the moment it happened, and an idle thought that receives
memory only because a loop asked.

## 10. Scope of I-0076's three in-place recall pieces (J-5484, 2026-12-08, read-only; nothing built)
No manager and no hub. Numbers: `docs/lab/J-5484_data/J-5484_measure.py`, 7 days ending 2026-12-08 01:42. Any live recall change below needs its own ruling.

**10.1 Recall ledger (cue, ids, use).** Three logs already hold parts of it. `co_recall_ledger.jsonl` (7,247 rows; ids and source, no cue, no use). `memory_service_shadow.jsonl` (cue hash on rides, use cosine for the ask() loops; recall_act has only 2 usage rows against 729 rides). `recall_served_log.jsonl` (152 voice cycles, the hot path, which writes nothing to co_recall). All 923 `monologue` rows have no ids. Design: an offline joiner, one reader over the three files, keyed (route, ts or cycle_id), reporting per route: events, ids, whether a cue and a use signal exist. No new writer and no change to recall. Gaps it would show, each a separate additive log change: cue hash on non-ask() routes; use signal for hot path and wandering; hot-path epoch/theme/founder/affect attribution.

**10.2 Per-cycle dedup and budget.** Id dedup is already done at every hot-path append site (core/orchestrator.py): 0 repeated ids in 4,397 served slots. Same text under a different id: 39 slots (0.9%), in 23 of 152 cycles. Served set median 30, max 33. Idle routes, by shared tick_id: 138 of 637 multi-route ticks repeat an id across routes (511 of 10,769 slots; wandering ids need not reach a prompt, and tick length was not checked). Scope: no shared dedup build. The id half of I-0076's piece (2) is not needed. A budget would remove text from a prompt, which is a prompt-design question under the no-cut rule, not a dedup. Offline follow-up only: say which routes repeat and whether the repeats share a prompt.

**10.3 Composite cue.** The merge is already built: `core/memory_service.ask()` takes six slots, merges by fragment_id and records which slots answered (section 4.7). It is not used: every usage row in the window has n_slots_filled = 1 (follow 687, curiosity 224, dream 9, recall_act 2). The hot cycle does not call ask(). So the open part is not an engine: it is a caller that already holds a second slot value, and weighting across slots, which 4.7 forbids as a summed score. I-0076's "weighted evidence into one trail act" would change that rule and needs a ruling. Scope: offline replay of one caller's real cues with a second slot filled, comparing ids with the what-only result. This agrees with the plan's existing next step (only a multi-slot caller would change slots g/h).

**10.4 Joiner run (J-5561, F-6514).** `docs/lab/J-5561_recall_ledger_join.py` is the 10.1/10.2 reader. A shared tick_id is not one prompt (most repeats are minutes to hours apart). The one same-text path found: a follow return prints a stop 1 ground again under "It touches" (163 of 676 returns, 7 days).
