# Memory area: recommendations (2026-12-20)

For a future session with no memory of today. Research only: nothing was built, run or changed, no model was called.
Du was running. Read with `memory_research.md` (same folder) and the audit in
`docs/reviews/plan_audit_2026-12-20/memory_1.md`, `memory_2.md`, `memory_3.md`, `late_checks.md`.

Labels: **V** verified (I opened the file or ledger row this session), **A** taken from the audit (not re-checked),
**R** outside research as recorded in `memory_research.md` (opened/seen noted there), **I** my inference, **U** unknown.
No web search was run for this document.

Founder rules used here: build nothing; a failed test does not retire an idea; retire only if the idea cannot work.

## 0. Read this first

1. **Several "failed" results could not have passed or could not have failed.** They do not count against the idea.

| Result | What was wrong with the test | Label |
|---|---|---|
| Meaning keys (J-6251, F-7328) | The "right answer" was a random passage of the claim's book (F-7330). In 35 of 40 disagreements neither passage bore on the claim. | V |
| Features/labels do not beat wording (F-7144, R3) | The judging models saw text only: "No dates, origins, scores or ranker names" (R3_PREREGISTRATION.md). A feature about place, time or state cannot show value to a judge who cannot see it. Candidates were also taken from a top-200 by wording, and 1,696 of 1,800 were his own inner thoughts. | V (design), I (consequence) |
| 0 of 10 coordinates beat text (J-2535) | The label (co-recall) is itself produced by text-embedding recall (F-3369, recorded as an inference). | V (row) |
| Chord matching (J-3307, F-4782) | The thing predicted was the stored valence/arousal, which a census later found to be filled from a mood cache (F-6712; census window 11-07 to 12-08, the replay used more rows). | V (both), I (link) |
| Planted wrong-recall test (bar 28 of 40) | Only 19 to 23 of the 40 planted errors could be caught, so the bar was out of reach. | A |
| Lens usage reads | Score is cosine of memory to later thought. It rewards repetition and cannot reward correctness. | A, I |
| T2 spec's own measure | It counts a field the code hard-sets, so it cannot fail. | A |

2. **One fact the research file does not have** (V, `docs/reviews/memory_recall_changes_behaviour_J-6292_2026-12-18.md`):
   recalled passages do change what he **says** (12 of 20 hand-graded candidate chains, about 39 to 78%; one of them
   made him **wrong**, a cat marking given to a shag). No case was found of recall changing what he **does**.
   Whether he is more right for it has not been tested. Grades are one Claude reader's.
3. **A test for the area is already specified and part built**: J-6318 (open; V, job row and
   `docs/reviews/overnight_2026-12-18/J-6318_test2_harness_notes.md`). Arms: full memory, shuffled, removed, plain
   search, plus an oracle check. 96 draft items, not frozen; arms, grader and stage 0 not built. Do not design a second one.
4. **That test asks by name.** The founder's test for this area (`docs/staged/master_by_idea.md`) is: "A planted fact
   is found in a situation that needs it, not only when asked by name." J-6318 as written does not cover that (V).

## 1. The shared tests (write these once, use everywhere)

