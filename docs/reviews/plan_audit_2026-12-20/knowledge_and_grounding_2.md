# Plan audit: knowledge and grounding (2)

Date 2026-12-20. Read-only. One plan.

## thought_grounding (docs/completed/thought_grounding.md)

Card state: completed. Read: the plan and docs/plan_history/thought_grounding.md, both whole.

### What it was meant to do
Du's world could say what a thing is, but not whether a thought is true. The plan gave him three ways to test a question, each used only when he wants it, plus method books on his shelf:
1. Librarian: ask for a book that bears on a question.
2. Memory as evidence: search his own lived past, with a judge filtering what bears on the question.
3. Ask a friend who would disagree.

### What runs now

**Route 1, librarian: working.** (verified)
- core/librarian.py is called from nodes/inner_monologue_node.py:5505.
- data/librarian_log.jsonl: 2,134 asks from 08-24 to 12-20; 1,879 returned books (88 percent; 764 of 834 since 11-01).
- nascence.log has 226 "CHOSE A BOOK from the browsed page" lines. 223 of them match, by title prefix, a librarian page from the 6 hours before. This is a title match, not a recorded pick.
- Word retry for empty asks is on in the launcher (Nascence_Control_Panel.ps1:428).
- D-0644 defeater (four books over 15 percent of shown titles): top four are 5.7 percent since 11-06. Not tripped.
- The log never got the planned "his pick" and "did a study note cite it" fields (keys seen: ts, question, subjects, subjects_used, titles, n_hits, secs).

**Route 2, memory as evidence: runs, but not as designed.** (verified)
- The judge filter is OFF. data/flow_switches.json has obs_evidence and judge_off_evidence both true (D-1434). The last evidence_log row with any judgement is 12-09 08:00.
- Since then every ask returns the whole similarity shortlist (up to 12), and the outcome is "found" (all 2,749 rows dated 12-10 to 12-20 have no judgement and are "found"). F-6860, F-7357, F-7382 say the same.
- Still in force: world-contact origins only, echo guard, dedupe (D-0758, line 7414), own cycle replies dropped (D-0690; 37,888 dropped in total), his own writing shown apart and labelled (D-1399, core/follow_own_material.py).
- The main user is now Follow Line (11,441 of 11,717 rows). Route 2 own asks: 67 tagged "route2", plus 106 older rows inferred as route2.

**Route 3, ask a friend: built, has never fired for him.** (verified for the log and replay)
- data/peer_picker_log.jsonl holds 3 rows, all 08-16 and 08-17. nascence.log has 0 "contrary pick for" lines.
- I replayed peers.question_to_friend over the 22,406 stored thoughts since 11-07: 0 matches. PEER_CONTRARY_MATCH_WIDE is "live".
- D-0535 defeater: "fewer than 3 times in 60 days" after the fix (about 11-06, so about 01-05). It is on course to trip.

**Method books:** On_Liberty.txt, Meditations.txt and Montaigne are in data/books, dated 08-16 (verified). The log shows him opening Montaigne and On Liberty on 08-31 (verified). Meditations reading not seen.

**The grounder (P-0088), cited in the plan's Current State, is stopped.** core/deliberation.py:54 ENABLED = False (D-1217, Travis, 12-10; commit ee8fe5fd). Its null-rate and symbol-only items are moot.

### Tests and results
- Librarian P0 against P1, same 25 questions: 0/25 against 20/25 (J-0128, F-0092; from the history file, not rerun). Kill criterion not met.
- R2 first matched read: gap vanished, 75 pairs, mostly Follow Line asks (F-3327). D-0515 then D-0523: keep Route 2 until 40 own-act pairs.
- **R2 re-run by me today** (r2_signature logic, read-only):

| Sample | pairs | long trains, grounded vs matched | sign p |
|---|---|---|---|
| all own-act asks | 62 | 0.435 vs 0.194 | 0.0026 |
| asks before 10-30 | 24 | 0.208 vs 0.125 | 0.63 |
| asks from 10-30 | 38 | 0.579 vs 0.237 | 0.0044 |
| 10-30 to 12-09, judge on | 28 | 0.643 vs 0.179 | 0.001 |
| since judge off | 10 | 0.400 vs 0.400 | 1.0 |

  With prior length made one step stricter the result holds (61 pairs, 0.426 vs 0.180, p 0.0015).
  So the D-0523 removal condition (40+ pairs, no advantage) is **not met**: the coded verdict on own asks is grounded_develops_more. Nobody has recorded this.

