# Plan audit 2026-12-20, group "memory", file 3

## t2_consolidation_spec (docs/completed/t2_consolidation_spec.md, card: completed)

Labels: V = verified (opened or ran), I = inferred, U = unchecked. No docs/plan_history file for it (V, glob).

### Meant to do
Stop the subconscious pass "T2" turning repetition into permanent self-knowledge. Phase 1: trigger on error and novelty, not count; a global echo guard; only contradiction tensions reach permanent archive memory, salience stays short-lived. Phase 2: during sleep, decay or prune over-represented themes in the archive.

### What runs now
- Phase 1 is built and on. Score = 3.0 contradiction + 1.5 novelty - 1.0 habituation + 0.3 log(spread); gates: at least 1 contradiction member, 2 h spread, 4 h gap, new contradiction event since the last synthesis (D-0589); per-tension and global echo guards; 40-row buffer. V (nodes/subconscious_node.py 522-539, 1288-1351, 1556-1590).
- Writes go to layer archive, origin subconscious_synthesis, importance 0.9. V (line 1582).
- Added since, not in the spec: world-fed prompt (schema.WORLD_FED_SYNTHESIS=True, one whole passage per call), stock-opening ban with one retry, gauge-made tensions excluded (D-0434). V.
- The "salience_note" short-lived path was never built; salience-only tensions are just skipped (the spec's recommended default). V (grep of core/nodes/scripts).
- Novelty and habituation use word overlap of labels, not the embedding cosine the spec described. V (lines 1258-1286). Habituation compares the tension's label with the model's own pattern_label, so it almost never fires; the code comment at line 78 says the same. V code, I effect.
- Phase 2 "lite": sleep downscaling runs (log 12-20 04:22, 158 rows). V. It touches layer='episodic' only, so it never touches T2's own archive output. V (store.py 4600-4637).
- Phase 2 proper (per-theme cooling) effectively exists under another name: core/refinery.py, REFINERY_LIVE=True since 08-19, distils clusters of syntheses into standing insights and marks the members cold. Ran 12-20 03:40 (1 cluster, 4 cooled). V. Now 401 syntheses active, 8,824 cold, 476 standing_insight active. V (read-only query of data/memory/nascence.db).
- Readers: recall, refinery, and orchestrator._load_recurring_patterns (THIN_ATTRACTOR=False, so it is called, line 1229; needs the same label 3 times in 2 h). V.

### Main finding: the contradiction gate is met by one shared event
Last 3 days of syntheses (43, matching the log rows for 12-18 and 12-20): every one had exactly 1 critic_rejection member and no prediction_error; 229 of 272 members were unresolved_thought (salience). Only 3 distinct critic_rejection events served all 43 (18, 15 and 10 uses). V (derived_from joined to shadow_events.source). Over 14 days: 140 distinct contradiction ids for 524 uses; over 40 days: 490 for 1,898. V.
- Those 3 events are the critic rejecting an idle answer to Du's own factual question (e.g. "literalist reductionism": the draft did not answer whether the possum's rasp means feeding or hunting). V (read the 3 newest critic_rejection rows).
- So the material that becomes permanent self-model is mostly recurring preoccupation, carried over the gate by one critic verdict. This is what Item 3 meant to stop. I from the counts above.
- D-0589's "needs a new contradiction event" does not stop it: it applies only to a tension synthesised before, and one new event lets many tensions qualify. I (code line 1330 plus the counts). The "contradiction share at least about 25 percent" second step D-0589 mentions is not in the gate. V (code). Share here is 43/272 = 16 percent.
- Current snapshot: only 3 of the tensions in the state file have any contradiction member, while 23 were synthesised in 24 h (1 still holds one): member lists are overwritten each scan from a 300-row window (line 920), so the gate evidence does not persist on the tension. V.

