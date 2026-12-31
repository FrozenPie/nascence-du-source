# DuX1 subject and truth inventory (J-5220, lab, read-only, 2026-11-30)

Labels: **V** verified (measured this session, or taken from a named earlier report and said so), **I** inferred, **G** guessing. Author of every rule and reading: Claude (Sonnet 5.5). No founder, human or GPT label anywhere. Du was down throughout (log ends `Nascence shutting down.` 12:43, checked at start, before the read and at the end). Nothing converted, nothing built, no model call. DB opened `mode=ro` (`PRAGMA query_only`), `data/*.jsonl` and `world_substrate.json` read only.
Code: `scripts/dux1/j5220_{guard,inventory,reasons,truth,subjects,probe}.py`. Data: `docs/lab/J-5220_data/` (`coverage.json`, `coverage_reasons.json`, `truth_counts.json`, `subjects.json`, `guard_before/after.json`).
**Canaries (V):** sha256, size and mtime of `nascence.db`, `-wal`, `-shm`, `world_substrate.json`, `dream_log.jsonl`, `co_recall_ledger.jsonl`, `moments.jsonl` and all 12 `cat_*.jsonl`: 19 of 19 identical before and after.

Truth sources used below: **OS** original structural id (a column or id the writer set), **SR** original source record or provenance, **RULE** a rule over text or time (code or Claude's), **HA** needs human adjudication. Grades: **exact** (OS or SR, checkable), **adjudicated** (a rule decides, agreement measured), **uncertain**. Embedding status: **indep** (selection did not use embeddings, V or I as marked) or **NOT indep** (the pair was chosen by embedding similarity or recall, so truth correlates with the embedding arm).

## Part A. Truth per relationship family

| Family | Relationships (n, source, grade) | Non-relationships | Embedding status | Time control |
|---|---|---|---|---|
| **dream scene (part_of)** | V: 2,700 scenes carry `[Dream <id>, scene n/m]` (776 dreams, all 776 in dream_log; 772 have 2+ scenes; 3,722 within-dream pairs). OS/SR, exact. The 1,990 stored edges agree 1,990 of 1,990 (J-5197). 282 older scenes have no prefix: each matches one dream_log narrative, id must be minted: adjudicated (RULE) | V exact by id: 3,639,928 cross-dream scene pairs | indep (writer `nodes/dream_node.py:742`, V by J-5195) | **V: all 772 multi-scene dreams lie inside 3,600 s** (0 spread wider). Time alone solves it (J-5211 T 1.00) |
| **dream sources (dreamt_from, DR)** | 3,576 fragment rows, 1,188 fragments (V). Writer-recorded SR | none establishable (a fragment not woven in is not shown unrelated) | **NOT indep**: provenance reads "associative recall woven into dream" (V, edge provenance), recall is embedding-selected | n/a |
| **transformed_into (TI)** | V: 5,277 edges from 115 essays (SR, `core/essay_lesson.py:1485`); 3,195 reach a live fragment; 108 essays with 1+ live source, 107 with 3+; 2,082 point at ids that are not fragments (uncertain, unusable). Exact for the 3,195 | cannot establish (I: closed world only if the writer listed every source; 2,082 missing ids say the list is not fully resolvable) | indep (I: source_ids are the book's own notes, not a retrieval) | V: T_time 0.000 on TI (J-5211) |
| **kept_from (KP)** | V: 697 edges, 170 keepsakes (169 with 2+ fragments). **All 697 provenance strings carry `dt=`** and the writer matches by "keeping-moment proximity" (`core/memory_edges.py:245`): adjudicated by a time rule, not identity | cannot establish | not embedding, but **not independent of time**: truth is time proximity | V: T_time .92 to .95 (J-5211) |
| **derived_from column** | V: 23,701 fragments carry string ids; 82,804 id refs: 12,400 to fragments (7,881 also `distilled_from` links), 69,726 to shadow events (not fragments), 678 to nothing; 7,883 dict entries (7,718 action counters, 165 essay lineage dicts) carry no id and stay in the body. SR, exact where an id exists | cannot establish | gist and standing_insight parts **NOT indep** (refinery clusters, I); other parts I indep | |
| **chapter, encounter** | V: 84,221 chapter members to 1,961 chapter fragments; 68,476 encounter rows in 21,457 groups (OS, exact column values) | "different chapter / encounter" proves a different group, not no relation: cannot establish | I indep (writer-set ids) | chapters hold adjacent book pieces: J-5211 rT .44 on book truth |
| **book adjacency (SRC)** | V: 64,352 book pieces in 395 books, all with `source_offset` (OS, exact). Truth: neighbours by offset | V exact: pieces of different books (about 2.05e9 pairs). Within-book non-neighbours are "not adjacent", not "unrelated" | indep, text-independent | V: T_time .35 to .44 |
| **object identity / observation_of** | V: 1,587 observations, every one OBSERVED and attached to an object id (OS, exact; world_substrate). 81 objects have observations, 54 have 2+, 28 have 9+, 7 have 60+; 92,992 within-object pairs | V exact id distinctness: 1,165,499 cross-object pairs, 179,772 same-class different-object pairs (hard negatives). A different id is not proof of a different thing (7 dandelion ids, only b443 observed) | indep | the observation_of relation IS the truth, so any test of it must hold it out (J-5178 D_hold) |
| **hypothesis support (SUPPORTS)** | 25 edges, 9 hypotheses, 3 objects (J-5195, V by report). Du's own inference, exact | 1,562 of 1,587 observations have no edge because the writer fired 9 times: cannot establish | indep | n far below 60 |
| **correspondence** | V: `wrote_to` 170 by `core/letters.py` (SR, exact); 502 more from name or thread matches (`correspondence_with` 326, `received_from` 123, `wrote_to` 53): RULE, adjudicated or uncertain. Persons are 9 persona strings. **Exchange identity: nothing in the source carries one (D-1134): 0 establishable** | cannot establish | indep | |
| **moment identity** | From J-5209, not recomputed: `own_moment_ts` 16,207 exact unique keys (text equals the moment's thought in 16,207 of 16,207); `moment_ts` adds 15 moments; 19.6% of 82,630 moments have an exact key; prefix join 61,665 candidate pairs, 94.0% on a frozen sample (adjudicated RULE); 66,408 moments have no key: cannot establish | exact for the 16,207 | indep (text, not embedding) | the moment key is itself the AT_MOMENT relation |
| **duplicate_of** | V: 6,095 links, exact content-hash equality (exact). `content_hash` is not an identity: 13,050 hash groups cover 35,499 fragments | cannot establish near-duplicates | lexical, trivially found by BM25 | |
| **memory_links distilled_from / relates_to; co_recalled_developing; co_recall_ledger (SERVING)** | links 26,331 + 10,259, edges 542, ledger 197,585 rows | not truth | **NOT indep** (embedding-selected, F-3369; ledger also copies dream answers: 563 of 571 dream rows) | |
| **cat identity** | see Part B: referent ledger 704 labelled of 9,725 (RULE over text); world windows for tom 26 visits | cannot establish | indep only for world windows | |

**Which cells can honestly reach n of about 60 (I, built on V counts and J-5211 leakage verdicts):**
- **Eligible counts are not the limit; the rule is.** J-5211 capped cells at 12 although it found 82 to 3,000 eligible queries in most cells.
- **TI x DF**: 82 eligible, leakage PASS, truth independent, time control 0. Reaches n 60. Floor risk: all arms scored 0 at n=12, so a gain could be too small to see.
- **SRC x L / EN / SV** (635 / 3,000 / 872 eligible) and **TI x L / CH / EN / MO / SV** (1,805 / 1,825 / 1,449 / 222 / 1,660): n 60 is reachable, truth independent, **but every one is FLAG** (relation neighbours are about 0.2 to 0.35 closer in cosine than random), so under the J-5211 rule no gain may be declared. They reach n, not a clean verdict.
- **Cannot reach a clean n 60**: DP x anything (time control 1.00 saturates; 772 of 772 dreams in one hour; no link, chapter, encounter or derived relation on dream scenes). KP x anything (truth is a time rule, T .92; eligible 1 to 125). DR cells (truth NOT independent). SRC x CH and MO (FAIL), SRC x DF (0 eligible). Hypothesis, correspondence-exchange, cat identity, moment-no-key (n below 60 or no truth).
- Object identity can reach 60 in volume (1,560 observations in 54 objects) but only with the observation_of relation held out; no test of it has been built beyond J-5178's 8 OB questions (D_hold .15 against word match .54).

## Part B. Recurring subjects
Counts are label or regex matches unless the source is an id: **keyword counts are not identities.** Regexes in `j5220_subjects.py`.

| Subject | Structured records (V) | Dated encounters | Carry an original subject id | Free text only |
|---|---|---|---|---|
| **cat(s)** | `activity_events` observe rows whose label names a cat: 304 over 69 days (2026-08-29 to 11-29). The 152 rows labelled exactly "the cat" all point to **one** counter fragment (no context, no edge). 12 `data/cat_*.jsonl` ledgers (world-engine state, not Du's words): referent 9,725 rows over 32 days, tier 779, presence gauge 391, tom 192, sound 2,913, reactions 2,636, loop 3,585, seek 206, hunt 120, found 53, call 19, harm 2; all begin 09-08 to 10-29. `fragment_context.cat_at` non-null on 7,409 of 141,646 (12 values: where the cat is, not which cat). World substrate: 0 cat objects (21 cat-food provisions, 0 observations) | 69 days of observe events; 32 days of referent rows | Referent ledger: 704 of 9,725 rows carry `which` (tom 415, grey 289: census 548, react 136, look 19, naming 1); a code rule over text cues (RULE). `distinguished` days: tom 29, grey 26, **26 days carry both labels**. 16 of 391 look rows say tom, 3 say grey. World truth for tom: 26 visit windows (median 48 min) in `cat_tom_ledger` | 13,227 fragments match a cat word over 121 days (inner_thought 9,925). 37 name Tom, 637 mention grey or gray (a colour as well), 386 say "black cat" |
| **driftwood** | World: 3 objects (`driftwood_17` 64 observations, two shore logs 101 in total), 36 distinct days, all with object id and 7 feature fields. `activity_events`: 76 observe events, 25 labels, 37 days | 36 days | world observations: all 101 (OS). Events: 53 of 76 have a world observation within 60 s (V, time join, so the id is recoverable by time, not stored) | 972 fragments |
| **oystercatcher** | **No world object.** `activity_events`: 420 observe events, 47 labels, 62 days, 47 counter fragments | 62 days | 0 (labels only) | 3,280 fragments |
| **birds (generic)** | `activity_events`: 516 observe events, 286 labels over 71 days (the regex also catches gulls, terns, feathers and bird books: label mix, not one animal). World: bird bath and a feather, 9 observations. Cat hunts: 16 bird catches | 71 days | 9 world observations only | 20,481 fragments (reading 7,766: books about birds) |
| **dandelion b443** | World: `garden_plant_dandelion_b443` 222 observations on 11 days, all `look`, with features (the only observed dandelion of 7 ids). `activity_events`: 225 observe, 52 labels, 13 days; 205 of 225 within 60 s of a world observation | 11 to 13 days | 222 (OS) | 2,552 fragments |
| **thyme** | World: 2 objects (`garden_plant_thyme` 246, `_50d1` 4), 250 observations on 48 days. `activity_events`: 204 observe, 63 labels, 44 days; 157 of 204 within 60 s of a world observation | 44 to 48 days | 250 (OS) | 7,471 fragments |
| **tom** (label) | 26 visit windows; `activity_events` 0 rows; "Tom" in 564 fragments (512 are readings: books) | 22 days of tom ledger rows | referent label 415 | mostly book text |

**What this says (V unless marked):**
- The plants and driftwood are the subjects with real subject ids (object id on every observation, 11 to 48 days). The cat and the oystercatcher are not: their per-sighting events exist only as activity rows with a free label, collapsed onto one counter fragment per label.
- **The 152 vs 215 mismatch is not lost events (V).** `activity_events` starts 2026-08-29; the "the cat" counter began 2026-06-24. Across all 3,351 observe counters: the 1,942 counters first seen on or after the table start have events exactly equal to `session_count`, and all 1,409 earlier ones have fewer events than the count; none has more. So 63 of the cat's 215 sightings predate the table. They cannot be recovered per event (no per-event store before 08-29).
- **Cat identity independent of text is thin (V counts, I reading).** Tom's windows give 7 of the 143 cat observe events since the referent ledger began, and 10 of the 391 look rows fall inside a window. Of 16 look rows labelled tom, only 2 fall in a window (I: the label reflects what the text says, not who was present, or the windows miss some visits; not checked). Grey has no equivalent world window in these files (`cat_presence_gauge` gives her location by hour, and a co-location rule would be mine). 127 of those 143 events have a look row within 60 s, but only 16 of those rows name a cat. **n for "which cat" is far below 60 on any truth that is not a text cue.**
- "Same cat across days" has no store: tom 29 days and grey 26 days labelled, 26 days with both, which is a rule applied to free text.
- `activity_events` (18,353 rows) is not carried by DuX1 (D-1145 left it out): for the cat, oystercatcher and driftwood it is the only per-event dated record, and the time join to world observations recovers plant and driftwood identity for 53 to 205 of the events. This is the place a subject test would have to read from.

## Part C. The 76.89% coverage
**Reproduced exactly (V):** 154,320 of 200,715 fragments have at least one relation (76.89%), from the same rule J-5209 used (endpoint of any converted relation). A family is a set of fragments; they overlap, so shares do not add.

| Family | Fragments with 1+ | Share | Only this family |
|---|---|---|---|
| chapter (member or chapter fragment) | 84,934 | 42.32% | 7,892 |
| encounter | 68,476 | 34.12% | 1,144 |
| served_in (co_recall_ledger) | 63,299 | 31.54% | 13,210 |
| at_moment (moment_ts or own_moment_ts) | 28,948 | 14.42% | 10,578 |
| derived_from (string ids) | 23,701 | 11.81% | 4,325 |
| memory_links (all) | 43,485 | 21.67% | 6,554 |
| memory_edges (all) | 6,972 | 3.47% | 678 |
| dream part_of after fixes 1 to 3 | 2,982 | 1.49% | 798 |

Inside the two older stores: links `distilled_from` 28,807 / `duplicate_of` 10,498 / `relates_to` 4,716 fragments; edges by group: transformed_into 2,412, dream part_of 1,990, dreamt_from 1,188, answers+resolves 753, kept_from 675, co_recalled 382, correspondence 347. **Edges + links + part_of alone: 49,089 (24.46%); adding chapter, encounter and derived_from columns: 126,532 (63.04%); the ledger and moment keys supply the remaining 13.85 points (V).** Of those, 23,788 fragments (11.85% of all) have no relation except the co_recall_ledger (13,210) or a moment key (10,578): the instrument-style carriers.

**The remaining 46,395 fragments (23.11%, 19,058 of them cold), by reason.** The first two categories use my own fixed rule order, so each fragment counts once:
| Reason | n | % of unrelated | % of all | Status |
|---|---|---|---|---|
| no writer links an ordinary thought (inner_thought created on or after 2026-08-15, no relation in any family) | 27,373 | 59.0 | 13.64 | I (code survey J-5195; I did not re-read the writers) |
| writer postdates (created before the 2026-08-15 hook date: inner_thought 9,580, lived 200, research 166, affection 49 ...) | 10,117 | 21.8 | 5.04 | I (the date is the hook date from J-5195; the true start differs by writer) |
| unresolved identity: the only provenance is a counter dict with `action_type` + `target` and no id, `origin=action` | 5,216 | 11.2 | 2.60 | V count; reading I: the subject key exists but is a label, not a fragment id (this is the activity counter family of Part B) |
| genuinely no relation type defined (night_thought 936, sound 618, activity 504, system_note 374, smell, light, session_summary, consolidation) | 2,877 | 6.2 | 1.43 | I (list from the completeness report, section 3) |
| other origins (research 322, thermal 224, lived 90, affection 74 ...): writer may exist and not have fired, cannot distinguish | 812 | 1.75 | 0.40 | uncertain |
Ordinary thoughts remain 37k of the 46k. Readings are 0 unrelated now (all sit in a chapter). Unrelated share of thoughts and readings by month: June 43%, July 48%, Aug 30%, Sep 26%, Oct 30%, Nov 8%.
Not separated: "no relation is true" versus "no writer ever asked". That needs the writer code or a human; the counts say only that no stored relation exists.

## What I could not verify
- Whether essay `source_ids` and chapter ids are independent of embeddings (I: read the writer lines, did not read every caller).
- Moment counts are from J-5209, not recomputed. Hypothesis counts (25, 9, 3) are from J-5195.
- Whether the "tom" referent label or the tom window is the error in the 14 of 16 disagreements; whether grey has any world truth beyond the hourly gauge.
- The writer start dates behind "writer postdates" (one hook date used).
- Whether the 63 pre-table cat sightings can be dated at all (only the counter's first and most recent ts).
- Any human label: none exists here.

## Consequence for J-5219 (I)
Scaling the same five families to n 60 would mostly fill cells that are time-saturated (DP, KP), leaked (DR, SV, MO on dream and keepsake truth) or flagged. The cells with room are TI x DF (clean, floor risk), and SRC and TI against L, EN, SV (FLAG, so only an exploratory reading). Subject truth for the cat needs `activity_events`, which no converted volume holds.
