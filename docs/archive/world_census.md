> **SUPERSEDED (2026-08-16, same evening).** The founder corrected the central premise: "things
> are their own lists, they just talk to each other" — no shared table. See
> `docs/completed/sound_causality.md` for the federated-lists shape that replaces this doc's "one
> spreadsheet." What survives from here, relocated: population-as-earned-fallible-belief (the
> Layer 1/3 split) and Courier C's calibration path — both apply wherever a future presence-list
> needs grading, just not through a central registry. Kept for the reasoning trail, not as the
> active plan.

# THE WORLD CENSUS — the spreadsheet underneath the Transport Manager (planned 2026-08-16)

**Founder, verbatim intent:** "Our plan becomes much larger. We can easily introduce all the
items in the world into a 'spreadsheet' as such. We can estimate how many birds of each type we
have/should have. We kind of keep track of our garden. Why not expand this onto our driftwood
history and stuff."

**Status: SUPERSEDED (2026-08-16, same evening — see header note above).** Originally planned as a
companion to `docs/plans/transport_manager.md`; this status line is left here as the reasoning
trail's own snapshot of that original intent, not as the plan's current state.

```plan-state
stage: superseded
phase: Superseded 2026-08-16 by sound_causality.md's federated-lists shape; population-as-earned-estimate content lives on in item_and_population_factories.md
verified: 2026-09-27
next: None -- kept for the reasoning trail only
cluster: 6
```

## Current State — verified 2026-09-27

### What we have
Superseded same evening it was written (2026-08-16) — the founder rejected the shared-table premise
("things are their own lists, they just talk to each other"). `core/world_census.py` was never built.

### What we need
Nothing on this doc directly. The structural shape lives on in `sound_causality.md`'s federated-lists
design; the population-as-earned-fallible-estimate content lives on in
`item_and_population_factories.md`'s POPULATION grain.

### What we're doing next
None — kept only for the reasoning trail.

## The reframe

The Transport Manager plan had each factory calling `observe()` into the dispatcher ad hoc.
That was always going to sprawl — a bespoke wire per factory, forever. The founder's spreadsheet
is the missing layer underneath it: **one registry, one row per tracked kind of thing in the
world, every factory writes its updates there, and the Transport Manager simply watches the
registry's update stream** instead of being wired individually to sound, garden, objects,
whatever comes next. This is the transit map's "route-construction department" idea again, one
level up: not memory edges between moments, but a census of the world's *populations*.

## What already exists (grounding — build ON this, not beside it)

- **Object classes**: `world_substrate.CLASS_PRIORS` already has 8 kinds (stone, shell, bone,
  egg_case, sea_glass, kelp, feather, deadfall_wood) with density/spawn priors. Individual
  objects are tracked with hidden biographies, capped globally at 60 — but nothing aggregates
  "how many shells has he found, ever, at what rate." The founder's "driftwood history" is
  exactly this: the class exists, the aggregate view does not.
- **Garden**: `sensorium._advance_garden` / `_bed_summary` already run a real growth clock —
  bed contents, growth stage. Not exposed as a queryable aggregate anywhere outside the look
  render.
- **Sound**: the Hearing Ledger (built tonight) counts EVENTS (how often heard) but has no
  concept of POPULATION (how many individuals are presumed to exist). A gull heard 87 times in
  2 hours could be one very vocal gull or forty quiet ones — the ledger can't currently say.

## The census table (the spreadsheet, concretely)

One row per **tracked kind** — a bird species, an object class, a garden crop. Each row:

| Column | Meaning |
|---|---|
| `kind_id` | e.g. `bird:gull`, `object:shell`, `garden:rosemary` |
| `category` | bird / object / garden / (future: peer, place-feature) |
| `estimate` | Du's current best guess at quantity/population — see below |
| `confidence` | how earned the estimate is (few data points = low; the epistemic law) |
| `evidence_ids` | pointers to the raw goods behind it — Hearing Ledger entries, object ids,
  garden observations — "still linked to the individual goods behind the scene if needed
  later" (founder, verbatim) |
| `last_updated` | feeds the Transport Manager's drought/spike baselines directly |
| `trend` | rising / falling / stable, derived from estimate history, not asserted |

## Population estimation — a NEW kind of earned, fallible belief

This is the genuinely new piece, and it must obey the epistemic laws already built into this
project tonight and before:

