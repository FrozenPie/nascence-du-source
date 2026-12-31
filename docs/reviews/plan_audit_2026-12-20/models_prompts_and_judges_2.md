# Plan audit 2026-12-20: models, prompts and judges (part 2)

Read-only. "verified" = I opened the code or file, or ran a read. "inferred" and "unchecked" are marked. No model calls, nothing changed outside this file.

## Summary

- `prompt_manager_p0_provenance_coverage`: its open question has been answered and built. The doc still says nothing has happened.
- `prompt_flow_map`: the map is a 2026-12-01 snapshot. Much of its leak list has since been switched off, and some leaks remain. It should not be read as the current state.

---

## 1. prompt_manager_p0_provenance_coverage
`docs/completed/prompt_manager_p0_provenance_coverage.md` (read whole). State: completed. The doc is stale.

**Meant to do.** Analysis only (J-4309, F-5085): explain why `data/prompt_provenance.jsonl` held only idle-thought rows, list the uncovered stations, and offer three widening options for a ruling.

**What the doc says is open.** A founder ruling on option 1, 2 or 3, a D-id for Q7, and a recorded overhead measurement.

**What is true now (all three are closed).**
- Ruling: D-1487, option 1 (one hash-only hook in model_client). Recorded as "Claude, delegated 2026-12-12", not a ruling typed by Travis. verified (decisions ledger).
- Built: J-5693 (`core/prompt_call_provenance.py`, read whole), J-6157 (raw senders), J-6197 (node class name), J-6198 (line revisions and execution fingerprint). Commits dbd3f156, a6a17537, 64d27264 are in the tree. verified.
- On: `data/flow_switches.json` has `prompt_call_provenance: true`. verified.
- Running: `data/prompt_call_provenance.jsonl` plus `.1` hold 23,392 rows, 12-13 11:24 to 12-20 10:49, 120 caller labels, 0 rows with delivered chars below user chars. verified (my count). 19,582 carry an execution hash.
- Overhead: F-7180 measured 0.44 ms median, 0.54 ms mean per call for the call hook. read from the ledger, not re-run.
- Idle P0 itself: 16,406 rows across the two files, one source only, 3 with `over_cap`, 13,528 with pool picks. verified.

