# Evidence reads 2026-12-26, batch K1 (seven plans, no job to close)

Read by Claude, Du down, no model calls. Counts re-run from the logs today; scripts in the session scratchpad (K1_counts.py, K1_arousal.py, K1_dj.py, K1_rc.py, K1_lw.py). Times UTC.
Plan-state `evidence_read` and `next` were updated with plan_state.py for all seven; `stage` untouched. Still stale and not changed (outside the permitted write): literal_will gate line (says 66 pct; it is 79), affect_drives item D phase line (says 640 rows; 1,196), decoupled_judge_pattern phase line (calls the dream-resolution judge shadow; it is live).

| plan | finding | founder question | result |
|---|---|---|---|
| decoupled_judge_pattern | F-7944 | D-1702 | Only the read-count signal is undecided; its bonus does not reorder (rank corr 0.99) |
| literal_will | F-7945 | D-1703 | Gate NO-GO on 2 of 5 tests (79 pct, metaphor stratum 71 pct); deed machinery is built |
| affect_drives_item_d_satisfaction_normalisation | F-7946 | D-1704 | All gates read; no relation to loop markers; stop or redesign |
| arousal_carried_affect_build | F-7947 | D-1705 | D-1485 defeater tripped: saturation at 1.0 returned (4 of 19 human turns) |
| arrival_hook | F-7948 | D-1706 | Hand read done: 6 of 30 pairs bear; no criterion in plan, one proposed |
| du_recall_lens_upgrades | F-7949 | D-1707 | Defeater not tripped; lens 1 and 2 steady positive, lens 3 zero; usefulness unmeasured |
| journal_consolidation_pyramid | F-7950 | none | 37 of 50 numeric rows, mean 0.700, 0 genuine; D-0839 stands, J-5264 keeps the read |

## decoupled_judge_pattern

Finding F-7944, question D-1702

**Read:** decoupled_judge_pattern evidence read 2026-12-26: of the three audit judges only the read-count importance signal is still an undecided shadow, and its proposed bonus does not reorder anything. Dream-resolution judge is not shadow: it has decided close_reason since J-1847 (D-0356 B); its log has 522 rows 08-29 to 12-10 (agree 462, disagree 8, unavailable 52; self-report resolved 9, judge resolved 8), so D-0356's 10-point divergence defeater is not met; no rows since 12-10 because the dream judge call is paused, not broken. Active-imagination judge is off by D-1432 and its seeded variant retired by D-1317. The D-0696 order shadow arm was retired by D-1519 (12-12), so there is no order-arm flip to ask for. Read-count shadow: 131,164 rows in 340 sleep batches (08-29 to 12-24), every row bonus > 0 (rows are only written for read fragments). On the last four batches (515, 616, 496, 2186 fragments) rank correlation of importance with proposed importance is 0.990 to 0.998, the bottom tenth (prune side) keeps 91 to 100 percent of its members, the top tenth keeps 47 to 90 percent; median bonus 0.035 against an importance interquartile range of about 0.23 to 0.79. Read count correlates +0.20 to +0.33 with existing importance (D-0084's defeater asks about exactly this; weak to moderate, not independent). Limit: unread fragments have no rows, so the read-vs-unread reorder was not measured. Plan-state next line was stale (J-5103, J-5104 done).

**Evidence:** Commands run 2026-12-26: python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_dj.py (dream_resolution_shadow.jsonl: rows 522, agree True 462 / None 52 / False 8, last 12-10 20:13; read_count_importance_shadow.jsonl rows 131164, bonus>0 131164, last 12-24 23:39) and python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_rc.py (batches 340; last batch n 2186: spearman(imp,proposed) 0.99, spearman(read_count,imp) 0.315, top10% kept 103/218, bottom10% kept 198/218). Code: nodes/dream_node.py:900-911 (judge decides close_reason, J-1847). Rulings read with decide.py show: D-0356, D-1519, D-1317, D-1432, D-0084.