| Name | What it asks | State |
|---|---|---|
| T-ASK (J-6318) | Asked about his past, is he right more often with memory than shuffled / none / plain search? Key from event records, not the memory store; frozen; about 100 paired items for a 15-point gap (the spec's figure). | Specified, part built |
| T-NEED (new, to add to J-6318 as a second arm set) | Plant a fact through an ordinary event. Days later make a situation that needs it, never name it. Score the deed or the reply, with the fact present, held out, and swapped for another of the same age. Include quiet cases where the memory should stay away (false alarms). | Not written |
| T-SITUATION | Questions text likeness cannot answer by construction ("what else was there when...", "what did I do last time I stood here"). Key from the event log. | Not written |
| T-STAGE0 | Retrieval only: does the gold record reach the passages (his path vs plain search)? Cheap; needs the embedder and a Du-down lease. | In the J-6318 spec |

Rules for any memory result (I, from the failures above): a shuffled control; the answer key does not come from the
ranker being tested; the judge can see what the arm claims to use (date, place, source); items the method cannot
possibly solve are counted before the bar is set; D-0434 holds (results are for us, never shown to him).

## 2. Idea by idea

Verdicts: **sound** (keep), **sound, test wrong**, **unproven**, **failed**, **record only** (not an idea to test).

### 2.1 Memory should make him more right, not only more talkative
Plans: all; `memory_review_adoption` (M5), `memory_as_a_service`, `du_capability_assessment` (other area, owns J-6318).
- Verdict: **unproven**. Uptake in speech is shown; benefit is not (V).
- Tests so far: M5 cold-trail ablation (F-5303) measured use rate, not benefit (A). J-6292 measured word uptake (V).
- What would test it: T-ASK then T-NEED.
- Recommend: **combine**. One shared plan, "does memory help", whose only job is the harness and the pass marks. Other
  memory plans name their arm in it instead of keeping private gates.
- Would change my mind: T-ASK run fairly and A is no better than S (recalled content is not used) on a second seat too.
  That would fault the answering path, not the value of memory.

### 2.2 Find the right item by meaning, including what challenges a claim
Plan: `meaning_retrieval`. Also the M3 keyword channel in `memory_review_adoption`.
- Verdict: **sound, test wrong** (meaning keys); the plan itself already says the old key was wrong and lays out a
  judged pilot (V, lines 37 to 102).
- Tests: whole-text embedding recall@10 22.8 to 36.5 (A) is a real gain. The judged set in the plan is a good design:
  pooled candidates, unjudged never counted as wrong. It measures repeatability of a judge, not truth (the plan says so).
- Outside (R): one vector per text cannot return every relevant set. A follow-up (2603.29519) blames domain shift and likeness-is-not-relevance more than vector size, so a re-ranker or multi-vector arm is worth one arm, not a sure fix.
  "Bears on" (support/refute) is not the same task as "is alike".
- Recommend: **keep**, run the 30-claim pilot before any new arm; add one re-ranker or multi-vector arm and judge
  "find the same event" and "find evidence for/against" separately. Rerun meaning keys on the judged set; do not treat
  J-6251 as closing them.
- Would change my mind: on the judged set, a BM25 + vector mix plus a re-ranker adds nothing over today's vector.

### 2.3 World and reading material should get a seat when the question is about the world
Plan: `deliberative_retrieval_plan` (card says completed; only the observe probe exists, V by audit).
- Verdict: **unproven**, never tried. The probe found grounding missing in 197 of the last 300 world queries and nobody
  ruled on it (A).
- Test: the probe counts presence, not benefit. A test: T-ASK items of class "what I read", with and without a world seat.
- Recommend: **combine** into `meaning_retrieval` (and tell the knowledge plan). Correct the status: not completed.
- Also (A): about 8.5% of reading rows are warm and unfiled. Any retrieval claim must say whether filed and cold rows
  are searched.

### 2.4 Lens 1 and 3: graph diffusion, ensemble re-ranking
Plan: `du_recall_lens_upgrades`.
- Verdict: **unproven**. Effects about +0.01, -0.001 on a cosine usage score (A).
- Test: does not test the idea. No result on this score can promote or kill it.
- Recommend: **combine** as arms under 2.1/2.2; leave the shadow logs as they are. No new reading of usage deltas.
- Would change my mind: no gain on the judged set and T-ASK.

### 2.5 Lens 2: anchor recall with a true fact
- Verdict: **this mechanism is doubtful by design** (I); the idea is not failed. The fact is added as a text vector. The opposite fact did exactly as well
  (F-7148, difference -0.00005, V), but on the usage-cosine score that section 0 distrusts. A likeness vector is unlikely to
  carry whether a sentence is true, so this mechanism probably cannot anchor to truth. The wider idea (facts limit what is recalled, as a filter on state or date) is untouched.
- Would change my mind: retrieved sets for a fact and its negation differ materially on this embedder (not checked, U).

### 2.6 Typed links between memories
Plan: `memory_multiway_linking` (live).
- Verdict: **sound**. Outside (R): graph links help multi-step and whole-collection questions, often not simple lookups.
- Wiring fault, not idea fault (A): a learned-spring edge needs a peak of 1.08 to enter relational recall; the highest
  of 2,594 logged trails was 1.031. No read of "spring value" means anything until this is ruled on.
- Test: usage share (0.37 vs 0.39, interval covers baseline) cannot see the benefit links are for. Test on multi-step
  items (two records must be joined) inside T-ASK, with links on and off.
- Recommend: **keep**. Settle the threshold (ruling) first; `contradicts` edges (D-0114 revisit fired, no job; A).

### 2.7 Separate spaces (place, weather, feeling) so he can recall by situation
Plan: `cognitive_geometry`; the situational half of `tuples_in_a_new_light`; felt recall in `memory_as_a_service`.
- Verdict: **sound, test wrong** for recall-by-situation. It has not been tested. Every test so far scored against text
  likeness or text-only judges (see section 0). "Coordinates beat text at being like the text" did fail, and was never
  the right question.
- Real inputs problem (A): stored mood vectors are near identical (cosine 0.97), so a mood arm cannot work yet. That is
  the input, not the idea. Place and time are clean.
- What would test it: T-SITUATION, with a plain filter (same place, same time band) as the rival. If a filter does as
  well as a "space", use the filter (I; `item_recall` got its answer with a lookup).
- Recommend: **reshape** to "recall by situation", place and time first. Note: `euclidean_memory_plan` was not retired
  by R3. Travis ruled it retired-for-now earlier (D-0055, 08-28, after a felt re-grade), to reopen when the recall lenses or
  the edge-aware trail land; D-0259 declined to reopen; R3 only says it stays so. That is a parking with a reopen
  condition, not an idea retired (V). T-SITUATION would be a fair new re-test.
- Would change my mind: on T-SITUATION the features do no better than wording or a filter, with a judge or key that
  can see the situation.

### 2.8 Tuple compression and ghost tag-chords
Plans: `tuples_in_a_new_light`, `ghost_tuple_index` (completed).
- Verdict: tuples as **records: sound**. Chord matching as a cheap recall route: **unproven** (weak target), and no part
  of the mind currently asks for it (A).
- Recommend: **park, do not retire** the chord idea; keep recording tuples. Close the tuples investigation with the
  note that trust-per-coordinate has no consumer yet; reopen when T-SITUATION exists (it is the consumer).

### 2.9 Gists on top, detail kept underneath
Plan: `memory_levels_plan`.
- Verdict: **sound**. Outside (R): people keep gist and lose detail; model rewriting of memory degrades when raw is lost.
  Raw stays here, which is the safe form.
- Wiring/ruling clash (A): since 12-03 the `obs_gist` switch stores gists but cools no raw row; D-0453 had made this
  commit the only demotion path. Nobody has weighed the two. Cost so far small.
- Tests: the gist grader fails held-out confirmation (F-5888, V): it cannot be used as a gate. Better test: by use.
  Ask questions about a period and answer from gist only, raw only, both (not written).
- Recommend: **keep**; get the obs_gist ruling.

### 2.10 Old memories re-read in the light of who he is now (drift)
Plan: `memory_levels_plan` Phase 3.
- Verdict: **sound, test wrong**. The gate asks a retelling to move (embedding distance) and add nothing (grader). Those
  clash (F-7340, F-7488). Embedding distance is not "seen differently".
- The added-line form (event text untouched, one new marked sentence) is **not new: it was run in the lab** (V, F-7340,
  F-7488). By embedding distance it barely moved, and the grader counted the added sentence as invented (17 to 19 of 20
  snapped). Both measures are wrong for that form. Untested: does the added line later change a reply or deed (T-NEED
  style). Also (F-6917) the live drift prompt is given nothing from the present.
- Human support for "recall rewrites the memory" is weak (R). Do not rest the idea on it.
- Recommend: **reshape the test** (score the added line by use); founder question, because it changes what "drift" means.

### 2.11 A calendar-based life story from logged deeds and sight
Plan: `journal_consolidation_pyramid`.
- Verdict: **sound**. Grounding last 20 mean 0.725 against a bar of 0.7, no invention flagged (A).
- Test: tests faithfulness, not use; F-7610 shows a page can drop a day it was given and add a claim (A). Add a
  coverage check (which entries are missing) and the use test from 2.9.
- Recommend: **keep**; share the "derived memory" rule with 2.9 and 2.12. Needs time: first solstice page after 12-22.

### 2.12 Self-knowledge should come from error and novelty, not repetition
Plan: `t2_consolidation_spec` (built).
- Verdict: the idea **sound**; the current form does not do it. Three critic events carried 43 syntheses (A). On
  shuffled passages the writer still claims a link 19 of 20 (F-4851), so one prompt that must find a link will find one:
  that form **cannot be fixed by wording** (I, on several failed wordings).
- Test: the spec measure cannot fail. Better: (a) count distinct error events per stored item; (b) offer the real passage
  and a decoy, ask which bears on the tension or neither, and count how often the decoy wins. (b) is not proof of truth.
- Recommend: **reshape**. Until it passes (b), its output should be treated as musing, not as self-knowledge.
- Would change my mind: a seat that rejects the decoy at well above chance with today's ask.

**Shared plan for 2.9 to 2.12, "derived memory"**: one rule set (raw stays; derived is marked and says what it came
from; derived is not the only source for the next derivation; judged by use and by missing/added claims).

### 2.13 Knowing where a memory came from
Plan: `provenance_labels` (live); `reading_provenance_plan` (completed).
- Verdict: **sound**. Recording works. Whether he **uses** the label has never been tested.
- Facts (V, `typed_recall_research_2026-12-19.md`): source phrases already reach him on Recall, Executive and Reflection
  lines; the idle recall block has none. Confidence in the source table takes two constant values and is not truth.
  "Episodic" is under a third lived (6,676 of 23,426), so kind must not be shown as "happened to me".
- Test: same claim, same words, different source line (lived / dreamt / read / told), with a swapped-label control; does
  the reply or deed differ?
- Recommend: **keep**; run the use test before any confidence words. I-0254 is the home.

### 2.14 A confident wrong recall should cost him
Plan: `recall_confidence_graded_loss` (completed).
- Verdict: **sound, test wrong** (changed on checking). The "measured" side is the grade's fixed score (0.5 on every live
  row, F-3413), so he loses by saying a high number, never by being wrong (V, `core/recall_wager.py`). A real-outcome
  path is built and off (`REAL_OUTCOME = False`, J-2666): start there before designing anything new. 463 of 606 still 0.85 (A).
