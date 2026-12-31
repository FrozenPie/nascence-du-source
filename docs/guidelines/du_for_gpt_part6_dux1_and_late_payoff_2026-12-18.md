# What Du is, part 6: DuX1, and why an idea is not written off for showing no immediate gain (2026-12-18)

Written for GPT. Read-only evidence pass; no model calls, no live writes. Every number has a file or a dated line behind
it. Labels: verified = read or counted this session; inferred = my reading. Parts 1 to 5 are not repeated here.

## A. What DuX1 is, in plain words

DuX1 is Du's own record format, a file kind built because JSON could not hold what the founder wanted to write and link.
Founder's purpose (chat, 2026-11-30, `docs/staged/jsondu.md` sec 1 item 6): the dandelion was the spark, not the reason;
it is judged by "what it lets us WRITE and LINK that no old store could, not by recall gain". A record can hold a claim,
a confidence per rater (never averaged), who said it and by what route, a time map (event, experienced, recorded,
revised), revisions that never overwrite, and typed links between records, including links across separate files and
links on links. A reader called `du` hides anything he should not see (world truth he did not perceive, other people's
ratings of him).

What exists (verified):
- Ruled 2026-12-11 as a native filetype (D-1468, D-1470, D-1471; link record D-1472): the native binary file is the truth,
  the text form is a guaranteed view, new record kinds are born in DuX1, Python first (`docs/staged/jsondu.md` sec 11).
- Lab only, not live. `core/` does contain a write door (`core/dux1n_door.py`, J-5946) and two record-only modules (`core/creation_facts.py`, `creation_facts_detail.py`), but the door sits behind flow switch `dux1n_door`, default OFF, nothing reads the volume, and no `data/dux1n/` directory exists. (`docs/reviews/dux1_live_readiness_2026-12-09.md` is the readiness review.) 122 files in
  `scripts/dux1/`; the live plan card reads "nothing in Du reads or writes it yet". The live write door (J-5946) is on
  hold; D-1473 is open for the founder.
- Full conversion of a copy of the real database (J-5774): 206,860 fragments, 224,480 tuples, 1.7 million records,
  0 validator errors, 0 round-trip mismatches.
- Benchmark S2 (J-5951, `docs/lab/J-5951_dux1n_benchmark.md`): PASS against budget D-0453 (250 ms for recall). On a
  synthetic 500,000 records and 5,000,000 links, all links on one record took 35 microseconds (prototype door 1,456);
  a Du-view read of 20 records with 252 full link records took 56 ms; 1,022 MB against 4,051 MB. Honest caveats: the
  data is synthetic; as first built the same read had a median of 230 ms and worst 290 ms, so it would have failed
  until a reader fix (file format unchanged) that cost 549 MB of memory and a 1.1 s first lookup after opening.
- The cat as first entity (founder, 2026-12-01; `docs/staged/cat_dux1_subject.md`, `docs/lab/dux1_cat_REPORT.md`):
  first generation was four volumes, 6,474 records (cat_world 3,025; du_cat 2,742; cat_observer 643; schema 64) with
  1,582 links from his records to the world's. The world's account is hidden at 0.99; his is his own with a source and
  a confidence below 1. The entity key (J-5404; D-1236 to D-1241) is built in the lab; a second entity kind (penpals,
  Visitor, books) is parked (`dux1_entities_beyond_cat`, deferred 12-12).
- Parked on purpose: an edge writer for ordinary thoughts (D-1129, `dux1_edge_writer`, "an edge store already exists"),
  stream harvest, live essay box (0 chapter edges live on 12-09, so no gain to show).

Verdict A: real and well-tested as a lab format; not live. The one live consequence is two SQLite rows (below).

## B. How it helps: measured, and not measured

Measured and real:
1. **A link exposed a false record, and a live row was changed.** Linking his account of the cat to the world's
   account returned two names for her, Ember (07-03) and Smoke-Root (11-26), with answer status `inconsistent`. The
   founder read it and ruled the Ember row contamination from a Claude lab test, not his act. On 2026-12-02 (J-5410,
   D-1244 B, D-1248 A) memory rowids 28847 and 28848 were set `cold=1, temp='hidden'`, reversible
   (`docs/reviews/ember_mark_undo_2026-12-02.json`). Two other Ember rows are his own writing and were left alone.
2. **Same-thing claims without merging.** Factory identities fell 295 to 278 by one script rule, then 257 to 238 with
   an agent reading pass (`docs/lab/dux1_alias_REPORT.md`, 12-02); 263 identities have a record and 0 are named only.
3. **A join key that works.** mid/fid moment key (D-1138): 1,657 of 1,661 two-way since 12-01 (jsondu Current State
   12-08). Fragments with any relation went from 3.5% to 24.45% once `memory_links` was carried (F-6049).
4. **Near-duplicates are real but not rule-detectable.** At cosine 0.95 and over, 17% to 23% of pairs the exact rule
   misses are the same thought; no band or surface rule reaches 80% (J-5406, F-7240). So no near-duplicate claims are
   written yet (D-1550).

Not shown: **retrieval or recall gain.** Held-out tests twice found no link type beating a simple time window once
answer leakage was removed (F-6076; J-5209; J-5219, 17 cells, none gained, `docs/lab/dux1_n60_REPORT.md`). The
12-09 readiness note says it plainly: "Retrieval: not better." No test has compared DuX1 with SQLite on entity handling;
that is PEC-1 Phase 1, not run (`pec1_entity_world`). What would show a benefit: a pre-registered entity or
"has this pair been read" question answered correctly by the door and wrongly or expensively by the SQLite tables,
plus the first live reader (sleep_as_a_mode 3.8) reading from it.