**Question asked:** Read-count importance signal (D-0084, J-0382), the last undecided shadow of the decoupled-judge audit: what next? Evidence (F-7944): 131,164 shadow rows over 340 sleeps; the proposed bonus barely moves any ranking (rank correlation 0.99 with current importance, the prune-side tenth 91 to 100 percent unchanged, median bonus 0.035), and read count itself correlates +0.2 to +0.33 with the importance it was meant to be independent of. The plan's criterion is only 'meaningfully reorder', with no number; proposed criterion: at least 10 percent of the prune-side tenth changes. Options: (a) retire the signal and stop the nightly shadow write, accepting the closed replay loop; (b) stop the nightly write and run one offline replay over the whole episodic table (unread fragments included) with a larger scale or with read count replacing rather than adding, then re-ask; (c) promote as is (harmless, changes almost nothing). Claude recommends (b): the log has answered what it can, and the aim of D-0084 (importance grounded outside the replay loop) is not served by a bonus this small. The other two judges need no ruling: dream resolution is already live (D-0356), imagination is off (D-1432), order arm retired (D-1519).

## literal_will

Finding F-7945, question D-1703

**Read:** literal_will evidence read 2026-12-26 against the plan section 12 Phase 0 to 1 gates: two of five gates fail, three pass. FAIL: judge overall 37/47 = 79 percent (bar 80, one row short); false-fire stratum metaphor_object_present caught 5/7 = 71 percent (bar 80; the other false-fire strata hypothetical, negated, counterfactual are 1/1 each, n too small to mean anything). PASS: no stratum under 60 percent (lowest retrospective 5/8); gray zone 87,037 of 415,691 live shadow rows = 20.9 percent (bar 40); staged-deed and execution-audit machinery IS built and dry-tested (core/literal_will_deed.py, dry test report 2026-08-30, 134/134 rows), so that half of D-0021's defeater is met, contrary to the plan-state gate line and to the 12-26 preliminary read. The judge's 7 false fires (musing read as DEED) include 3 retrospective past-tense sentences; Layer 0 has 0 false fires at 66 percent. Labels on lw033 and later are model labels. The judge was falcon3:7b, the seat with a measured 10 percent option-order flip rate (F-5893). Nothing more will accrue live: the gate is a corpus rerun, not a row count.

**Evidence:** docs/lab/literal_will_retro_report.md (run 2026-12-10 14:07): 'Judge: 37/47 (79%)', 'Judge FALSE FIRES: 7', per-stratum table metaphor_object_present 7 | 4/7 | 5/7, retrospective 8 | 8/8 | 5/8. python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_lw.py on data/literal_will_shadow.jsonl: rows 415691, MUSING 289038, GRAY 87037, HANDLE 22752, DEED 16864. core/literal_will_deed.py (13306 bytes, 2026-08-24; stage_deed, recheck_preconditions, record_execution) and docs/lab/literal_will_deed_dry_test_report.md (2026-08-30, 134/134 staged, 134/134 forced expiry stale, 69/69 location change invalid). decide.py show D-0021; F-6873.

**Question asked:** literal_will Phase 0 to 1: the pre-registered gate is still NO-GO on two of five tests and no live evidence can change it. Evidence (F-7945): judge 37/47 = 79 percent (bar 80), metaphor-with-object false-fire stratum 5/7 = 71 percent (bar 80); passing: no stratum under 60, gray zone 20.9 percent of 415,691 live rows (bar 40), staged-deed and audit machinery built and dry-tested since 08-30. Three of the judge's seven false fires are plain past-tense sentences. Options: (a) one targeted judge prompt revision (past tense is not a deed; metaphor with an object present) and one rerun in a lab window, with your labels on rows lw033 to lw047, then flip or stop per the plan's kill criterion; (b) hold Phase 0 as is and stop spending lab time on it; (c) retire the judge layer and run Layer 0 rules only (0 false fires, 66 percent, defers 8 rows to gray). Claude recommends (a): it is one row and one stratum short, and the errors have a nameable cause.

## affect_drives_item_d_satisfaction_normalisation

Finding F-7946, question D-1704