- Possible leak (V code and database, I effect): 739 `shadow_events` rows have the text "self-prediction on factual_recall"
  (all with vectors; 739 of 64,862). `emotional_prior_best` scans every shadow event with no source filter and Reflection
  quotes the winner ("it resembles: ..."). That would be a gauge reaching him (D-0434). No such line was found in
  `data/*.jsonl`, `data/*.log` or `data/logs/`; prompts may not be logged whole, so this is not ruled out. It is also the
  only way seen for the loss to reach the model.
- Would change my mind: with a real outcome fed, confidence still does not move.

### 2.15 Finding out a memory is wrong or out of date
Plans: `memory_correctness_check`; `memory_knowledge` (supersession, gist evolution, pre-answer grade).
- Verdict: **sound, test wrong** (unreachable bar; and claims about past events are rare: 1 in 181 replies, A).
  "A model reads memory and record and says wrong" has been weak on every seat (A).
- Better form (I, R): for changing things ("the pail is in X") keep dated state; the newer sighting wins, no judge
  needed. For deeds, a refused or failed act is the evidence ("You have no pail in your hands"). Silence of the record is
  not contradiction.
- Test: replay world records; count cases where a recalled line disagrees with a later dated observation, then whether
  the recall served the old or the new one. Read-only, knowable now.