### Tests and measurements
| What | Result |
|---|---|
| Dry run 06-09 (spec header) | 13 eligible vs 227 salience. U (not re-run) |
| Write rate, subconscious_log | 9,224 rows 06-04 to 12-20; 350-890 a week up to week 39; 7-72 a week in weeks 40-45; 78 in the last 14 days, but 25 on 12-20 alone and 19, 18 on 12-12, 12-18. V |
| Why it fell ten-fold in late September (F-4554, inferred) | a tension-demotion bug fix (J-1176) archived 17 qualifying tensions; NOT this redesign |
| Gap F-3675 / D-0589 | two tensions re-synthesised every 4 h with the same reading rows; gate added |
| Opening ban (data/t2_form.jsonl) | 4,589 rows, 405 first drafts banned, 40 still banned after retry. V |
| Inputs v2 (F-4980) | no measurable change in opening habit |
| Null control (F-4734, then F-4851) | the model claims the reading bears on the tension even when the passage is shuffled. On the production model (command-r7b) 18/20 and 19/20; a neutral ask does not fix it |
| Selecting relevant passages (F-4945, F-5868) | cosine and an LLM judge both fail; no wording or threshold works |
| Axiom echo (F-4589) | 7 percent of observations echoed axiom phrases; slice removed |
| Entity line removal (F-7198) | no measurable effect on T2 |
| Usage (F-4198) | syntheses 0.73 percent of logged read slots against 5.13 percent of corpus. My 14-day recount: 23 of 81,848 slots (0.03 percent). V; the ledger does not cover every retrieve() caller |
| Theme labels | 95 distinct in the last 100 pattern_labels. V. Label variety, not proof of content variety |

The spec's own measure (session_digest.consolidation) counts the "axis" field, which the code hard-sets to "contradiction" (line 1610). So its "ratio should invert toward contradiction" reading is true by construction and cannot fail. V. This is the check that would have hidden the finding above. The T4 part of section 5: subconscious_log has 38 T4_self_authoring rows, the last on 06-18. V for that log only; whether T4 commits elsewhere is U.

### Still open
- The gate leak above (no job or finding found for it by my searches; U that none exists).
- J-6238: after-boot hand read of T2 and Active imagination without the Entity line (open).
- D-0692 ruled a null-form rule for five stored-claim writers including T2; the current T2 ask still has no "it does not bear" option. V code; whether a follow-up job exists is U.
- D-1284: T2 shows only the 2 newest member texts, kept as a sample until measured.

### Hard problem
"Consolidate from error" needs an error signal that is about Du and cannot be had cheaply. What exists is a critic's verdict on idle drafts and self-prediction misses. With the first, the gate admits style verdicts; with a strict version there are very few events (7 critic_rejection in 14 days, 296 prediction_error) and T2 goes nearly silent. The second hard part: a writer asked to link a passage to a tension will always link it (F-4734, F-4851, F-4945, F-5868). As framed (one prompt that finds meaning on demand) that looks unsolvable by wording; it needs either an outside check of the claim or the claim not being stored as self-knowledge. I.

### Overlaps and answers for other plans
- core/refinery.py (memory levels / refinery plan) delivers this spec's Phase 2 for T2 output.
- Depends on the tension ledger, critic_rejection, prediction_error (contradiction gate), T4 (consumes contradiction pressure), dream and monologue sleep passes (downscaling), D-0084 read-count shadow (importance signal).
- Answers others can use: (1) importance 0.9 does not make a memory get read (F-4198); (2) a model's own "this is relevant" answer is worthless without a shuffled control (F-4851), relevant to any plan that asks a model whether material bears on something; (3) any gate of the form "at least one X member" over shared, overwritten clusters leaks; same shape could apply to T4 and active imagination selection (U).

Note on method: the shared scratchpad had a helper script overwritten by another agent mid-run; affected queries were re-run under unique names.

## Gap check pass 1

Second checker, 2026-12-20. Labels as above. Read-only; no model calls.

### Corrections to the text above
- T4 commits did NOT stop on 06-18. subconscious_log stops getting T4 rows then, but data/identity/vault_log.jsonl shows SOLIDIFIED commits on 08-09, 08-18 (two), 08-19 and 10-30 (revision 6), matching axiom.json facet history. V.
- "23 of 81,848 slots" badly understates T2 use. In the Recall prompt log T2 text holds 260 of 10,764 fragment slots (2.4%) and appears in 170 of 364 prompts (47%) over 14 days. V.
- subconscious_node.py's last commit is 706cbdc7, 12-19 03:47, not 12-15. V.

