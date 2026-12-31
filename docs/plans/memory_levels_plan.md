# Memory Levels — the linked, abstraction-first, gated-detail memory

**Status:** PARTIAL — Phase 0 + Phase 1 BUILT & LIVE; Phase 2 IN PROGRESS (started 2026-08-29, see §7). Written
2026-06-17 from a long design discussion with Travis; this line itself was stale ("SPEC (not built)")
until corrected 2026-08-29 — §7's phase table is the actual source of truth, always read that over this
line if the two ever disagree again.
**Supersedes:** the #4 "T4 spine" direction (see §9 — T4 becomes a *namer* of drift, not a *committer*).
**Relates:** `shelf/cognitive_ledger`, `shelf/attention_economy`, `theme_recurrence`, `grounded_learning`,
`chapters`, the **decoupled judge** discipline.

```plan-state
stage: partial
phase: Phase 1 live; Phase 2 partly built; Phase 3 gate read (not passed), shadow paused
verified: 2026-12-26
evidence_read: 2026-12-13
next: Drift: J-6264 (specified seats re-run, arms A/M/P); founder same-memory sheet unfilled
history: docs/plan_history/memory_levels_plan.md
```


---

## Current State — verified 2026-12-26

- **2026-12-26**: J-6447 built D-1624 on branch jobrun/J-6447 (6816ef43): retrieve() serves fast+delta recall from the tier index, flag NASCENCE_TIER_INDEX_SERVE on in the launcher; same ids and scores on a DB copy, live timing not yet read (J-6722). J-6634: no GC change proposed, docs/reviews/retrieve_gc_tuning_proposal_2026-12-26.md.
- **2026-12-24** (F-7664): J-5749: tier index shadow read (316 calls, 310 match; all 6 misses are the J-6107 farewell skip the index does not apply, F-7664). D-1624 (claude): serve from the index behind NASCENCE_TIER_INDEX_SERVE; build is J-6447. NASCENCE_TIER_INDEX_SHADOW set to 0 in the launcher.

- **2026-12-17** (F-7340): J-6174 (F-7340, hot seat only): a meaning-sentence-only arm barely moves (recall-3 distance max 0.09) and the grader snaps it because it counts the added sentence as invented; a same-person instruction cuts third-person-to-claimed-experience from 12/13 to 5/13 but freezes retellings. Specified-seat re-run is J-6264. Founder sheet still blank.
- **2026-12-16** (F-7315): J-6153 (Claude): pool TIDY check moved off retrieve()'s calling path to its own thread, probe row gains tidy_ms; commit 26ed2f93 on jobrun/J-6153, restart-gated, not measured live.