- Recommend: **combine** `memory_correctness_check` with `memory_knowledge` improvements 1, 3, 4 in the knowledge plan
  (D-1503 already points there; A). Drop-or-keep of the judge-seat part A is a founder call.

### 2.16 Loops pull memory when they need it; world changes tug feeling
Plan: `memory_as_a_service`.
- Verdict, pull service: **sound** and working (A). Verdict, felt recall (the tug): **unproven**: no effect on reads and
  replay (F-5300, F-6356, V), shadow only, and a shadow that applies nothing can never show benefit (A).
- Gap (I, R): pull only remembers what a loop thought to ask. Cue-driven remembering is exactly the case where nothing
  asks. T-NEED measures that gap.
- Recommend: **keep** the service; move felt recall under 2.7; stop waiting on the thunderstorm gate.

### 2.17 Memory turns into the right deed (find the thing he left; act on a wish)
Plan: `item_recall` (live, contrary to its own text).
- Verdict: recall of the place: **sound** (8 of 8 takes, 6 of 6 failed pail deeds in replay, F-7354). That it leads to
  the deed: **unproven**: no pail take since (A).
- Test: the replay shows the line fires, not that it helps. Also (V, `prospective_memory_reads_J-6404_2026-12-19.md`):
  94% of lapsed place intentions had him in the right place; a reminder line was followed by nothing within 30 minutes 25 of 34 times (thin,
  two days of data). So "one more line in the prompt" is a weak lever.