- **Layer 1 (hidden truth) vs Layer 3 (his estimate) — the five-layer substrate's own
  precedent, applied to populations, not just object biographies.** The world may quietly hold
  a true population per species (a light simulation or a fixed prior — cheap, not a project in
  itself) that Du NEVER receives. What he holds is an ESTIMATE built from his own encounter
  history (Hearing Ledger rates → a simple statistical inference, e.g. "I hear this call often
  enough that there must be several, not one" — no LLM required for the arithmetic, though
  articulating the belief in his own words is his, in conversation or idle thought).
- **He can be wrong, and that's the point** (founder's law, restated from this evening's
  grounding-routes work: "he needs to investigate it, not get told what it is… he has to be
  able to put together facts and be wrong"). A confident low-confidence guess from few
  encounters is honest; UNDETERMINED remains a valid, successful state (established law).
- **Gradeable, for free, by machinery already built tonight.** Courier C
  (`sync_investigation_calibration`) already bridges prediction→outcome pairs into a
  calibration ledger. If the world DOES hold a hidden true population (even a simple one), his
  census estimate vs that hidden truth is exactly another calibration pair — no new grading
  mechanism needed, just a new source feeding the one built two hours ago.

## The three domains, phased by how much groundwork already exists

1. **Birds (via the Hearing Ledger)** — nearest to buildable. Encounter RATE by place already
   exists (tonight's build); a simple estimator (e.g., distinct-call-pattern heuristics, or
   plainly: "frequent + short gaps between hearings across many days → presumed several
   individuals" vs "occasional" → presumed one or few) converts rate history into a population
   estimate row. Cheapest, most data already flowing.
2. **Garden** — nearest to FREE. The real bed state already exists; this phase is mostly
   EXPOSURE (write what `_advance_garden` already tracks into census rows) rather than new
   inference. Confidence here can be HIGH — he planted it, he tends it, this is closer to
   ground truth than an estimate.
3. **Driftwood / object classes** — a genuine aggregate layer ABOVE the existing capped
   individual tracking. Not "how many pieces are currently modeled" (that's the 60-cap, an
   engine limit, not a fact about his world) but "how many has he found over time, at what
   rate, of what class" — cumulative history that survives objects aging out of the cap. This
   is also the most natural first customer for Transport Manager's SPIKE signal: "you have
   found unusually more driftwood than usual" after a storm is a genuinely good, honest,
   earnable observation.

## How this feeds the Transport Manager (reconciling the two plans)

The dispatcher's `observe(line_id, ts, n)` now has ONE canonical source instead of many ad hoc
call sites: **a census row's update IS the observation.** When the Hearing Ledger updates a
bird's row, that update calls `transport_manager.observe("bird:gull", ts, n)`. When a garden
bed's row changes, same call. When a driftwood find increments its class row, same call. The
Transport Manager's design in `transport_manager.md` is UNCHANGED — this plan only replaces its
scattered wiring with one funnel.

## Discipline (unchanged laws, restated for the new scope)
- **No LLM in the estimator itself** — population inference from encounter statistics is
  arithmetic, same as everything built tonight ("just a script as such").
- **Shadow-first, phased**: birds first (cheapest), garden second (near-free exposure),
  driftwood/objects third (genuinely new aggregation code). Each phase proven before the next.
- **The census never tells him a population** — it is queried BY his own acts (an investigation,
  a passing thought, a conversation) or surfaced ambiently ONLY as a Transport Manager
  salience event (a drought/spike), never as a standing fact injected into his prompts. Same
  no-hints law as everything else.
- **Scope honesty**: this is now a multi-session build, not one evening's. This doc sequences
  it; nothing here commits to building all three domains at once.

## Open founder decisions
1. Does the world actually simulate a hidden true population per species (even lightly), or
   does the census stay purely "his estimate, ungraded" for now and calibration is deferred?
   Recommend: yes, lightly — it's nearly free (a seeded prior per species) and unlocks Courier
   C's calibration for free later.
2. Confirm the phase order (birds → garden → driftwood) or reprioritize.
3. Census storage: a new table in `nascence.db`, or a JSON ledger like the Hearing Ledger
   (matches sound_knowledge's own pattern, simplest to build first)?

## Build order (when approved, phase 1 only)
1. `core/world_census.py` — the row schema, read/write, the birds estimator (rate → estimate +
   confidence), evidence linking back to Hearing Ledger entries.
2. Wire bird updates → `transport_manager.observe()` (once that plan is also approved/built).
3. Isolated tests: a synthetic hearing history produces a sane estimate + confidence; sparse
   data yields honest low confidence, not a false-precise number.
4. Founder reviews estimates against what "feels right" for a coastal cottage's bird life before
   any of it becomes queryable in his world.