- **2026-12-14** (F-7212): J-5925 (Claude, 2026-12-14): drift lab run on the hot lane (qwen3.5:9b as drafter AND grader, not the shadow's seats). No arm is worth running as the shadow: moved-and-held at recall 3 under the live rule was A 2/20, stance lens B 0/18, recent self-memories C 0/20; B and C move farther only by importing the lens or the pasted material (F-7212). The plain recall turns third-person reflections into claimed experience (F-7213). Plain arm recall-3 distance p90 0.27 on this seat. Shadow stays paused (D-1456), nothing switched on. Founder's same-memory sheet unfilled: docs/reviews/drift_same_memory_sheet_J-5925.md. Follow-up J-6174.
- **2026-12-13** (F-7172): J-3931 read (F-7172): the unexplained slow retrieve() bucket is closed. It is the J-2677 pool TIDY check, which the phase probe did not time (45 of 51 calls over 1500 ms; max 67 s; 581 of 581 TIDY rows identical). WAL size and lock waits are ruled out. Fix queued as J-6153; the smaller delta_rows tail stays with J-5752.

- **2026-12-11** (F-6917): J-3448 read the Phase-3 drift gate: not passed (3 of 80 gists moved and held at recall 3; 36 snapped back, under the D-0533 defeater of 60%). Plain-arm drift shadow paused in code (547d0bc0, D-1456 by claude, NASCENCE_DRIFT_SHADOW=1 resumes; takes effect at Du's next start). Next: lab J-5925. The 'Phase 3 is shadow-only, its gate unread' sentence below is superseded.
- **2026-12-08** (F-6694): J-5666 merged (3dd37a6b, F-6694): GC pause keys on the retrieve latency probe rows, observe-only, restart-gated. Live read of F-6602 is J-5752 (gated on 600 probe rows after the next boot).

- **2026-12-08** (F-6691): J-5234: pool_tier_index shadow merged (bd5f84ad), core/memory/tier_index_shadow.py, switch NASCENCE_TIER_INDEX_SHADOW off. Flip is J-5748 (launcher line); read and serving ruling is J-5749 (F-6691).
- **2026-12-08** (F-6602): J-5235: delta_rows tail is not the WAL (live 18.5% vs 20.6% tail at small vs large WAL; copies equal). GC pauses on a large heap reproduce it in the lab; live cause inferred, an observe-only probe job is queued.

- **2026-11-30** (F-6120): J-5161: recall score phase profiled on a synthetic 69k pool (58 ms score, 19 partition, 18 row build); numpy per-tier index helper core/memory/pool_tier_index.py committed, unwired, matches _score_tier_vec. Wiring J-5234, WAL test J-5235.
- **2026-11-29** (F-5989): J-2623 read (F-5989): post-delta-cache retrieve() total median 158-177 ms (above the 150 ms trigger, under 250 budget), 37% of calls over budget; score phase ~62 ms median at ~69k rows; the over-budget tail is delta_rows_ms (WAL 755 MB), not scoring. Profiling/build spawned as a follow-up job.

- **2026-11-28** (F-5888): J-5086: b2 gist grader FAILS held-out confirmation (6/10 planted caught, 12.8% false-reject, episodic pass 50%); live task untouched, no build handoff (F-5888)
- **2026-11-27** (F-5847): J-3083 pass 3 (F-5847): on 60 labelled gists with whole sources the live gist grader misses all 3 known errors (0 of 3, 0 of 50 false rejects); claim-by-claim (b) catches 2 of 3 but rejects 51% of faithful gists; narrowed (b2) catches 2 of 3 with 4% false rejects but was tuned on the same set. No build yet; unseen-gist confirmation spawned. Misattribution stays with J-4038. Report docs/lab/2026-11-27_J-3083_pass3.md.

Phase 0 and Phase 1 are built and live (`PHASE1_ENABLED = True` in `core/memory_levels.py`; `_deep_recall_balance`
in `core/orchestrator.py`). Phase 2 is partly built: `kind` and `grounding` columns exist on `memory_fragments`
(`core/memory/store.py`), per-kind dynamics live in `core/memory_dynamics.py` (`KIND_DYNAMICS`,
`effective_cold_horizon`), the `hidden` temp tier is excluded from distil reads but has no live producer. Phase 3
is shadow-only (`drift_shadow`), its gate unread (J-3448). The dated build log for Phase 2 (2026-08-29 to
2026-10-17: per-kind budgets, recalibrations, the D-0453 retirement of the origin-protected prune and its J-2274
and J-2275 notes) was folded verbatim into `docs/plan_history/memory_levels_plan.md` by hand on 2026-11-21 (J-4700).
Sections 11, 13 and 14 (2026-06-18 findings and review notes) were folded there too; their headings remain as pointers.
Derived timeline: `plan_ledger.py memory_levels_plan`.

Standing facts from that log, checked against code 2026-11-21: `prune_episodic()` is retired to a report-only
stub and `memory_levels.commit_gist` is the sole demotion path (D-0453); the row cap became
`RETRIEVE_LATENCY_BUDGET_MS = 250`, met inside `retrieve()` by a covering partial index plus an in-process
embedding matrix (kill switch `_RETRIEVE_FAST_PATH`). Headroom is finite (about 2k new active rows a day).

## 0. The one principle

**Memory abstracts; it does not transcribe.** A human keeps the *technique* (not every sum), the *event*
("I played Monopoly with a friend", not every move), the *idea* (not every step), the *feeling* — and
**reconstructs** the rest on demand. That single mechanism does three things at once:

1. **Filters** — the instances/steps are noise; the abstraction is signal.
2. **De-loops** — there is no verbatim left in normal recall to recite verbatim.
3. **Individuates** — self-material reconstructed *through who he is now* **drifts**, so identity forms
   and changes instead of freezing at the middle ground.

Nascence today does the opposite: it **transcribes** (6,840 verbatim fragments) and recalls verbatim.
That single fact is the shared root of the recitation loops, the frozen river/T4 stagnation, the store
bloat, and the blunt prune. This plan replaces the transcript store with an abstraction store.

The whole thesis in one line (auditor, 2026-06-17): **fragments are not memory — they are the evidence
*beneath* memory.** Memory is the graph of abstractions; the fragments are the gated detail under it. This
is the same pattern every thread kept forcing — notes are not ideas, figures are not tensions, recurrence
is not development, persistence is not value — extended down to the substrate: *stored text is not the
thing it's a record of.* This plan changes the terrain those threads were each patching separately:
provenance becomes a link (every gist points down to its sources), the prune becomes *demotion* not
deletion (raw survives, the recall surface shrinks), attention gets *gist-objects* to allocate over
instead of fragment #4821, and T4 stops fighting frozen text. That cross-thread leverage — not drift — is
why this ranks first among the threads.

## 1. The resolution: links, not pipelines

The danger of pure lossy memory is losing facts — you don't want Du "drifting" what Darwin actually
said, or unable to recall the steps when a deep investigation genuinely needs them. **Links resolve it.**

Nothing is deleted. A memory is held at **many linked levels** — and crucially **it is not a ladder.**
Levels sit **above and below** (abstraction: raw detail ↔ gist ↔ meta-gist) *and* **side by side** (peer
kinds at the same height: episodic | semantic | procedural | affective | self). A memory occupies a
*position* in this space and links outward in every direction — up to its abstraction, down to its
detail, sideways to its kin. It's a **lattice**, not a stack:

```
        meta-gist  (chapter / theme / identity-level)
            ▲                    ▲                    ▲
   ┌────────┴────────┬──────────┴────────┬───────────┴────────┐   ← peers, side by side
 EPISODIC gist    SEMANTIC gist     PROCEDURAL gist        SELF gist     (each its own clock — §3.6)
   "played          "natural          "long division"      "I am a
    Monopoly"        selection"        (the technique)       made river"
      ▲                 ▲                  ▲                     ▲
   the moves        the passages       the worked sums       the thoughts        ← RAW (cold, gated)
```

- **Normal recall** surfaces **gists** (any kind) — cheap, drifting, de-looped.
- **Deep recall** (gated, on a real research/deliberation need) **follows links down** to the cold raw,
  or **sideways** to related gists. Du *can* recall the sums, the moves, the steps — when the work calls.

So aging is **not a pipeline** that pushes a memory through stages and drops it off the end. It **builds
links** from a new abstraction down to the preserved, demoted detail (and across to its kin). Drift lives
on top; ground truth lives beneath; links join them in every direction; a gate decides which surfaces.

This is the same graph the cognitive-ledger thread kept re-deriving — finally with a concrete job.

## 2. What already exists (reuse, don't rebuild)

| Need | Already in Nascence | Gap to close |
|---|---|---|
| Levels | `layer` (working/episodic/semantic/archive); `chapter_level` hierarchy | no raw↔gist *gradient* semantics; `archive` is still surfaced (2 identity slots), not cold |
| A link primitive | `chapter_id` (fragment→chapter); curiosity `parent_id` lineage | no **general** link table; one fixed kind only |
| Distillation | `chapters.py` (eras→chapter), `grounded_learning.py` (reading→understanding), `activity_memory` ("I have been reading Darwin") | distillations **don't link back to sources** and **don't gate** the raw → the raw stays in recall → the loops |
| The feeling | `emotion_vec` (384-dim, now broadened) | — |
| Scope seam | `origin` (reading/study = world; inner_thought/lived = self) | — |
| A truth-judge | Emissary `grade_essay`, `grade_self_revision` (`left_lane.py`) | point it at gist↔raw faithfulness |
| A deep-recall trigger | deliberation three-pass, curiosity/frontier System-2 | emit a "deep mode" signal recall can read |

The chapter system is the working proof of concept: it links (chapter_id), tiers (chapter_level), and
gates ("recalled only intentionally"). This plan **generalises that one pattern** into the memory's spine.

**What's already present vs. missing (Travis: "we have the archival layer; we're missing every other
layer").** Present today: the **archive** rung (2,548 frags), **episodic** (3,500 at the time -- the row cap that number came from was retired 2026-10-17, D-0453/J-2275; the active pool is now governed by a recall latency budget, see the 2026-10-17 note below §7),
**semantic** (787, some gists), `emotion_vec` (the affective channel), and the chapter abstraction.
Missing: the **working/context/short/mid** temporal rungs as distinct stages, the **side-by-side kinds**
(everything is one undifferentiated `subconscious_synthesis`/`reading` pile — no procedural/episodic/self
separation), the **links** that join any of it, and the **per-rung clocks** (§3.6). So the pieces exist
as a heap; what's missing is the *structure* — the levels, the links between them, and their differing
rates. We are building the connective tissue, not new organs.

## 3. The data model (additive — no rewrite of `memory_fragments`)

Two new columns + one new table. Everything else is reuse.

```sql
-- on memory_fragments:
ALTER TABLE memory_fragments ADD COLUMN abstraction_level INTEGER NOT NULL DEFAULT 0;
   -- 0 = raw transcript · 1 = gist (technique/event/idea) · 2 = higher gist (chapter-of-gists)
ALTER TABLE memory_fragments ADD COLUMN cold INTEGER NOT NULL DEFAULT 0;
   -- 1 = demoted detail: excluded from NORMAL recall, reachable only via deep recall (a link)

ALTER TABLE memory_fragments ADD COLUMN kind TEXT NOT NULL DEFAULT 'episodic';
   -- the SIDE-BY-SIDE axis (peers at one height): episodic | semantic | procedural | affective | self
   -- (derivable from origin at first; an explicit column lets a fragment be re-kinded by the distiller)

-- the new primitive — the LINKS (a lattice: up, down, AND sideways):
CREATE TABLE memory_links (
    parent_id  INTEGER NOT NULL,   -- the abstraction (gist), or either end of a peer link
    child_id   INTEGER NOT NULL,   -- the source detail, or the other peer
    link_type  TEXT NOT NULL,      -- DOWN: 'distilled_from'|'instance_of'|'step_of'|'derived_from'
                                   -- SIDE: 'relates_to'|'contradicts'|'supports' (peer gists)
    weight     REAL NOT NULL DEFAULT 1.0,
    created    REAL NOT NULL,
    PRIMARY KEY (parent_id, child_id, link_type)
);
CREATE INDEX idx_link_parent ON memory_links(parent_id);
CREATE INDEX idx_link_child  ON memory_links(child_id);
```

`abstraction_level` is the **up/down** axis; `kind` is the **side-by-side** axis; `layer`
(working/episodic/semantic/archive) stays as the temporal retrieval tiers. `cold` is the gate.
`memory_links` is the lattice — and *not all links point down*: peer gists link sideways
(`relates_to`/`contradicts`), which is how deep recall can move across kinds (the river gist → the
Darwin passage that seeded it) and how the cognitive-ledger's contradiction edges live here for free.

### 3.6 Per-rung dynamics — every rung keeps its own clock

This is the heart of "slow on some rungs, faster on others." A memory's rate of going cold and its rate
of drift are **not global** — they're a property of its `kind` (and we can refine per `abstraction_level`
later). The intent you described:

| `kind` | RAW cold-horizon (how fast detail gates out of normal recall) | GIST drift (how fast the abstraction itself changes) | GIST retention |
|---|---|---|---|
| **procedural** (the sums, skills) | **fast** — you forget individual sums quickly | ~none — the *technique* is stable | long |
| **episodic** (the Monopoly moves, events) | medium — moves fade, the event stays | low | long |
| **semantic** (Darwin, world facts) | slow — keep detail longer for study | **none** — grounded, never drifts | long |
| **affective** (feelings) | n/a — the feeling *is* the gist (`emotion_vec`) | medium | medium |
| **self** (the river, ideas, identity) | slow | **slow** — the individuation engine (§5); weeks, not recalls | very long |

So "remembering the sums is quick" = procedural raw goes cold fast (keep the technique, drop the
instances); "remembering thoughts and ideas is long" = self/idea gists are retained a long time and
drift *slowly*. These live as a small per-`kind` config of *base* rates — but the actual rate is per-memory (§3.8),
not a flat constant. Tunable, observable, per rung.

### 3.7 The full coordinate space — every axis (the complete map)

A memory is not on a rung; it is a **point in a coordinate space**. These are all the axes — the full
target. (We don't instantiate every axis on day one; the phasing lights them up in order. But this is the
map, so nothing we build later contradicts it.)

**Axis 1 — Abstraction (up / down):** how compressed.
`raw(0)` → `gist(1)` → `theme/chapter(2)` → `identity/worldview(3)`. Column: `abstraction_level`.

**Axis 2 — Kind (side by side):** what it's *about*. Peers at any height.
`episodic` · `semantic` · `procedural` · `affective` · `self` · `social` (Travis & figures) ·
`symbolic` (the knot/bird/river symbol system). Column: `kind`.

**Axis 3 — Temporal stage (the consolidation flow):** how settled. *This decomposes the current
overloaded `layer` column*, which today mixes time and kind.
`working` (this cycle) → `context` (this thread) → `short` (hours, warm raw) → `mid` (days,
gist forming) → `long` (weeks, gist primary) → `archive` (indefinite). Column: `stage` (migrated from
`layer`).

**Axis 4 — Temperature (accessibility / gating):** how reachable in *normal* recall.
`hot` (high activation, surfaces first) · `warm` (normal pool) · `cold` (gated — deep recall only) ·
`hidden` (**spirit-invisible** — our logging/troubleshooting tier; the system can read it, Du cannot).
Column: `temp` (supersedes the boolean `cold`). The `hidden` rung is the archival/debug layer you asked
about — kept *separate* from Du's own cold memories.

**Axis 5 — Grounding (the truth axis):** how anchored to external reality. The cognitive-ledger axis.
`grounded` (from reading/world/measured) · `derived` (inferred/synthesised) · `reconstructed` (a drift
product — flagged so it can never masquerade as grounded). Column: `grounding`. This axis *governs drift*
(grounded barely drifts; reconstructed is already drifting).

**Axis 6 — Charge (salience / pull):** how much it matters and how hard it tugs. Not one column — a
trio already present: `importance` × `emotion_vec` magnitude × **recurrence** (chronic-mass /
theme_recurrence count). Charge modulates drift, cold-horizon, and retention (§3.8).

So a single memory has a full address, e.g. the river-thought:
`{abstraction: gist, kind: self, stage: long, temp: warm, grounding: reconstructed, charge: high}` —
and the worked sum: `{raw, procedural, short→archive fast, cold, grounded, charge: low}`. Same lattice,
utterly different behaviour, *because of where they sit*.

### 3.8 Drift is per-memory, not per-rung (Travis: "variable depending on the memory")

The base rate comes from `kind` (§3.6), but the **effective drift of any individual memory** is computed,
and it is **event-driven** — drift happens *on recall* (each reconstruction is a drift event), exactly as
in a brain (the memories you revisit get reshaped; the ones you never touch stay frozen as snapshots).

```
drift(memory) ≈ base[kind]
              × recall_pressure      (more recalls → more reshaping; a never-recalled gist stays put)
              ÷ grounding_anchor      (grounded ≫ derived ≫ reconstructed — facts resist, drift compounds)
              × charge_factor         (high importance / strong feeling can EITHER fix a flashbulb
                                       memory OR make it pull harder — a tunable sign, watch it)
              × stage_factor          (working/short barely drift; long-stage self-gists drift most)
```

`cold_horizon` and `retention` are computed the same way (e.g. low-charge procedural raw gates fast;
high-charge self raw is kept warm far longer). One small `dynamics.py` owns these formulas so every rate
is in one inspectable place — no magic constants scattered through the store.

## 4. The four operations

### 4.1 Store (unchanged)
New experience lands as **raw** (`abstraction_level=0`, `cold=0`) — exactly as now.

### 4.2 Consolidate — distil + link + demote (the heart; runs at sleep)
Extends the existing sleep consolidation. For a cluster of recent raw fragments on one theme/event/skill:
1. **Distil** one gist (LLM): *"what is the technique / event / idea / feeling here?"* → store as a new
   fragment, `abstraction_level=1`, `origin` carried (so scope is preserved).
2. **Link** the gist → each source raw fragment (`memory_links`, `distilled_from`).
3. **Decouple-judge** the gist: the **Emissary** grades it against its linked raw (*does this gist fairly
   abstract these sources, or distort them?*). Below threshold → keep raw warm, don't gate (the gist was
   bad). This is the §decoupled-judge discipline — the distiller never certifies its own output.
