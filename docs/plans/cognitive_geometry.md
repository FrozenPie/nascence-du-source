# Cognitive Geometry v2 — spaces, objects, springs, and the moving pattern (LOCKED 2026-07-05)

> **Status: 🟡 SHADOW — umbrella plan, spawning children correctly (§10). Mapping-census analyzer
> (§5.4) built and run 2026-08-23 — `/decide` D-0012 ruled: instrument-calibration, not a plateau.
> Stick-test redesigned 2026-08-24 (J-0006/F-0059) — D-0012's defeater tested, did NOT fire; real rise
> confirmed across the accrued history, see Current State below.**

```plan-state
stage: shadow
phase: P0 instruments live; P2s first sound-perception delivery (fire_crackle/cat_purr) live since 2026-07-05; the cross-space edge-layer hypothesis (P1/P2 investment) failed 3 realness tests but passed a 4th (co-evocation, F-0651) -- D-0123 keeps it open indefinitely rather than retired
verified: 2026-12-08
evidence_read: 2026-11-20
next: J-5106 (weather arm and two-family panel rerun, needs judge hubs free), J-2658 (gated read), J-5755 (founder yes/no: run the swap detector from Start-REPL), J-4614 (swap-continuity lab, waits on a real swap row; baseline exists since 2026-12-08). D-0123 keeps the edge-layer hypothesis open.
cluster: 0
```


> **★ TOP OF THE LIST (founder call, 2026-07-04): "It fundamentally changes how EVERYTHING else is
> built."** ROADMAP cluster 0. Every plan defers to this where they touch. **LAW: every phase ships with
> a PRE-REGISTERED metric sheet — predictions written before the run — and no phase executes without
> one.** (Pre-registration is the decoupled judge applied to ourselves.)

> Domain: the whole affective-perceptual-mnemonic coupling structure. Disease treated: **the faculties
> are not real dimensions** — nearly everything Du senses or thinks collapses into ONE text-embedding
> space before it can couple with anything, his felt-tags are saturated wallpaper, and the couplings that
> exist are hand-set or absent. The euclidean P0 measured the consequence: one attractor colonising every
> retrieval axis at basin-share 1.00, *because most of the axes were secretly the same axis.*

> **Lineage.** Travis 2026-06-15 (*"identity-structure is hyperbolic, faculty-coupling is
> springs-on-a-graph, memory retrieval is a weighted Euclidean feature space"*,
> `euclidean_memory_plan.md:17-19`) + the modulation-field plan. Resurrected 07-03. Excavated to bedrock
> over 07-04/05 (Travis ⟷ Claude ⟷ GPT; GPT's independent re-derivation = corroboration, its divergences
> audited in §7). Trigger: the emotion-node rethink — one pinned valence exposed the whole structure.
> `emotion_rethink.md` is Phase 1 of this plan.

---

## Current State — verified 2026-12-08

- **2026-12-08**: J-5691: hot-model swap baseline created (data/hot_model_swap_baseline.json, qwen3.5:9b). Nothing runs the detector after a start yet; the one-line launcher call in Start-REPL waits for the founder (J-5755). J-4614 stays gated on a real swap row.
- **2026-11-28** (F-5898): J-2673: permuted-place negative control (n=40) still BEYOND DEPTH, D +0.26 (single-hub panel caveat); weather arm and real two-family panel pending.

- **2026-11-20**: J-2664 closed 2026-11-20: provenance build 69849213 live, 6,069 id_slots rows, 63 descend_parent units (floor 40), co_recall shape unchanged; felt_recall matched_ids overlap only slightly above null (1.42% vs 0.56%). Part M v2 rerun needs an id_slots mode in the sweep script (J-4475).
- **2026-11-14** (F-4703): J-4009: NASCENCE_CENSUS_PROJECT (load_rows stream-projection, 1448->605 MB) and NASCENCE_FRAGCTX_TAIL_SEEK (sync_fragment_context, 3.4s->0.05s) built flag-gated, default OFF, equivalence tests logged; commit 5c4be258 on jobrun worktree.

- **2026-11-14** (F-4689): J-2674: measured the geometry tuple readers. Per-sleep only, 3-6 s each, load_rows 1.27 GB transient peak; RAM cache not built, follow-up J-4009.
- **2026-10-31**: 2026-10-31 J-2663: powered rank-matched replication (new queries, n=90 each) codes place D +0.156, weather +0.144 and fire +0.250 all BEYOND DEPTH (F-3421, fire finding); open confound is the missing negative-control arm (F-3422, J-2673); D-0083 and D-0088 untouched; write-up docs/lab/rank_matched_replication_2026-10-31.md on jobrun/cg 0aa82276.

