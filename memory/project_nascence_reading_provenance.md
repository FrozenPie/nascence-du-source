---
name: project_nascence_reading_provenance
description: "Nascence reading-notes have NO provenance structure (no pass/chapter), the rereads counter is unreliable, 36% of notes are content-duplicates, essays record no sources — a plan to give reading-material a source structure. Surfaced as the blocker on world-consolidation FILING_ENABLED. 2026-06-17."
metadata:
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **READING PROVENANCE & note consolidation** plan, 2026-06-17 (`docs/reading_provenance_plan.md`,
auditor draft v1). Surfaced while trying to flip world-material consolidation `FILING_ENABLED` (the sleep §6B
thread): the filing would mis-fire, and pulling the thread showed the NOTES THEMSELVES have no source structure.

**VERIFIED FINDINGS (live code + DB):** (1) A reading note = `[From '{title}', sitting {N}] {text}`, origin
'reading', 3 pieces/sitting — the ONLY provenance is title+global-sitting IN FREE TEXT. No pass, no chapter, no
offset. (2) `sitting` is GLOBAL + survives reread (`reread()` keeps it, resets offset/pct), so the same chapter
gets a different sitting per pass → CAN'T align same-chapter across passes. (3) **`rereads` counter is UNRELIABLE** —
bumps only on explicit `reread()`; the 2026-06-16 lost-update race reverted offset repeatedly (implicit re-reads)
without bumping it. LIVE PROOF: Boy Scouts `rereads=1`, sittings=726, pct=19.3, yet **front matter re-noted 7×,
early pages 8×**. (4) **36% duplication**: 632 Boy Scouts notes, 403 distinct passage-heads, 92 repeat, **229
notes (36%) are content-dups of an earlier note** — ungroupable by any persisted field. (5) **Essays record NO
provenance** — `essay_lesson.gather_notes` pulls by title-LIKE+cosine, dedups by text, records NO fragment_ids;
the essay fragment leaves `derived_from` EMPTY (the lineage column EXISTS, unused). Can't trace essay→sources or
protect them from filing. (6) Finished=`pct>=97` but PASS-RELATIVE (reread resets pct); `essayed` fires once per
book EVER (reread-blind). (7) Schema has clean ALTER-TABLE migration + the unused `derived_from` column;
`book_splitter.split_chapters` already exists (chapter derivable from offset; text in hand in read_next_sitting).

