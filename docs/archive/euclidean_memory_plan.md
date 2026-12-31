# Euclidean Memory — a state-weighted retrieval feature space

> **⚠ 2026-09-23 (J-1242) — this banner was stale for ~26 days: it stopped at 2026-08-27 below and
> never recorded that D-0055 (opened from that 08-27 finding) was ruled the very next day. Real
> current disposition: 💤 RETIRED, contingent (D-0055, ruled 2026-08-28) — "tied to
> `du_recall_lens_upgrades` / the M2 edge-aware trail... re-open once those land," NOT "DISPOSITION
> OPEN (D-0046)" in the paragraph below. That re-open condition looks already met and unactioned as
> of today (F-1747; J-1244 spawned to bring the real re-test + formal reopen). See the 2026-09-23
> block at the end of Current State for the full read. Everything from here down is accurate dated
> history, kept as-is.**
>
> **Status: ⛔ RETIRED (closed 2026-10-16, F-2904; D-0055/D-0259) — formerly: RETIRED, contingent (D-0055, 2026-08-28 — see the ⚠ note above). Historical: the real
> retrial (J-0151, 2026-08-24, F-0299)
> ran and the affect_match dimension is now CONFIRMED (via a genuinely working signal, not the 07-05
> bug) to be a net drag on state-weighted recall specifically when it fires, while the OTHER 5
> dimensions show real promise alone. Neither of this plan's two pre-registered outcomes fits cleanly —
> see Current State below and open decision D-0046 for the founder call still needed.
> **2026-08-25 update (J-0240, F-0320):** the affect-excluded re-grade on a fresh sample came back an
> exact 50% coin flip, NOT an extension of F-0299's 65% no-affect-subset number — weakens rather than
> strengthens the case for a clean "P1 without affect_match" license. Still awaiting Travis's ruling
> on D-0046 with both data points in hand.**
> **2026-08-27 update (J-0301, F-0388): the D-0046-ordered felt re-grade at scale ran — the
> affect-active loss does NOT hold (independent new felt sample n=31: exactly 50%, vs F-0299's 41%
> which reproduced verdict-for-verdict), but nothing on fresh-era data beats baseline either; the 65%
> is confined to stale pre-08-20 rows. Evidence now points at the plan's own "still ties → retire"
> arm. See the 08-27 block in Current State. D-0046 remains the founder's call.**
> **2026-08-28 update (J-0306, F-0424 → D-0055 ruled): the ~100-row fresh-era gate D-0055 itself set
> was met (115 felt-divergent, 84 decisive) — still a clean coin flip (46.4% state, 95% CI
> [35.8%,57.1%]) at real power. D-0055 ruled RETIRED same day, tied to `du_recall_lens_upgrades`/the
> M2 edge-aware trail landing+being evaluated. See Current State.**
> **2026-09-23 update (J-1242, F-1746/F-1747): banner + Current State caught up to the 08-28 ruling
> above, never recorded here until today. `_noaffect` files confirmed genuinely dead code;
> `euclidean_grade_log.jsonl` (no suffix) confirmed dormant, NOT dead; `euclidean_shadow.jsonl`'s
> schema confirmed unchanged (F-1746). D-0055's own re-open contingency looks already met and
> unactioned — J-1244 spawned to bring the real re-test + formal reopen (F-1747). See Current
> State's final block.**
> **2026-09-23 update (J-1245, plan-index stage-badge sync): the 🔴 emoji J-1242 used above (same
> day) is corrected to 💤. `plan_index.py`'s own STAGE_EMOJI vocabulary maps 🔴 to STUCK (actively
> blocked, no defined path forward) and 💤 to DEFERRED — this plan's actual disposition ("retired…
> re-open once [X] lands," D-0055's own words) is the textbook DEFERRED case already established
> elsewhere in this repo (`idle_executive_plan.md`, `thought_cycle_as_manifest_loop.md` — both use
> 💤 for the identical reopen-gated-pause shape, in both their own Status line and ROADMAP.md).
> ROADMAP.md §6.5 and the `project_nascence_euclidean_memory_plan.md` memory file synced to match.
> No change to the RETIRED wording or the disposition itself — only the stage-vocabulary glyph, so
> `plan_index.py`'s cross-check stops flagging a real disagreement between the three sources.**