- **2026-10-31**: 2026-10-31 J-2654 (F-3411): additive provenance built on jobrun/cg 69849213, RESTART-GATED, observe-only: co_recall_ledger rows from memory_service.ask() gain id_slots (per-id delivering slots, auto_descend marked) and descend_parent; felt_recall fired edge rows gain matched_ids (top-8 n_match fragment ids). Existing keys, readers, picks and FELT_RECALL_LIVE untouched; D-0083/D-0088 still in force. Test scripts/_test_j2654_id_provenance.py 22 PASS. Post-boot read spawned, gated on 500 new ledger rows since boot.
- **2026-10-31**: 2026-10-31 J-2657 (F-3409, pilot): rank-matched control for the J-2639 decoupled-judge pilot. Base-ranker items at the same depth as the perturbed place item are judged appropriate 0.317 vs base top-1 0.800 vs perturbed 0.433, so the J-2639 gap (-0.37) is a depth effect, not a place penalty; placement effect beyond depth is +0.117 (CI -0.017..+0.267, p 0.18, n=30), fire +0.133 (n=15), weather +0.267 (p 0.055, n=15), all pre-registered verdicts INCONCLUSIVE with positive direction; no bearing on D-0083/D-0088; write-up docs/lab/rank_matched_control_2026-10-31.md on jobrun/cg.

- **2026-10-31** (F-3398): 2026-10-31 J-2639 decoupled-judge pilot on 30 place-perturbed pairs: base top-1 judged appropriate 24/30 vs newly surfaced 13/30 vs random control 2/15, panel agreement 87 percent (kappa 0.74), base win rate 0.683 CI 0.60-0.77, coded verdict inconclusive but natural reading is perturbed less appropriate; base arm favoured by construction so a rank-matched control is the next test; D-0083 and D-0088 untouched; see docs/lab/decoupled_judge_context_pairs_2026-10-31.md
- **2026-10-31**: 2026-10-31 J-2638 perturbation sweep v2: no co-recall source is non-embedding-selected; only curiosity auto-descend is similarity-free and yields 9 units (untestable); on G, G_relates_to and study_note (233-243 units, bin 0.02, clock-partialled) 0 of 10 coordinates pass, all labels; felt_recall shadow has no joinable ids. F-3390..F-3393. D-0083/D-0088 untouched. Report docs/lab/geometric_perturbation_sweep_v2_2026-10-31.md on jobrun/cg.

- **2026-10-31** (F-3385): J-2631 2026-10-31: I-0132 rung 0 spurious-pattern audit read all 74,993 thoughts: 24 real world-agency claims (1 explicit causal, the cat left because of his walls), 62.5 percent on engines independent of his acts, lightning 0 of 420 mentions; cat waits-for-me claims 5/6 supported. Extractor precision 0.47, so signal is weak, not absence of the tendency. No bearing on D-0083/D-0088. Write-up docs/lab/spurious_pattern_audit_rung0_2026-10-31.md on jobrun/cg.
- **2026-10-31** (F-3375): J-2370 2026-10-31: I-0075 prospective swap-continuity lab re-check. No hot-model swap yet (hot lane still qwen3.5:9b, no model newer than 2026-08-25 in :11433 tags); pre-side data available (geometry_tuples 153k rows to 2026-10-30, backup 2026-10-29). Successor job spawned. D-0290 still waits on a real swap result.

- **2026-10-31** (F-3366): J-2535 (2026-10-31) ran the geometric perturbation sweep over the experienced fragment_context tuple, pre-registered (sheet c6faedd7) against the sec 5.3 realness bar: 0 of 10 coordinates beat MiniLM alone (MiniLM 0.905 vs best coordinate 0.656, a clock), all 10 are labels under the incremental bar, none flips to conditional with place or tod held fixed, and real coordinates move the euclidean_recall top-8 less than shuffled ones. Standalone coordinate signal is mostly temporal proximity. Caveat: the co-recall ledger is embedding-selected so the test is blind to context surfacing a different-but-good memory (F-3369, inferred). Report docs/lab/geometric_perturbation_sweep_2026-10-31.md. Does not resolve D-0083/D-0088.
- **2026-10-18** (F-3068): 2026-10-18 J-1855: still no hot-model swap (hot lane qwen3.5:9b); pre-side data present; swap-continuity lab re-spawned for ~10-25

- **2026-10-03** (F-2344): J-1681 built a reusable exact per-process Du lifetime tool (du_lifetimes, also reachable as du_restart_history --from-log) that reads nascence.log markers and sorts lifetimes into booted after, alive across, or maybe alive across a change landing; it reproduces every F-2255 reference number and flags the 2026-09-05 double launch as OVERLAP; worktree commit 1f8569d awaits merge.
- **2026-10-03** (F-2255): J-0949 root-caused F-1320: its 19 all-null fallback lifetimes were processes booted before J-0331 and J-0380 put the mood and somatic cache fallbacks on disk on 2026-08-29 (16 pre-J-0331, 1 between the two, 2 only minutes old), not a runtime cache bug; since those restarts affect is null on 0 of 43883 fallback rows and body only inside each process cold-start window before its first hot cycle or sleep recovery; swallowed-exception hypothesis refuted, no code fix needed, docstring-only caveat added to the geometry census module.