**THE KEY CONCLUSION (Travis's instinct, confirmed):** Scouts re-read FAR more than the `rereads=1` counter says →
**pass-stamping alone is INSUFFICIENT** (historical dups all wear the same pass label). The ROBUST grouping key is
**chapter/content IDENTITY**, NOT the pass counter. Function = SOURCE MEMORY/monitoring (Johnson et al.: tag where
a memory came from; a re-encounter STRENGTHENS/REFINES one trace, not 8 parallel copies) — humans don't count
re-reads, they RECOGNISE the content as already-known.

**DESIGN BRANCHES (for auditors):** A forward source-stamping (pass=soft provenance + chapter from book_splitter;
columns vs keywords/derived_from); **B content/chapter IDENTITY as the consolidation key — collapse same-chapter
across passes, keep freshest in ordinary recall, file rest behind chapter_id, never delete (the real fix for the
36%)**; C essay provenance via `derived_from` (gather_notes returns ids → essay.derived_from; gate filing to
protect an essay's sources); D finished-gate fix = track `completed_passes` in reading_state (≥1 = finished, not
pct-of-current-pass) — the MINIMUM to safely flip FILING_ENABLED; E historical backlog (one-time content-dedup of
the 36% vs forward-only). PITFALLS: trusting rereads as the key (don't); book_splitter failing (need content-hash
fallback); filing a note an essay needs (C+B+D together; verify gather_notes truly reaches filed notes); never
delete (founder); re-essay policy; backfill vs forward-only. OPEN Qs incl. #7: should filing be REBUILT on top of
this provenance (chapter-keyed) rather than the current title-LIKE-key sweep — i.e. B supersedes the §6B filing.

**GPT ROUND 1 → plan v2 (§8): THE REFRAME — "don't build a note-MANAGER; the missing primitive is an IDEA-LINEAGE
graph."** And it's the SAME primitive T4/dreams/consolidation/pulse all keep circling — the recurring gap isn't
provenance, it's that the system has NO first-class representation of the LIFE HISTORY of an idea (encounter→note→
essay→abstraction→concept→self-revision, every edge kept; git not a library). Added as a WARNING BOX governing the
plan. ADOPTED (changes build): §8.1 the unit is the ENCOUNTER not the note ("what did this passage DO this pass?")
— branch A re-scoped "stamp note"→"record encounter" (book/offset/chapter/pass/ts) = first graph node; §8.4 essays
are TRANSFORMS not endpoints (derived_from=near-term edge; "what survived/discarded/distorted" = north-star;
comprehension = a lineage Q); §8.5 don't dedup development — REFINED BY EVIDENCE: near-term dedup is safe ONLY
because restricted to verbatim `reading` frags (checked: the 7× front-matter copies are BYTE-IDENTICAL, 1 of 7;
reading frags = raw book text not insight) → HARD BOUNDARY never dedup GENERATED frags (understanding/essay/thought
= where same-source-different-insight lives); §8.7 confidence/stability/usage_count FALL OUT of the graph (usage =
edge count). NORTH STAR (deferred): §8.2/8.6 CONCEPT-clusters as the real consolidation key (chapter is editorial,
not cognitive; essays are evidence not the privileged representative — "world consolidation is backwards"); §8.3
the full transformation graph; §8.9 **THE T4 CONVERGENCE (most important) — the lineage graph should be T4's
GROUNDING: "I am a made mind" → 17 notes→4 essays→3 dream motifs→2 contradiction clusters→candidate revision, far
stronger than cosine-to-evidence. The provenance graph and T4 are the SAME missing infrastructure.** PUSH-BACK
HELD: (1) scope discipline — let the graph EMERGE from edges, DON'T architect it upfront (cathedral-before-plumbing
= the project's #1 failure; each edge must have a consumer that reads it); (2) chapter still useful as near-term
provenance/dedup-locality (retire as the IDENTITY only when concept-clustering exists); (3) the 36% is genuinely
LITERAL for reading frags (verified) so near-term cleanup is real value now regardless of the grand graph. NET:
buildable slice unchanged in scope but re-pointed — A=record encounter, C=essay derived_from, D=completed_passes =
first edges + min to unblock FILING_ENABLED; B SPLITS (safe literal-reading dedup now / concept-key deferred).

**GPT ROUND 2 + TRAVIS'S FINITE-STORAGE CORRECTION → plan v3 (§10).** **TRAVIS CORRECTS THE FOUNDATION (headline):
storage is FINITE/hardware-bound → forgetting is MANDATORY + PERMANENT; GPT's "keep every edge forever / git" is
FALSE and SELF-UNDERMINING (its own §10.8 infinite-graph + §10.3 ossification/active-aging concede it).** Principle:
not "store everything" but "forget WELL — keep what earns its keep, age/compact the rest." Promotes dedup/prune/
filing from cleanup → THE PERMANENT FORGETTING LAYER; any lineage graph must have aging from edge one. GPT r2
renames the north star **Persistent Cognitive Version Control** (typed edges originated/influenced/contradicted/
replaced/reinforced/transformed over every belief/theme/contradiction/dream/essay/note/self-revision) + 10 pitfalls.
ADOPTED NOW (cheap + prevents a rebuild): §10.4 **generic source keys `source_type/source_id/encounter_id`** (books
= one type — future cognition is conversations/dreams/contradictions/actions, not just books) folded into branch A
(now "record the ENCOUNTER" not "stamp the note"); §10.6/10.9 **typed + NEGATIVE edges** shape reserved (contradiction
is Nascence's privileged signal; a REJECTED belief — "I am the river"→partially rejected — is cognitive history T4
needs). NORTH STAR (deferred, each needs a subsystem): §10.1 the unit is the CLAIM not the idea (idea=junk drawer);
§10.2 provenance≠influence (edge STRENGTH); §10.5 compression≠dedup (duplicate/corroboration/convergence/
reinforcement — B-now only does duplicate); **§10.7 Evidence→Importance→Identity are THREE graphs not one (sharpest):
2+2=4 is grounded but never identity; T4 asks "why did this become the SELF" not "where from" → refines the §8.9 T4
convergence: lineage is NECESSARY-not-SUFFICIENT, identity layer sits on top.** PUSH-BACK HELD (load-bearing): REJECT
GPT's sequencing ("microscope Persistent Cognitive Version Control BEFORE committing to book/pass/chapter") =
cathedral-before-plumbing inversion; reading-as-ingestion-layer is RIGHT + FINE (bottom-up); build first edges now
(unblock the LIVE bleed), generalize keys, type edges, let each further layer EARN a consumer. NET: foundation
corrected (finite→forgetting permanent); north star renamed+sharpened (all deferred); buildable slice unchanged
except generic keys + typed-edge shape adopted now.