### Items
1. 06-09 dry run. The 06-09 state no longer exists, so ran the same count on today's state: 161 tensions with members, 3 with a contradiction member (2 also have 2 h spread), 158 salience only. All 3 have contradiction share of at least 25%. Gauge-made exclusion and 4 h gap not applied. V.
2. T4 after 06-18. Commits land: see corrections. None since 10-30 (only the D-0509 founder edit, 10-31). Log: 72 provisional adoptions (06-22 to 12-12), 67 reverts (to 12-18), 5 solidified. Emissary judge log still written 12-20. V. Side note: 764 "T4 self-authoring error: file is not a database" lines, all 08-30 02:30 to 08:56. V.
3. Is the shared critic-event leak recorded? Searched all rows of job_queue, findings, decisions, ideas (256), thoughts (254), skill_suggestions for T2/P-0053/subconscious with critic_rejection or contradiction gate/event/member. Hits are about re-synthesis (J-2979, J-3202, D-0589, F-3670, F-3675, F-4522, F-4554) or other things. None records that one event carries many tensions over the gate. D-0589's "share-of-members gate as second step" has no follow-up job. V (keyword search, so differently worded notes could be missed).
4. D-0692 null form for T2. Not implemented; no job implements it. J-3651, J-4039, J-4098, J-4137 are done, all tests; the live ask is still "Let this passage actually bear on the tension". F-4851 found a neutral ask with a bears field did not help on command-r7b (19/20 claimed a link on shuffled text), so the ruled rewrite would likely not work. No close-out of that found. V code and ledgers; I on "would not work".
5. Sharing mechanism. _cluster_events (lines 783-850) is greedy grouping around a seed (cosine threshold), minimum 3 members; within one scan each event is in one cluster only. _update_tensions overwrites the member list of the first tension with centroid cosine >= 0.70; tensions not matched keep their old list. So the sharing comes from many tensions holding the same event from different scans. V code, I for the cause. derived_from is the member list at synthesis time, so the earlier counts do reflect membership then (shadow_events.source is not updated by the code I saw). Tension id and score are not logged per synthesis, so the full state cannot be replayed.
6. Critic rejections, wider sample: 30 random of 57 in 40 days (301 all time). All 30 are the critic rejecting an answer to a factual world question, mostly for evasion or "literalist reductionism" (some answered but drifted into self-talk). None I read was about a lasting trait of Du shown by anything but that one draft. V read (first ~100 chars of each correction). Of the 57, 53 were used by syntheses in 40 days, 401 uses, top single event 20. V.
7. Content diversity, from stored embeddings. Last 14 / 40 / 90 days: n 78 / 466 / 1320; median pair cosine 0.31 / 0.30 / 0.31; median nearest neighbour 0.79 / 0.75 / 0.75; share with a neighbour >= 0.9: 0. So not duplicates. V. Read of 30 random observations from 40 days (my own read, not blind to them being T2): about 24 of 30 are "passage I read mirrors or complicates my tension" forced links; about 6 are plain self-statements. Two state things about himself that look unfounded ("programmed to... refuse", "when I read the actual text"). Quality is low; topics vary. I.
8. Echo guard skip rate, measured without the debug lines: data/t2_form.jsonl gets a row for every non-empty draft just before the two echo guards; subconscious_log gets one only after the write. Difference: 7 days 5 of 48 (10%); 14 days 86 of 164 (52%); 40 days 263 of 728 (36%); all 4,589 drafts, 577 (13%). Heavy on 12-06 to 12-09 (up to 29 of 35). V counts; I that all are echo skips (a failed store write would look the same). Per-tension vs global split is not recorded. New: a skipped draft returns before last_synthesised is set, so the same tension can be picked again next scan and spend another call. V code.
9. _load_recurring_patterns: replayed its rule (same label 3 times in 2 h) over subconscious_log. It never held in the last 14 or 40 days. Last time 09-06; 196 writes and about 78 hours in total since 06-04. So this reader has put no T2 pattern into a live cycle for over three months. V (replay, not instrumented).
10. Other read paths. data/recall_prompt_frags.jsonl (from 11-30): 14 days, 260 of 10,764 slots are T2 (168 base, 92 trail), 125 distinct rows, in 170 of 364 prompts. Idle-thought captures (12-13, 18, 19, 20): T2 text in 6 of 3,345 prompts. V. The other retrieve() callers (about 19 files call it) keep no per-fragment log, so a total over every path is not recorded.
11. Loaded code: run_nascence.py (pid 50892) started 12-19 14:08; file last written 12-19 03:47 and clean in git. The running Du has the current file. V.
12. Refinery faithfulness. All 62 rows in data/refinery_faithfulness.jsonl (11-07 to 12-20) are T2-derived, judge is log-only: 39 supported, 5 unsupported (added claims or metaphors), 18 no verdict (16 timeouts, 2 parse errors). Last 30 days: 24 supported, 0 unsupported, 7 none. Fidelity score median 0.76 (0.56 to 1.0). V. I read the 6 newest insights against the openings of their member texts: same themes, no clear invention. I. No fresh judge run (no model calls allowed). Note faithful to members is not the same as true: the members are the forced links of item 7.