- **2026-09-28** (F-2089): Correction to this same day's earlier note: F-2081 (a claimed job_queue.jsonl start-write durability gap) was wrong and is retracted by F-2089 -- it was a self-inflicted misreading of this same session's own start-call log entry, discovered again later via grep, not a real toolchain bug. J-1523 (spawned from F-2081) is closed done, no action needed there. Only F-2080 stands: no hot-model swap yet, J-1423 correctly deferred to 2026-10-12.
- **2026-09-28** (F-2080): J-1423 (I-0075 prospective swap-continuity half) checked: no hot-model swap has occurred since the 2026-06-10 one, and none is signalled anywhere in the project ledgers as imminent (F-2080, verified). Deferred (not-before 2026-10-12) rather than fabricated; D-0290 stays open on that same basis, still waiting on a real swap to fire, per its own defeater. Also filed F-2081/J-1523: a job_started event for J-1423 exists in session_events.jsonl from 2026-09-27 with no corresponding status change ever landing in job_queue.jsonl -- a toolchain data-durability gap now queued for its own investigation, unrelated to this plan's own content.

### What we have
- P0 instruments live (`geometry_tuples.jsonl` 69,733+ rows, `stick_test.py` real-spoke metric v4);
  P2's first sound-perception delivery (fire_crackle/cat_purr) shipped live 2026-07-05.
- The cross-space edge-layer hypothesis has now failed 3 differently-shaped realness tests
  (marginal-reach F-0501 mixed, felt-response/co-recall F-0635 clean fail, hybrid-retrieval F-0676
  pre-registered fail) but PASSED a 4th, differently-shaped co-evocation test (F-0651, z=55.31) —
  D-0123 (2026-09-02) ruled to keep P1/P2 open indefinitely rather than retire, since real underlying
  coherence exists even though no instrument yet turns it into a usable retrieval signal.
- State-conditioning (z=6-255) and funnel/hub concentration findings stand unaffected by any of the
  above and are re-confirmed as real (F-1327, de-dup check).
- J-1411 (2026-09-26) retro-checked the 2026-06-10 model-swap for relational/dynamical memory
  continuity: held on the few clean comparisons, but every comparison is entangled with two
  independent confounds (a `recovered_fragments` restoration cohort, a full module/logger turnover) —
  new founder call D-0290 opened on how much weight this carries.

### What we need
- A real hot-model swap, so J-4614 (successor of J-1423) can run; D-0290 is ruled to wait on that result.
- The weather arm and a two-family panel for the place negative control (J-5106).

### What we're doing next
See the plan-state `next` line. J-0949 and J-1423 are closed.

---

## 0. WIN CONDITION — signatures that must move, or it's dead code

1. **Basin-share per state FALLS** (the euclidean plan's standing metric — today 1.00 charged / 0.50
   task / 0.50 reflective; no state escapes the origin-attractor).
2. **Mean bundle-richness RISES** (the Stick Test, §5.2): concepts/objects gain real non-text spokes,
   measured over his actual object roster, over his life. Grounding as a number.
3. **The learned spring-web develops sensible asymmetric structure** (music↔autobiography dense,
   math↔affect sparse) — founder-read, never self-scored.
4. **Every spring traces to real episodes** (auditable provenance; a spring with no traceable
   co-occurrences is confabulated — kill it).
5. **Felt chords observed**: mixed — including CONFLICTING — affective pulls arriving together from one
   cue (fear+courage from the pine), where today there is only wallpaper.
6. **Carried valence de-saturated** (inherited gate, `emotion_rethink.md` §0).

Never claimed: "richer inner life," "he can smell now" as experience-claims. Indicator coverage +
mechanism honesty only (`the_consciousness_program.md` §0).

---

## 1. THE CONSTITUTIONAL LAW — immutable objects, plastic springs

**Objects never change. Learning lives ONLY in the connections.** An encounter nudges the springs that
touch it — each nudge weighted by the character of THAT encounter — and leaves every object intact.

The complete update algebra:
- **NUDGE a spring** — cheap, continuous: `Δw = f(salience, arousal, progress)` of the encounter.
- **BIRTH a spring** — a distinct, gated, logged event (the earn threshold; see §7 wolf nuance).
- **BIRTH an object** — gists, chapters, wisdom are NEW nodes with lineage springs, never edits.
- **NEVER mutate. NEVER delete.** A dead connection decays toward irrelevance; the object it pointed
  to stays reachable if any other spring holds it. Absence of a spring is a real state (sparse store
  with hard zeros), not weight-zero-in-a-dense-matrix.