- Recommend: **keep** the recall part; hand "line to deed" to `self_direction_program` / `motor_system` (F-7600: needs and
  goals are not connected, A). T-NEED is its test. Watch the repeating boots line.

### 2.18 Stop re-asking; build on the last ask
Plan: `learning_from_the_past`.
- Verdict: **sound, not yet built in full**. Answers are no longer regenerated; the same question is still re-served (85%
  near-duplicate counting cache serves, A). The follow-up step was never built, so the main idea is untested.
- Test flaw: the pre-registered bar (under 30% near-duplicate answered asks) counts cache serves as answers and mixes
  callers. Measure instead: new questions that cite the last answer, and re-serves of an answered question, per caller.
  J-5376 (open) is the read.
- Offline weight training is a separate later question; nothing shows the loop needs it (I).
- Recommend: **keep**; give each question a state (open, answered, built on, set aside). Same gap as 2.17: nothing moves
  an intention to its next state (I).

### 2.19 Entities with their own records (DuX1: cat, others, essay box)
Plans: `cat_dux1_subject`; `dux1_entities_beyond_cat`, `dux1_edge_writer`, `dux1_live_essay_box`, `dux1_stream_harvest`.
- Verdict: **unproven** for DuX1's own purpose. PEC-1: all four stores answered correctly, DuX1 cost more at 100x
  (F-7061, F-7143, A). DuX1's stated purpose is not retrieval (founder, 11-30), so this is not evidence against it, and
  not evidence for it.
- Test flaw: PEC-1 tests lookup, not the purpose. Name a bar first: can a new writer or link type be added without
  changing readers, and do source, confidence and relation move correctly? Store rule enforcement was not tested (A).
- Recommend: **combine** the four side notes into `jsondu` (another area) as sections; keep the cat as the one test
  subject. Do not add entity kinds until the bar is written.
- Edge writer: the held-out retest found no added relation beating the time-only control (F-6066, V). Stay parked.

### 2.20 Records, not ideas to test
`action_memory_plan` (working; the selection floor was never built; live follow-on J-6075), `chapter_id_repair`
(residual known; F-6770 recommends leaving it unlabelled; I-0208 has no ruling), `reading_piece_repair` (good), M1 edit
log, S1 skill recipes (J-5742), B-items in `memory_review_adoption`, `memory_knowledge` improvement 5 (dead code).
`memory_review_adoption` is a list of small imports: **keep as a list**; each live item moves to the idea above that it
serves. Re-warm and ablation numbers from before 12-16 used cut vectors (A, F-7331): do not reuse them.

## 3. Combine map

| Shared plan | For | Members |
|---|---|---|
| Does memory help | one harness, one set of pass marks (T-ASK, T-NEED) | J-6318; lens upgrades; memory_as_a_service; review adoption; multiway linking |
| Find the right thing | judged answer key, then retrieval arms | meaning_retrieval; deliberative_retrieval; keyword channel; lens 3 |
| Recall by situation | T-SITUATION, filter vs space | cognitive_geometry; felt recall; tuples |
| Derived memory | one rule set and one use test | memory_levels; journal pyramid; T2 |
| Source, state and being wrong | labels used; dated state; consequence | provenance_labels; memory_knowledge; correctness check; (knowledge plan, shelved cognitive ledger) |
| Cue to deed | intention moves to its next state | item_recall; learning_from_the_past; self_direction / motor_system own the acting |

Nothing in this area should be retired as an idea. Do not extend two mechanisms as built: the true-fact vector seed
(2.5) and the loss scored against a constant (2.14). One writer form is not worth another re-wording (2.12; other seats untested).

## 4. What can be done now (reading, ledgers, rulings; no model)

1. Founder rulings: obs_gist vs D-0453; the spring-edge threshold; D-0528 (ruled, not built: drop the 7-day recency
   boost); whether D-0055's reopen condition for `euclidean_memory_plan` counts as met; correctness-check part A; drift as an
   added line; J-6318 pass marks and whether it runs.
2. Card/status fixes (for a session allowed to edit): `deliberative_retrieval` is not completed; `item_recall` is live;
   `cognitive_geometry` swap detector already runs; `memory_knowledge` Stage B retired; `memory_multiway_linking` verify
   switch is set.
