# Plan audit, group "memory" (part 2), 2026-12-20

Read-only audit. "Verified" = I opened the code, data or ledger named. "Inferred" = my reasoning from them.
No tests or scripts from the repo were run; no model calls. Du was running while the data was read.

## Across the plans (read this first)

1. **Most reading is outside ordinary recall** (verified, SQL on nascence.db): 5,836 of 68,395 reading rows are neither cold nor filed behind a gist (8.5%); study 1,083 of 7,585; whole store 81,378 of 216,647. Retrieval work (meaning_retrieval, deliberative_retrieval) has to say whether it searches filed and cold rows.
2. **Records pile up with no reader** (verified by grep): `source_state` and `made_from` (50,890 edges; only existence checks found), `assessment_events.fold()` (no caller; no file yet), ghost memory index (empty), world index (only hud/server.py reads it), recall world check (no log file at all).
3. **"Can it ever say wrong?"** Recall wager outcome, recall world check, gist verifier and teacher/provenance confidence all stall on the same thing: no decoupled source that reliably says a recall is wrong. Evidence: store check 112 of 112 scored 1.0; planted test 15 of 40 at best (F-7134); replay 23 "wrong", 0 correct (F-7113); gist judge failed (F-6789).
4. **Older retrieval measurements used cut vectors.** 43% of fragment vectors were made from the first 128 tokens until 12-16 (F-7331). Usage cosines, ablation labels (F-5303), re-warm used rate (F-6955) and the J-2535 sweep predate the fix (inferred from dates).
5. **Answers one plan already has for another:**
   - J-6251: model-written meaning keys did not help retrieval (+2.7, failed). Evidence against the write-side LLM distill in tuples Lens 4 (I-0126) (inferred).
   - F-4782 (whole-chord matching worse than single key) closes the ghost index first consumer, D-0636's wait, and most of tuples Lens 4.
   - J-5563 (F-7153): a second cue slot makes memory_service worse. Relevant to meaning_retrieval "several rewrites" arm (inferred: check, not the same test).
   - J-2535: none of 10 experienced coordinates beats text similarity (report itself says the label favours text). Same direction as felt recall showing no effect.
   - KEYWORD_SHADOW (M3): in 250 rows the keyword channel adds about 8 rows per query with about 0 overlap with what was served. This is the data for meaning_retrieval's BM25 arm; usefulness not judged.
   - F-6712: valence/arousal in fragment_context are 100% cache-filled (inferred values). Felt recall tugs from those values, which may be why it shows nothing (inferred, not tested).

## meaning_retrieval (card: partial)
- Meant: given a claim, find what in his books, memories, talk or models supports or challenges it.
- Now (verified): Phase 0 done. `_text_parts`/`_encode_whole` in core/memory/store.py; thresholds reset and merged (eb3a6a01 is in HEAD). No answer key, no judged set, no arm built.
- Tests: recall@10 22.8% -> 36.5% with whole text; meaning keys failed (J-6251); 91,100 vectors rewritten (F-7331); thresholds re-measured (F-7349).
- Open: plan's `next` line is stale (J-6260 and J-6263 are done). Judged pilot has no job (grep of job_queue found none open).
- Hard problem: no ground truth. Judge agreement is repeatability, not correctness (the plan says so). "Bears on" for interpretive claims may not be decidable from one passage.
- Links: M3 keyword shadow, deliberative_retrieval, filed/cold rows (point 1).

## memory_as_a_service (card: shadow)
- Meant: loops pull memory when they need it; ambient idle recall off; world changes tug feeling.
- Now (verified): IDLE_AMBIENT_RECALL, IDLE_FOUNDER_RECALL, IDLE_DIVERGENT_SEED all False. memory_service.ask() in use; shadow log 46,394 rows to today, rides and usage from follow, recall_act, curiosity, pursuits, dream (no dream rows since 12-13). Felt recall: 15,661 rows, 0 applied. So sections 2 and 4 are working; only section 3 is shadow. The card state understates it.
- Tests: felt recall control reads no effect (F-5300), replay no effect (F-6356); usage sheet trips no kill (F-5419, F-6256); composite cue worse (F-7153). All 9,527 usage rows have 1 slot filled.
- **D-0908 revisit trigger partly met**: a thunderstorm fired on 2026-12-01 20:13 (two rows, n_match 24). The plan's "there are still no thunderstorm edges" is out of date. No re-read queued that I found; one event cannot give an interval excluding zero.
- Open: J-3432 (16 of 20 rows). Six-slot cue built but why/how dead (F-5453).
- Hard problem: whether recalled memory changes anything he does; usage cosine only shows resemblance.
- Links: J-6318 memory-ablation harness is the test this plan lacks.