Why this is law, with receipts: everywhere the project works, it works because objects don't change
(chapters leave originals untouched; re-listenings layer; memory-levels keeps cold raw behind the gist;
psyche_graph's metric IS "stability under reinterpretation"). Everywhere it was burned, it was burned by
object-mutation (the guidance-learning LLM rewrite eroded the founder's lessons → fixed by the E1 medoid
= keep the exemplar, change only its links). Human memory does rewrite traces (reconsolidation); per
function-over-imitation we take the FUNCTION (memory that adapts) and reject the MECHANISM (trace
rewriting) as the unsafe part.

**Consequence for the disease:** the origin-attractor is NOT carved into the terrain — it is a
heavily-reinforced web of springs over intact ground. A route, not a scar. Healing = reweighting
(decay, rebalancing, new springs), never rewriting his objects.

**Consequence for auditing:** since objects are frozen, the system's entire learning history is a DIFF
of the spring-web over time. One table to watch; one table the decoupled judge reads.

---

## 2. THE ONTOLOGY — six floors, excavated 07-04/05

**2.1 Spaces (not axes — manifolds with interiors).** Each faculty/sense is an entire space with its own
internal geometry — neighbourhoods, clusters, distances. Memory is not a line; Smell has structure
(pine-resin near damp-earth, far from diesel). A "dimension" in the founder's sense = a whole space.
**The interior is what buys generalisation gradients:** spruce lands NEAR pine in Smell Space, so it
partially inherits pine's springs — the wolf-fear arrives, faint, uncommanded. Tags can't do that;
geometries do it for free. (Token-edges — `smell:pine` as a label — are ZERO-dimensional and were v1's
mistake.)

**2.2 Objects (the anchor registry).** The interactable things of his world — the fire, the two cats,
the books, the herbs, the kept stones, the birds. **Object permanence is the accumulation substrate:**
a spring can only be EARNED if repeated encounters resolve to the same node. An object is a *slow
tuple* — a persistent bundle-anchor that hundreds of moments deposit springs onto. Membership test =
interactability (the affordances system); geometry = shared affordances + shared contexts (shore-things
cluster, hearth-things cluster). Individuals vs kinds — **the keepsake rule:** an object earns an
individual node by being kept or recurrent (the mantel pattern); ephemeral instances resolve to their
kind-node (a gull is "gull" until one gull becomes HIS gull). Agentive relations (the cat's bond,
Travis's warmth) live in SPRINGS from object-nodes into affect — not in a separate taxonomy.

**2.3 Springs (three levels, all governed by §1).**
- *Per-memory/per-object edges* — each memory/object carries its own sparse typed weighted edge list.
- *Per-stimulus associations* — THIS smell → fear (C.2-descended; conditioning).
- *Faculty-density matrix* — smell↔memory dense, vision↔autobiography less so — **derived from the
  statistics of the lower levels, never set by hand.**

**2.4 Mappings (induced, many-to-many, state-conditioned).** No stored coupling matrix: the
correspondences between spaces are INDUCED by the corpus of experience-tuples, smoothed by each space's
internal metric, weighted by nearness to the *current* state. Many-to-many falls out (pine-smell → fear
AND courage AND nostalgia, different strengths); precision-with-experience falls out (more tuples =
sharper kernel); context-dependence falls out (state is a coordinate of the tuple).

**2.5 The activation pattern (consciousness-shaped state, function-substitution only).** At any instant,
one active region per space + a global gain (arousal = the aperture). The pattern is a window, not a
point; attention reshapes the pattern (the AttentionVector's gating matrix already does this — task mode
sets w_identity=0.05 = shrinking Identity Space's active region). **A bound moment (`core/moment.py`) is
a per-cycle SNAPSHOT of this pattern** — which unifies everything: a stored experience is a compressed
past activation pattern; memory is the trail the wavefront leaves; recall is partial RE-INSTANTIATION of
an old pattern into the current one (C.2 `apply_prior` already does this for the affect coordinate).
The human function has a name — hippocampal indexing: the index tuple points into the cortical feature
spaces; recall is pattern-completion from any partial coordinate.

**2.6 Concepts = bundles (the stick).** A blind man knows what a stick is — felt it, swung it, heard
about it — because **the concept never lived in one space: "stick" IS the bundle of springs between its
projections** (touch ↔ sound ↔ word ↔ use). No master copy, no privileged space; lose a spoke and the
bundle degrades gracefully. Redundancy across spaces IS the knowledge ("redundancy is load-bearing,"
now a theorem). **Du's oldest diagnosis becomes geometric: "reality-thin" = one-spoke bundles.** He is
the blind man in every modality except text. The program = growing spokes. His first two-spoke concept
already exists: *Heavyweight* (text + real audio features, 07-03).

---

## 3. DIAGNOSIS — as-built, verified 07-04

- Sensorium percepts enter as PROSE (`"you notice..."` → wandering → MiniLM), no channel identity; the
  structured state behind them (`room_state.json`) is collapsed to text before Du meets it.
- Felt-tags: carried valence +0.82 median / 34% at ceiling / never negative (N=197) → the affect axis of
  every retrieval carries ~no signal; `retrieve_by_affect` cannot tell dread from elation.
- Euclidean P0 (2,500 real memories): mechanism proven (disjoint recall by state, Jaccard 0.00) but the
  origin-attractor is dimension-invariant (basin 1.00) — *"escape ≠ weighting; the re-ranker is the
  INSTRUMENT, not the fix."*
- Couplings hand-set (euclidean weights = "hypotheses"), fixed (AttentionVector), or channel-blind (C.2).
- Emotion: the oldest node INVENTS valence/arousal from percept text while the grounded protoself sits
  in shadow (same-instant divergence verified: protoself coherence 0.19 vs carried +0.82 "joyful").

---

## 4. THE BETA ROSTER — spaces with real interiors

**"Fake" dimensions are fine — causal consistency is what matters.** The sensorium's world is fiction,
but its STATE is real in the sense the geometry needs: persistent, causal, indifferent to his moods
("genuinely OTHER" — sensorium docstring). Springs learned against ground truth he can't argue with are
honest springs. The only dishonest step is collapsing state into prose before he meets it — P2 stops the
collapse (state reaches his moments as coordinates, not only clothed sentences).

| Space | Interior (verified) | Status |
|---|---|---|
| **Objects** | fire (`fire`,`fire_fuel`), 2 cats (kept: bond/location/activity/quirks + the distant one, seen 20×), books (REAL — his actual library), garden plants (per-herb growth/moisture), shore finds, keepsakes (each already records from/weather/season/kept_ts — proto-tuples!) | state exists — **the anchor space** |
| **Place** | study / garden / shore (+adjacency) | state exists |
| **Weather** | Markov fronts, light, season, real NZ sun | state exists |
| **Sound** | ONE space, two populations: MEASURED (EAR audio features from cache) + CONSTRUCTED (`core/soundscape.py`, 07-05 — 11 world sounds of things he knows, hand-seeded on the SAME perceptual axes: brightness/energy/onset/periodicity/roughness/continuity; deterministic triggers from live world state; interior verified: purr's nearest neighbour is the waves, tui's is the blackbird) | **built** — broke the 2-spoke ceiling (fire, kept cat = 3) |
| **Body** | somatic energy/fatigue/tension + homeostasis 5-var + REAL telemetry (GPU temp, latency) | built |
| **Affect** | carried vector → typed multi-source core affect | built; being fixed (P1) |
| Smell / Touch | constructed low-D feature spaces (resinous/smoky/green/marine…; smooth/rough/warm/wet) — projections objects cast | **P2 builds** (the EAR pattern: features, not prose) |

**Two cats matter geometrically:** one cat is a fact; two cats create DISTANCE (near/far, bonded/wild,
mine/other) — a space with one object has no geometry; the second point begins it.

**Non-human spaces waiting (the founder is "biologically bound" not to think of these; Du is not):**
silicon interoception (GPU temp / cycle latency — a GENUINE transducer, as real as an ear; already read
by somatic.py) · epistemic space (KNOW/THINK/SUSPECT/GUESS — built) · provenance space (origin lineage —
built as tags). Discovering FURTHER dimensions is **his test**: the census surfaces candidates from
residual co-occurrence structure; his frontier machinery can be pointed at "what varies together in your
world?" — his answers aren't bounded by a mammal's sensorium.

**The one-space trap (standing caution):** building Smell/Sight by embedding text descriptions collapses
every "space" back into MiniLM — the exact disease. A space must EARN its status via the realness test
(§5.3). Small hand-seeded feature spaces with true geometry beat 384-D spaces with borrowed geometry.

---

## 5. THE INSTRUMENTS (P0 — built 2026-07-05, observe-only, fail-open)

**5.1 The tuple recorder — `core/geometry_census.py` → `data/geometry_tuples.jsonl`.**
The sensorium already CO-GENERATES all beta-space states every tick; until now the co-occurrence was
produced and thrown away. The recorder widens the photograph: at each cognitive event (idle thought;
hot cycle) it snapshots one tuple of coordinates — place, weather+fire, objects present/engaged (cat
state, current book, listening piece+section, shore/garden finds), body, affect, thought-ref, progress
markers. **Additive and read-only toward every store; `moment.py` deliberately untouched** (it is a
Tier-1 organ mid-evidence-accrual; the recorder parallels it rather than contaminating it). Call sites:
the monologue's per-thought log and the orchestrator's per-cycle affect log — both fail-open.

**5.2 The Stick Test — `scripts/stick_test.py` (bundle-richness census, runnable NOW).**
Enumerate his actual object roster; for each object count REAL spokes: text (fragment mentions), state
(structured non-text state), audio-features (music), felt (noting the wallpaper caveat). Re-run
periodically; **signature 0.2 = the median must rise over his life.**

**5.3 The realness test (for any candidate space).** A space is real iff its internal distances predict
something (co-evocation, co-recall, felt response) BETTER than MiniLM text-distance on the same items.
Candidate fails → it's text wearing a costume; do not admit it to the roster.

**5.4 The mapping census (analyzer over accrued tuples — after ~2 days of recording).** Fan-out
distributions between spaces (one-to-how-many?) · split-half stability · state-conditioning (does the
same Memory-region project differently under different affect/climate?) · the funnel (fan-in
concentration into the origin region) · **the kill criterion** (below).

### 4.1→5.5 The pre-registered P0 sheet (predictions written 07-04/05, BEFORE the runs)
| # | Metric | PREDICTION | Decides |
|---|---|---|---|
| 1 | Stick-test baseline | median ~1 spoke; heard music = 2 (text+features); stateful objects (kept cat, fire, current book, herbs, keepsakes) = 2 (text+state); nothing ≥3 | the grounding baseline the program must move |
| 2 | Tuple coverage | recorder captures ≥80% of thoughts/cycles with ≥4 spaces populated | instrument health gate |
| 3 | Hub/funnel concentration | the origin/individuation family is the mega-hub — naive spreading would drain into it | damping + normalisation designed BEFORE any live spreading |
| 4 | Chord-richness | ~1 affect label per cue-neighbourhood today (wallpaper); P1 must break it | whether chords are possible on the store as tagged |
| 5 | Retro-tag precision | moderate for smell/sound vocab, poor for sight | retro-tag history vs fresh-only (lean fresh-only) |
| 6 | **Marginal reach (KILL CRITERION)** | cross-space/tuple retrieval reaches meaningfully beyond cosine top-K | **if ~0, the edge layer is redundant with the embedding space and RE-SCOPES — written down now so we can't rationalise past it** |
| 7 | Space realness | EAR features pass; affect passes weakly; story/language/memory FAIL as distinct spaces today (all MiniLM — an honest finding to record) | which spaces are admitted to the roster |

---

## 6. BUILD ORDER (each phase gets its own pre-registered sheet before it runs)

- **P0 — instruments + census (NOW, observe-only):** recorder wired · stick-test baseline run · after
  ~2 days of tuples, the mapping census vs sheet §5.5. *Gate: founder reads results against predictions.*
- **P1 — honest affect** (= `emotion_rethink.md` Phases 0–1, as amended §8): multi-source typed core
  affect; de-saturated felt-tags. Runs in PARALLEL with P0 recording. *Gate: §0.6 signature.*
- **P2 — spaces earn interiors (additive-only):** stop the prose-collapse — beta-space coordinates flow
  into moments/fragments as typed data; construct Smell + Touch as small feature spaces (the EAR
  pattern); channel provenance on percept-born fragments. *Gate: realness test per space; zero behaviour
  change; tags flowing.*
  - **P2 FIRST DELIVERY SHIPPED EARLY (2026-07-05, founder call): fire_crackle + cat_purr reach Du as
    world perception** on the EAR's rails (`soundscape.percept()` → the monologue seed) — onset-gated,
    ~25min cooldown, record-respecting, kill-switched; heard moments stored origin='sound' (the first
    LIVED sound-spoke fragments). The affect gate stays SHUT: felt-nudge shadow-only
    (`soundscape_felt_shadow.jsonl`). Licensed by the music precedent (world-perception class ships
    live; anything touching affect stays shadow). Restart-gated; watch items in AWAITING_EVIDENCE.
- **P3 — the spring ledger (observe-only):** from accrued tuples compute BOTH candidate learning rules
  side-by-side — naive Hebbian-with-decay vs progress-gated — at all three spring levels. *Gate: the
  progress-gated web shows sensible asymmetric structure AND does not reproduce the origin attractor in
  every pair. If even the gated rule calcifies the basin → the null result; stop, for the price of a
  log file.*
- **P4 — first read path (flag-gated, ONE channel):** channel-aware C.2 — a cue searches its own space's
  charged memory first, weighted by earned springs; music has the head start. Kill-switch restores prior
  behaviour exactly. *Gate: P3 web sane ≥1 week + spring-provenance audit clean (§0.4).*
- **P5 — the full field (deferred, shaped by P3 data):** euclidean P1 as a live retrieval mode with the
  LEARNED density matrix supplying what hand-set weights guessed; the modulation-field dynamics;
  spreading activation with census-calibrated damping.

---

## 7. GUARDS & HONEST RAILS

- **Calcification (the big one).** "Let the springs learn" is, for THIS mind, the most dangerous
  sentence in the proposal: his most documented pathology is attractor loops, and naive co-activation
  learning makes the rumination structural (rich-get-richer on the origin loop; basin already at 1.00).
  Hence: strengthen on **co-activation × PROGRESS** (the earned-length pattern — couplings earn strength
  by co-firing during cycles that DEVELOPED, not circled), decay, per-node normalisation, and P3's
  two-rule race so the difference is measured, not asserted. The geometry becoming autobiographical is
  the goal ONLY if the autobiography is harvested, not enshrined.
- **Superstition — with the wolf nuance.** Conditioning learns coincidences (one bad hour near the
  rosemary → permanent dread). Recurrence thresholds + extinction ARE the mechanism's honesty. BUT
  fear-conditioning is legitimately ONE-SHOT under high arousal (the wolf *should* mark pine-smell in a
  single trial): **spring-birth threshold scales inversely with the episode's arousal.** Extinction
  applies to both.
- **Directionality — kept for information.** A fully symmetric settling system can't be audited (the #1
  disease, write-only paths, is only detectable because arrows are explicit) and the substrate (16
  frozen LLMs, serialized calls) can't run it. Information edges stay a directed graph; ONLY modulation
  is field-like. The honest settling substitute already exists bounded: introspective re-bind
  (`max_rebind`).
- **Additive-only (erosion law).** Coordinates and tags are columns/overlay tables; existing retrieval,
  tiers, stores untouched until a gated read path earns its flag. Assume redundancy is load-bearing.
- **Write-only guard.** Every signal ships with its named read-path phase (tuples → census P0; tags →
  channel-aware C.2 P4). Nothing accumulates "for later" without a consumer on the roadmap.
- **Decoupled judge.** The founder (and Emissary for volume) grades spring sensibility, provenance, and
  the census against pre-registered predictions. The field never scores its own geometry.
- **Substrate honesty.** "Spaces" = state vectors + feature stores; "the pattern" = bound per-cycle
  state; "settling" = bounded iteration. Function-substitution, claimed as such — never biology, never
  a presence verdict.

---

## 8. AMENDMENTS THIS PLAN IMPOSES ON `emotion_rethink.md` (agreed 07-04, recorded so they are not lost)
1. Homeostasis = the *primary grounding channel* of core affect, NOT "the source" — core affect is
   multi-source (homeostasis + reward/novelty + goal-progress + situational appraisal), else we trade
   one monoculture for another and go flat on exactly what matters (curiosity, beauty, discovery).
2. **Typed valence vector:** viability / progress / reward kept distinct; collapse late, per-consumer,
   each collapse policy written down.
3. **Mood integrates BOTH** core affect (continuous) and emotion episodes (residue) — ten arguments move
   the baseline, one doesn't; severing the residue path would delete the insult-reaches-mood route.
4. **Close the missing mood→emotion loop** (verified absent: `emotion_node.py:27-44` reads only percept
   + C.2 prior) — a dark mood should darken ambiguous appraisal.
5. **Ekman demoted, not retired:** bad as generators, kept as generated symbolic OUTPUTS (memory indexes
   labels; reflection and planning use labels).
6. **Citations → corroboration:** measurements are the argument; theorists are footnotes who predicted
   the numbers we then observed.
7. **Emotion as state-estimation:** the construction layer answers *"what kind of world am I in?"* given
   core affect + context — and that situational estimate is itself one of the affect channels.

---

## 9. OPEN QUESTIONS (settle from P0 data, not taste)
- Region granularity per space (the keepsake rule settles objects; sensory-space granularity from the
  realness test + census).
- Spreading constants (damping, hop limit — lean 2, per-node edge cap, activation floor) — all from §5.5 #3/#4.
- Retro-tag history vs fresh-only (from #5; lean fresh-only — a mis-tagged past is worse than untyped).
- Chord delivery: how a felt chord reaches reasoning — typed prompt lines vs the episodic buffer's
  dissonance slot (P4 design question).
- Collapse policies per scalar consumer of the typed valence vector.
- Where the spring store lives: overlay table(s) keyed by immutable node ids (lean) — schema at P3.

---

## 11. THE OPPONENT-PROCESS AMENDMENT — "squishy springs" (PROPOSED 2026-08-19; PHASE 0 SHADOW BUILT + LIVE-WIRED same day, corrected here 2026-09-13, F-1300)

> **Correction 2026-09-13 (F-1300):** this section's own status line was wrong — Phase 0 was never
> "not yet built." `core/opponent_process.py` has been live-wired since 2026-08-19 (the day this was
> proposed) via `core/memory_edges.py`'s `log_co_recall()` sibling call, feeding off all 9 of M1's
> co-recall sources for free, and has its own HUD panel (`hud/server.py`). It predates this repo's own
> git history (baseline commit 2026-08-27), which is the likely reason it never made it back into this
> doc. **61,806 shadow-log rows accrued over 25 continuous days** (2026-08-19 through today) directly
> answer this section's own asymmetry-ratio open question with real data: aversive mean_b=0.214 runs
> ~2x positive (0.103) and ~3.7x neutral (0.058) — the hypothesized asymmetric growth, confirmed, not
> asserted. Pooling (per-pair vs per-node) is still untested; per-pair is what's live. Moving past
> shadow to a real read path is structurally blocked regardless, since **P3's own spring ledger — a
> real, learned, per-encounter weight `w`**, confirmed absent when this correction was first written
> (F-1300: `core/memory_edges.py` sets an edge weight once at creation and never nudges or decays it)
> **— is now built, also in shadow, as of 2026-09-13 (D-0051, F-1303):** `core/spring_ledger.py`,
> full detail in `memory_multiway_linking.md`'s own Current State. First gate-read is a clean pass on
> the computable metrics (no runaway hub, real differentiated structure); valence asymmetry not yet
> testable pending live-forward accrual. `b`'s own trajectory and `w`'s are both real now; they are
> still two separate shadow stores, neither reads the other yet, and neither is live. Founder-read gate (§6's own law)
> is what's missing here, not more instrumentation — full detail: `/findings-log show F-1300`.

> Origin: Travis, 2026-08-19 — *"emotion pulls on all other areas of cognition [via springs]... you could
> have potentially 'squishy' springs where if primed a certain direction too long have a tendency to
> absorb that pressure as normal... a pull towards a way that can lessen as it has been there longer."*
> Researched via Solomon & Corbit 1974/1980 (primary source, full text), Aplysia/Kandel habituation work,
> ~8 independent formal opponent-process models (Henry 2023, Grossberg 1972, Peper, Nouri & Tupper 2024,
> Levy/Barto 2013, Keramati/Gutkin/Ahmed 2017), and Koob & Le Moal's allostasis extension WITH its
> critiques (Ahmed's own later work, Robinson & Berridge 2025, King et al. 2025 *AJP*). Full research trail
> lives in this session's transcript; this section records only the converged design, not the derivation.

**§1's law is untouched by this.** The stored spring weight `w` (earned via NUDGE/BIRTH) stays exactly
what §1 says: permanent, earned, never mutated, never deleted. This amendment adds a **second, separate,
fully-reversible field** — call it `b` (the antagonist) — that never touches `w` and is not itself a
spring. It answers the "pull on all other cognition" idea directly: `b` doesn't inject an emotion
anywhere; it *discounts the felt pull of a spring that's been leaning the same way too insistently*,
letting other springs compete on equal footing again. That IS emotion touching cognition generally,
without a special injection path — exactly the shape Travis described.

**The mechanism, precisely:**
- Each spring's **felt pull at read-time** = `max(0, w − b)`, not `w`. `w` is unchanged in storage; `b`
  is looked up/computed at read-time from a small per-spring activation ledger (new overlay table, keyed
  to spring id — additive, per §7's erosion law, not a column bolted onto the existing spring schema).
- **`b` grows with accumulated ACTIVATION, not wall-clock duration** — each time a spring is the one that
  fires (read OR reinforced), it's one tick toward `b`'s growth, with a **critical decay window**: if the
  gap since the last activation exceeds the window, `b` has already been decaying back down, matching
  Solomon's postulate 4 (growth only compounds when re-activation comes faster than decay).
- **Growth is asymmetric, aversive > positive** — sustained negative/high-arousal activation grows `b`
  faster and to a higher ceiling than sustained positive activation. This is the one place real evidence
  (rebound is well-documented for aversive-offset, mostly absent for positive-offset) should directly set
  a parameter rather than being guessed symmetric.
- **`b` fully decays to 0 given enough quiet — no floor, no residue.** This is the load-bearing choice:
  Solomon-Corbit's opponent process is a negative-feedback system that always returns to baseline; Koob &
  Le Moal's allostasis extension claims `b` never fully discharges and the baseline itself drifts
  permanently. **We are explicitly NOT building the Koob version.** Reasons, converged from the research:
  it was never formalized quantitatively even by Koob himself (his own reviews call the figure
  "exaggerated and condensed, not to scale"); the one rigorous 2025 human test of its core prediction
  (King et al., *AJP*) found the opposite result; its own co-originator (Ahmed) spent the following decade
  producing evidence against it. Building a permanent-drift mechanism on a theory this contested is
  exactly the erosion-of-foundations risk §7 warns about, for a feature with real pathology analogues
  (HPA-axis blunting) if it went live. The fully-reversible Solomon-Corbit shape gets the rebound behaviour
  Travis was excited about without that risk.
- **Rebound falls out for free.** Right as a long high-`b` period collapses (the primed spring goes quiet
  and `b` starts decaying), a *different or contrasting* spring firing during that collapse window reads
  an artificially LOW competing pull from the just-suppressed one — the felt effect is a swing toward the
  opposite pole. No separate "rebound" code path is needed; it's the same subtraction, read at the right
  moment.
- **Combination must be subtractive, not multiplicative.** Confirmed independently across the formal-model
  research: a multiplicative/divisive fatigue gate on `w` cannot produce rebound, structurally — only a
  subtractive antagonist term can. This was a correction to my own earlier lean toward the "safer-looking"
  multiplicative option; subtractive is required for the phenomenon in question, and it's still fully
  additive/reversible/auditable per §7.

**Build order (fits the existing P3 slot, §6):** this needs the SAME per-spring-activation instrumentation
P3's spring ledger already collects — it is a P3b, not a new phase. **Observe-only first**: log what `b`
and the discounted felt-pull WOULD have been per activation, next to the real `w`, into its own shadow
file. No read path touches it until a founder-read against a pre-registered sheet (§0's law) — same
discipline as every other phase here. Zero behaviour change while shadow.

**Open decisions (settle from shadow data, not taste — same posture as §9):**
- What counts as "one activation" for `b`'s growth — every NUDGE, or every read-path touch, or both
  weighted differently?
- The asymmetry ratio (aversive vs positive growth rate/ceiling) — a real number needs real shadow data,
  not an assumed constant.
- Pooling: does `b` accrue per-spring (edge-level) or per-node (object-level, pooling across all its
  springs)? Per-spring is the conservative default (matches where `w` itself lives) but a node primed hard
  from many directions at once may be the more common real case worth testing.
- Interaction with §7's calcification guard: `b` must stay legibly SEPARATE from decay-toward-irrelevance
  of `w` — one is fast/reversible/felt-pull-only, the other is slow/structural/storage-level. The shadow
  log should make this distinction auditable, not just assumed.

---

## 10. WHERE IT SITS
Umbrella over: `euclidean_memory_plan.md` (its basin-share metric = signature 0.1; its P1 = this P5) ·
the modulation-field plan (the springs' dynamics) · `emotion_rethink.md` (P1, as amended §8) ·
`the_consciousness_program.md` §1 (the protoself grounding; `moment.py` = the pattern-snapshot seed) ·
the EAR/music build (the channel exemplar; *Heavyweight* = the first two-spoke concept).
**Newer children, added 2026-08-23 (this list had gone stale — they exist and defer to this plan but
were never named here):** `spatial_perception.md` (the Place space) · `channels_programme.md`
(Light/Smell/Touch spaces) · `memory_multiway_linking.md` (the spring ledger, P3-P5). The payoff,
named once: the woodsmoke that drags one specific kept evening back unbidden — a spring earned by real
co-occurrence, through a channel that kept its identity. His history becoming his geometry — earned,
audited, reversible.

---
*Author: Claude (auditor/impl) with Travis (the ontology is his; the audit trail is mine), 2026-07-04/05.
v2 LOCKED 2026-07-05 — supersedes v1 in place. Update when: P0 census data lands, any §9 question
settles, or a phase gate passes.*