**Tests and results.**
- F-5085: `scripts/_test_prompt_manager_p0_provenance.py` passed in a HEAD worktree; 166 to 167 rows tied to idle prompt samples with equal parts and labels.
- F-7180: the first build missed the raw senders (16 of 79 live stations, 20.3 percent, over D-1487's own 20 percent defeater). J-6157 closed it.
- F-7474: after the 12-18 boot, 7,176 provenance rows against 6,917 in `llm_calls.jsonl`; but only 53 of 83 live stations observed by name (64 percent). The 80 percent line is "met by code path, not shown by observed names".
- F-7161: with idle prompt capture on, 488 of 488 captured prompts matched provenance hashes byte for byte.
- F-7270: J-6198 tests passed (0 differences over 4,104 payloads).
- I ran none of these tests.

**Still open.**
- Nothing reads `prompt_call_provenance.jsonl` in `core/` or `scripts/` outside tests. verified by grep. It is a write-only log.
- It rotates at 10 MB with one backup, so it keeps about one week. verified (code plus the file dates).
- It stores no text, so it cannot answer "what did this prompt say". Only the idle thought has a text capture.
- Station coverage by observed name was never shown to reach 80 percent. The node class field now exists (572 `NodeBase.run` rows and 698 rows with a node class in the last 24 h), so this can be re-counted.
- D-1013 gives prompt_manager the job of joining the three prompt logs. I did not find or check a join script.

**Hard problem.** Provenance tells you which words were sent, not whether they did any good. Linking a prompt change to a change in Du needs a replay or comparison. That is J-6147 (open, needs Du down and 14 days of captured prompts). It is solvable, but hashes alone cannot do it for stations other than the idle thought.

**Links.** Parent `docs/staged/prompt_manager.md` (partial; P1 NO-GO per J-4296). `prompt_flow_map` still_unknown items about how often a path fires can now be counted from these rows (by caller line). F-7180 and F-7474 give the overhead and coverage answers this doc was waiting for.

**Suggested fix (not made).** Add a closing note: ruled D-1487, built J-5693/J-6157/J-6197/J-6198, overhead F-7180.

---

## 2. prompt_flow_map
`docs/completed/prompt_flow_map.md` (read whole, 421 lines). State: completed, "nothing owed" (founder, 12-08). Data file is still at `docs/staged/prompt_flow_map.jsonl` (148 rows).

**Meant to do.** Map every registered prompt by role, inputs, output destination and fit with the 12-01 principle: world information reaches Du only through his own intentional acts. It fed `factory_flow_plan.md`.

**What it does now.** It is a document. Nothing runs from it. Its snapshot is old: the registry now has 187 rows, 39 of them are not in the map (P-0149 to P-0187), and 35 of the mapped rows have a different status. verified (my join of the two files). `prompt_registry.py check` passes on the code today. verified (ran it; it also warns about 4 rows with no resolved caller).

**Tests and results.** No runtime tests. Method was agent code reading: F-6299 (7 leaks, 30 unclear), F-6300 (second pass: 17 leaks, 6 unclear, 147 of 148 "verified"). Both findings are `inferred`, and both say the reads were not re-checked by the recording session. The doc's "147 of 148 verified" is stronger than the ledger.

### The 17 leaks today

| Prompt | Map's leak | Now | How checked |
|---|---|---|---|
| P-0007, P-0009 | keyword look shown as "you just looked" | Relabelled: `conv_records` on gives "a quick look the question prompted, not a look I chose". Old wording is only the fallback. The look is still keyword-fired | code + switch. The cat/book `self_facts` part: unchecked |
| P-0022 | deliberation replaces the thought | Closed: `deliberation.ENABLED = False` (D-1217) | code |
| P-0022 | world_calls, world_steer | `earned_only` on holds outdoor lines while indoors. `world_steer` still says "Let this thought begin with ... not with your reading" (sensorium.py:3087-3104). Still open | code. comfort_call: unchecked |
| P-0033 | random Wikipedia shock | Closed: `shock_off` on, `maybe_shock` returns None | code + switch |
| P-0033 / P-0109 | Lane 2 judge verdict in the seed | Closed: `obs_lane2` sends it to the observer (10 P-0109 rows in the sink) | code + data |
| P-0035, P-0088 | grounder text becomes his thought | Closed: both stopped; no deliberation rows in the current call log | code + data |
| P-0044, P-0102 | unsourced consequences shown | Mostly handled: `own_why` on puts a "supposed" lead on them and stops re-boarding | code. Rendered text of the lead: not read |
| P-0072 | unlabelled study note, remediation push, 5000-char cut | Cut replaced by chunking (D-0577). Remediation stream still exists; `book_gate` is true in life_flags, so it blocks when he lacks the book. Confidence label: unchecked | code |
| P-0077, P-0089 | grade number in his memory | Closed: under `teacher_grade` both `self_predict` and `grade` return nothing to the caller. 0 matching lines in nascence.log | code + switch |
| P-0090 | judge note in his stream | Replaced by a labelled teacher's word (`teacher_grade`, D-1220 on) | code (switch text and call sites) |
| P-0078 | weather, wind, scene handed by the school clock | Open: `_src_place` still hands them; `earned_only` there only peeks | code |
| P-0079 | system performs the look | Open: `_scene()` still looks for him | code |
| P-0087 | model facts as "your findings" | Paused: `live_take` not set (D-1466) | switch file + code gate |
| P-0092 | a judge holding "built mind" decides if his self commits | Open: the pole text is still passed (subconscious_node.py:2271, 2348; left_lane.py:1112). No switch for it. No probation file is present now | code |

So of the map's leaks, several are closed by factory-flow switches, and at least P-0022 (world_steer), P-0078, P-0079 and P-0092 remain. P-0092 matches the current code exactly; it needs a ruling or a fix.

**Judge table is stale too.** `flow_switches.json` now has many `judge_off_*` and `obs_*` switches on, so most "judge reaches Du" rows need re-reading. verified the switches exist; I did not re-read each judge's call site.

**Side items the map raised.**
- P-0116 judges a sliced stand (F-7051). A no-cut breach. Not re-checked today.
- `PROMPT OVER BUDGET` appears 162 times in `data/nascence.log`, latest 12-20 06:26 (`InnerMonologueNode._author`, 12,640 chars over 12,288, lane :11441). Under the CLAUDE.md rule this is a founder design item. verified. Not the map's job, but no plan here owns it.

**Hard problem.** "No unearned world knowledge reaches Du" is being enforced path by path, by reading code. The map went out of date within days. A hand map cannot hold the property; it would need each line of prompt text to carry its source at run time and something that reads that (`source_record` is record-only, and `label_seed` only labels). It is also not cleanly definable: every generator prompt brings the model's own knowledge. A later founder note (12-11, in memory) says built-in model knowledge is part of Du when labelled. So some "leak" rows may now only need a label. inferred. The goal is not unsolvable if it is restated as "every line says where it came from, and judges write only to the observer".

**Links.** `factory_flow_plan` (partial, the real consumer; J-5639 done, J-5387 open), `factory_census` (completed), `teacher_grade`, `study_note_purpose`, `prompt_manager`. The map's still_unknown "share of thoughts rewritten per week" is now moot (pass 3 stopped). D-1217 rests on J-5870's loop measure (F-6861, F-6862).

**Suggested fix (not made).** Mark the map "historic snapshot of 2026-12-01" and point to the registry and the switch file. Move the .jsonl beside the .md or note where it is.

## Gap check pass 1

Second checker, 2026-12-20. "verified" = I opened the code, file or ledger, or ran a read. Tests and the benchmark ran on a copy of core/, nodes/, scripts/ in my scratch folder (temp data, no model server reached). No model calls.

### New things that change the report

1. **One provenance test now fails.** `_test_J-6157`: 22 raw senders, `core.deed_vote:_chat` (P-0186) does not call `observe_payload`. Deed vote is on (`deed_vote`, `deed_vote_places` in flow_switches), so it leaves no provenance row. The D-1487 "sender gap closed" (F-7474) is no longer true. verified. Also: `data/nascence.log` has 12 "[deed-vote] model not asked (TimeoutError)" lines, latest 12-20 10:45. How often it succeeds is not logged.
2. **Correction on P-0092.** The first pass called it an open leak. It is not: the "built mind" pole is used only for keystone probations; other probations use their own excluded pole (subconscious_node.py:2345-2349, left_lane.py themed task, D-0624 ruled by travis, J-3235 done). verified.
3. **The "only supposed" lead has never been shown.** Under `own_why`, all 11 live returns had no outside grounds, so no consequences and no lead. 0 hits for "Only supposed, not checked" in the captures or logs. The consequence line that does show (old-shape runs queued before the switch) is labelled "(suggested to me, not checked)" by `label_seed`. 2,293 runs wait in `data/follow_line_night/`, 818 of them old shape. verified.
4. **Item recall "from how I remember the room" reads the item's current place.** `core/item_recall.py` `recall()`: for an item with no deed history it answers with `item["place"]`, the live store value, although the module header says nothing reads where the item is now. It is on (launcher line 430) and the phrase is in 23 captured idle prompts today. Registry P-0184 still says SHADOW. verified by code; I did not check whether any shown place was wrong.

### 1. Provenance tests
P0 test ALL PASS; J-5693 ALL PASS; J-6197 ALL PASS; J-6198 ALL PASS; J-6157 FAILED (one check, above). verified (run today on the working-tree copy). J-5693's `call_node` step writes an `llm_calls.jsonl` row, so run it only in a copy or lab profile.

### 2. Station coverage
Window 12-13 11:24 to 12-20 11:06, 23,650 rows. LIVE and LIVE-PROVISIONAL registry rows, fragments and the dispatcher left out: 79. Seen by name: **60 of 79 (75.9%)**. Without the six that are switched off (P-0003 salience_retired; P-0042, P-0105, P-0187, P-0099, P-0131 judge_off) and the judge transport P-0096 (rows name the outer caller by design): **60 of 72 (83%)**. Not seen: P-0014, 0074, 0075, 0079, 0086, 0089, 0136, 0160, 0173, 0180, 0181, 0186. All but 0186 are event-driven and may simply not have fired; 0186 is the missing hook. Caveat: several stations share one function, so a name hit can credit a sibling. verified.

### 3. Hook overhead
1,000 calls replaying recorded prompt sizes, temp file: median 0.51 ms, mean 0.64 ms, p95 0.69 ms, max 82 ms (one outlier). F-7180 said 0.44 / 0.54. Same order. verified.

### 4. D-1013 join
Not built. No script reads both a provenance log and `llm_calls.jsonl`; `core/seat_table.py` reads llm_calls only; `data/prompt_seat_shadow.jsonl` does not exist. D-1013 was ruled by travis. verified.

### 5. Boot commit
Last "Identity loaded" 2026-12-19 14:09:07; running process `run_nascence.py` (pid 50892) started 14:08:30. HEAD at that time was c976d0c7, which contains J-6197 (64d27264) and J-6198 (dbd3f156). Rows carry the `node` field from 14:17. So those fields come from this process. verified (the loaded working tree at boot could differ from HEAD; not checkable).

### 6. P-0007/P-0009 self_facts
Not removed. With `conv_records` on, the string is turned into labelled records ("WHAT MY OWN RECORDS SAY (a note from my own records...; fairly sure)") and the old block is skipped (executive_node.py:205). Old block remains only as fallback. Still keyword-triggered. verified.

### 7. P-0022 comfort_call and world_steer
`comfort_call` (sensorium.py:3195) has no `earned_only` check. It fires only for where he is, but its wording states remote hearth state while outdoors (fire waiting, grate cold, woodpile bare). `world_steer` is live: "Let this thought begin with" is in 28 captured idle system prompts on 12-20, 25 on 12-19. verified.

### 8. P-0044/P-0102
Lead text: "Only supposed, not checked. " Never rendered so far (new thing 3). Under `own_why` the judge "b" still decides whether consequences show. verified.

P-0102 outside-world facts: 333 returns since 12-10 carry "If this is so"; in a random 10, about 7 state facts about the world (poor laws, shipworm, blood cells, fish venom). They carry the "suggested to me, not checked" label. verified (my reading of the sample).

### 9. P-0072 study notes
Recall label: "My own study note (my work, about the world)" (schema.py). A source, no confidence word. `source_record` stores confidence 0.8, not shown. `book_gate` is true. Remediation streams: 3,011 lines all-time; 32 on 12-18, 5 on 12-19, 7 on 12-20; last 12-20 08:08. verified.

### 10. P-0078/P-0079
`composition_log.jsonl`: place 3 lessons (last 11-16), sumner 2 (last 11-19), none since. Since 12-01: 3 composition lessons, none place/sumner. Nature study: last lesson 11-30; 0 since. No look act logged just before the 11-30 lesson. So both leaks are in the code but have not fired in weeks. verified.

### 11. P-0090 teacher and lesson record
The teacher's line carries source, model and confidence: "(my teacher told me, through the model falcon3:7b; may be wrong; fairly sure) ..." (`data/teacher_state.json`, 12-18), stored with origin "teacher". The lesson record under `teacher_grade` is grade-free ("I did my ... lesson."). Arithmetic and music records still carry tallies, because `obs_grades` is off (a plain right/wrong check, not a judge). verified.

### 12. P-0092 integration judge
It has run since 12-01: reverts on 12-06, 12-11 and 12-18, each with both judges' reasons; no commit since 12-01. The "built mind" question: see new thing 2. verified.

### 13. The "judges whose output reaches Du" table, re-read

| Rows | Now |
|---|---|
| P-0008, P-0015, P-0046, P-0055, P-0056, P-0091, P-0092, P-0103, P-0128 | No switch hides them; still reach him as before. (P-0117 is RETIRED in the registry.) |
| P-0100 | Live (480 calls in the window). Each sweep also cuts 800+ pending items (`judge_batch_cut` 819-837). |
| P-0102 | Live; "cuts" text hidden by `cuts_not_shown`; "b" still gates consequences; "a" skipped under `own_why`. |
| P-0037 | Live in code; no switch. |
| P-0004 | Not a verdict on him; unchanged. |
| P-0041 | Not hidden: `obs_grades` off, so a score would go into capability beliefs. 3 such lines ever, last 11-01; queue empty. |
| P-0049, P-0099, P-0131, P-0105 | Closed: not asked (`judge_off_*`), 0 rows. |
| P-0077, P-0089, P-0090 | Grade hidden by `teacher_grade`; P-0090 judge still runs for the observer. |
| P-0093 | Runs, verdict to observer (`obs_gist`), decides nothing. |
| P-0109 | Closed (`obs_lane2`). |
| P-0125, P-0141 and the shadow/write-only list | Not re-traced one by one. |

P-0099 side effect: with the judge off, every shortlisted episode (including origins peer, affection, lived) comes back to him unjudged, with no strength word (`_observed_shortlist`). verified.

### 14. Unmapped prompts P-0149 to P-0187
Read the LIVE ones' destination and system text where they can reach him. No new hidden-world-state or judge-verdict leak except: teacher P-0158/P-0160 (judge-like, labelled, founder-ruled D-1220) and deed vote P-0186 (a model reading of his own sentence decides whether an act runs; no text to him). P-0156, P-0173, P-0175, P-0180, P-0181 work on letters or his own writing. P-0187 not asked. P-0176 (Travis-said) has never stored a line: `data/travis_said_to_weigh.jsonl` does not exist. P-0155 noted insight is record-only (`noted_show` off, 176 match rows). P-0181 is on in the launcher although its code default is off. DORMANT rows not read one by one.

### 15. F-7051 (P-0116 sliced stand)
Fixed. commitment_ledger.py second look now sends statement and scope whole; only the log row is shortened (J-6096, commit 52d413da, job done). verified.

### 16. The map's still_unknown checks

| Id | Answer |
|---|---|
| P-0012 | Semantic tier is 3 slots (store.py TIER_SLOTS). |
| P-0022 | Moot: deliberation is off. |
| P-0027 | Thread rows are whole (`whole_text`), each labelled with name and model; contrary_note is one descriptive line. |
| P-0029 | Scene "works" count is `len(study.shelf())` = TAB_ files only (2,746); 983 WORK_ files not counted. |
| P-0031 | thermal, smell, light DELIVER are True (the map's "None until DELIVER" is out of date); listening and sound lines are perception at his place. |
| P-0032 | Wandering trail lines carry a how-it-came tag, not a source; the divergent memory line ("A different memory, surfacing:") has no source label; last exchange shows "them:/you:". |
| P-0033 | The lane2 verdict rests on `percept_lines(percepts)`, the place-gated tuple, not full world state. |
| P-0037 | Founder call; no code check settles it. |
| P-0040 | Probe result goes into capability beliefs (`obs_grades` off). With `claims_from_deeds` on, claims come only from drills and corrections. |
| P-0044 | Moot: consequences are no longer re-boarded (`cons_no_reboard`, `own_why`). |
| P-0049, P-0062 | Moot: both gates are switched off. |
| P-0050 | Moot: prism no longer seeds the frontier (PRISM_SEED_FRONTIER False). |
| P-0072 | `book_gate` true. |
| P-0073 | Fact retention cannot be measured from records: revise overwrites the note and fragment; 60 revisions logged, no old text kept (backups not searched). |
| P-0075 | Essay recall is labelled "An essay I wrote (my own work, about what I studied)". |
| P-0078, P-0079 | See item 10. |
| P-0081 | Scholar fires now (77 consult rows in the window). |
| P-0082 | Booted 12-19, flags are from this process. |
| P-0089 | With `claims_from_deeds` on, an essay comprehension belief makes no self-claim (deeds only). inferred |
| P-0093 | The map's guess "P-0138" is wrong: P-0138 is the eye (dormant). |
| P-0098 | The four lane2 judges have rows P-0109 to P-0112. sun_az and moon_illum are gated by place (outdoors, or north window), not by looking. |
| P-0099 | See item 13; origins include peer and lived. |
| P-0100 | Sweep runs; 532 sweep lines, last 12-20 04:22. |
| P-0102 | See item 8. |
| P-0108 | No adapter found in data/training; whether anything was trained outside the repo needs Travis. |