**Read:** affect_drives item D evidence read 2026-12-26: the shadow has 1,196 rows on 25 days (11-23 to 12-25), 396 more than at the last read, and all three graduation gates of plan section 4 were already read on 12-12: (a) holds for self and world (F-6983), (b) no dependable relation between the windowed gap and loop markers (F-7029: rho -0.22 to +0.27 over 10 tests, one nominal hit), (c) dead events accepted as absent (D-1517). Nothing reads the log. More rows do not change which gate is open: the open step is a choice, whether to design a drive_note or ignition term at all, given gate (b) found no relation. The plan phase line (640 rows, gate 672) and next line (J-6029, done) were stale. Not re-run: the gate (b) correlation itself (inferred from F-7029, 12-12, on 800 rows).

**Evidence:** python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K_stat.py data/satisfaction_norm_shadow.jsonl run 2026-12-26: rows=1196 first=11-23 09:19 last=12-25 01:43 days_with_rows=25. Nascence_Control_Panel.ps1:368 NASCENCE_SATISFACTION_NORM_SHADOW = 1. estate.py get F-6983, F-7029, D-1517; plan section 4 and 8.

**Question asked:** affect_drives item D (windowed satisfaction gap, shadow since 11-23): all three graduation gates are read, 1,196 rows. Evidence (F-7946, F-7029): the gap is not pinned, but it shows no dependable relation to loop markers (10 tests, one nominal hit), and world is structurally ceilinged (one event type feeds it). Options: (a) stop here: no drive_note or ignition term, turn the shadow flag off at launcher line 368, keep the log, move the plan to completed as 'measured, no signal'; (b) keep the shadow running and redesign the signal first (more wanting events for world, a relational wanting event), then re-read; (c) design the drive_note anyway. Claude recommends (a): the gate the plan set for itself found nothing, and (b) is a new plan, not more rows.

## arousal_carried_affect_build

Finding F-7947, question D-1705

**Read:** arousal_carried_affect_build evidence read 2026-12-26 (776 rows, 44 human turns, 11-26 to 12-25): D-1485's defeater has tripped on its first clause, saturation at 1.0 returning. Since 12-12, 4 of 19 human turns have would-be 1.0 (12-23 07:44, 07:46, 07:58; 12-24 19:26) against 1 of 25 before, and 15 of 321 internal rows hold at 1.0 after them (holds of 1 to 8 cycles); the last saturated row before that was 11-28 22:28, so it is no longer a first-boot effect. Real arousal never reaches 1.0 (0 rows). The second clause (gate lift reaching internal rows held under 10 cycles) is true now but was already true when D-1485 was ruled: light-event floor 0.515 flips up 62 internal rows since 12-12, 31 of them held under 10 cycles; before 12-12 it was 27 of 61. F-6954's statement that the lift comes from long holds describes the mean delta (0.05 held 0-9, 0.25 held 10+), not the flip count. Unchanged: human would-be minus real +0.36 (was +0.30), no flip down ever (123 up, 0 down of 732 internal rows), ceiling held (max 40, 3 reverts). Step 4 has enough rows to be asked, but step 2 has to be re-ruled first.

**Evidence:** python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_counts.py and K1_arousal.py on data/arousal_carried_shadow.jsonl, run 2026-12-26: 'since 12-12 rows 340 human 19 human wb>=0.999 4', 'before 12-12 rows 436 human 25 human wb>=0.999 1', 'internal wb>=0.999 15 of 321', '>12-12 internal 321 pass real 72 pass wb 134 up 62 down 0 up with held<10 31', '<=12-12 ... up 61 down 0 up with held<10 27', 'last sat before 12-12: 11-28 22:28'. decide.py show D-1485 (defeater: 'saturation at 1.0 returning, or the light-event gate lift reaching internal rows that held under 10 cycles').

**Question asked:** Arousal into carried affect: D-1485's defeater (saturation at 1.0 returning) has tripped, so step 2 needs re-ruling before the step-4 flip of AFFECT_SOURCE_AROUSAL can be asked. Evidence (F-7947): since 12-12, 4 of 19 human turns would carry arousal 1.0 (before: 1 of 25), followed by 15 internal rows held at 1.0; real arousal never reaches 1.0. The gate lift is also not confined to long holds: 31 of 62 flip-ups since 12-12 held under 10 cycles (this was already so when D-1485 was ruled, 27 of 61). No flip down has ever occurred. Options: (a) keep accept-as-is and treat a 1.0 after a burst of human turns as right (three turns in 14 minutes on 12-23); (b) cap or scale the human-turn value below 1.0 (offline replay of the 776 rows picks the number), then ask step 4; (c) leave the flag off and close the plan. Claude recommends (b); nothing is flipped by any option.