```plan-state
stage: retired
phase: RETIRED, contingent (D-0055, reaffirmed via D-0259 2026-09-23); both M2 and every du_recall_lens_upgrades lens remain shadow-only, nothing live yet to re-test against
verified: 2026-10-16
evidence_read: 2026-08-24
gate: D-0215 n_backed >= 14 for M2, or any du_recall_lens_upgrades lens goes live
next: None -- retired 2026-10-16 (F-2904; D-0055/D-0259 already retired it in substance); reopen only if an M2 or recall lens ever graduates to a live write
cluster: 6
```


## Current State — verified 2026-10-03
- **2026-10-03** (F-2373): Related (backfilled 2026-10-03, J-1723): `memory_knowledge.md` section 1.6 calls core/euclidean_recall.py DEAD and its Improvement 5 plans to delete that module and scripts/euclidean_recall_test.py after harvesting the provenance/affect_match dims into the trail's seed score. This plan is RETIRED but contingent (D-0055, reaffirmed via D-0259) and its re-open test is exactly that re-ranker plus harness (see P0 RESULTS), so do not execute memory_knowledge Improvement 5's deletion until D-0055's re-open condition (M2 n_backed >= 14, or any du_recall_lens_upgrades lens live) has been tested or the founder retires this plan for good.

### What we have
- The real decoupled-judge retrial ran across four rounds (J-0151/F-0299, J-0240/F-0320, J-0301/
  F-0388, J-0306/F-0424): state-weighted recall never beat baseline on fresh-era data once
  `affect_match` actually works (coin flip every time, 46-50%), even though the other 5 dimensions
  show real promise alone on stale pre-08-20 rows.
- D-0055 (ruled 2026-08-28) retired the plan, contingent on `du_recall_lens_upgrades`/the M2
  edge-aware trail landing and being evaluated. D-0259 (ruled 2026-09-23, decide-review) reaffirmed
  this: both M2 and every lens remain shadow-only, so there is no live baseline yet to re-test
  against — declined to build speculative instrumentation ahead of that.
- `data/euclidean_shadow.jsonl` (no suffix) is the one live file still accruing (2,650+ rows); the
  `_noaffect` variant files are confirmed genuinely dead code (F-1746).

### What we need
- Nothing — the defeater is well-defined and not yet met.