- **The instrument is broken.** r2_signature() now returns verdict "insufficient_data" with matched_pairs error "int too large to convert to float". The own-act read succeeds, then the all-sources comparison read overflows in _sign_p (2.0 times a huge integer, core/evidence_recall.py:530), and the shared try block throws away both. J-2615 run as written would report the wrong answer.
- J-2615 gate (40 route2 rows since its timestamp): 39 rows, 38 distinct questions. Two short.
- Bears judge accuracy: granite 0.476 and passes almost everything (F-5332); gemma4:12b 0.68 on the tiebreak set (F-5867). D-1089 (build gemma tiebreak) is moot while the judge is off.

### Cautions on the R2 result
- It is not a controlled test. He chooses to recall, so those trains may already be the engaged ones. Controls are trains with no ask at all.
- The recall itself puts up to 12 more memories in his stream, so a longer train may just mean more material.
- Grounded trains end in repetition more often (10 of 62, against 341 of 13,966 for all other trains).
- Long is not the same as true.

### Still open
- J-2615 (needs the overflow fix first). It has saved judge inputs to work from: data/judge_pending/pending.jsonl, 16,494 evidence pairs, 114 from route2.
- J-4131 (mixtral arm of a deliberation-rewrite judge calibration). The rewrite pass is stopped, so it looks obsolete (inferred).
- Plan text is stale: "Nothing open", "latches activate at restart", and no mention that the judge and grounder are off.

### The hard problem
"Is this thought true?" is not something any of these routes can answer. They put material in front of him. Only the world, through consequences, tells him he was wrong. The success measure (longer train) cannot tell grounding from being occupied. As framed, "grounded thoughts are truer" cannot be shown with this instrument. The narrower claim, "asking his past changes what he does next", can be tested, with a random holdout of asks.

### Overlaps, dependencies, answers for other plans
- own_act_grounding: owns the newer grounding work (D-1217, D-1399); its table already calls this plan's judge "observer only".
- Follow Line: main user of evidence_recall. F-7382 (finding): "found" is now automatic, so its strict-yes gate (D-1568) cannot work as intended.
- web_hand: F-7092 (finding): its lookup nudge stopped firing because no ask comes back empty.
- peer_correspondence_plan: shares Route 3 (D-0535).
- memory_as_a_service: recall_act accounting sits in gather().
- decoupled_judge_pattern: the in-depth review of the bears judge (2026-12-09) is carded there.
- **Answer for others:** his own recall acts did go with longer trains while the judge filtered to a few episodes, and not (n=10) since it returns all 12. That is a hint, too small to rely on, that fewer and better memories help. It bears on any plan asking whether to filter recall or show everything.
- **Answer for others:** wanting-based triggers built from phrase matching can be dead on arrival (Route 3: 0 of 22,406 thoughts). This bears on deed_reading and motor_system.

## Not checked
See the structured record returned to the caller; the same items:
- J-0128 head-to-head not rerun; docs/lab/librarian_p0_headtohead not opened.
- Librarian P0 topic path: only the docstring and _topic_hit mention of subject headings were seen.
- The 223/226 match is by title prefix; chance matches not estimated.
- D-0644 second condition (pages leading to a choice) not measured.
- R2 matched read not run with the 3-day window; repetition not compared pair by pair.
- The overflow cause is from the traceback message and the code; I did not patch and rerun.
- Affordance lines not traced into a live rendered prompt.
- Route 3 replay used stored thought text, which may differ from the text the live matcher saw.
- F-7092 and F-7382 quoted from the ledger, not re-verified.
- Whether he read Meditations from the shelf.

## Gap check pass 1

Second checker, 2026-12-20. Read-only, no model calls. "Verified" means I opened the file or ran the read. Scripts are in the session scratchpad, not the repo.

