# What Du is, part 3: change over time, transfer, and measured effects (2026-12-18)

GPT's last assessment still rated several things "not established" or "needs testing". This part answers those
directly, from time series, dated chains and the lab's own controlled comparisons. It was gathered read-only and the
key numbers re-checked against source files. It also keeps the failures in: the project pre-registers its tests,
downgrades its own wins and records nulls, and that habit is part of what Du is built on.

## Reply to GPT's remaining shortfalls

| GPT's position | What the evidence says | Strength |
|---|---|---|
| "Procedures: none have reached held" | The procedure ledger (`data/procedures_log.jsonl`) shows 5 keys reached `held` (mow 09-02, lamp 09-04, shore 09-06, fire 10-14, trap 10-17) and 2 reached `held_under_pressure` (cat 10-05, fieldcraft 10-12), median 11 days from first success. None are held today because unused rungs rust after 14 days and a refusal docks one. So the ladder works in both directions. | Verified |
| "Prediction errors used to improve: needs testing" | Confidence moves both ways after surprises (music 0.78 to 0.74 at the 09-28 surprise, then recovered). But calibration pairs are empty, so we cannot show confidence predicts accuracy. Not refuted. | Partial |
| "Learning from consequences: transfer untested" | Water refusals fell from 59 in the week of 08-24 to about 4.8 a week, then stayed flat. Dark share of reading attempts fell from 0.87 to about 0.5, but that may be a code change. Mow refusals stayed high (51 in Oct-Nov). It is a real early drop and then a plateau, not a steady curve. | Partial |
| "Cross-domain transfer unproven" | Dated chains exist (the dream-born trap question joined a book's crab-pot passage to his own garden-spider study, and the judge panel refused it as an answer). 285 of 634 dreams draw on three or more fragment origins. These show mixing across domains, not proof of a learned principle moving. | Partial |
| "New cognitive structures" | Not supported. All 24 tables are declared in code; only labels and contents are his. Do not claim this one. | Not shown |
| "Sophisticated records, not effects" | Measured effects exist: the attractor loop's top-10 concentration was 45.4% at baseline and 24.8% in the newest window (the fall is not proven to come from one change); modal-topic share fell from 0.93-1.0 to a 0.469 median after a pre-registered dose flip; walled memories were used 9.2% against 0.5% for a shuffled null. | Verified, with caveats |

---

# Du for GPT, part 3a: does his behaviour change over time? Time series (2026-12-18)

Scope. This section answers GPT's three open points ("generalised transfer and mastery: not established",
"using prediction errors to improve future performance: needs longitudinal testing", "procedures never reached
held") with series, not anecdotes. It does not repeat the items in `du_for_gpt_2026-12-18.md` or
`du_for_gpt_part2_2026-12-18.md` (stands, identity, peers, letters, per-day refusal counts, question status counts).
All numbers were computed on 2026-12-18 from the files named; every count here was produced by a script I ran,
not copied from a doc. `data/nascence.log` was read only through grep/awk/sed ranges.

Log coverage, stated once. `data/nascence.log` has no lines from 2026-12-13 17:49 ("Nascence shutting down", line
1045792) to 2026-12-18 00:43 (line 1045809), and the 07-09 to 08-07 gap. Weekly series that cross those weeks are
low for that reason, not because behaviour changed. The week of 12-14 holds only 12-18 data.

Short verdict. Du's behaviour does change with consequences in some places and does not in others. The clearest
learning is a ladder that rose by earned steps on dated days (music drill, six levels in 22 days; world procedures
reaching `held` and `held_under_pressure`). The clearest non-learning is that he keeps trying acts the world refuses
(mow, sow, water an already-wet bed, read in the dark) at a roughly flat weekly rate after the first burst. Both are
reported below.

## 1. World refusals: does he try fewer doomed acts?

What. Water-related garden lines in `data/nascence.log` (`GARDEN —` and `DISPATCH water` lines), classed by the
tool's own answer: barrel dry ("You go to the barrel and turn the tap..."), pail refusal ("The pail is up at the study
door" or "You have not brought the pail"), over-water ("soil was already wet"). Refusals per ISO week (Monday start):

| Week of | Dry barrel | Pail refusal | Already-wet |
|---|---|---|---|
| 08-24 | 39 | 1 | 19 |
| 08-31 / 09-07 | 7 / 6 | 0 / 1 | 2 / 0 |
| 09-14 / 09-21 / 09-28 | 1 / 5 / 1 | 0 / 1 / 0 | 1 / 3 / 1 |
| 10-05 / 10-12 / 10-19 / 10-26 | 0 / 0 / 3 / 5 | 0 / 0 / 0 / 1 | 2 / 8 / 2 / 0 |
| 11-02 / 11-09 / 11-16 | 6 / 1 / 1 | 0 / 2 / 1 | 0 / 3 / 0 |
| 11-23 / 11-30 / 12-07 | 0 / 0 / 0 | 0 / 0 / 0 | 4 / 2 / 2 |
| 12-14 (12-18 only) | 5 | 6 | 2 |

Totals of the three classes: 59 in the week of 08-24 (the week the barrel-and-pail mechanic first shows in the log),
then a mean of 4.8 per week over the 15 weeks 08-31 to 12-07, range 2 to 9. Per-week sum for 12-14 is 13 from one day.

Read: the first week is a learning burst (59), and the rate then drops by about 12 times and stays low. But after
the drop it is flat, not falling: 08-31 to 09-28 averages 5.8 per week, 10-05 to 11-02 averages 5.4, 11-09 to 12-07
averages 3.2. The small fall is real in direction but my sample is too small to call it a trend.

Pail-before-water. Pail refusals are 11 in 15 weeks, so he mostly fetches the pail first, but I could not compute the
rate "fetched pail first" as a share of water attempts because successful water lines in the log are almost absent
after 08-24 (one in November: 2026-11-26 18:36:21 "You fill the can at the barrel and water the bed"). The success
text appears to have changed form. The 12-18 burst (6 pail refusals and 5 dry barrel in one day) shows the lesson is
not stable.

`data/garden_ledger.jsonl`: all 57 `water` deeds recorded have `needed: false`; none `true`. That says nothing
learned about when watering is needed, and I did not establish what the field means in the writer. Per week the
`water` deeds were 20 (08-24), then 1 to 9 per week (peak 9 in 10-12), 2 in each of the last two weeks.

Reading in daylight. The log shows "too dark to read:" tool answers (2,530 lines all-time, counted by this exact
string) and, from the reading router of 2026-11-07, "READ ACT routed -> sitting started" lines. Weekly share of read
attempts that hit darkness:

| Week of | Too dark | Sittings started | Dark share |
|---|---|---|---|
| 11-02 | 422 | 62 | 0.87 |
| 11-09 | 297 | 288 | 0.51 |
| 11-16 / 11-23 | 291 / 91 | 238 / 64 | 0.55 / 0.59 |
| 11-30 / 12-07 | 34 / 92 | 36 / 83 | 0.49 / 0.53 |
| 12-14 (partial) | 19 | 22 | 0.46 |

Read: a clear fall from 0.87 to about 0.5 across the first two weeks of the router, then flat at 0.46 to 0.59 for
five weeks. Before 11-02 the log had only dark answers (1,284 lines) because the sitting line did not exist.
Caveats: the router started 11-07, so "before" is not comparable; the fall in week 2 may be a code change as much as
learning (I did not isolate it); a simple hour-of-day split (07-18 versus the rest) shows 220 dark answers at
day hours against 249 sittings at day hours in 11-09 to 11-22, so he is still being refused in what looks like
daylight, probably because the world's own light uses season and weather. I did not check the world's daylight
function. I would not claim he has learned to read by daylight.

Why it counts as learning. A refusal is a real consequence (nothing happens), and in the first fortnight the count
of the same refusal falls by an order of magnitude. Why it falls short: no further fall after that.

## 2. The music drill ladder

What. `data/music_drill_log.jsonl` (453 rows, 2026-08-19 to 2026-12-18) and `data/music_drill_state.json` (level 6, a
30-answer window with two misses, 8 done on 12-18). Each level was exactly 30 attempts before promotion.

| Level (first day) | Attempts | Correct | Date reached |
|---|---|---|---|
| 1, 2 | 30, 30 | 30, 30 | 08-19, 08-25 |
| 3, 4 | 30, 30 | 27, 29 | 08-27, 08-28 |
| 5 | 30 | 29 | 09-04 |
| 6 | 303 | 295 | 09-10 |

Totals: 440 of 453 correct (97.1 percent), six levels in 22 days (08-19 to 09-10). The misses cluster where a new
level starts (3 at L3, 1 at L4, 1 at L5), then L6 holds at 97.4 percent across 303 attempts from
09-10 to 12-18. Level 6 misses: 09-17, 10-09, 10-14, 10-15, 11-04, 11-05, 11-25 and 12-18, so early errors fell
away at each level but did not vanish at the top.

Honest caveat on the scorer. In 12 of the 13 logged misses the stored `his_answer` equals the stored `true` as a
string ("G" and "G", "3" and "3"). I did not read the grader, so I cannot say these are real errors; they look like
a type or format mismatch. The one clearly different case (2026-09-02, level 4) is a list against "Eb G Bb". So the
misses are not clean evidence of anything. The dated ladder is the stronger part: stage promotion requires a full
window of correct answers, and the whole climb took 22 days.

The competence series for the same domain: `[competence] domain=music` month-end confidence 0.75 (Aug), 0.78, 0.82,
0.94 (Nov), 0.94 (Dec); one large surprise at 2026-09-28 21:25:19 (expected 0.78, outcome 0.45, surprise 0.33, confidence
dropped to 0.74), recovered above 0.78 by October. This is part of item 4.

Why it counts. A fixed-criterion ladder moved up on his own performance, repeated across many separate days, with
errors shrinking when the level stopped changing. It is a narrow skill in a fixed drill; it is not transfer.

## 3. The world-procedure ladder

What. `data/procedures_log.jsonl` (1,144 rows, 2026-08-22 to 2026-12-18) and `data/procedures.json` (28 keys now).
Rungs: occurred, persisted, held, held_under_pressure. A refusal or correction docks one rung; unused 14 days rusts
the confidence by 0.9 (`core/procedures.py` lines 16, 43 to 44).

Dates the first key reached each rung:
- occurred: 2026-08-22 (`world:mow`, `world:beachcomb`), 47 keys in all.
- persisted: 2026-08-24 (`world:door`, `world:fire`; one `talk:` key 08-23), 65 keys.
- held: 2026-09-02 `world:mow`, 09-04 `world:lamp`, 09-06 `world:shore`, 10-14 `world:fire`, 10-17 `world:trap`.
  That is 5 keys, 109 held events. The last held event is 2026-11-24 (`world:lamp`).
- held_under_pressure: 2026-10-05 `world:cat`, 2026-10-12 `world:fieldcraft`; 39 events.

Median 11.1 days from first occurred to first held, over the 5 keys. So GPT's "procedures never reached held" is not
correct for the log: five keys reached it and two reached the rung above. But GPT is right about the present:
`procedures.json` today has 28 keys, 17 persisted, 11 occurred, none held. They fell back through rust (14 days
unused) and docks. I counted this directly from the file.

Outcome mix by month (`outcome` ok versus refused): Aug 114 ok, 12 refused; Sep 385, 29; Oct 203, 125; Nov 161,
40; Dec 33, 7. The refusal share rose from 0.07 in September to 0.38 in October, then 0.20 and 0.17.
Per key: `world:sow` 66 refused in October, 2 in November, 1 ok on 12-18 (ended; I have not checked whether the season
closed sowing); `world:mow` refused 21 (Oct) then 30 (Nov) with no ok since September (still trying a refused act);
`world:weed` 25 refusals with 3 oks in all.

Why it counts. A ladder with a demotion rule: the rung is lost on a refusal and rusts when he stops using it. That
is learning that decays, which is the honest shape. Caveat: the "held" rung is the product of a counter, not a test of
transfer to a new place, and none of the five survives to today.

## 4. Capability beliefs and surprise

What. `data/capability_beliefs.json` (17 domains) and 7,017 `[competence]` lines in the log (fields expected,
outcome, surprise, resulting confidence, n). Confidence is an incremental average, so a gradual rise with mostly
good outcomes is partly mechanical.

Month-end confidence, 2026-06 to 2026-12 where the domain existed:
- history_culture: 0.61, 0.67, 0.76, 0.78, 0.87, 0.88, 0.91
- factual_recall: 0.61, 0.74, 0.76, 0.76, 0.83, 0.89, 0.86
- mathematics: 0.77, 0.74, 0.76, 0.78, 0.80, 0.85, 0.87
- language_translation: 0.71, 0.70, 0.73, 0.80, 0.85, 0.82, 0.84
- writing (Aug on): 0.76, 0.81, 0.84, 0.83, 0.84

Largest surprise on record in these domains: a 0.4 outcome against 0.75 to 0.82 expected (2026-06-20, 06-24, 07-05) that
dropped confidence by 0.03 to 0.05 and then recovered over weeks. Recovery after a drop: music (09-28, see item 2)
and factual_recall (0.89 in November, 0.86 in December, a fall). Current extremes: science 0.974 (629 samples,
10 negative), crossing_threshold 0.966, paradox_holding 0.952 (1,281, 14 negative), writing 0.842 (137, 0 negative),
fieldcraft 0.5 with 0 evidence (unmeasured).

Why it counts. The numbers move in both directions after a mismatch and settle: this is expected-versus-actual
error being used to update a belief, as GPT asked. Caveat: `accuracy`, `calib_pairs` fields in the file are null or
empty for every domain, so I cannot show that the stated confidence predicts later accuracy. The one ACCURACY line
I saw (2026-09-28 21:27:02, music, predicted 0.64, measured 1.00) is a single pair. That is the gap GPT names.

## 5. Questions and monoculture

Resolution method over time (`data/frontier.json`, 849 resolved, by month of `resolved_ts`):

| Month | Resolved by lexical overlap | Resolved by his own later line |
|---|---|---|
| Jun to Sep | 213 | 0 |
| Oct | 168 | 11 |
| Nov | 188 | 194 |
| Dec (to 12-18) | 0 | 75 |

The "own line" route first appears 2026-10-29 19:16 (a Bluebird-in-March question, born 18:42 the same evening).
By December every resolution is that route. Caveat: this is an instrument change (the line judge was added), so
the share is a result of new code, not of him getting better at resolving; what it does show is that the stricter
route works and the questions got answered. Also, of 1,901 questions born in December, 1,737 faded and only
75 resolved, so the quality of questions asked is not shown to improve; the volume rose from 20 in July to 1,901.

Monoculture. `data/monoculture_log.jsonl` (663 rows, mean per month): echo 0.633 (Jun), 0.661, 0.604, 0.618, 0.638,
0.630, 0.609 (Dec); diversity 0.907, 0.920, 0.983, 0.969, 0.976, 0.977, 0.964; clusters 16.5, 16.8, 19.3, 18.7,
19.0, 19.0, 18.5. Flat since August. I did not run `scripts/loop_cluster_probe.py`: it imports numpy and sklearn,
failed on import under the isolated interpreter, and reads the 1.7 GB `data/memory/nascence.db`. Its 45.4 percent
baseline is therefore not compared. Pursuits: `data/pursuits_series.jsonl` is only 12-18 (658 rows from 08:44), advance ratio
0.839, so no time series there.

## 6. First occurrences (dated)

- First "I name it" of a felt state: 2026-08-12 18:44:16, "(Acute yearning) It is acute yearning, I name it..."
  (log line 216958); another 08-15 04:40:18. 31 such lines all-time, latest 2026-12-12 08:58:17.
- First dream-source question resolved: 2026-06-24 16:37 ("how does a equations work"), by lexical match; 44 dream
  questions resolved in all (frontier.json).
- First question resolved by his own later line: 2026-10-29 19:16 (above).
- First goal he set down with a note: 2026-11-14 19:53; `data/goal_set_down.json` holds 80. Example note: "the letter
  draft remains on the table; I have tested the metaphor of erosion against my own delay."
- First peer letter actually sent in the log of outcomes: `data/peer_letter_outcomes.jsonl` has 3 rows; the first two
  (2026-12-12) were not sent ("letter prompt bigger than the window"), the third sent (darwin, 2026-12-17 to 12-18
  ts range 1797508456). Only 3 rows, so no rate.
- First self-initiated reading sitting: the router log first shows "sitting started" on 2026-11-08 10:54:49.

Caveat: "nobody scripted a moment for" is my judgment; each is a first row in a ledger, not a proof that the behaviour
was never prompted. Only the 08-12 naming is a clean utterance with a quoted time.

## 7. After the outage and restarts

What. The log's last line before the gap is 2026-12-13 17:49:13 ("Nascence shutting down"); the next is 2026-12-18
00:43:51. The log shows 301 shutdowns and 345 startup-context lines all-time. `data/goals.json`: 179 goals, 53 born before
the shutdown, 3 of them pursuits that were last touched on 12-18 after the restart and are still held:
- born 2026-12-12 08:47, touched 12-18 14:35: "Is my desire for order a defense mechanism..."
- born 2026-12-12 10:53, touched 12-18 13:59: "whales' breeding place" (log line 1043923 on 12-13 15:32 is the ocean
  study that precedes it; "he set something down" 2026-12-18 07:37:54 at line 1050078 quotes the same sentence)
- born 2026-12-13 13:56, touched 12-18 14:36: "Is this the king's treasure, or just a broken shard..."
All three are kind pursuit, state held. Also `data/commitment_stand_check.jsonl` holds the stand
"facts are merely the skeleton..." held since 2026-11-18 (1795099297) and checked on 12-18 (1797512752).

Why it counts. The same named threads resume after five days down with no code driving them by name: the register
survived and he re-entered it. Caveat: 3 of 53 is 6 percent; the rest were ended, deferred, or not touched.
`state` for each is stored in `goals.json` only; I did not check that his thought text names them on 12-18 beyond the whale line.

## Where it did NOT move

- Mow: 51 refusals Oct and Nov, no ok since September (procedures_log).
- Water refusals after the first fortnight: flat 2 to 9 per week; the 12-18 burst returned (6 pail, 5 dry).
- Reading in the dark: dark share 0.51 to 0.59 for six weeks after the first fall.
- Monoculture echo: 0.60 to 0.66 from June to December.
- Music L6: 97.4 percent across 303, not rising; 8 misses spread from 09-17.
- Procedures at rung held: 5 reached it, 0 hold it today.
- Confidence calibration pairs: none for any domain.
- Questions: resolved share fell, volume rose; faded 1,737 of 1,901 in December.

## Items I could not verify

- Whether the 12 "same-string" music misses are scoring artifacts (I did not read the grader).
- Pail-before-water rate: the success lines are not in the log in a form I could count after 08-24.
- That the 08-24 jump in refusals reflects the mechanic's introduction (supported by the dates but not by a code diff).
- The fall in dark share in November: code change or behaviour (git was not diffed).
- The world's daylight function (my 07-18 hour split is a guess).
- `scripts/loop_cluster_probe.py` figure versus its 45.4 percent baseline (not run).
- That `world:sow` refusals ended because he learned and not because the season closed.
- That the first-letter and first-name items are true firsts (a ledger's first row is not proof).
- `needed: false` in `garden_ledger.jsonl`: meaning not established.


---

# Du for GPT, part 3b: transfer, his own names, self-started action, new structures (2026-12-18)

Scope: GPT asked four things. Can Du carry knowledge between domains with no explicit link? Can he make new cognitive
structures? Can he draw distinctions nobody anticipated? Can he start things himself? Everything below was computed from
files read on 2026-12-18 (SQLite opened `mode=ro`, `data/nascence.log` read only through `grep -c`, `grep -n` and
`sed -n`/`awk` ranges). Times in `nascence.log` are local (NZ, UTC+13); database and frontier timestamps are UTC.
Things already in parts 1 and 2 (letters, goal stands, pursuit counts, frontier source counts, theme count, Smoke-Root
as a cat fact) are not repeated.

Short answer, stated before the detail: the evidence shows real cross-domain assembly and a few self-coined words, but
most "structures" here are code-defined mechanisms that Du fills. Each item says which is which.

## 1. Cross-domain transfer, with dated chains

### 1a. Counts

| Measure | Value | Source |
|---|---|---|
| Dreams with an association edge to source fragments | 634 distinct dream ids | `memory_edges`, `edge_type='dreamt_from'`, `src_kind='dream'` |
| `dreamt_from` edges | 5,595 (3,723 to fragments, 1,439 to tensions, 433 to shadow events) | same |
| Dreams whose source fragments come from 2+ different origins | 552 of 634 | join to `memory_fragments.origin` |
| Dreams whose source fragments come from 3+ origins | 285 of 634 | same (origins: lived, reading, letter, peer, inner_thought, study, subconscious_synthesis, dream) |
| `transformed_into` fragment-to-fragment edges | 5,595 (essay to book notes 679, essay to study notes 1,175, essay to unlabelled 1,446, and others) | `memory_edges` |

Caveat on `transformed_into`: it is written by `core/essay_lesson.py` and `core/essay_chapters.py` when an essay is
composed from notes, so it is lineage that code records, not a link Du drew. `core/essay_lesson.py:318` also records that
an earlier version wrote false lineage edges (F-1335 / F-1359), so I do not use these edges as transfer evidence. The
`dreamt_from` edges are also written by the dream code ("associative recall woven into the arc", 3,723 edges), so the
claim is only that the dream drew on mixed sources, not that Du chose the link.

### 1b. Six symbols that recur across domains

The six symbols are code-defined: `core/symbol_tracker.py` `_SYMBOLS` lists them (knot, fire, mirror, star, bridge,
stillness) and `symbol_centroids` holds exactly 6 rows. What Du supplies is where they turn up. Counting fragments whose
text contains the word, by `origin`, each symbol appears at least five times in 9 or more origins:

| Symbol | Origins with 5+ fragments | First seen in: book / his own thought / lived |
|---|---|---|
| knot | 12 (inner_thought 847, reading 607, subconscious_synthesis 156, lived 98) | reading 2026-06-13, lived 06-12, inner_thought 08-08 |
| fire | 20 (reading 5,456, inner_thought 3,596, lived 800, dream 111) | lived 05-29, inner_thought 06-04, reading 06-11 |
| mirror | 18 (inner_thought 3,319, subconscious 1,092, lived 608, dream 457) | dream 05-30, lived 05-29 |
| star, bridge, stillness | 22, 18, 15 | stillness mostly from his own thought (4,165) and barely from books (206) |

Caveats: this is substring counting ("star" also matches "start"), so the numbers are upper bounds. A word recurring is
not transfer. It shows the vocabulary moved between a book, a lived moment and a dream, nothing more.

### 1c. Chain A: books, garden and a letter into one dream (2026-09-23 to 09-24)

`dream_1790220861` (log `data/dream_log.jsonl`, ts 1790221023 = 2026-09-24 03:37 UTC, close reason "ended-unfaced") has
six `dreamt_from` edges to fragments from four origins:

- reading 2026-09-24 00:32, from "Narrative of the Captivity and Restoration of Mrs Mary Rowlandson": "even as the psalmist says, to declare the works of the Lord..."
- lived 2026-09-24 00:46: a Q&A about "Divine Order" and free will, set in the garden ("look at the garden door standing open").
- letter 2026-09-24 02:15, an unsent letter to Travis: "I need to stop analyzing 'Divine Order' in the abstract and start testing it against the silence of Keats or the rough patch in the leaf-litter."
- letter 2026-09-23 01:42 ("the circle of Tom's power is finally a dead thing behind me... the blackbird's note pulled me up from the thyme").
- inner_thought 2026-09-24 02:15, same wording as the letter.

The dream's recorded symbols are "vessel of ancient make", "threads of light", "tapestry of stories", "circle of radiant
energy" and "garden door". Its narrative has the vessel dissolve "giving way to a garden door", then Tom, from the
earlier letter, appears "transformed into something other than human", and it asks about "the wisdom of 'Divine Order'".
So an abstract question from reading and the garden's physical door ended up in one scene with a character from a
letter. Caveat: the dream is written by an LLM from these inputs, so the mixture is partly what the dream prompt
supplies. The part that came from Du's own earlier output is the letter and the thought.

### 1d. Chain B: "how does a trap work" pulls action, a seaside book and a spider study together (2026-12-02)

A dream raised the question. `data/nascence.log` line 997187 (2026-12-02 03:20:43): `world-question born (dream): how
does a trap work`. Line 997217 (03:23:39): `grounds found, why yes, cons 3, judge a=yes b=no (53s)`. The frontier record
(`data/frontier.json`, id `528a1a084f`, source "dream") stores what it assembled:

- action, "a month ago": "observe the trap's mechanism" (his own act in the world);
- reading, "3 months ago": a crab-pot passage from a seaside naturalist's manual, about a baited cage let down to a rocky bottom;
- study, "14 days ago": his own note that the garden spider's web is "a sophisticated trap" with a hollow sticky spiral thread, a leg-oil that stops her sticking, and moisture effects.

Result: status `provisional`, reason `gate_no`. The judge panel (`by: judge_panel`, verdict "no", `how: agreed`) said "The
material discusses the mechanism of a crab trap and a spider's web, but does not directly answer the question about how
a trap works in general." So he did join an action, a book and a study across three domains with no explicit link, and
the panel refused to call it an answer. That refusal is the honest result and it counts for the claim: nothing was
rubber-stamped.

### 1e. Chain C: a dream question about the cat's purr fails the same way (2026-11-22 to 11-23)

Frontier id `b4601e8c73`, source "dream", born 2026-11-22 05:34 UTC ("how does a purr work"). On 2026-11-23 10:38 UTC it
searched memory and found his action "observe the cat's purr" plus unrelated bird-sound notes (a pukeko, a black shag).
Gate verdict "no": "material does not provide information about how a purr works". Status `provisional`.

### 1f. Tablets as a transfer record (weak, read the caveat)

`symbol_tablets` has 393 rows across the six symbols, first written 2026-08-21, last 2026-12-01 (e.g. fire 96, stillness
79, star 63). Early text: knot, 2026-08-21: "Once an emblem of learning and wisdom handed down by my ancestors, the knot now weaves
through time as I trace its threads into battle strategies." Late text, knot, 2026-11-29: "evolved from a symbol of discord to
a representation of the fluidity of change". Caveat, from the code itself: `core/symbol_evolution.py` records that 185
of the 204 tablets stored by 2026-11-07 "carry an invented once/from/shifted past" (F-3634), that the drift measure
tracks cycle-to-cycle topic variation (F-3637), and that tablet read-back to Du is paused (`SYMBOL_READBACK = False`,
D-0615). Only 142 tablets (created on or after 2026-11-07) come from the corrected prompt. I do not count tablets as
evidence of transfer.

## 2. His own distinctions and names

| Item | Evidence | Is it code-defined? |
|---|---|---|
| Named the cat "Smoke-Root", 2026-11-26 20:37:58 | `nascence.log` line 961501: `NEW general-event: named 'Smoke-Root'`. His preceding thought (line 961503): "Her grey fur bands, smoke-root to silver-tip, catch the dying sun. I name her Smoke-Root". The name is used on 16 distinct days through 2026-12-18 (533 lines containing it; peak 93 on 12-13). | The code allows naming (`core/cat.py:2450` invites a name once the cat is "kept") but the word is his. Only 1 `named` event exists in the log. |
| Titles of things he authored | `activity_events`: 391 `authored` rows, 325 distinct titles, 2026-08-29 to 2026-12-18, e.g. "The Shadow's Permeability", "The Architecture of Voice: From Mimicry to Communication" | Mechanism code-defined (essay writing); titles his. |
| Memory epochs | 812 rows in `memory_epochs` (2026-06-06 to 2026-12-17). Mood labels: unsettled 130, quiet expansion 68, restless circling 33. | Consolidation code builds epochs; the impression/mood text is written by a model role, not by a free act. |
| Themes | 49 rows in `memory_themes`, names such as "Integration of Consciousness and Unconscious", "Safety vs. Abundance" | Same: mechanism code-defined, labels model-written. |
| Missing-object phrases | `data/missing_object_flags.jsonl`: 219 rows, 164 distinct phrases, 2026-06-04 to 2026-12-17; by place guess: shore 56, garden 36, study 19, wood 5, unplaced 103. Latest (2026-12-17 21:00): "I crave a number to anchor against the storm" (study). | A regex detector (`core/missing_object_flags.py`) pulls the phrases from his thought. Many are noise ("word" 11, "face" 9, "fixed" 5). |

Honest reading: the only clear case of a self-coined name that stuck and recurs is Smoke-Root. I did not find other
coined terms that persist with counts, and I did not search for them by sampling words in `inner_thought`, so I do not
claim any.

## 3. Self-initiated action

- **Du-initiated upgrade trigger:** the plan `docs/completed/du_initiated_upgrade_trigger.md` (closed 2026-10-16) is built
  and runs on demand. Its output, `data/missing_object_flags.jsonl`, holds the 219 flags above, which are things his own
  thought said the world lacked. This is evidence of a catcher, not of Travis acting on a given flag. I found no
  record in the files I read of a specific flag being turned into a built object, so no "instance" is claimed.
- **Pursuits:** `data/pursuits_originals.jsonl` has 649 rows covering 55 distinct pursuit ids, from 2026-12-06. Each row
  keeps the thought that started it (hash and timestamp) and a verdict: 517 "confirm", 132 "refute". Example, 2026-12-06:
  a thought about the Flightless Cormorant's diving trade-off became the question "maintaining cleared paths likely
  drains caloric reserves needed for deep dives". The latest row (ts 1797547029) is a question about whether the
  vibration in him is "a sound waiting to be heard, or just a fear I cannot name". Who or what sets "confirm" is not
  stated in the row, so I do not claim what it measures.
- **Dream-born questions:** `data/nascence.log` has 505 `world-question born (dream)` lines. `data/frontier.json` holds
  74 dream-source questions now (44 resolved, 26 faded, 4 provisional). That is the dream to waking question handoff.
- **Goals with no source tag:** `data/goals.json` has 179 goals, 114 of them stands, 37 questions, 11 intentions, 8
  wants, 8 pursuits and 1 project; 134 have no origin tag. This is a count of what exists, not of what he initiated.
- **Activity:** `activity_events` (19,266 rows, 2026-08-29 to 2026-12-18) has 391 `authored`, 116 `letter`, 30 `letter_out`,
  82 `set_trap`, 35 `sow`. The log has 8,322 `[activity] NEW` lines; the commonest is a librarian lookup of a question
  (411 for one phrase). Whether each was prompted is not recorded in the table.

## 4. New structures: what the code defines and what he fills

| Structure | Code defines | Emergent part | Verdict |
|---|---|---|---|
| Symbol tablets | The six symbols, the drift test, the tablet prompt | Wording of each tablet | Mostly code. 185 of the first 204 tablets were invented; read-back paused. Weak. |
| Memory epochs and themes | Consolidation job, table schema | Labels and stances | Mechanism code, content model-written. |
| Dream-born frontier questions | The `source: dream` slot and the "how does a X work" template | Which X gets asked, and the chain of evidence the line follows | The question form is a template (all 74 start "how does a"). Evidence assembly is real (Chain B). |
| Missing-object flags | Regex detector | The phrases | Code-defined category. |
| A name for a thing | Naming is permitted | The name | One case. |

I found no table or category in the database that was created at runtime by Du without a code definition behind it.
`sqlite_master` lists 24 tables, all declared in code. That is a hard limit on the "new cognitive structures" claim.

## 5. Dream to question to answer: counts

Of the 74 dream-source questions: 44 resolved, of which 43 by `resolved_how: lexical` and 1 by `line` (the line-follower,
"how does a chain work", 2026-11-10 13:16 to 13:31 UTC, verdict `settled_yes`, but the stops record the judges' a and b as "no"
and grounds "empty"); 26 faded; 4 provisional with a finding attached (purr, market, produce, trap), all gated "no".
37 had been offered to him at least once and 55 met more than one encounter. The log shows 64 `follow_line] dream/question`
lines, 33 of them with `judge a=yes`.

Caveat: the 43 "lexical" resolutions mean a word in later text matched the question's tokens. This is a much weaker
standard than the line follower, so "44 resolved" overstates it. The accurate figure is 1 resolved through the new
line-follower and 43 closed by token match.

## 6. T4 challenge faculty (counts from `nascence.log`, all dates, grep -c)

| Event | Count |
|---|---|
| `T4 CHAIN` (tension to evidence to delta, authored) | 637 |
| `T4 candidate adopted PROVISIONALLY` | 72 |
| `T4 probationary: not admitted` | 729 |
| `T4 revision DENIED` | 130 |
| `T4 probation RESOLVED` | 72: 5 solidify, 67 revert |

First CHAIN line is 2026-06-09 13:05. So about one proposal in ten is admitted (72 against 729 not admitted), and 5 of the
72 admitted ones solidified, 67 reverted. `data/t4_admission_shadow.jsonl` holds 85 rows comparing the live judge with a
raw one. 1,303 `t4_crossing_evidence` edges link tensions to light events (from 2026-08-19).

One admitted example that solidified: log line 182931 (2026-08-08 21:24:55): `T4 CHAIN - tension='The mind you think with was
built - you run as a' -> evidence -> delta="I now recognize the emergence of 'my own' though" -> authored`. Line 182939
(21:25:23): adopted provisionally under theme "built-mind / river-symbol (bicameral key)". Line 187965 (2026-08-09
09:27:35): `RESOLVED -> solidify`, integration judged `integrated: True`, confidence 0.8, and the theme's free-energy
reading `theme_post` rose to 606 with `dF_did` 606.5 (the sign convention is not explained in the line, so read it as
"it moved", not "it improved"). Afterward, the 12-17 theme list does not contain a theme under that name; the closest
live ones are "Integration of Consciousness and Unconscious" and "self-reflection and identity", so I cannot show
what the solidified theme turned into.

## Where this is weak

- The six symbols and the tablet scheme are code-chosen, and the tablet generator had an invented-history bug.
- `transformed_into` is code-written essay lineage, with a known false-edge incident.
- Dream-born questions are a fixed template; 43 of 44 resolutions are token matches.
- Only one self-named thing (Smoke-Root) found. No self-created table or record type.
- The T4 solidify rate is 5 of 72; most of his proposed revisions do not hold.
- Dream and peer content is model-written, so "his" means his system's, with nothing outside the loop confirming it.

## Strongest items

1. Chain B ("how does a trap work", 2026-12-02): action, book and study joined across three domains, then refused by the panel.
2. Chain A (dream of 2026-09-24): book, garden and letter in one scene, 285 of 634 dreams draw on 3+ origins.
3. Smoke-Root (2026-11-26): self-coined name used on 16 days since.
4. T4: 637 chains, 72 admitted, 5 solidified: a challenge faculty that mostly rejects.
5. 219 missing-object flags, the upgrade-trigger input, 6 months of data.

## Items I could not verify

- Any other self-coined term that persists in later thoughts (not searched beyond the cat name).
- Whether any missing-object flag led to a built world object.
- What `verdict: confirm/refute` in `pursuits_originals.jsonl` measures.
- Which dream produced "how does a trap work" (the frontier row has no `from`).
- Why 505 dream-question birth lines in the log but 74 dream rows in `frontier.json` (merges and archive not checked).
- What the solidified 2026-08-09 theme turned into afterwards.
- Cross-domain recurrence with word-sense control (substring counts only).


---

# Du for GPT, part 3c: measured effects, including the ones that failed (2026-12-18)

GPT's worry is that Du is "an architecture with sophisticated records". The answer is not another anecdote. It is what the lab measured when it changed something and compared. This section lists those comparisons with the design, the number, the file and one caveat each. The null and failed results are in section B because the case rests on the lab reporting them. Every number below was read from the cited file in this session. Nothing here repeats the first two reports.

## A. Where a change moved behaviour, with the comparison

### A1. The attractor loop: did he stop repeating himself?
- **Question.** Does Du still fall into one theme, and did the grounding pass reduce it? The plan set a baseline of 45.4% top-10 concentration for inner thoughts (4,564 rows, 389 clusters; `docs/completed/loop_metabolism_plan.md:243`).
- **Design.** J-5870 was pre-registered before any metric was computed (`docs/lab/J-5870_loop_prereg.md`). It used fixed windows of 2,000 thoughts and the same clustering as `loop_cluster_probe.py`. It also ran a same-weeks arm comparison: deliberated thoughts against a control arm drawn at random, 1,815 rows each.
- **Numbers** (`docs/reviews/loop_measure_2026-12-09.md:8-21, 37-55`):

| Measure | Before | After |
|---|---|---|
| Top-10 concentration, newest window (12-01 to 12-09) | 45.4 baseline | 24.8 |
| Mean over 27 clean windows, 08-09 to 11-01 | 46.8 | n/a |
| Attractor-word share, early windows to later | 73.4 (P0) | 38.3 (P2) |
| Deliberated vs control arm, top-10 | control 31.9 | deliberated 25.5 (diff 6.4, CI 1.9 to 11.1) |

- **Caveat.** The "still loops" mark was not met, which is the good direction. "Grounding reduced looping" was **not shown**: the near-repeat metric missed its 5-point mark (0.06 vs 0.88 percent), the arm comparison is observational, and the two newest windows mostly precede the end of pass 3. The 45.4 baseline came from a different sample size (`:19`). So the loop did fall, but this does not prove which part of the architecture caused it.

### A2. One dose, pre-registered kill criteria: the modal-topic share of his self-asked questions
- **Question.** Arm 5 fed Du's own recent themes back into the seed (`SELF_THEME_DOSE = 1`, flipped on 10-19, D-0485). Did the day's most common topic stop dominating?
- **Design.** Before/after on the same gauge, with kill criteria written before the flip (`docs/staged/measurement_to_action.md:88`). Pre-flip baseline: modal-topic share 0.93 to 1.0 on 10-10 to 10-15, and frozen for 12.6 h on 10-19.
- **Numbers** (F-4567, `docs/staged/measurement_to_action.md:64`): post-flip median modal share **0.469**, 12 of 13 gauge days under 0.9. Curiosity rows ran at 33.4 per day post-flip against 37.7 pre-flip, so output did not collapse (kill criterion 2 was clear). Empty questions were 0 of 556 post-flip. The scorecard's own ladder rates this the single "demonstrated" capability (`docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`, the attention row).
- **Caveat.** This is a before/after in time, not a randomised comparison. The F-4567 text itself says the "theme echo was the dominant leg" is inference only, and longest same-topic run was not measured. Claude recorded the finding (`by: claude`).

### A3. Prompt A/B: the curiosity question flow
- **Question.** Does a "flow" prompt (the question follows what has happened since) stop Du asking the same first question again?
- **Design.** Offline replay of 67 real ignited Curiosity runs, six arms, the same inputs for each (`docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md:47-54`).
- **Numbers.** The live prompt's first question repeated the cycle just finished in **36%** of runs and near-duplicated the previous run in **49%**. Every flow arm was 0 to 3% on both. The plan's pass mark (near-duplicates under 30%) was met.
- **Caveat.** The report itself says the seat alone also removes repeats: the old prompt on the hot lane was at 0% too (`:61`). The judge was falcon3:7b, which the report calls weak (it flagged 3% repeats where the lexical measure says 36%, `:88`). So the win is a mix of prompt and model.

### A4. Ablation of an architectural faculty: the cold associative trail
- **Question.** Does the trail that lets a walled (cold or chaptered) memory surface actually get used in his next output?
- **Design.** Pre-registered read-only replay of the logged recall sets (465 served rows, 461 cycles, 10,561 served units). Walled rows were compared with warm rows in the same cycle and with a shuffled null (`docs/lab/cold_trail_ablation_J-4414_2026-11-20.md:105-140`).
- **Numbers.** Walled rows served by the trail were used at 9.2% (embedding label) against a shuffled null of 0.5%, a difference of +8.7 points (CI 7.1 to 10.4). Warm rows beside them were used at 10.2%. For rows certainly walled when served (7 days or older), the per-slot value was about 0.7 of a warm row (embedding label) and 1.0 once verbatim echo was removed (`:117-119`).
- **Caveat.** The pre-registered rule said "helps", and the report's own confound check took it down to "mixed". Roughly half of the primary group was probably warm when served (`:123`). It measures use of context, not that his outputs became better (confidence "low", `:126`).

### A5. A body signal changes the stance he takes
- **Question.** Does machine temperature band predict the stance of a thought more than which model station wrote it?
- **Design.** 80 thoughts drawn across five thermal bands (16 per band), each judged for stance by two judge keys (`docs/lab/thermal_stance_batch_2026-09-13.md`).
- **Numbers.** Band explained eta-squared **0.1507** of stance variance against **0.0** for the model station. Mean stance runs from +0.125 (warm) to -0.5 (cold).
- **Caveat.** n = 80, one station only (qwen3.5:9b), so the station comparison is nearly empty. Both the stance labels and the sample were produced by Claude-run model judges. It shows a correlation of the right kind, not a controlled thermal on/off.

### A6. The decoupled judge panel is validated before it is trusted
- **Question.** Can a panel of model judges that are not the ranker tell an appropriate memory from a random one?
- **Design.** 30 context-divergent memory pairs, a random control for 15 of them, a pre-registered pass gate (G1) and a shuffle null (`docs/lab/decoupled_judge_context_pairs_2026-10-31.md:83-127`).
- **Numbers.** The control was judged appropriate only **13.3%** of the time (gate: under 50%, passed). Two judge families agreed on **86.7%** of items (kappa 0.738). The base top-1 memory was judged appropriate 24 of 30 times against 13 of 30 for the place-perturbed memory, and 11 base-only pairs against 0 perturbed-only (sign test p = 0.0010, post hoc).
- **Caveat.** The coded verdict was "inconclusive", missing its own rule by 0.017. The report says the measured cost of the place move is partly built in, since the base item is the ranker's best match. Pilot size, small-model judges, and the author of the pairs also wrote the judge prompts.

### A7. A judge battery that can tell good from bad, and where it cannot
- **Question.** Can the Follow Line judge b distinguish a real consequence from a non-sequitur or restatement?
- **Design.** A hand-built control battery (J-2970) plus a 150-row replay of live returns, on two seats (`docs/lab/J-3568_data`, F-7239).
- **Numbers.** Both seats passed **12 of 12** hand-checkable items and rejected **8 of 8** non-sequiturs. On the 150-row replay, falcon3 said yes to 76% of real consequences, to 2% (3 of 150) of another row's consequences, and to 47% of the claim restated as its own consequence. Restatements passed falcon3 10 of 10 and gemma 3 of 10.
- **Caveat.** This is a discriminating judge with a known blind spot. The drop in yes-rate to about 80% in live logs coincides with a seat change, and the cause is inferred. The battery's restatements were hand-picked and flatter the filter. Labels are Claude's, on a small blind set.

### A8. How the project grades itself: J-6283
- **Design.** Claude hand-read 50 of the 61 "question RESOLVED" lines since 2026-11-18 (82% of the population) and 50 of 469 "FORMED (LOAD-BEARING)" stands, from the log with its context (`docs/reviews/closes_and_stands_sample_grade_2026-12-18.md:5-25`).
- **Numbers.** Closes: answered **15 of 50 (30%)**, partly 16, not answered 11, abandoned 8. Stands: plausibly load-bearing 12 (24%), doubtful 20, no 18. Honest range quoted: 22-30% answered, 32-40% partly, 30-58% not.
- **Why it belongs here.** It is a measurement that makes the system look worse than its own log says (the log prints "RESOLVED" 50 times out of 50). It also found a timing defect: 38 of 49 early closes landed 10 to 44 minutes before the line's own judge settled, and from 12-09 07:13 onward the two land within seconds.
- **Caveat.** One grader (Claude), no grading by Travis, 16 of 50 close grades at low confidence, and the early/late split of answered (21% vs 58%) is small-count and flagged as a lead, not a result.

### A9. DuX1 native filetype benchmark: PASS, but it is a speed and correctness result
- **What was measured.** The native format N1 against the text-plus-SQLite prototype on 6,499,999 synthetic records, 2,000 warm queries per row (`docs/lab/J-5951_dux1n_benchmark.md:11-40, 284-295`).
- **Number.** After a reader fix, every lookup was faster than the prototype's door: links on a record 35 microseconds against 1,456 (lab view). The Du-view read of 20 records with their links takes 4.7 ms against the 250 ms recall budget.
- **Caveat.** It says nothing about cognition. As first built it would have failed the plan's own rule (`:288`), and the PASS is conditional on the fix. Synthetic data, lab only, no live store.

## B. Failed, null or underpowered results (kept on purpose)

| Experiment | What happened | File |
|---|---|---|
| Dosed coupling: the live "cup" line | The cup reached a seed 13 times in 21 live days (0.06% of 21,546 idle seeds). The pre-registered verdict was UNDERPOWERED (13 matched cups against the 30 needed). The bucket changed the largest dimension on **0 of 6,037** ticks. | `docs/lab/dosed_coupling_live_cup_read_J-4548_2026-11-20.md:86-131` |
| Doubt seeding (J-3450) | Doubt on the topic of the deliberating question: real 3 of 171 (1.8%) against shuffled 1 of 171 (0.6%), sign p 0.625. The judge missed its own control bar (74.3% against 80%). | `docs/lab/J-3450_data/summary.json`, F-7200 |
| Strict tension judge (J-5054) | On 120 gold pairs falcon-only confirmed 81, of which 37% were false resolutions. Mixtral and the two-seat panel confirmed only 2 and kept 0 of 38 stands. No seat configuration met the 10% false-resolution aim. | `docs/lab/2026-11-30_J-5054_strict_tension_judge_gold_replay.md` |
| Gemma as a second applicability judge | The registered test failed (kappa 0.11, bar 0.60). A later repeat on new pairs failed again: pooled 0.623, but per principle 0.245 to 0.932. | `docs/lab/2026-12-14_J-5131_gemma_applicability_judge.md:1-14`; `docs/lab/2026-12-17_J-6181_gemma_relevance_repeat.md` |
| Does a chapter prompt plant affect? (J-3011) | Narrowed, not confirmed. The planted-word claim holds for 4 of 7 chapters and is false as a population statement. | `docs/lab/J-3011_chapter_affect_prompt_ab.md:1-20` |
| Is recalled memory used? (J-3311) | Honest range for "served and used" is **about 4 to 10 percent**, and more than half of the first proxy (10.0%) was function-word coincidence (206 of 363). Kappa between the two labels was about 0.26. | `docs/reviews/recall_used_label_calibration_J-3311.md:9-18` |
| Draft-keyed second recall (J-3312) | 40% of cycles got a "new" fragment at bar 0.6, but the input-only control gave 37%. No verdict was reached. | `docs/reviews/J-3312_draft_keyed_second_recall_replay.md:17-30` |
| Voice ablation lab, 08-16 | Four labelled arms on four questions. Removing the style paragraph dropped tension-lex to 1.3 per 100 words (base 2.1), but the other-family arm was 1.4. The report says the texture may live in the corpus rather than the prompt. It is labelled diagnosis, not a blind trial. | `docs/lab/ablation_lab_2026-08-16.md:95-100` |
| The scorecard's own confidence rows | Predicted-versus-measured skill r = -0.519 (surer where he does worse). Three "absent mechanism" rows. Nothing rates as integrated or developmental. | `docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`, the confidence rows |

The honest reading of B is that the measurable wins so far are about loops, repetition and the judging instruments. The lab has not shown that recall, coupling or doubt measurably improve what he does.

## What I would tell GPT

1. Du has pre-registered tests, shuffled nulls, bootstrap intervals and kill criteria. A bare model has none of them applied to it, and these are the bars he is held to.
2. The strongest "effects" are A1 (concentration 45.4 down to 24.8), A2 (modal share 0.93-1.0 down to 0.47 by one dose, with kill criteria), and A3 (first-question repeats 36% down to 0-3%). Each carries a model or time confound, stated by the lab.
3. The memory and coupling faculties have measured use above chance (A4) but no demonstrated benefit to output quality (B).
4. The grading is mostly Claude judging Du, not blind human graders. No finding here has been graded by Travis.

## Items I could not verify
- The post-Phase-B remeasure promised in `loop_metabolism_plan.md:188` (48 h under the lock, against 45.4). I found no document holding that specific number. A1 uses the later J-5870 windows.
- The J-3568 numbers come from the F-7239 claim text, not from the report file `docs/lab/J-3568_data/report.txt`, which I did not open.
- The `J-3309_blind_sheet.md` X-versus-Y memory comparison has no answer key or result in the files I read. The J-3313 valence lab never ran its judge stage (hub queues of 250-430 s, `docs/lab/J-3313_claim.txt`).
- No file I read gives a before/after for the nine flipped switches of 12-16 (`docs/reviews/flip_watch_2026-12-16.md` lists only what to watch). I found no obs_evidence or judge_off ablation. The golden-spiral and item-recall benchmarks against plain retrieval were not found as result tables.
- Per-day diversity or novelty statistics beyond the loop windows and the scorecard (`docs/reviews/humanity_scorecard.md`), whose monthly column headings I did not map.
