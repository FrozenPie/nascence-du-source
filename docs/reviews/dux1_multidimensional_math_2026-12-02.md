# Is our multidimensional math useful in DuX1? (2026-12-02, I-0227)

Read-only investigation. No code changed, no model call. Findings F-6326, F-6327, F-6328.
"Multidimensional math" means every place Du's data is treated as a point, a path or a distance in a space, plus
the UDMS measures over code. Labels: **measured** (a number from a run or a query),
**inferred** (my reading of measured things), **guess**.

## Short answer

Yes, in three narrow ways, and no in most of the ways the names suggest.

- One distance has evidence behind it: the distance between two text embeddings (an embedding is a list of 384
  numbers a small model gives a piece of text; close lists mean similar wording). Everything else that is called a
  coordinate was tested and behaves as a **label**, not as something with a meaningful distance (all 10 of 10,
  `docs/lab/geometric_perturbation_sweep_2026-10-31.md:132`).
- So DuX1 should hold the tuple as labels in discrete spaces, use text-embedding closeness only to **propose**
  claims, and hold the few real shapes (sound strings, one ribbon, six symbol centroids) as small data.
- UDMS as "the geometry engine" has nothing ready to plug in today. Its checked measures are about code files, and
  its maths library for Du data is parked with known bugs.

## Summary table

| Item | What it really measures | Read by anything | DuX1 use |
|---|---|---|---|
| Geometry tuple (`data/geometry_tuples.jsonl`, 291 MB) | A snapshot of Du's situation at a thought: place, weather, cat, body, eight affect values. Labels, not distances | Yes: `mapping_census`, `object_graph`, `stick_test`, `memory_edges`, `fragment_context` table | **Yes, (a)** as labels and **(b)/(c)** by exact label joins. Not as distance |
| Cognitive geometry cross-space springs | Whether things recalled together share situation labels | Shadow instruments only | **Maybe, (c)** as a check on brackets |
| Sound strings (`sound_strings_shadow.jsonl`, 210 MB) | Where a sound is on its built onset/peak/tail curve; six axes | The shadow reader only | **Already in DuX1 lab** as `geom` paths (`scripts/dux1/extras.py:125-153`) |
| Ribbon (F-2017) | How far the summary Du is handed sits from the real audio, second by second | Nothing; one piece computed once | **Yes, (a)**, small; one piece only |
| Sound mix | Which sounds mask which | Shadow reader, which returned FAIL (F-5661) | **No** until the mix is fixed |
| Golden spiral recall (Theta) | Whether a memory was made at the same time of day and season as now | Yes, live in recall since 11-14 | **Maybe, (d)** as a cyclic time question |
| Text embeddings (two per fragment) | Wording similarity | Yes, the main recall path | **Yes, (b)**: propose near-duplicates. Top pick |
| Emotion embeddings | The felt state when a memory was stored | `emotion_construction`, `euclidean_recall` (observe only) | **Maybe, (a)** as data; not as distance |
| Symbol centroids (6) and tablets (393) | The average wording around a symbol, and each time it moved | Read-back is gated off for self symbols | **Yes, (a)/(d)**: first real "shape with a history" |
| Theme centroids (44) | The average of a theme's member epochs | Theme tracking | **Maybe, (a)** after symbols |
| Co-recall ledger (44 MB), 546 `co_recalled_developing` edges | Which memories surfaced together | Yes, relational recall | **Maybe, (b)**: propose relations. Circular, see below |
| Spring ledger (71 MB); Euclidean recall | Two rival link weights per co-recalled pair; recall re-ranked by six mixed features | Spring ledger: validated and live write since 09-25 (D-0215; corrected 2026-12-02, was "shadow only"). Euclidean: shadow only | Spring ledger **yes, modest** (corrected); Euclidean **no** |
| Trains, transport, coupling rides | Train ids, train length and why it ended; how unusual an event line is (one number) | Yes, live | **(a) only**: brackets and ordered links. No geometry in them |
| UDMS dossier (imports, shared state, co-change) | Which code files depend on or change with each other | Claude Code sessions | **Maybe, (c)**, file level only |
| UDMS regimes, motifs, hygiene, DTW, `core/math` | A repo's rhythm class; a tag per function; dead code; DTW counted commit bursts, not timing (F-4185); parked maths library | Rarely or never | **No** for now |

## Part 1. What exists

**Geometry tuples.** `core/geometry_census.py:329` (`snapshot`) writes one row per idle thought or cycle to
`data/geometry_tuples.jsonl` (`:77`). Measured: 291 MB today; about 1.4 KB a row; 171,723 rows on 11-05 (F-4042),
so roughly 200,000 now (inferred from size). A row holds place, weather, tide, sun, moon, cat state, book, body,
eight affect values, sounds, smells and the first 70 characters of the thought. A join table `fragment_context`
(35 columns) carries the same labels per memory. What the findings say: the index built over it serves none of its
seven intended readers (F-1749). The sweep tested ten coordinates against a bar fixed in advance and all ten came out
as labels; the best single coordinate picked a co-recalled partner 65.6% of the time against 90.5% for text
similarity alone.