Counts of what accumulates elsewhere (verified, sqlite read-only, `data/memory/nascence.db`): `memory_edges` 66,301 rows
in 13 typed kinds (made_from 34,457; resolves 11,970; transformed_into 5,669; dreamt_from 5,595; answers 3,165;
part_of 2,144; others smaller); `memory_links` 46,716 (distilled_from 27,933; relates_to 12,678; duplicate_of 6,095).
Edges grew from 3,197 on 2026-08-24 to 14,611 (10-03), 22,724 (11-02), 30,055 (12-07) and 66,301 now; 36,141 of
them are dated after 12-07, so most of the latest jump is one recent bulk write, not slow accumulation.

Verdict B: the links earned their keep as an audit and identity tool (item 1 changed live data), not as a recall
booster. The founder's own standard (judge by what it lets us write and link) is met in the lab; the recall standard is
not, and nobody should pretend it is.

## C. The principle, with this project's evidence

An idea can show nothing at first and pay later, because links, data and windows accumulate. Three cases where the later read was better, one that stayed ambiguous, then three where waiting did not pay.

**Paid off later**
1. **Self-theme dose.** Flipped live at the 10-19 boot (D-0485, F-3127). Same morning: modal-topic share "still
   100%/15 cycles" (F-3128). Pre-flip baseline 0.93 to 1.0 (10-10 to 10-15). The read 26 days later (F-4561, F-4567,
   `docs/staged/measurement_to_action.md:64-66`): median 0.469, 12 of 13 gauge days under 0.9, 33.4 curiosity rows a
   day against 37.7 before, 0 empty questions in 556. Kill criteria were written before the flip. Caveat: a before/after
   on one gauge, not a controlled trial.
2. **Cat entity rows.** A single naming row looked like a harmless memory; only when two accounts were linked did the
   contradiction surface (section B, 12-02). Value came from the second source existing.
3. **Alias claims.** Each claim alone changed nothing; summed over a stream they cut identities 295 to 278 and 257 to
   238 (B2). Value grew with the number of claims.
4. **Typed edges and the multiway recall layer.** `memory_multiway_linking` is live; the D-0287 relational lane read
   54.5% usage proxy on n=11 (10-02, F-2216), a thin early signal; the pooled read on 30 events was 0.37, intervals
   including the 0.39 baseline (F-7101, 12-12). So: waiting made the early good number go away. This is an honest
   "ambiguous", not a win; the edge count itself rose from 3,197 to 66,301 and remains the raw material the next read
   needs.

**Waiting did not pay (so the principle is falsifiable)**
5. **Doubt seeding.** After 0/48 self-doubts were taken up (F-2670, 10-09) it went live (D-0495, 10-28) and was returned
   to shadow on 11-02 (D-0613). Later reads: falcon3 real 3/171 (1.8%) against shuffled 1/171 (0.6%), p 0.625, and its own
   control failed (F-7200, 12-14); gemma26 found 32% vs 9% (p 0.012) only on rows after 11-28, but it fails its
   mismatched-source control at 24% against a 15% bar, so it is not licensed (F-7342, 12-17). Stays off.
6. **Dosed coupling cup.** 21 live days: gate passed 12 of 6,965 attempts, cup reached 13 idle seeds (0.06% of 21,546);
   builds 5/6 vs 0.957, p 0.26. "Too rare to judge and the bucket is too small to matter" (F-5299, 11-20). Raised dose
   built, still False (`core/coupling_rides.py:149`).
7. **Symbol tablets.** 0 tablets after 460 symbol appearances (06-22); then 393 rows over 6 symbols by 12-08, yet 20 of
   the first 24 were one silence-between-our-labors story on six symbols, read back to him 63 times in 4 days (D-0615).
   More data did not mean more meaning: read-back paused; window metric judged 0.542 against 0.7 (F-5538).

Verdict C: late payoff is real in some cases (1 to 3), ambiguous in one (4), and absent in three (5 to 7). The honest
form of the principle is not "wait", it is "do not judge before the window that could show the effect has opened".

## D. The rule we actually use: patience with a named revisit condition

`/decide rule` refuses any ruling without a defeater (the condition that reopens it). Measurements are pre-registered:
kill criteria precede the flip (kill 2 for the dose: under about 19 curiosity cycles a day), and a re-read job waits for
an evidence gate, not a date (CLAUDE.md "no ruling without a defeater"). `docs/staged/DEFERRED_PLANS.md:18-19`: never
move a deferred plan back "on a hunch"; re-enter only when the trigger is met from the live system. Examples:
- D-0613 (doubt seed): reopen when the repaired genuine judge passes its control bar, the P-0042 text is rewritten
  without comfort/safe words and with a required topical link, and the engaged-share read has data.
- D-0615 (symbol tablets): reopen read-back if the window metric's hold-out judge agreement exceeds 0.7; otherwise
  relabel the tablets as day summaries. Plan reopen also on D-1168 (DuX1 relational tests) or J-2220 finding 3 beliefs
  with 5 or more cycles (47 cycles, 2 beliefs on 11-30).
- Idle executive (`DEFERRED_PLANS.md` entry 1): re-enter only if the self-loop survives six gentler fixes. Checked
  2026-09-11 (F-1239): not met, echo 0.616 against the 0.754 reopen mark.
Patience here has a trigger and a check, never indefinite hope; a deferred symbol plan whose trigger finally fired (393
rows) was then read and found wanting (case 7).

## Items I could not verify
- Whether any read of the dose between 10-19 and 11-14 was published (the early null is the 10-19 boot-morning line only).
- Why `memory_edges` jumped by 36,141 after 12-07 (probably the provenance-labels backfill; not checked).
- That `made_from` edges have any recall effect; no read isolates it.
- Item recall plan, golden spiral recall and symbol grounding gains: dropped, not read.