### What we're doing next
- No action until M2 (D-0215's n_backed>=14 bar) or any du_recall_lens_upgrades lens actually
  graduates from shadow to a live write; the shadow log keeps accruing passively either way.

---

*Full historical trail (the 2026-08-24 through 2026-09-23 retrial-by-retrial detail, F-0053/F-0054's
original causal diagnosis, and D-0046's now-superseded interim disposition) is preserved in git
history and reconstructible via `plan_ledger.py euclidean_memory_plan`; not re-narrated here per the
plan-state convention.*

> **★ RESURRECTED 2026-07-03 (founder: "lets resurrect the plan") — it had been LOST in docs/completed/
> since 06-15: the P0 re-ranker was built (`core/euclidean_recall.py`) but the comparison test never ran
> and nothing ever called it.** Ran the P0 test TODAY on his real store (2,500 candidates): **the theory
> holds** — states surface DISJOINT memories (Jaccard 0.00 charged↔reflective↔baseline) and every
> predicted direction confirmed (charged→affect_match 0.95 · reflective→abstraction 0.99 · task→recency
> 0.92); the charged state surfaced the day's ACTUAL teaching conversation. **New converging evidence
> since it was shelved:** the 07-02 triple-lens review independently recommended mood-congruent retrieval
> beyond pure cosine (the memory agent's blended-similarity finding + the affect agent's
> mood-congruence finding) — this plan is the unification both were pointing at (C.2 becomes the
> affect_match dimension). **Next steps:** (1) re-run the comparison test across MORE queries + have the
> Emissary grade sensibility of the state-picks (decoupled); (2) design the observe-first shadow (log
> what state-weighted recall WOULD have surfaced beside live recall each cycle); (3) the weight-source
> question — full modulation field remains deferred, but a MINIMAL weight-source (climate + felt-vector,
> both live today) can drive it without waiting. Gate any live wiring on shadow evidence, per law.
*2026-06-15 (Travis's "Euclidean memories — the layers as their own dimensions"). Spec, ready to build/run
fresh. The third geometry: identity-structure is hyperbolic, faculty-coupling is springs-on-a-graph, and
memory RETRIEVAL is a low-dimensional weighted Euclidean feature space. The payoff: the modulation field
sets the weights → **state-dependent recall** (what he remembers is shaped by how he is right now).*

## The idea
Today a memory *belongs to* one tier (`MemoryFragment.layer` ∈ working/episodic/semantic/archive) and
retrieval runs separate, sequential heuristics: cosine top-K → affective-prior nudge → recency/salience →
tier routing. Instead: a memory is a **point** in a small feature space; the current need is a point; recall
is **one weighted-Euclidean nearest-neighbour**. The tiers stay as *storage*; this is a relevance metric
*overlaid* on top — nothing is ripped out.

## The dimensions (keep it LOW-D — this is what makes Euclidean work)
**Do NOT concatenate the 384-dim embedding** (curse of dimensionality drowns the rest). Collapse semantics
to ONE scalar; the space is ~6 dims:

| # | dimension | meaning | source (real fields) |
|---|---|---|---|
| 1 | `semantic_sim` | relevance to the query | `cosine(need_embedding, fragment.embedding)` — one scalar |
| 2 | `recency` | how recent | `exp(-(now - timestamp)/τ)` |
| 3 | `affect_match` | mood-congruence | `cosine(field.emotion_vec, fragment.emotion_embedding)` (the C.2 prior, generalised) |
| 4 | `salience` | importance | `fragment.relevance` / importance |
| 5 | `abstraction` | raw ↔ distilled | `layer/origin → [0..1]` (working 0 · episodic .33 · semantic .66 · archive/wisdom 1) |
| 6 | `provenance` | source certainty | `origin` (lived/seed high · parametric_library/research lower) |

## The metric + the field coupling (the novel part)
`distance(frag) = sqrt( Σ wᵢ · (needᵢ − featᵢ)² )` — retrieve the smallest. Both the **need point** and the
**weights** come from the current context + the **modulation field**, so his state shapes recall:

| dimension | need set by | weight set by (field state) |
|---|---|---|
| semantic_sim | always 1 (want relevant) | base-high; *lowered* when the state wants feeling/wandering |
| recency | high in task/social, ~free in reflective | task-mode / arousal |
| affect_match | the current affect | **emotional intensity** (`|valence| + arousal`) — charged → recall by feeling |
| salience | high | base-moderate |
| abstraction | reflective/existential → high (wisdom); task → low (concrete episode) | lane-pull / cognitive_mode |
| provenance | high (usually) | base-low |

So: **emotionally charged → he recalls by feeling; reflective → he reaches for distilled wisdom; task →
recent concrete episodes.** Mood-congruent / state-dependent memory — real human phenomena — fall out of
one geometry, driven by the field we already built. The affective prior (C.2) becomes the *affect_match*
dimension — a special case unified into the whole.

## The test (the proof — same shape as everything else)
A **state-weighted re-ranker**, observe-only, compared against current retrieval on REAL memories:
1. Pick a fixed query.
2. Run the re-ranker under 3 field states: **charged** (high |valence|+arousal), **task-calm**,
   **reflective** (high abstraction/self-pull).
3. Show the top-K for each + the current method's top-K.
4. **The proof:** does the SAME query under different states surface *meaningfully different* memories — and
   are the differences *sensible* (charged → emotionally-matching; reflective → abstract/wisdom; task →
   recent/concrete)? If yes, state-dependent recall is real and earns a (gated) read path.

## Phases / cautions
- **P0:** build the re-ranker + the comparison test (observe-only; no change to live retrieval).
- **P1 (gated on P0 showing meaningfully-better/different recall):** offer it as a retrieval *mode*, the
  field supplying weights. Tiers remain storage.
- **Cautions:** low-D + semantic-as-one-scalar (or Euclidean fails); the weights are *hypotheses* (tune,
  don't trust); it must beat/usefully-differ from current retrieval, not just re-describe it; observe before
  licensing. Third geometry — hold the same bar we held the field to.

## ★ DECOUPLED-JUDGE GATE RESULT (2026-07-05 — the gate this plan named; scripts/euclidean_grade.py)
**State-weighted recall does NOT earn its divergence.** The Emissary (llama3.1, a different family — the
decoupled truth-lane), judging BLIND (A/B flipped per row) over all 68 divergent shadow rows, rated the
state-weighted top-K MORE relevant to the moment in **33/68 (49%)** vs baseline cosine's **35/68 (51%)** —
a coin flip, tied-to-slightly-worse. The plan's core promise (state shapes recall toward MORE-relevant
memories) is **not supported by a decoupled judge on live data.**

**And the affect dimension is the confirmed drag** (the plan's central open question, answered): split by
`affect_w`, state-weighting did WORSE on charged states (HIGH affect_w, n=52: **46% state**) than calm ones
(LOW, n=16: **56% state**) — the predicted direction. The `affect_match` dimension, running on the
**+0.82-saturated felt-tags**, drags recall BELOW baseline exactly when it is weighted most. This is the
P0 conclusion ("the re-ranker is the INSTRUMENT, not the fix") now backed by a decoupled judge.
*Caveats: llama-8B judge; `equal`=0/68 (judge reluctance to tie → marginal calls forced to a side); LOW
affect_w n=16 is small — the direction matches the hypothesis, not a strong effect size.*

**DISPOSITION — moved off dead centre, not by shipping but by an honest measurement:** euclidean does NOT
earn a P1 license today; it is **confirmed BLOCKED on `emotion_rethink` P1** (honest, de-saturated
felt-tags), not on nothing and not a dead idea. Stays parked as cognitive_geometry **P5**. **The exact
re-test and prediction are now set:** re-run `euclidean_grade.py` after emotion_rethink P1; if
state-weighting then beats baseline — *especially on HIGH affect_w* — it earns P1; if it still ties, the
idea is genuinely retired. The oldest open plan now has a clean, dated verdict and a one-command retrial.

**UPDATE 2026-08-23 (plan-overlap audit):** the unblock condition above was satisfied over five
weeks ago — `emotion_rethink.md`'s own record shows `AFFECT_SOURCE_PROTOSELF` flipped live
**2026-07-07**. No retrial of `euclidean_grade.py` has been recorded since. This plan is not still
genuinely blocked; it's overdue for the one-command retrial its own disposition above already
specifies. Flagging rather than running it — re-running a grading script is a data-generating
action, not a doc fix.

## P0 RESULTS (2026-06-15 — built + run on 2500 real memories)
`core/euclidean_recall.py` (observe-only re-ranker) + `scripts/euclidean_recall_test.py` (3 states +
semantic baseline). Findings:
- **Mechanism PROVEN.** Same query → disjoint recall by state: charged↔reflective Jaccard **0.00**,
  task↔reflective 0.00, reflective↔baseline 0.07, task↔baseline 0.33. Feature means move as designed:
  affect_match charged **0.93** ≫ task 0.34 ≫ reflective 0.00; abstraction reflective **0.99** ≫ 0.33;
  recency task>reflective (charged high = felt-tag-recency artifact, fades as tags accumulate).
- **The origin-attractor is DIMENSION-INVARIANT.** Basin-share: baseline 0.38 → charged **1.00**, task 0.50,
  reflective 0.50 — NO state escapes; all increase it. His charged memories ARE identity talk; his distilled
  wisdom IS origin-struggle. The basin has colonised the affective + abstraction axes, not just semantic.
- **Escape ≠ weighting.** State-weighting can't move off the origin because there's no non-origin mass in
  ANY dimension yet (the 88%/5% store-skew through three lenses). The re-ranker is the INSTRUMENT, not the fix.
- **Validates observe-first on affective drift (item 3 of emotion_vec):** charged recall = origin-content, so
  affective drift today would deepen the origin, not escape it. Wait for non-origin felt-tags.
- **New metric:** `basin-share per state` — re-run periodically; it should FALL as grounding adds non-origin
  mass (the un-collapsing of the dimensions, made visible). P1 (gated) unchanged: license a read path only
  once a state both differs sensibly AND surfaces useful non-origin recall.

## Where it sits
The **memory half** of the modulation field: the field weights *memory retrieval* (this) the same way it
gates *bursts* (pulse manager) and biases *affect/lanes*. One state, shaping perception, action, and
recall. Complement to the hyperbolic identity/memory *hierarchy* (research-later) — different facet, different
geometry, both true. Ready to build fresh.