**Cognitive geometry in general.** `core/mapping_census.py:39` holds 12 spaces, all discrete region sets. The
cross-space "springs" idea failed three realness tests and passed one: memories recalled together share more
situation labels than random groups (F-0651, z 55 overall, z 10 for pairs more than a day apart). Caveat, measured
later: every co-recall source is itself picked by embedding similarity (plan state, J-2638), so this is not an
independent signal.

**Strings, ribbon, mix, real hearing.** `core/sound_string_shadow.py:40` logs each active sound's point on its
constructed curve. Shadow only. The ribbon was computed once, on one piece (Heavyweight): mean width 0.294, widest
section 0.632, twist 62.7 degrees a second (F-2017). Width means "how far the section summary Du receives is from
the audio". The mix reader FAILED (F-5661). Real hearing is a design only.

**Golden spiral recall.** Only the angle part (Theta: same time of day, same season) is built
(`core/theta_shadow.py`, `core/associative_recall.py:1359`). It is live and its defeater did not fire over 15 days
(F-6000). The radius part (age sets detail) has no build.

**Embeddings.** Measured today in `data/memory/nascence.db` (read-only): about 219,800 fragments, each with a text
embedding and many with an emotion embedding (`core/memory/store.py:716`, `:1280`); `symbol_centroids` 6 rows
(fire 533 samples, stillness 385, star 168, mirror 141, bridge 128, knot 124); `symbol_tablets` 393 rows, each with
its own embedding, drift and date; `memory_themes` 44 with centroids; `memory_edges` 11 types, of which
`co_recalled_developing` 546. Two warnings from findings: the recall cache `data/embedding_matrix.npz` holds 38,265
stale vectors (F-6103), so any lab must read the database column, not the cache; and the emotion embedding was
saturated near +0.82 for a long stretch (`core/stick_test.py:12`), so emotion distance is weak for old rows.
Euclidean recall (six mixed features) lost to the baseline where affect matched (F-0299, D-0046).

**Spring ledger, coupling, trains, transport.** `core/spring_ledger.py:64` computes two rival weights per
co-recalled pair. **Corrected 2026-12-02:** this line first read "shadow only; I found no finding that says either
weight predicts anything". That was wrong. F-1316 and D-0215 record the test: fragments with a gated weight of 0.3
or more were used more by the next thought (+0.131, CI +0.082 to +0.184; +0.114 with the two busiest fragments
removed). D-0215 authorised the live write; `core/memory_edges.py:983-988` writes real `co_recalled_developing`
edges since 09-25, read live in relational mode (D-0287). The later review counts 546 such edges
(`old_geometry_revisit_2026-12-02.md` case file 4; count not re-run here). Limits stand: 63% of backed cases came
from two fragments, and the post-live read (J-2369) is not done. `core/trains.py` gives
each thought train an id; `core/train_metrics.py` logs length and end reason; `core/transport_manager.py` scores an
event line by how unusual it is. These are ids, counts and one-number scores, with no graph distance or geometry.
The brane is a GPT essay (T-0066); `core` has no code by that name.

**UDMS.** Measures: static imports and inheritance, shared read/write state, co-change PMI (how much more often two
files change in one commit than chance, `C:/UDMS/core/udms/topology.py:371`), regime class
(`regime.py:119`), a motif tag per function from a small feature vector (`function_analysis.py:142`), outlier and
dead-code hygiene (`orphan_detection.py:564`), DTW (`trajectory.py:43`). What was checked: STATE and CONTRACT hits
are exact. The ranked list beats a shuffled list by a small margin (reads 6.5% against 2.9%), and against the fairer
"another call's list" null the tiered ranking is not better (z +0.8, `calibration_and_tiering_vs_shuffled_null_2026-11-18.md`).
DTW measured burst counts and was dropped (F-4185). Of eight Du-data trials, four were NOT HELPFUL; the Betti
number was an edge count (F-4028) and the Koopman gain a scale artefact (F-4029). `core/math` is parked (D-0195).

**What DuX1 already has (F-6327).** `EMBEDDING/1` records (`scripts/dux1/embedding.py:1`, rule V15); `geom` sound
strings and `measure` records for the UDMS trials and the sweep (`scripts/dux1/extras.py:5-7`); a ribbon builder with
no real input (`scripts/dux1/phase0b_batch1.py:121-147`); `SAME_IN/1` for identical text only (`:6-8`).

## Part 2. Could DuX1 use it?