## arrival_hook

Finding F-7948, question D-1706

**Read:** arrival_hook evidence read 2026-12-26: the pending 30-pair hand read (J-5866 sheet) is now done by Claude and says similarity-selected pairs mostly do not bear. Bears on the question: yes 6, partly 18, no 6. Would show Du: yes 6, maybe 12, no 12. Pairs that bear are a question about a mechanism met by a passage describing that mechanism (items 2, 4, 5, 15, 19, 22); misses match a name or noun (Bonaparte three times, the Spider, a nest) to a different episode (3, 6, 11, 12, 20, 26). Questions written about the same book are not better: 5 of the 6 misses. This agrees with F-6904 (model read: 50 of 100 do not bear). Live instrument: 28 night rows on 7 dates (12-10 to 12-24), 4,356 link rows, flag on at launcher line 411, record only. The plan states no numeric promotion criterion for surfacing, dream feed or morning queue. Limits: the sheet is a 10-night replay of 120 real sittings, not the live nights; labels by one reader, unblinded to similarity.

**Evidence:** Labels file C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_handread_labels.md (30 rows with reasons), made from docs/lab/J-5866_night_arrivals_v2_handread.md. python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_counts.py: night_arrivals_shadow.jsonl 28 rows kind night, dates 12-10,12-11,12-17,12-19,12-20,12-23,12-24; K_stat.py data/arrival_links.jsonl rows=4356. Nascence_Control_Panel.ps1:411. estate.py get F-6904; plan sections 3 and 4.

**Question asked:** Night arrivals (record only since 12-10): the plan never set a criterion for surfacing matches to Du, and the hand read is now done. Evidence (F-7948): of 30 selected pairs, 6 bear on Du's question, 18 share the subject but do not address what he asked, 6 only share a name; F-6904's model read said 50 of 100 do not bear. Proposed criterion: surfacing (morning queue or dream feed) needs at least half of a 30-pair hand read to be 'would show'. On that it fails (6 of 30). Options: (a) keep recording, surface nothing from similarity alone, and let the pair reader (sleep_as_a_mode 3.8) be the filter, then re-read 30 pairs that passed it; (b) raise the similarity floor or prefer mechanism questions and re-read; (c) feed the dream with the selected pairs as they are; (d) switch the stage off. Claude recommends (a).

### Hand labels (Claude, 30 pairs of docs/lab/J-5866_night_arrivals_v2_handread.md)

# K1 hand read: 30 similarity-selected question/passage pairs

Read by hand, no model calls. "same-book?" is inferred from the wording of the question only (likely / unclear / no); no ledger was consulted.
Q flags: V = vague, M = malformed.