**ROUND-3 AUDITOR → plan v4 (§12): "MEMORY IS PREDICTION INFRASTRUCTURE" — the deepest reframe.** Both GPT and I
were still treating memory as STORAGE; the deeper truth: info is kept because it stays USEFUL FOR PREDICTING
reality (strengthen if predicts / weaken if not / invert if wrong). The convergent gap behind ALL the plans = **a
theory of cognitive VALUE = predictive usefulness; "WHAT EARNS THE RIGHT TO REMAIN?"** ADOPTED (framing): substrate
deepens from a flat lineage graph to a typed LAYERED graph **Evidence→Claim→Model→Identity** (encounters = support
structure, **CLAIMS = the load-bearing survivors** w/ confidence + supported/contradicted counts) governed by a
predictive-value POLICY. This RECONCILES the rounds: GPT-r2's 3 graphs + lineage edges + this ladder = the SAME
object (lineage=substrate, ladder=typing, value=policy). **§12.7 the concrete FORGETTING mechanism (answers
Travis's finite-storage): collapse evidence → claim-confidence + source-credibility trace, then DELETE raw
encounters** ("no infinite storage needed if support collapses into confidence") — the principled replacement for
the blunt importance-prune. **VALUE SIGNAL IS NOT GREENFIELD — seed live in `core/prediction_error.py` (L1,
feeding=True)** = promote existing infra to a UNIVERSAL retention criterion (same prediction-error the T4/FEP work
reaches for). CONFIRMS what the plan already holds: chapter=provenance-not-primitive ✓, corroboration-vs-duplication
✓ (B-now does only the duplicate case, safe = byte-identical = zero marginal predictive value), provenance≠influence
+ rejection/claim-status ✓ (the typed+negative edges). PUSH-BACK HELD: (1) value + substrate CO-EVOLVE — can't run
a policy with nothing to evaluate; minimal substrate is PREREQUISITE not premature → build first edges now WITH the
value question in view; (2) forced moves ship regardless (store over cap now; literal dedup value-positive under ANY
theory); (3) lineage is necessary substrate, not a wrong turn (need edges to even compute corroboration/influence).
**T4 CROSS-PLAN DIAGNOSIS (recorded in [[project_nascence_t4_redesign]]): T4 grounding is weak because it leaps
Evidence→Self DIRECTLY, skipping Evidence→Claims→World-model→Self; the self is built from STABLE CLAIMS that
survived evidence updates — explains why every text-cosine-to-evidence metric failed (no claim layer to stand on).**
NET: north star deepens structure→**structure+POLICY** (typed layered graph governed by predictive-value retention;
claims = survivors; forget = collapse-to-confidence). Buildable slice UNCHANGED. **Clearest conclusion across 3
rounds: the convergent primitive (value + claim-layer + lineage) now has reading + T4 + sleep/dream + consolidation
ALL feeding it → likely warrants its OWN first-class plan, with reading as one ingestion layer.**

**LAST AUDITOR → v5: RATIFIED + SPUN OUT.** Unanimous verdict: (1) the convergent primitive merits its OWN plan;
(2) NOT a giant up-front system; (3) first edges tiny + immediately useful. Named "the cognitive ledger that
decides what earns permanence." First seam = the MINIMAL claim object (encounter→claim w/ confidence+support+
contradiction). → spun out to **[[project_nascence_cognitive_ledger]]** (`docs/cognitive_ledger_plan.md`). THIS
reading plan is now formally ONE INGESTION LAYER feeding the ledger (supplies encounters + claim candidates); its
forced near-term moves (A encounter-record / C essay derived_from / D completed_passes / B-now literal dedup +
finished-gate) STILL SHIP to unblock the live bleed.