- **Near-duplicate thoughts (role b). Yes.** The format has the exact rule and names the missing piece. Text
  embedding closeness can propose `MAY_BE_SAME/1` assessments by `script`, status candidate, with the raw cosine
  stored as a measurement and not as a probability. Live rules miss judged duplicates (frontier rule 26 of 28, F-4799).
- **Entity key and the cat (roles b, c). Maybe.** The cat lab left 9,523 of 9,866 referent rows out because they do
  not say which cat, and pinned each sighting to "the nearest earlier state change" by time. The tuple labels
  (`cat_at`, place, standpoint, time) can propose which entity a row is about by exact label and time-window join,
  and can check that the 257 encounter brackets hang together (members share a place label and a time window).
  This is a label join, not geometry.
- **Symbol centroids with history (roles a, d). Yes, small.** Six centroids and 393 dated tablets are the only real
  "shape that moved over time" in the stores. They fit `EMBEDDING/1` plus revisions, and give the door a question
  it cannot answer today: how far did the wording around "fire" move between two dates.
- **Ribbon (role a). Yes, but one piece.** The shape exists with no data, and F-2017 has the data for Heavyweight.
  Stored as `RIBBON/1` with a `measure`, its width is a confidence note on a source: how lossy the summary was.
- **Memory tiers, many embeddings (role a). Yes, as already designed.** An embedding per space as a record is in
  plan section 10. This review adds one caution: only the text space has a tested metric. Emotion, weather and
  place go in as data with no metric declared, as the format's own rule says.
- **Factory aliases (151 unclaimed, 9 of 17 rule claims doubted). Mostly no.** The doubted claims lump blocks
  hundreds of lines apart inside one 3,598-line function. UDMS works per file and tags per function, so it cannot
  split them. A plain check (do two spellings' line ranges overlap) would catch the nine, and that is ordinary
  parsing, not this math. UDMS shared-state hits could at most flag two factories that write the same store.
- **Co-recall proposing relations (role b). Maybe, later.** Picked by embedding, so it mostly repeats the first.
- **Door questions (role d).** "Nearest in tuple space" has no support. "Same labels as this moment" and "same
  time of day and season" work as exact or cyclic filters.

## Part 3. Rank

**1. Text-embedding proposals for near-duplicate thoughts.** Test: take about 5,000 thought fragments with their
database embeddings; for each find its closest other thought; build a null from random pairs; cut the closeness
range into bands; a reader labels 100 pairs spread over the bands (same thought, same theme, different); write the
passing band as candidate `MAY_BE_SAME/1` claims in a lab volume. Useful if one band is judged "same" at least 80%
of the time and holds pairs the exact rule missed. Not useful if no band is clean, or the hits are shared openings
such as dream scene headers. Cost: one script, no model call, half a day plus 100 labels. The 90.5% figure is not
evidence for this: those pairs were chosen by the same embedding (F-6328).

**2. Tuple labels for entity proposals and bracket checks on the cat volumes.** Test: for the referent rows with no
cat named, join by time and place to the world's cat states and count rows with exactly one candidate; separately
score each of the 257 encounter brackets for label agreement. Useful if a clear share (say over half) get one
candidate and the bracket check flags a handful that a reader agrees are odd. Not useful if most rows have two
candidates or none, or every bracket passes trivially. Cost: one script against existing lab volumes, about a day.

**3. Symbol centroids and tablets as the first embedding volume with history, with the Heavyweight ribbon beside
it.** Test: write 6 centroids, 393 tablets and one ribbon as records; add one door question (movement of a symbol
between two dates); compare tablet drift with drift between random contexts. Useful if the validator passes, the
question answers with source and confidence, and real drift stands clear of the null. Not useful if drift equals
the null (then the tablets are noise and stay as text only). Cost: about a day; 1 to 2 MB of output.

**Leave alone, and why.** Tuple distance and "nearest in tuple space" (10 of 10 labels). The spring ledger weights
(corrected 2026-12-02: this said "never validated"; they were validated and went live, D-0215, so they are not a
leave-alone item: see retest R4 in `old_geometry_revisit_2026-12-02.md`). Euclidean recall (lost, F-0299). The sound mix (FAIL, F-5661). Golden spiral radius (not built).
UDMS `core/math`, Betti, Koopman, DTW (parked, bugged or NOT HELPFUL). UDMS as engine: keep the contract idea
(UDMS reads volumes, writes `measure` and `assess` records) but wire nothing until it has one Du-data result that
beats a named null.

**Founder principles at risk.**
- A closeness score is a proposal. It is written as an assessment by `script`, never a merge, never a probability.
- Confidence does not pass along a chain: A like B and B like C says nothing about A and C.
- Proposal 2 uses hidden world state. Its claims must stay hidden from reader `du`, or the world would be leading.
- No instrument result here may enter Du's own records as his knowledge. A centroid or a ribbon width is the
  instrument's view of him, not something he knows.