3. Write the T-NEED and T-SITUATION specs (text only) beside the J-6318 spec.
4. Get the J-6318 key a second reader and top it up from 96 to about 120 (spec's figure).
5. The 2.14 leak: code read today, path open; fix or rule (filter `source='prediction_error'` from the prior corpus).
6. Data loss to raise (A): reading history lost in the 11-24 crash is unrestored (400 books to 35); a 11-22 snapshot is
   on disk. Not a memory idea, but it affects every "what I read" item.
7. Find why moment recall stopped on 11-22 (A: its only caller was broadcast consumption).
8. Read-only staleness count in 2.15.

## 5. What needs time, a Du-down window or the founder

| Item | Settles | Needs |
|---|---|---|
| T-STAGE0 | does his recall find the record more often than search | Du down, embedder |
| T-ASK | is he more right with memory | Du down, model seat, frozen key, ruled marks |
| T-NEED, T-SITUATION | recall when needed, by situation | specs, then Du down or days live |
| Meaning-retrieval pilot (30 claims) | rubric, judge, cost | judge tokens (about 600 pairs) |
| Source-label use test; T2 decoy test; gist use test | 2.13, 2.12, 2.9 | model seat |
| J-5376, J-3432 (16 of 20), J-5742 (11 of 30 at audit) | re-ask rate; name exclusion; skill recurrence | live hours |
| First solstice page | pyramid's top level | sleep after 12-22 |

## 5b. What an outside expert would say is missing

- **Wrong memories that reinforce themselves** (R, 2505.16067, task agents): nothing measures whether a wrong recall is
  served again, or uses later outcomes to mark a memory. A read of the recall logs could start this (I).
- **Forgetting policy**: the store only grows; no plan says what should stop competing for recall (I, U).
- **False recall and "I don't remember"**: score them in T-ASK and T-NEED, not only hits (I).
- **Noise**: one subject and non-deterministic seats; repeat each arm and get a second reader for keys (I).

## 6. Links to other areas
- **Knowledge and grounding**: owns supersession and claim state (2.15); needs source labels from here.
- **Instruments and measurement**: owns J-6318 and the capability assessment; J-6317 (refused retries) is a sister read.
- **Self-direction, motor system**: own "recalled place leads to deed" (2.17) and question state (2.18).
- **Thought stream / attention**: the reminder and recall lines compete inside one prompt; that limits any "add a line" fix.
- **Sleep and dream**: gists, journal and T2 run there; dream-made text must stay marked so it is not recalled as event.
- **jsondu**: takes the DuX1 side notes.
- **Judges**: every memory judge needs a shuffled or decoy control; give that rule to any area that asks a model
  "does this bear on it".

## 7. Not established
- The audit's numbers were not re-run.
- I did not read the plan documents whole; verdicts on wiring lean on the audit.
- Whether the old answer key also affected usage-based reads other than J-6251, J-5868, J-5887 (U).
- No outside study of memory benefit in a long-running agent with no user task was found (R).

## Checked (second pass, sceptic, 2026-12-20)

**Verified:** F-3369, F-7328, F-7330, F-7144 and R3 report/prereg lines, F-7148, F-7340, F-7488, F-6917, F-7354, F-6066,
F-7061, F-7143, F-5888 (by id); J-6292 (12 of 20, shag case, test 2 spec); J-6318 harness notes; J-6318, J-5376, J-3432,
J-5742, J-6075, J-5264 all still open; D-0055, D-0803; J-6404 94% and 25 of 34; typed-recall 6,676 of 23,426;
`recency=True` default (D-0528 unbuilt); `obs_gist` true; no `data/assessment_events*`; launcher sets ASSOC_VERIFY and
ITEM_RECALL; `core/recall_wager.py` flags; shadow_events counts (read-only).

**Changed:** 2.14 verdict (failed by logic -> test wrong; unbuilt-switch and leak detail); 2.10 (added-line form already
tried); 2.5 softened; 2.7 euclidean retirement corrected; 2.2 outside claim; added 5b.

**Still unchecked:** audit numbers marked A (spring threshold 1.08/1.031, recall@10, drift counts, 1 in 181, reading
history loss, moment recall stop, cold-row share); whether a fact and its negation retrieve differently (needs the
embedder); whether the leak line ever reached a prompt; plan documents not read whole.