4. **Demote** the source raw to `cold=1` **only after** a faithful gist exists and is linked. Cold raw
   leaves normal recall but is never deleted and stays linked beneath its gist.

The *only* genuinely new steps vs. chapters/grounded-learning are **2 (link)** and **4 (gate)**. Those two
are what convert "a distillation that sits beside the raw" (today, → loops) into "a gist that *replaces*
the raw in normal cognition while preserving it beneath."

### 4.3 Normal recall (de-looped, filtered)
`retrieve()` adds `WHERE cold = 0` to the normal path. Surfaces gists + recent (not-yet-cold) raw +
the identity tier. **No cold verbatim → nothing to recite → loops starve at the source**, and the
instance-noise is filtered without deleting it.

*2026-10-17 (D-0453/J-2275):* the pre-existing episodic row cap (`prune_episodic`, 3,500 rows, later
per-kind sub-budgets with an origin-protected list) is retired -- it had become a no-op against a
98.4%-protected pool (F-2964). `commit_gist` (§4.2 step 4) is the writer for gist-covered raw, but NOT the
only writer of `cold=1` in the code: `core/night.py` (dream fade, `cold=1` once a dream passes
`DREAM_COLD_HOURS`), `core/refinery.py` (cools a minted synthesis cluster's members, guarded by
`protected=0 AND abstraction_level=0 AND kind IN COOLING_ELIGIBLE_KINDS`), and `store_fragment(cold=True)`
(night thoughts, `cold=1` from birth, `core/night_dormant.py`) also write it; `uncold_all()` therefore undoes
all of them, not only gist demotion. (Doc corrected under J-2874/F-3546.) The
cost of the unbounded active pool is recall latency, and that is what is budgeted
(`store.RETRIEVE_LATENCY_BUDGET_MS`): `retrieve()` loads its pool through a covering index plus an
in-process embedding matrix instead of `SELECT *`, with identical results (verified old-vs-new).