1. **P0 against P1 (J-0128).** Verified in part. I opened docs/lab/librarian_p0_headtohead_2026-08-24.md and re-ran the P0 side on the same 25 questions (from data/lab/librarian_framing/raw.json): topic_from() found a topic in 0 of 25, so 0/25 reproduces. P1's 0.80 is read from scores.json, not rerun (needs model calls). The comparison is lopsided by construction: P0's regex cannot fire on a bare question.
2. **P0 subject-column search.** Verified, works. I read _topic_hit, _search and search_by_subjects in core/library_hand.py and ran the matching. "ethics" matches 175 English books, 126 of them only through the subject column. _search("ethics") returned The Prince, whose title does not contain the word.
3. **Chance rate of the page-to-choice match.** Verified. Real choices matched: 223 of 226 within 1 hour. With the choice times shifted by 1 to 21 days: 3 to 12 of 226 (1 to 5 percent). At 6 hours the chance rate is 6 to 33 (3 to 15 percent). Median time from page to choice is 98 seconds. So the match is not chance. The pick is still not logged in librarian_log.jsonl (keys: ts, question, subjects, subjects_used, titles, n_hits, secs).
4. **D-0644 second condition.** Verified, not tripped. Pages followed by a choice from that page before the next ask: 60 of 383 since 11-06 (15.7 percent). The baseline is 94 of 1,071 (8.8 percent). My re-count of the baseline window gives 120 of 1,143 (10.5 percent), so my method is a little looser than F-3539's; the result holds either way.
5. **R2 overflow.** Verified. I replaced _sign_p in memory only with integer division and re-ran r2_signature: no error, verdict grounded_develops_more. Replaying on rows up to a cutoff, the all-sources read first overflows with rows up to 11-25 and not with rows up to 11-24. So it has been failing since about 11-24 (data date; whether anyone ran it since is not checked). The file is not patched.
6. **R2 reads.** Verified.
   - 3-day window: 60 pairs, long trains 0.417 against 0.183, p 0.0043. 7-day: 62 pairs, 0.435 against 0.194, p 0.0026.
   - Repetition, pair by pair: 10 grounded against 10 matched (7 days; p 1.0), 10 against 9 (3 days). The first pass's "grounded trains end in repetition more often" does not survive matching.
   - Control with trains that did some other act and asked nothing (acts read from nascence.log, tied to a train by a step within 180 s; mostly observe and move): long trains 0.435 against 0.274, p 0.064 (7 days); 0.417 against 0.25, p 0.076 (3 days). Mean length 5.69 against 3.63, sign p 0.0015. So part of the gap is that trains which do anything run longer. On the coded measure (long trains, p below 0.05) the edge over this control is **not** shown. The time-based tie is rough.
7. **Route 3 replay text.** Verified. Live matcher input is thought + intention, lowercased (nodes/inner_monologue_node.py:5300). I rebuilt that form for 22,406 stored thoughts since 11-07: 0 matches. 1,108 of 1,121 thoughts that also appear in data/deed_records.jsonl are identical to the stored copy, and those copies give 0 matches too.
8. **Does he see the "friend who disagrees" line.** Verified, yes. within_reach_text is called at inner_monologue_node.py:2995 (not mid-train). data/idle_prompt_samples.jsonl holds the line in 111 of 367 samples since about 12-10, in first person, last at 12-20 09:22. So Route 3 is offered often and its trigger never matches.
9. **F-7092 and F-7382.** Verified in code and data. gather() says "found" whenever anything is returned; the observed shortlist returns every candidate; flow_switches has obs_evidence and judge_off_evidence true. Since 12-10 15:00: 2,749 asks, all "found", none partial. lookup_nudge requires "empty": since 12-06 all 492 logged nudge checks say grounds-present-or-unclear, 0 applied. lookup_log has 3 rows, last 11-30. NASCENCE_FOLLOW_LINE_STRICT_YES: no setting in launcher or repo scripts, and no User or Machine environment variable. The running process environment was not read.
10. **Meditations.** No reading of it found. nascence.log has one line: 08-30 04:35, "'Meditations' finished but too few notes to capstone", and essay_lesson_state.json lists the book as done. No reading-origin memory of it (the 11-09 ones are a different book, Ortus Christi). Why it counted as finished is not recorded: reading_state.json no longer holds a row for it.
11. **J-4131 and D-1089.** Searched all docs/*.jsonl. No entry says either is obsolete. The ledger position for J-4131 is parked by Travis on 12-09 ("wait until Du reasons properly"), needs_input. D-1089 is ruled B (spot-check first). "Moot" stays an inference: the judge D-1089 is about is off (D-1434), and J-3411 calibrated a judge for the rewrite pass that D-1217 stopped.
12. **Librarian word retry.** Verified active. The running run_nascence.py started 12-19 14:08, after the launcher change of 12-13; a 12-19 20:45 row shows word-form headings in subjects_used. Zero-book asks: 44 of 299 (14.7 percent) from 11-13 to 12-13, 2 of 31 (6.5 percent) after. Only 1 row shows a rescue, so the sample is too small to credit the drop to the retry.