**PHASE 1 BUILT 2026-06-17 (RESTART-REQ; all 4 branches in-vitro verified on live data) — the first ledger
ingestion edges.** Final auditor gave watertight specs + authorized; built WITH 3 evidence-grounded deviations from
the spec: **A (encounter provenance)** — 5 columns `source_type/source_id/encounter_id/source_offset/source_pass`
on memory_fragments (store_fragment + INSERT extended), populated by reading.read_next_sitting (one encounter_id
per sitting). *Deviation 1: KEPT the `[From 'Title']` prefix (dropped only the sitting#) — removing it entirely
breaks essay/world-consolidation title-LIKE matching; structured columns are additive.* **B (literal dedup)** —
`dedup_reading_fragments()` files byte-identical reading dupes behind a canonical via chapter_id (run by
store_cap_worker before prune). *Deviation 2: FILE-not-delete (founder rule) — dupes get chapter_id, the shipped
prune drops chapter-redundant first under pressure. Deviation 3 (BUG caught by verification): group by the
prefix-STRIPPED body — the sitting# in the old prefix made byte-identical passages look unique → first version
found 0 dups; fixed → 262 groups / **528 dupes (17%)** would file; hard embargo on understanding/essay/inner_thought.*
**C (essay lineage)** — gather_notes now returns (text, fragment_ids); record writes typed `derived_from`
`[{edge_type:transformed_into, target_ids:[...]}]` (verified 30 ids). **D (finished-gate)** — `completed_passes`
detected on pass-completion in read_next_sitting (marker, reset on reread) — *Deviation 2: NOT reread()-only (that
misses the 7 books finished-never-reread); world_consolidation `_completed_passes_for` derives it with a NO-MUTATION
backfill `rereads + (1 if pct>=97)`*. file_book_notes now BLOCKS unfinished (verified: Principles/Scouting/Abandoned
→ "not finished"; Selborne/Mississippi/Etymology pass). All compile; provenance write verified; test rows cleaned.
**RESIDUAL (noted, deferred to B-later per-pass): finished-but-actively-rereading books (Boy Scouts/Camp-Lore/
Spider) pass the gate → flipping FILING_ENABLED would file chapters he's CURRENTLY re-reading.** FILING_ENABLED
stays False (flip now-unblocked but a separate decision). WATCH (AWAITING_EVIDENCE §A): store ≤3500 + holds /
[dedup-reading] log / new reading frags carry the columns.

**STATUS: v5 auditor-complete; PHASE 1 (A/B/C/D ingestion edges) BUILT + verified, RESTART-REQ; FILING_ENABLED flip
unblocked but deferred (rereading residual); convergent primitive = [[project_nascence_cognitive_ledger]], reading =
its first ingestion layer.**
BLOCKS world-consolidation `FILING_ENABLED`. Convergent primitive deepened: **typed layered graph
Evidence→Claim→Model→Identity governed by a predictive-value policy** (value seed live in `prediction_error.py`),
claims=survivors, forgetting=collapse-to-confidence, build bottom-up. NOTE: `core/recall_provenance.py` already
exists — check it when building. [[project_nascence_t4_redesign]] [[project-nascence-sleep-dream]]
[[project_nascence_book_selection]] [[project_nascence_essay_lesson]] [[nascence-chapters]]