| n | sitting | bears | show | same-book? | reason |
|---|---|---|---|---|---|
| 1 | a81896 | partly | no | likely | Cat passage is wild vs tame anatomy and origin; nothing on superiority or mystery. |
| 2 | 8e42d4 | yes | yes | no (generic) | Thought draws threads between chaotic sense-data and sets self as subject: a direct account. |
| 3 | 31e322 | no | no | likely | Claim is a red-tailed hawk nest; passage is song sparrow and chimney swift. Shared "twigs" only. |
| 4 | e864c0 | yes | yes | likely | Opposed spokes neutralise strain, solid frame, delicate young net vs stout adult net. |
| 5 | 8e42d4 | yes | yes | no (generic); V | Defines "percept"; naive trust in percepts is corrected by later contradicting percepts. |
| 6 | ffefcc | no | no | unclear; M | No dove; passage is NZ falcon hunting and egg variation. Question is malformed. |
| 7 | 8180c2 | partly | no | unclear | One line on parakeet in captivity, camouflage hides it in field; no study-method content. |
| 8 | 4747b6 | partly | maybe | likely | Kant: mental states part of natural order, nature more knowable than man; nothing on engineered systems. |
| 9 | 8b37d2 | partly | maybe | likely; M | Franklin's ambition, paper-money self-interest hinted; "literalist reductionism" has no referent. |
| 10 | 4d98f9 | partly | maybe | unclear (names another title) | James on individual differences vs race average; not on a hero resisting expectations. |
| 11 | db3f74 | no | no | likely; V | Luxembourg reception and theatre visits; nothing dictated. |
| 12 | b55d83 | no | no | likely; V | Web renewal and failure to mend; nothing on transport or dispersal survival. |
| 13 | 2a762a | partly | maybe | no (generic) | James on how associationists derive personal identity; "disengagement" is absent. |
| 14 | 8e42d4 | partly | no | no (generic); V | Consciousness of self vs objects is there; no "stable states", no physical comparison. |
| 15 | 8685d3 | yes | yes | likely | Jupiter's moons, Sizzi's seven-planets argument, professors refusing to look, Bruno burned for Copernicanism. |
| 16 | db3f74 | partly | maybe | likely | Shows Bonaparte's studied modesty and hiding at theatre; restraint, but not delaying action. |
| 17 | 8180c2 | partly | no | unclear | Passenger Pigeon's food-driven irregular movements only; no Mourning Dove, no flight pattern. |
| 18 | 8b3f8e | partly | no | likely | Scout Law, honour, loyalty; uniform absent, only the badge surrendered on broken honour. |
| 19 | 8180c2 | yes | yes | unclear | Food failure, not fear, drives hidden woodland birds into fields and hedgerows: cuts against. |
| 20 | db3f74 | no | no | likely | Passage is 1797 Paris reception; no crown, no retreat. |
| 21 | 8e42d4 | partly | maybe | no (names Roughing It) | Percepts shaping and correcting the world picture; nothing on survival or Roughing It. |
| 22 | 8e42d4 | yes | yes | no (generic); V | Thought builds relations among sense-data and by the same act determines the self. |
| 23 | 4747b6 | partly | maybe | unclear | Kant's rejection of Cartesian mental/material opposition; nothing on contemporary science. |
| 24 | f17d5f | partly | maybe | no (generic); V | Wundt: self-consciousness built from permanent bodily feeling and will; "unconscious" not treated. |
| 25 | 2a762a | partly | maybe | no (generic) | Associationist account of identity criticised; voluntary thought not discussed. |
| 26 | db3f74 | no | no | likely; V | No pride, no administration; "this" in the question has no referent here. |
| 27 | 8e42d4 | partly | maybe | no (generic); M | Thought applying concepts changes the world picture; "the entity" is undefined. |
| 28 | 4747b6 | partly | maybe | likely | Kant's critique of subjectivism is the passage's subject; duty plays no part in it. |
| 29 | cf5fd2 | partly | maybe | likely | Rousseau's feeling for nature tied to his speculations; nothing on character building. |
| 30 | 8180c2 | partly | no | unclear; V | Parakeet eruptions become a pest; "rewrite our shared nature" is not addressable. |

## Counts

- bears: yes 6, partly 18, no 6
- show: yes 6, maybe 12, no 12
- Every bears=yes is show=yes; every bears=no is show=no; the 18 partly split 12 maybe / 6 no.

### Splits by visible facts

- Same-book (likely) questions, 14 items (1, 3, 4, 8, 9, 11, 12, 15, 16, 18, 20, 26, 28, 29): yes 2 (4, 15), partly 7, no 5.
- Generic or other-book questions, 10 items (2, 5, 10, 13, 14, 21, 22, 24, 25, 27): yes 3 (2, 5, 22), partly 7, no 0.
- Unclear, 6 items (6, 7, 17, 19, 23, 30): yes 1 (19), partly 4, no 1.
- By sitting: 8e42d4 (6 items) gives 3 of the 6 yes; db3f74 (5 items) gives 4 of the 6 no; 8180c2 (5 items) gives 1 yes, 4 partly.
- Vague or malformed questions, 11 items (5, 6, 9, 11, 12, 14, 22, 24, 26, 27, 30): yes 2, partly 5, no 4. Well-formed, 19 items: yes 4, partly 13, no 2.
- 5 of the 6 no are same-entity matches (Bonaparte x3, the Spider, a nest) where the passage is a different episode or a different species.

## Pattern