## memory_correctness_check (card: shadow)
- Meant: a silent check that can find a recall wrong against his own records.
- Now (verified): RECALL_WORLD_CHECK True; data/logs/recall_world_check.jsonl does not exist (not under data/ either). Part A unwired. REAL_OUTCOME False.
- Tests: old check 2/40; model seats falcon 8/40, gemma 15/40, 0 true called wrong (F-7134); only 19 to 23 of 40 planted errors were catchable, so the 28/40 bar was unreachable. Replay over 85,602 thoughts: 43 claims, 23 wrong verdicts, 0 correct (F-7113). World store repair J-6135 is marked done, so that cause may be gone; no re-replay seen.
- Open: recommendation to drop part A stands unruled as far as I saw. Card `next` (J-6081, J-5847) is stale: both done.
- Hard problem: looks unsolvable as framed. Claims about a past event are rare in replies (1 in 181), and "record says otherwise" needs a record that rules things out; records mostly only fail to mention.

## memory_review_adoption (card: shadow)
- Meant: take the useful parts of rival memory systems, shadow first.
- Now (verified logs): M1 edit log 27,650 rows (to today 04:22); M3 keyword shadow 250 rows (J-6043 gate 300); M4 re-warm 5,874 rows (254 would_warm); B2s broadcast tap 1,418 rows, 2 non-empty; S1 skill recipes 11 rows (J-5742 gate 30, slow); EPISODIC_DEMOTION_PAUSED True; AST_CONTROL False.
- Tests: M5 ablation: cold-trail rows are used above chance but less than warm (F-5303). M4b used rate 1.8%, below the 6-14% base (F-6955). M2 gist judge failed (75% recall, 23% false reject; F-6789). B3 critic text does not reach a reply (F-5357).
- Open: S1, M3 read, no promotion of anything. D-0564 has a 60-day revisit from 11-02 (about 01-01).
- Hard problem: no measure of benefit to Du; only use-rates.
- Note: doc body section 6 and Current State heading (2026-11-19) are old; rows are newest-first out of order.

## provenance_labels (card: built)
- Meant: record who and what wrote every item; label teacher and pen friends by model; later move confidence by events.
- Now (verified): live. written_by 6,548 rows from 12-11 to today; labels in real memories ("through the model falcon3:7b / gemma-4-26b-a4b"). Plan's "not yet run live" is stale. source_record and assessment_events switches True. data/assessment_events.jsonl does not exist: nothing emitted or emitter broken (not determined). fold() has no caller, so phase 3 is record-only with no read path.
- Defect, fixed: 1,601 rows (12-11 21:31 to 12-12 12:55) name the model as a blob path; fixed by J-5966. No memory text carries a blob path.
- Coverage: F-7166 98% of items have a source. model 'qwen3.5:9b' dominates.
- Open: phases 4, 5; confidence words to Du; no job for a read path that I saw.
- Hard problem: agreement between his own models is not independent support; real independent events are rare.
- Links: phase 3 is the claim/confidence layer reading_provenance spun out to docs/shelf/cognitive_ledger_plan.md, and overlaps memory_correctness_check.