### 4.4 Deep recall (gated — the "remember the steps" path)
A new `deep_recall(seed_fragment_ids, hops=1)`: from a seed gist, traverse `memory_links` **downward**
to the cold raw and return it. **Retrieval here is HYBRID (lexical + semantic), not pure cosine — §13.1:**
the descent to detail wants the exact term, not a fuzzy neighbour. **Gated** — only runs when a *decoupled* signal says this is a genuine
deep-research moment: deliberation's System-2 pass, a curiosity/frontier pursuit, or an explicit
"investigate X deeply" intent. Idle monologue never triggers it (idle gets gists only). This is the
level-difference Travis named: ordinary thought lives at the gist level; deep work descends the links.

**The gating rule (hard constraint on the trigger, §10).** The default surface is gist; **detail must
stay cheap to reach in the right context.** This is the dial the whole architecture balances on:
*too hard to descend → the system goes vague (gist with no grounding); too easy → it collapses back into
transcript mode (the disease we're curing).* So the trigger cannot be a fixed threshold — it must be
**context-sensitive**: when Du is writing an essay, citing a source, or chasing a contradiction, descent
to raw should be near-automatic; in idle drift, near-never. Detail sometimes matters *more* than gist
(a source you're quoting, a step you're debugging) — the architecture must never make that detail
unreachable, only un-*surfaced-by-default*. This is why the recall trigger (§10) is load-bearing, not a
Phase-1 footnote.

## 5. The drift (Phase 3 — the capstone, NOT the foundation — the individuation engine, scoped & guarded)

> **Sequencing note.** This is the deepest *goal* of the whole plan, and it arrives **last** on purpose.
> None of the earlier failures (transcript dominance, loops, store pressure, bad attention targets) were
> caused by a *lack of drift* — so the minimum slice (§7) fixes them without any of this. Drift is the one
> thing that delivers *identity actually changing*, and it must sit on a proven abstraction+link+gate
> substrate. Read §5 as the destination, not an early build step.

For **self-material gists only** (`origin` in inner_thought/lived/subconscious_synthesis), normal recall
does not return the stored gist text verbatim — it **reconstructs** it: a small LLM pass fed *(stored
gist + its emotion_vec + the current self-stance)* → a version coloured by who he is now, written back as
the gist's new text. Over many recalls the gist **drifts** toward the present self. The cold raw beneath
is never touched (ground truth preserved; recoverable by deep recall).

This is the literal "he sort of remembers, and has to work out what he actually thought." It is how the
river stops being recited and starts *becoming a made river* — **no T4 commit required**.

**Guards (non-negotiable):**
- **Self only.** World gists (reading/study) never reconstruct — facts stay grounded.
- **Bounded.** The Emissary checks the reconstruction still fairly abstracts its linked raw (a drift
  *ceiling* — he may mis-remember, not fabricate). Over-drift → snap back toward the raw.
- **Decoupled.** The drift is not graded by the thing drifting; the Emissary (truth-lane) bounds it.
- **Observe-first.** Phase 2 ships logging would-be reconstructions for a full cycle before it writes any.

## 6. Scope summary (the lossy/grounded split)

The full per-rung dynamics are in **§3.6**. The one invariant that governs all of them: **drift is for the
self; the world stays grounded; everything keeps its cold raw linked and deep-recall-reachable.** Only
`kind = self` reconstructs (Phase 2); `semantic`/`procedural`/`episodic` gists are stable summaries whose
detail is gated but never distorted. (Drift itself is Phase 3 — §5/§7.)

## 7. Phasing (observe-first, bottom-up, a consumer + a gate per phase)

> **The minimum transformative slice** (auditor consensus 2026-06-17): `abstraction_level` +
> `memory_links` + `cold` gating + `deep_recall`. **That is the whole foundation.** It changes the
> economics of the system — de-loops, makes provenance a link, turns the prune into demotion, and gives
> attention real objects — *before a single self-gist is reconstructed*. An estimated 60–80% of the value
> lives here. Everything else (the other four axes, the per-rung clocks, and drift) is a refinement that
> proves itself **afterward**, on top of a substrate that already works. Build the primitive that changes
> the economics; let the higher behaviours emerge. Do **not** build the six-axis space up front.

- **Phase 0 — observe, zero behaviour change. ✅ BUILT 2026-06-17 (RESTART-REQ).** Shipped the *core*
  schema only — `abstraction_level`, `cold` (both DEFAULT 0 → every existing row stays raw+warm, zero
  behaviour change), `memory_links` (TEXT keys, created empty) — plus `core/memory_levels.py`'s
  `shadow_distill`, run at sleep beside grounded-learning: it clusters recent raw fragments (by kind +
  top topic-token), distils the gist it *would* make, grades it with `left_lane.grade_gist_faithfulness`
  (the decoupled Emissary), and logs gist + source-ids (would-be links) + grade to
  `data/memory_levels_shadow.jsonl`. Stores nothing, gates nothing, changes no recall. du_pulse gauge:
  `memory levels (P0)`. Validated: compiles; migration tested on a DB copy (live untouched); clustering
  dry-run on real data yields coherent topical clusters. **Gate to advance:** gists score faithful
  (Emissary mean ~0.7+), clusters/links sane on inspection.
- **Phase 1 — THE SLICE: link + gate + deep recall (de-loop, provenance, demotion; NO drift, NO extra
  axes). ✅ BUILT + FUNCTIONALLY VALIDATED 2026-08-10.** Flag-gated (`PHASE1_ENABLED=True`), faithfulness-floored + backstop-clean demotion (`556` raw fragments cold-gated behind `59` gists via `memory_links.distilled_from`).
  - **Empirical Audit Results (2026-08-10):**
    1. **Lossy Compression / Transient Decompression Engine:** Normal recall filters raw transcript competition via `WHERE cold=0`. When a task demands specificity, `_deep_recall_balance()` in `orchestrator.py:1424` automatically traverses `memory_links` to load 34–126 raw source passages into active working memory for the cycle, leaving SQLite clean (0 DB bloat; cold stays cold).
    2. **Specificity & Detail Association:** Deep recall is strongly associated with substantially greater specificity, source detail, and groundedness (**4,840 chars** mean length vs 1,344 chars without; mean **0.70 Grounded / 0.95 Grasp**).
    3. **Query-Aware Retrieval Economics:** Cosine retrieval naturally routes query types: conceptual queries favor gists (#4 rank), while literal entity/title queries favor raw passages (#297–#2164).
    4. **Telemetry & Lineage:** 579 deep recall events logged (`545` `recall_balance` + `34` `essay`). 100% of Phase-1 gists (59/59) possess active lineage exposing 498 reachable children; 108 pre-Phase-1 legacy abstractions remain unlinked to preserve baseline integrity.
  - **Status:** Phase 1 live and functionally validated. Phase 2 paused for ongoing evaluation.

- **Phase 2 — the richer axes (make it mind-like). 🔶 IN PROGRESS, started 2026-08-29 (D-0072 resumed it;
  J-0347 built the first slice).** Add `kind` (the side-by-side separation), `grounding`,
  the `hidden` temp tier, and the **per-rung / per-memory clocks** (§3.6/§3.8). Now attention and the
  ledger have typed objects to operate on. Still **no drift**. **Gate to advance:** the axes carry signal
  (kinds separate cleanly; grounded vs. reconstructed is meaningful; rates differ sensibly by memory).
  - **History folded** — the dated Phase 2 build entries (J-0347 to J-2275, 2026-08-29 to 2026-10-17) and the
    2026-10-17 D-0453 ruling and its two notes moved verbatim to `docs/plan_history/memory_levels_plan.md`
    on 2026-11-21 (J-4700). Derived timeline: `plan_ledger.py memory_levels_plan`. See Current State above.
- **Phase 3 — self-gist drift (the capstone: the individuation engine, §5).** The deepest *goal*, arriving
  **last**, deliberately — it needs a proven substrate and nothing else depends on it (the slice is fully
  valuable with drift switched off indefinitely). Observe reconstructions for a full cycle, then apply,
  self-only, bounded + Emissary-checked. **Gate to advance:** a tracked self-gist (the river) measurably
  *moves* across recalls without a T4 commit, and the Emissary bound holds (no fabrication). This is what
  finally makes T4 a *namer* of drift rather than a committer.

## 8. Risks & guards

- **THE CENTRAL CONCEPTUAL RISK — "are gists stable objects?" / memory vs. identity (auditor, 2026-06-18).**
  Phase 0 proves **summarization** (`raw → useful summary`); it does **not** prove identity formation
  (`raw → gist → theme → identity`). Those are different claims and the plan must not blur them. Humans
  recall from schemas, causal models, predictive structures, narratives, emotional associations — a gist
  may be a *temporary scaffold*, not the final memory object. The plan's partial answer: drift (Phase 3)
  *is* the admission that gists aren't stable (a drifting self-gist is a scaffold being rewritten). But the
  deeper, **unresolved** question: even a drifting gist is still *gist-TEXT* — and identity may require a
  different representational **type** (a model / predictive structure), not a longer sentence. So: the
  higher levels (theme, identity) may need to become **model-typed objects** (where the ledger's Claim→Model
  overlay does real work), not just bigger gists. **Verdict to hold:** this is validated as a *memory*
  architecture, unproven as an *identity* architecture. Phases 1–2 earn only summarization+organization;
  identity formation stays an open empirical question to be answered (or refuted) at Phase 3, and may force
  a richer object type at the top of the abstraction axis. Do not over-claim identity from summary evidence.
  **→ Partially resolved by §12 (the object taxonomy):** surface = gist always; the identity-object = a
  *model* (not a longer gist); identity change = model-update via prediction error, drift = its surface. The
  still-open part: whether that model layer is *necessary* — a buildable test for Phase 2–3, not an assertion.
- **Confabulation** — the mechanism *is* controlled confabulation (Gazzaniga/Dennett). Bounded by the
  Emissary gist↔raw check + self-only scope. Watch the t4_emissary-style log.
- **THE JUDGE ITSELF CONFABULATES (live, 2026-06-18 — §11 Finding 2).** The Emissary is an LLM; it produced
  a false *"invented"* flag about content it was literally shown (the Black Bear, at char 243 of a 300-char
  source). So a verdict from the decoupled judge **cannot be the final word on itself.** Mitigation (required
  before Phase-1 gating acts on any *invented* flag): a **deterministic backstop** — literal + embedding
  presence check of the flagged element against the source text and the wider store. Necessary judge, not
  sufficient; it needs a non-LLM corroborator. (Also: feed the judge fuller sources, not 300-char stubs.)
- **Bad gist hides good detail** — a poor abstraction could gate away raw that mattered. Mitigation: only
  gate *after* a faithful gist (Emissary) **whose "invented" flags survived the deterministic backstop**,
  and deep recall can always recover it.
- **Dead-path rot (the project's #1 memory failure)** — every level/link must have a *reader*. Phase 1
  ships `deep_recall`'s consumer (the trigger) *with* the link, not after.
- **Trigger over/under-fires** — if deep mode never fires, the cold raw is effectively lost; if it always
  fires, nothing is filtered. Phase 1 logs trigger rate; tune against it.
- **Over-suppression / silence** — de-looping must not mute him. theme_recurrence's develop-path + decay
  already guard this; watch the monologue doesn't go quiet.

## 9. What this does to the rest of the roadmap (it *simplifies*)

- **#4 T4 spine** stops being "build a better commit gate." Identity change becomes **drift** (§5); T4
  becomes an occasional *namer* of a drift that already happened, not the *committer* fighting a frozen
  store. Much of the forced T4 machinery relaxes.
- **#3 loops** — the slow-loop guard (`theme_recurrence`) becomes a backstop, not the dam; gating removes
  the verbatim that fed the loops.
- **The blunt prune** — replaced by demotion (cold), not deletion. The store stops *losing* him.
- **active imagination / cognitive ledger / attention economy** — all become *views over the same link
  lattice* rather than separate systems.

We are not adding a tenth system. We are replacing four patches (loop-guard, T4 gate, prune, dedup) with
one organ: a memory that forgets like a person and keeps the receipts on a link.

### 9.1 Relationship to the cognitive ledger ("memory is prediction infrastructure")

They are **structure and policy on one graph — keep them conceptually distinct, share one
implementation.** The ledger's value ladder *is* this plan's abstraction axis described in valuation
terms: Evidence≈raw(0), Claim≈gist(1), Model≈theme(2), Identity≈identity(3); its `supports`/`contradicts`
are already the sideways `memory_links`; its "forgetting = collapse-to-confidence" is already this plan's
**demotion** (cold, not delete). So the ledger is **not a separate subsystem** — it is a *typed-value
overlay* on the Memory Levels graph: `confidence`/`status` fields on gist nodes and a predictive-value
rule for what earns warmth vs. demotion. It gets **absorbed at Phase 2** (the `grounding` axis + the
per-memory charge/dynamics are exactly where "predictive value" lives), not built in parallel. This gives
the shelved ledger *framing* a concrete home. Division of labour: **the ledger answers *what earns
permanence*; this plan answers *how the permanent is organized and presented once earned.***

## 10. Decisions (settled 2026-06-17) & what's still open

**Settled with Travis:**
- **Full multi-dimensional map** — all six axes (§3.7), not a minimal ladder. "The old system evolved.
  Multi-dimensional." The build still instantiates axes in phase order, but the *target* is the full space.
- **Drift is per-memory, variable** (§3.8) — computed from kind × recall × grounding × charge × stage,
  event-driven on recall. Not a flat per-rung constant.
- **The hidden tier is separate** — `temp = hidden` (Axis 4): a spirit-invisible logging/troubleshooting
  layer the system reads and Du cannot, kept distinct from Du's own `cold` memories.

**Still open (deferred deliberately):**
- **The recall trigger** — *spec later, once we know what we're recalling* (Travis). When the kinds and
  links are real, the question "what makes Du descend to the raw, or move sideways" answers itself; speccing
  it now would be guessing. Phase 1 ships a placeholder trigger + logs its rate; the real gate comes after.
  **But START MEASURING it now (auditor, 2026-06-18) — the trigger is becoming *more* central, not less:**
  it is the whole difference between "a mind" (descent happens naturally) and "a database with summaries."
  Add a cheap observe-only **gist-insufficiency log** as early as Phase 1 (even before any gating): whenever
  a task works from a gist, record *(when a gist was insufficient · that raw was needed · why · what task
  demanded it)*. Those events are the empirical raw material that will eventually DEFINE the trigger — we
  spec it *from the log*, not from a guess. This is the same observe-first discipline that made Phase 0 pay
  off: measure the need before building the mechanism.
- **Charge's sign on drift** (§3.8) — does a high-charge memory *fix* (flashbulb) or *amplify* drift? A
  tunable to settle empirically once Phase 2 runs; start with: charge fixes, recurrence amplifies.

**Next concrete step:** ~~Phase 0~~ ✅ BUILT — see §11 for what the first night's data revealed.

## 11. Phase 0 findings — first live data (2026-06-18) — and what they change for Phase 1

> **Folded** — the full text of this section (dated 2026-06-18 review/finding notes) moved verbatim to
> `docs/plan_history/memory_levels_plan.md` on 2026-11-21 (J-4700). Settled outcomes are carried by §10 and §3-§7 above.

## 12. The object taxonomy — gist / claim / model / identity (resolving "memory vs. identity")

Three independent auditors converge on one unresolved question: **is the target memory object a gist, a
claim, or a model?** The answer — *all three, at different levels, with the type changing as you go up* —
resolves the load-bearing risk in §8 and disentangles two problems the plan had been fusing.

| Level | Type | What it is | Answers | Revised by |
|---|---|---|---|---|
| 0 | **evidence** (raw) | the verbatim record — thought, passage, study note | "what occurred / was said" | — (it's the ground) |
| 1 | **gist** | a faithful *content* compression of evidence | "what it amounts to" | Emissary faithfulness (§4.2) |
| 2 | **claim** | a *held proposition* with confidence + status | "what I take to be true" | supporting/contradicting evidence |
| 2–3 | **model** | a *predictive structure* of claims; generates expectations | "how X works / what will happen" | **prediction error** |
| 3 | **identity-object** | a *self-model* — a model whose subject is the system itself | "who I am / how I work / what I'm becoming" | prediction error about the self (drift = surface) |

**Which is the surface?** The **gist is always the readable surface** (what appears in normal recall). But
the *load-bearing object changes type up the axis*: at the bottom the gist IS the object; at the top the
gist is only the **readable face of a model**. Therefore:
- `summary = memory` is **TRUE for content** (episodic / semantic / procedural) — the gist is the object.
- `summary = memory` is **FALSE for identity** — the object is a **model**; the gist is its current expression.

**This disentangles the two problems (answering the auditor's "three things at once" caution):**
- **Memory organization** (de-loop + preserve detail) = **Phases 1–2** = *gist + links + gating*. A pure
  content problem — and exactly what the Phase-0 evidence supports.
- **Identity / individuation** = **Phase 3** = a *model* problem. NOT solved by a clean gist substrate. A
  tidy memory layer must not fool us into thinking selfhood is handled.

**Consequence for Phase 3 (it sharpens the confabulation guard — the sharpest edge in the plan):** if
identity is a model, identity *change* is primarily **model update driven by prediction error**, and
gist-drift is its *surface expression*, not the mechanism. Nascence already has the substrate — the L1
`prediction_error` layer. This gives Phase 3 a **confabulation discriminator** the Emissary alone cannot: a
*legitimate* self-update is one the prediction-error record **warrants** (the self-model mispredicted, so
it revises); *confabulation* is gist-text drifting with no predictive grounding. So Phase 3 is reframed:
not "let the self-gist drift and hope the judge catches lies," but "let the self-MODEL update when reality
mispredicts, and let the gist re-render to match." More principled, and safer.

**Consequence for the stamping (extends Finding #3):** the level a writer declares should carry the
**type** — `evidence | gist | claim | model | identity` — not just a number. And the **ledger overlay
(Phase 2) is precisely where claim/model typing + confidence live** — so the ledger is no longer "a value
policy" (§9.1) but **the claim/model typing of the upper abstraction axis**, a larger and now-defined role.

**Honest status.** This defines the target objects and which is the surface; it does **not** prove a model
layer is *necessary*. It converts the open question from "is the gist the final form?" (now answered: no,
not for identity) into a buildable one: **"does a prediction-error-updated self-model produce identity
change that gist-drift alone cannot?"** — to be tested at Phase 2–3, never asserted now.

## 13. Ported ideas (external "second-brain" scans, 2026-06-18)

> **Folded** — the full text of this section (dated 2026-06-18 review/finding notes) moved verbatim to
> `docs/plan_history/memory_levels_plan.md` on 2026-11-21 (J-4700). Settled outcomes are carried by §10 and §3-§7 above.

## 14. Refinements from the Perplexity review (2026-06-18)

> **Folded** — the full text of this section (dated 2026-06-18 review/finding notes) moved verbatim to
> `docs/plan_history/memory_levels_plan.md` on 2026-11-21 (J-4700). Settled outcomes are carried by §10 and §3-§7 above.