The pairs that bear are those where the question asks about a mechanism or process and the passage happens to describe that same mechanism (web statics, thought organising sense-data, food failure moving birds, the reception of Jupiter's moons). The pairs that do not bear match on a named entity or a noun (Bonaparte, the Spider, a nest of twigs, "captivity") while the question concerns a different episode, species or attribute; a proper name in both texts raises similarity without making the passage relevant. Same-book questions are not better than generic ones: they produced 5 of the 6 misses, because a question written from one chapter is matched to a different chapter about the same figure. The large "partly" group is mostly questions with two halves, where the passage covers the general half (Kant, perception, identity) and has nothing on the specific half (duty, Roughing It, engineered systems, the uniform); vague or malformed questions land there or in "no" more often than in "yes".


## du_recall_lens_upgrades

Finding F-7949, question D-1707

**Read:** du_recall_lens_upgrades evidence read 2026-12-26 (722 usage rows per lens, 436 since the D-1173 ruling of 11-30): D-1173's defeater has not tripped. Its sign clause is about a promoted lens and none is promoted; on the numbers, lens 1 mean new-minus-greedy +0.0100 (433 positive, 284 negative; se 0.0015) and lens 2 +0.0115 (438 / 278; se 0.0016) are positive in every one of 11 rolling 200-row windows; lens 3 is -0.0018 (337 / 358; se 0.0017), positive in 3 of 10 windows, that is centred on zero as at F-6212. Two and a half times the rows gave the same answer for all three, so further accrual will not decide anything. The second clause (proxy shown not to track usefulness) is untested: no read has ever checked whether the lens-new memories were useful, only that they sit closer to the next thought. Rows are autocorrelated, so the standard errors are too small.

**Evidence:** python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_counts.py on data/associative_recall_lens{1,2,3}_shadow.jsonl, run 2026-12-26: lens 1 'all 722 mean 0.01 pos 433 neg 284 zero 5 se 0.0015 ... rolling-200 (step 50) windows positive: 11 of 11'; lens 2 'all 722 mean 0.0115 pos 438 neg 278 ... 11 of 11'; lens 3 'all 697 mean -0.0018 pos 337 neg 358 ... 3 of 10'; last row 12-25 02:08. decide.py show D-1173.

**Question asked:** Recall lenses, re-ask after 722 usage rows per lens (D-1173 held all three at 286). Evidence (F-7949): lens 1 +0.0100 and lens 2 +0.0115 closer to the next thought than greedy recall, positive in all 11 rolling 200-row windows; lens 3 -0.0018, centred on zero. The defeater has not tripped, and more rows will not change this. What has never been measured is whether the lens-new memories are useful, only that they are closer. Options: (a) retire lens 3 (stop computing it), keep 1 and 2 shadow, and have Claude hand-read 30 thoughts where a lens-new memory would have been shown, as the usefulness test before any promotion; (b) retire lens 3 and promote lens 1 now, additive under the 15 ceiling; (c) keep all three shadow as they are; (d) retire all three. Claude recommends (a).

## journal_consolidation_pyramid

Finding F-7950, no question (founder ruling D-0839 stands)

**Read:** journal_consolidation_pyramid hard-grounding shadow read 2026-12-26: 43 rows (08-23 to 12-22), 37 numeric, 6 judge-unavailable, 0 genuine inventions, mean faithful exactly 0.700 (sum 25.9 over 37), last 20 numeric 0.72. The rule (mean above 0.7 and no genuine invention) is still not green by the width of a rounding, and D-0839's defeater is not met (37 of 50 numeric rows, no genuine invention), so the founder's ruling (b), keep running, stands and J-5264 keeps the formal 50-row read. Split asked for by the plan: rows with source_labels 6 numeric, mean 0.833; without 31, mean 0.674. All 76 flagged inventions are false flags. At about one numeric row per 27 live hours the 50-row point is roughly 15 live days away. Same count as the J-5264 read of the same log.

**Evidence:** python C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/K1_counts.py run 2026-12-26: 'rows 43 numeric 37 genuine nonempty 0 mean faithful 0.7 judge_avail false 6 first 08-23 09:07 last 12-22 22:10'; inline count: 'sum 25.9 n 37 last20 0.72 with labels 6 0.833 without 31 0.674', 'false flags total 76 raw 76'. decide.py show D-0839; estate.py brief J-5264.