## tuples_in_a_new_light (card: designed)
- Meant: trust code per coordinate, boxed groups, compression, LLM weave, over nine tuple families.
- Now (verified): no `_c/_o/_q/_a` columns in fragment_context; ghost memory index not built live; box script offline only. fragment_context now 156,810 rows, joined to 72% of fragments (doc's 98,869 / 63.8% is old).
- Tests: R1 census says colour is not trivial (F-6712); D-1341 build nothing. Box: place reliable, SOLID only on slow coordinates (F-6247). chord_echo failed (F-4782); key-blend no arm wins (F-5912); exact cache misses follow (F-5999). J-2535: all 10 coordinates are labels. D-1165 weave door stays closed.
- Open: nothing authorised. Practically finished as an investigation: close or shelve.
- Hard problem: no consumer wants per-coordinate trust or boxes.

## action_memory_plan (card: completed)
- Meant: a findable first-person record of what he did.
- Now (verified): working. activity_events 19,615 rows; 9,421 origin='action' fragments, newest today ("observe the cat, 226 times"; "Returned to ... 13 sittings").
- Differences from the plan: 2,574 distinct "observe" targets, so volume is not bounded by a few objects; deed records "I did this: ... What came back to me" also carry origin action. 2,601 action rows are cold.
- Not built: the Phase 1 selection floor (activity_memory.py header says it waits on the probe).
- In-vitro gate not re-run by me.

## chapter_id_repair (card: completed)
- Meant: repair notes filed behind the wrong gist by a one-word match.
- Now: ledger-supported shipped (J-1232/1233, sweep filed 509, F-2651; D-0721/D-0727 applied). FILING_ENABLED True. Residual about 105 gists / 2,114 fragments is I-0208 (open); J-5511 found only about 20% derivable. I did not verify filing correctness in the DB.
- Open: D-0245 hold on clear batches is still the standing ruling. Doc's "What we're doing next" (re-run D-0273) is stale: J-1494 ran it (F-2093).
- Hard problem: the original gist id list is lost; about 80% of the residual cannot be derived.

## deliberative_retrieval_plan (card: completed) -- THE CARD IS WRONG
- Meant: give world material a guaranteed seat in recall, then a second-model relevance judge.
- Now (verified): only Phase 0, the observe-only probe (core/retrieval_probe.py, called from store.py ~2674). task mode still max_rebind=0 (core/orchestrator.py:229). TIER_SLOTS has no world quota; no floor, no grounding_deficit re-retrieve, no judge. Doc header still says "PROPOSAL, not built".
- Data it did collect: 6,194 probe rows; 2,794 world queries, 1,055 with grounding deficit; in the last 300 world queries 197 had the deficit. This is the Phase 0 gate evidence and I found no read of it or ruling to drop Phase 1.
- Should be: partly built, parked, or explicitly superseded.
- Links: meaning_retrieval, action_memory (waiting for the floor), point 1.

## ghost_tuple_index (card: completed)
- Meant: cheap tag-chord matching over tuples; first use chord_echo replacing single-key couriers.
- Now (verified): core/ghost_tuples.py exists. World index rebuilt every 10 minutes (world_manifest.py:239), read by hud/server.py only. Memory index empty in the live process (module's own note, J-3306); couriers unchanged; chord_echo never built and failed its replay (F-4782).
- Verdict: superseded/dead for Du. D-0636 waited for that replay; retire-or-keep not revisited as far as I saw.

## reading_piece_repair (card: completed)
- Confirmed: 1,622 of 68,395 reading rows (2.4%) end without end punctuation by my rough test (plan: 1.5%, was 64%). Backup and undo file exist. Phase 4 parked (D-1154). Spot-reading of text not done.

## reading_provenance_plan (card: completed)
- Meant: give reading notes source structure; then an idea/claim lineage.
- Now (verified): source_type='book' and source_offset on 68,237 rows; essays with derived_from 203 of 204; completed_passes in code (18 of 36 state entries have it); dedup_reading_fragments exists, and 0 duplicate bodies remain among recallable reading rows (17,572 duplicate bodies overall, not deleted).
- Not built: concept key and claim object (cognitive_ledger_plan is on the shelf).

## recall_confidence_graded_loss (card: completed)
- Meant: make 0.85 confidence cost something so stated confidence starts to vary.
- Built and live (verified): GRADED_LOSS True, gap 0.30; 606 rows since 11-18, 468 graded losses.
- **It has not worked**: 463 of 606 are still exactly 0.85. Variance within SUSPECT 0.00105 (last 100: 0.0008) against D-0803's revisit bar of above 0.0029 and baseline 0.00289. Variance fell.
- Likely cause (inferred): the number is Reflection.confidence (core/epistemic_state.py:290); I found no competence or wager input in nodes/reflection_node.py. Under D-0434 nothing returns to the thing that produces the number, so a loss cannot change it. As framed this looks unsolvable.
- **J-4091 gate is met and unread**: 112 rows with shadow_scorable=True (gate 100), all measured 1.0. This also answers D-1262's "100 rows with variety": rows yes, variety none.

## Gap check pass 1 (second checker, 2026-12-20)

Read-only. Data read while Du was running. Judgements from my own reading are marked "my read".

### Corrections and new findings (read these first)
1. **Reading history was lost in the 11-24 crash and never restored** (verified, not in the first review). `data/_snapshots/daily/20261122/reading_state.json`: 400 books, 176 with `completed_passes`. 12-01 snapshot: 11 books, 4. Today: 35, 18. The 11-25 handoff says the file was all NUL and "not restored". Effect: Gadsby, Where No Fear and Insect Adventures filed notes up to 11-22 and have read "not finished (no completed pass)" since 11-24. No job or finding for a restore found (grep). The 11-22 snapshot is still on disk as a source. `book_feelings.json` was in the same crash (87,529 bytes then, 8,710 now; restore not checked).
2. **Chapter filing residual is much bigger than "105 gists / 2,114".** That figure is only the part F-2093 counted as new. Re-running the code's own `_cites` over the live DB: 60,561 filed reading notes checked, 17,868 behind a gist that does not cite their book (241 gists; 18,228 / 243 with the launcher's short-title flag). Same count as F-2093, so no new ones and no repair.
3. **The dream loop stopped calling memory on 12-02, not 12-13.** Last `dream` rows 12-02 08:05/08:11. Flow switch `lineage` went on then; `dream_node.py:460` (C-124) skips the recall because the collision dreamer never read it. By design; the plan still lists dreams as a caller.
4. **"Nothing returns from a wager loss" is not right.** `prediction_error.FEED_LEDGER=True`: losses are written to `shadow_events` (734 factual_recall rows, latest today, text "I felt 0.85 but measured 0.50"). `core/gauge_tension.py` (J-5805, F-6777) keeps gauge tensions out of T4, T2, imagination and dream prompts. But `emotional_prior_best` (`core/memory/store.py:3317`) scans all `shadow_events` without that filter, so a pre-affect lean could quote "self-prediction on factual_recall" into the Reflection prompt. No such line seen in `nascence.log` or captured prompts. Whether this would move the stated confidence is untested.
5. **Recall world check was already explained:** F-7514 (12-18). 162 completed replies since the build, 0 claims. The first review did not find it. Its seat-test numbers are from F-7124, not F-7134.
6. **Lens 4 has one positive result the first review left out:** F-6972, offline box labels by falcon3:7b were matched to their own box 25 of 25 by a second model. J-6251 is about retrieval keys and does not test this.

### Item by item
1. **memory_as_a_service history:** read whole. No contradiction with the review. One latent trap (F-2373): if `COURIER_TEXT_DELIVERY` is flipped off, three readers would count the "would have delivered" rows as deliveries.
2. **chapter_id_repair history:** read whole. Confirms the D-0245 clear hold and the shipped D-0256/D-0257 fixes.
3. **chapter_id DB:** verified. The 10-08 sweep's 12 books hold their notes; 7 gists are fully or almost all correct, the rest carry older wrong notes (e.g. To a Skull 3 of 732 cite the book). D-0721: the three chapters have 0 members. D-0727: all 9 level-2 labels carry the correct span. J-5511: `result.json` gives 698 of 3,528 = 19.8% (all flagged: 4,681 of 19,646 = 23.8%).
4. **meaning_retrieval vectors:** 49 pairs of long rows with the same first 1,500 characters and different tails all have different vectors (a cut embedder would give identical ones). `embedding_matrix.npz` is healed: 500 sampled long rows all match the DB. Outside-database stores are listed and decided in the J-6260 review section 5. `scripts/_test_J-6257_embed_whole.py` not run: it loads the embedder.
5. **Judged pilot job:** all jobs naming the plan read (J-6261, J-6263 done). None for the pilot or answer key.
6. **D-0289 defeater:** was read. F-2688 (J-1512, 17 days): tripped on grounding of the would-have-shown set only; D-0410 ruled B (stands, close the self-gist leak).
7. **Thunderstorm:** one storm, 12-01 20:13 (weather and sound rows, lean -0.51 against baseline -0.12, not applied). F-6614 read that storm for the lightning rule, not for D-0908. F-6356 replay (12-02) includes 3 thunder arrivals, no separate result. Fire not regular: fired fire rows Sep 20, Oct 63, Nov 7, Dec 3. So D-0908's compound trigger (event and an effect) is not met.
8. **Dream rows:** see correction 3. Dreams did run (`dream_log.jsonl` to today).
9. **World check file:** see correction 5. Code confirmed: it writes only on a claim or a due verdict.
10. **F-7113 replay:** no rerun found. World stores now agree (0 of 738 objects differ in location). Only decision for the plan is D-1492 (proceed); none records dropping part A.
11. **memory_review_adoption:** M1: edit log against `night_log` over 75 sleeps and naps: replay 74 match, downscale 71, fade 72, two mismatches in all (4,122 rows fall outside sleep windows, mostly 12-18 and 11-20, not explained). B4: done, strict column in the plan table; AST-1 row still says "Present" while the shadow equals the baseline (needs a founder call, as the plan says). B3b: F-5357 finding only; no code change was part of it. S1: code and call site (`core/hands.py:322`) opened; 11 rows, four sequences seen twice. M2: J-4552 and J-4598 done, verifier fails, pause stays.
12. **KEYWORD_SHADOW usefulness (my read, 10 rows, top 3 each, text cut to 220 characters for my screen):** about 10 of 30 added rows bear on the query's own subject; most others share a word or motif. Average 8 added per query; 8 overlaps in 250 rows in total. A small single-reader sample, not a measure.
13. **assessment_events file:** expected to be absent. `data/teacher_challenges.jsonl` does not exist, and the only retraction ever is 07-07. `error_pathway`'s `retraction_ledger.retract` does not write assessment events at all.
14. **Prompt labels:** code verified. P-0026 (`peers.letter_heading`), P-0027 (`_thread_context`, dormant) and P-0086 (`peer_model.py:274`) all add `provenance.aside`, with `label_seed` on. No full text of these prompts is captured, so live wording is unchecked.
15. **Tuples reports:** `J-3307_chord_echo_results.md` confirms the fail; J-3309 results and F-5912 agree (no arm wins); box script exists and ran (F-6247). Cue repetition was read (F-5317, F-5999: pooled 26% exact repeat, curiosity 75%). Affect keys are not normalised: 228,804 rows have 8 keys, 634 have 2 or 3; no job found.
16. **action_memory:** action records do reach reply recall (42 of 94 logged human replies had at least one, `recall_served_log.jsonl`). None of those 94 turns was found asking what he did, so that exact case is untested. The in-vitro script loads the embedder; not run.
17. **deliberative_retrieval:** `docs/completed/INDEX.md:47` says "absorbed -> core/deliberation.py, the 3-pass". That is wrong: `deliberation.py` is a grounded-why pass on idle thoughts and does no retrieval. No ruling to drop Phase 1 found. Probe fields: pool = top 8 scored per tier (not the whole pool); `world_in_selection` adds pool hits and recent-world hits, so one fragment can count twice; `grounding_deficit` = world query and neither.
18. **Ghost world panel:** works (HUD running on 8080, `/api/world` returns 20 factories, 738 items). Whether it is looked at: unchecked. The page was opened today but `/api/world` was only fetched by my check in the current log. J-2542 has no close note; D-0636 and J-3247 carry its outcome.
19. **reading_piece_repair:** 300 random three-piece sittings: 299 join back to the book text in order. 20 spot-read: pieces end on sentences; one breaks after "Mr." and table-like books break oddly. Good.
20. **reading_provenance:** unfinished books are skipped in practice (55,063 "not finished" log rows, none filed). The D-0562 held-essay guard is in `file_book_notes`. The plan's "don't file a note an essay derives from" guard is not there (`derived_from` does not appear in `world_consolidation.py`). No per-chapter locality: dedup groups by identical body text. See correction 1.
21. **Graded loss:** test run on an isolated copy of `core/` in the scratchpad: OK. `Reflection.confidence` is the number the model writes in its JSON reply (`nodes/reflection_node.py:471`); the wager only reads it. Indirect path: correction 4.
22. **Ledgers:** checked later findings that cite an id used here, and later findings tagged with these plans: none overturns a claim above. Untagged, uncited ones could still be missed.

## Gap check pass 2 (ledger read, 2026-12-20)

Item: "Ledgers checked only for later findings that cite or are tagged with these items."

What I did: a keyword scan of every record in findings, decisions, job_queue, ideas and thoughts for this group's
features (691 findings, 138 jobs, 104 decisions, 33 ideas, 8 thoughts matched), then read clipped one-line views of the
matches not already named in the memory reviews: findings, decisions and ideas dated 11-15 or later, and part of the
older findings and decisions. Done jobs were read by title only, or not at all. Not every record was read in full.

### Corrections to the review above
1. **"J-4091 gate is met and unread" is wrong.** The wager rows were read by J-5248 (11-30), J-4187 (F-6229) and F-6748
   (12-08: 101 scorable rows, all 1.0, so D-1262's "variety" condition is not met). J-5318 closed the founder call, and
   D-1262 keeps REAL_OUTCOME off. Only the J-4091 row was left open.
2. **F-6229's "variance 1.14e-05, a collapse worse than before" is a selection artefact** (verified:
   `core/recall_wager.py:163` and `data/logs/recall_wager_shadow.jsonl`). `graded_loss` is true only when
   0.30 <= gap < 0.40, i.e. predicted 0.80 to 0.89, so its variance is over rows picked by the predicted value. Over all
   606 rows carrying the key the variance is 0.00105 (235 rows to 11-30: 0.00123; 371 since: 0.00092), 463 at 0.85.
   The review's own numbers are right. D-0803's bar (above 0.0029) is still not met, so the verdict stands. F-6229 is the
   text J-5318 quotes; it should not be reused.
3. **The chapter-filing residual was already measured**: F-6770 (12-09) gives 121 flagged gists / 3,528 fragments for
   the I-0208 proxy and 19,646 for the whole flagged set, 4,681 uniquely derivable, and recommends leaving them
   unlabelled. Pass 1's correction 2 is therefore not new. I found no ruling on that recommendation; I-0208 is still open.

### Additions
- **action_memory** (completed) has live follow-on work the review left out: cat observations were thin and collapsed
  (F-6085), D-1149 ruled C, a sighting writer runs in shadow (`data/life_flags.json` activity_sighting_shadow true,
  1,262 rows today), and J-6075 (compare, then put promotion to Travis) is open.
- **provenance_labels read path**: the review saw no job for one. There is still an open idea, I-0254 (12-18, typed
  recall: kind, source type and confidence reach him with the recalled row), with F-7591: memory kind is stamped but
  gates nothing, and recall does not re-warm cold rows.
- **memory_review_adoption**: F-6683 had already read B1s and S1. Flipping AST_CONTROL's bandwidth arm would have changed
  nothing in the reply prompt on the 5 turns where it would have fired. F-6250: B2s tap 2 non-empty rows in about 485.
- **deliberative_retrieval**: F-6998 (12-12): task-mode cycles (max_rebind 0) also never run `_compute_attention`, so
  they get no attention line and urgency does not reach bandwidth (ledger claim, code not re-opened).

### Not contradicted
Nothing else I read overturns a claim in the review for meaning_retrieval, memory_as_a_service, memory_correctness_check,
tuples, ghost index, reading_piece_repair or reading_provenance. Open jobs that match: J-3432, J-5742 (both named or
gated), J-6075, J-4091. No matching decision is open.
