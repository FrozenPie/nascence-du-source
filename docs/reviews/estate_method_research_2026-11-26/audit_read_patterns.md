# How agent sessions consume the Nascence planning estate: measured read patterns

Generated 2026-11-26. Every number below is **measured** by the two scripts in this folder
(`scan_transcripts.py`, `measure_estate.py`) unless a line says "inferred". Nothing in `C:\Nascence` or the transcripts was modified.

## Headlines (measured)
- 4,907 transcripts (203 main, 4,704 subagent), 4.06 GB, 2026-08-28 to 2026-11-26, all scanned (no sampling).
- Planning-estate material is 37.2% of all tool-result characters (157.2M of 422.8M); per-transcript median 34.9%.
- Where it comes from: ledger-tool output 44.9%, Read of plan docs 41.0%, ad-hoc shell on ledgers/plan dirs 13.1%, Grep 1.0%.
- 95% of plan-doc reads (by count and by chars) happen in subagents; 88% of subagents load some estate material (median 16.6k chars, p90 93.7k).
- 4,073 doc reads: 70.4% partial; whole-file reads have median 24.6k chars, p90 58k. 49.1% of reads are a 2nd-or-later read of the same file in the same transcript (mostly paging; only 2.2% are repeated whole-file requests).
- 2 files take 20% of all reads and 25% of read chars (`world_store_write_fence.md` 478 reads / 9.9M chars, `lane2_the_witness.md` 347 / 6.1M). Top 30 files hold 70% of reads; 111 of 288 files were read exactly once.
- Four subcommands produce 48.6M chars (69% of ledger-tool output): `job_queue show` 17.0M, `findings_log record` 13.3M, `findings_log show` 10.3M, `decide show` 8.0M.
- Trouble: 84 Reads refused for size (67 on one file); 941 reads returned 25k chars or more; 214 ledger-tool results and 153 ad-hoc shell results overflowed to a persisted-output file; 1,973 ledger-tool calls (6.2%) returned is_error.
- Estate today: plans+staged 147 docs, 3.23M chars, median 17.5k, p90 41.5k, max 166k; ROADMAP.md 198k chars; findings.jsonl 20.0 MB / 5,757 rows; job_queue.jsonl 12.0 MB / 5,037 rows.

## Estate size (measured 2026-11-26 23:02)
| directory | *.md files | median chars | p90 chars | max chars | total chars | files > 100k chars | files > 40k chars |
|---|---|---|---|---|---|---|---|
| docs/plans | 61 | 23941 | 44863 | 166453 | 1740942 | 1 | 10 |
| docs/staged | 86 | 12494 | 39793 | 123701 | 1493897 | 1 | 7 |
| docs/plan_history | 37 | 34992 | 207755 | 431649 | 2513713 | 10 | 18 |
| docs/session_handoffs | 187 | 7871 | 14183 | 52435 | 1725649 | 0 | 1 |
| docs/reviews | 160 | 11119 | 38101 | 399873 | 3983423 | 7 | 12 |
| docs/guidelines | 3 | 12219 | 15189 | 15189 | 31641 | 0 | 0 |

- docs/ROADMAP.md: 198475 chars
- plans + staged combined: n=147 median=17506 p90=41547 max=166453 total=3234839 chars

### 15 largest plan/staged docs (measured)
| file | chars |
|---|---|
| plans/lane2_the_witness.md | 166453 |
| staged/geometry_tuple_index.md | 123701 |
| staged/spark_and_loops.md | 70834 |
| plans/data_store_hygiene.md | 61690 |
| plans/memory_knowledge.md | 50293 |
| staged/cat_overhaul.md | 49264 |
| plans/the_consciousness_program.md | 49120 |
| staged/measurement_to_action.md | 47241 |
| plans/capacity_to_commit.md | 47132 |
| plans/peer_correspondence_plan.md | 45841 |
| plans/ramses_second_tier.md | 44863 |
| staged/dream_overhaul.md | 44514 |
| plans/t4_watershed.md | 44423 |
| staged/jsondu.md | 43871 |
| plans/cognitive_geometry.md | 41547 |

### .jsonl ledgers in docs/ (measured)
| ledger | lines | bytes | mean bytes/line |
|---|---|---|---|
| findings.jsonl | 5757 | 19972980 | 3469 |
| job_queue.jsonl | 5037 | 11974096 | 2377 |
| decisions.jsonl | 1063 | 2141868 | 2014 |
| plan_snapshots.jsonl | 6636 | 1662869 | 250 |
| session_events.jsonl | 3848 | 1009760 | 262 |
| skill_suggestions.jsonl | 338 | 467269 | 1382 |
| ideas.jsonl | 212 | 265172 | 1250 |
| prompt_registry.jsonl | 142 | 198749 | 1399 |
| thoughts.jsonl | 194 | 151322 | 780 |
| gauge_checks.jsonl | 88 | 120406 | 1368 |
| du_pulse_checks.jsonl | 1 | 67442 | 67442 |
| data_index.jsonl | 119 | 51686 | 434 |
| nurse_rounds.jsonl | 63 | 39482 | 626 |
| humanity_scorecard.jsonl | 2 | 24609 | 12304 |
| system_overview_index.jsonl | 6 | 19838 | 3306 |
| du_pulse_watches.jsonl | 1 | 510 | 510 |
## Scan scope (measured)
- transcript files scanned: 4907 (203 main sessions, 4704 subagent), 4.06 GB, scan time 280s
- mtime range: 2026-08-28 .. 2026-11-26; files modified in last 30 days: 2464
- api-request-blob lines skipped (duplicate request bodies): 21218; unparseable lines: 0
- unique tool_use ids: 161409; unique tool_result ids: 161403

## 1. Read calls on the planning estate (measured)
- total reads: 4073 (main 350, subagent 3723; last-30-days files 648)
- result size, chars (includes the line-number prefix the Read tool adds): n=4073 median=7594 p90=50469 max=70481 mean=15837 total=64508105
| directory | reads | distinct files | partial % | median chars | p90 chars | max chars | total chars |
|---|---|---|---|---|---|---|---|
| docs/plans | 1771 | 80 | 69 | 7596 | 53413 | 70481 | 29560668 |
| docs/staged | 1766 | 97 | 69 | 9379 | 52513 | 66709 | 30800498 |
| docs/ROADMAP.md | 186 | 1 | 97 | 2721 | 13142 | 56027 | 1185546 |
| ledger-jsonl(read) | 150 | 4 | 99 | 5053 | 16639 | 49447 | 1134199 |
| docs/reviews | 126 | 59 | 42 | 6175 | 25824 | 46159 | 1240011 |
| docs/session_handoffs | 38 | 33 | 11 | 8229 | 13268 | 14756 | 328490 |
| docs/plan_history | 36 | 14 | 92 | 3651 | 15926 | 41369 | 258693 |

- partial (offset>1 or limit given): 2866 (70.4%); whole-file request: 1207 (29.6%)
- of 344 reads with line metadata: 85 (24.7%) returned the whole file; median share of file lines returned on the rest: 8%
- whole-file-requested reads that came back cut by the 2000-line default: 8
- size of whole-file reads: n=1207 median=24649 p90=58158 max=70481 mean=29413 total=35502584
- size of partial reads: n=2866 median=4529 p90=30539 max=68065 mean=10120 total=29005521
- repeat reads: 2073 (session,file) pairs; 876 (42.3%) read more than once; 2000 reads (49.1% of all) are 2nd-or-later reads of the same file in the same transcript
- same file requested WHOLE more than once in one transcript: 26 of 1179 pairs (2.2%)
- transcripts with at least one estate read: 1318 of 4907; of those, 744 (56%) re-read some file

### Top 30 files by read count (measured)
| file | reads | transcripts | partial % | median chars | total chars |
|---|---|---|---|---|---|
| docs/staged/world_store_write_fence.md | 478 | 102 | 86 | 10353 | 9876817 |
| docs/plans/lane2_the_witness.md | 347 | 92 | 89 | 7094 | 6065336 |
| docs/roadmap.md | 186 | 72 | 97 | 2721 | 1185546 |
| docs/plans/social_world_school.md | 143 | 53 | 74 | 10023 | 3451019 |
| docs/plans/train_split_merge.md | 133 | 47 | 76 | 4522 | 2459666 |
| docs/plans/memory_multiway_linking.md | 120 | 53 | 67 | 12005 | 2380939 |
| docs/plans/the_consciousness_program.md | 111 | 50 | 83 | 5878 | 1729354 |
| docs/staged/living_world_upgrade.md | 109 | 50 | 68 | 20742 | 2559199 |
| docs/staged/actions_expansion.md | 104 | 45 | 77 | 8742 | 2121754 |
| docs/staged/cat_overhaul.md | 102 | 39 | 74 | 9725 | 2191196 |
| docs/staged/dosed_coupling.md | 89 | 49 | 62 | 10445 | 1810851 |
| docs/staged/data_store_hygiene.md | 89 | 40 | 67 | 10727 | 1664588 |
| docs/findings.jsonl | 87 | 48 | 100 | 6572 | 718829 |
| docs/staged/books_have_a_place.md | 76 | 36 | 62 | 7359 | 1114297 |
| docs/plans/ramses_second_tier.md | 64 | 37 | 69 | 5948 | 1170738 |
| docs/staged/memory_as_a_service.md | 63 | 37 | 59 | 13595 | 1351829 |
| docs/staged/udms_du_capability_trials.md | 54 | 22 | 76 | 3703 | 569521 |
| docs/staged/dream_overhaul.md | 49 | 22 | 80 | 5308 | 691091 |
| docs/staged/geometry_tuple_index.md | 47 | 22 | 81 | 13459 | 1092412 |
| docs/plans/garden_upgrade.md | 45 | 34 | 47 | 32192 | 1009406 |
| docs/plans/capacity_to_commit.md | 45 | 23 | 82 | 6805 | 838173 |
| docs/plans/thermal_causality.md | 44 | 22 | 64 | 6595 | 901951 |
| docs/plans/t4_watershed.md | 39 | 19 | 85 | 3738 | 518678 |
| docs/plans/peer_correspondence_plan.md | 38 | 19 | 66 | 18343 | 1011157 |
| docs/staged/ignition_pressure_and_time.md | 37 | 20 | 62 | 6719 | 541495 |
| docs/decisions.jsonl | 34 | 11 | 97 | 4502 | 214934 |
| docs/plans/cognitive_geometry.md | 33 | 21 | 64 | 7567 | 765321 |
| docs/staged/chapter_id_repair.md | 29 | 20 | 48 | 11258 | 446720 |
| docs/job_queue.jsonl | 28 | 14 | 100 | 4339 | 199069 |
| docs/plans/guidance_learning.md | 27 | 20 | 37 | 20278 | 426861 |

- distinct estate files ever read: 288; top 30 files hold 70% of reads; files read exactly once: 111

## 2. Grep calls on the estate / ledgers (measured)
- total: 1322 (subagent 1158); result size: n=1322 median=414 p90=2909 max=18079 mean=1154 total=1525908
| target | calls | median chars | p90 | max | total chars |
|---|---|---|---|---|---|
| docs/plans | 445 | 613 | 2970 | 17077 | 544242 |
| docs/staged | 329 | 735 | 4508 | 18079 | 590661 |
| ledger:findings.jsonl | 153 | 65 | 237 | 3384 | 23241 |
| docs/ROADMAP.md | 140 | 813 | 3326 | 5250 | 167660 |
| ledger:job_queue.jsonl | 77 | 67 | 372 | 989 | 10862 |
| docs/reviews | 57 | 1405 | 2813 | 13181 | 93678 |
| docs (root, whole tree) | 46 | 669 | 1639 | 5114 | 38711 |
| ledger:decisions.jsonl | 41 | 32 | 329 | 1611 | 7120 |
| docs/session_handoffs | 14 | 1094 | 4456 | 5904 | 22629 |
| docs/plan_history | 12 | 1353 | 7807 | 8352 | 26976 |
| ledger:ideas.jsonl | 5 | 16 | 16 | 16 | 80 |
| ledger:thoughts.jsonl | 3 | 16 | 16 | 16 | 48 |

| output_mode | calls | median chars | p90 | total chars |
|---|---|---|---|---|
| content | 1158 | 528 | 3175 | 1470125 |
| files_with_matches | 120 | 59 | 1056 | 40844 |
| count | 44 | 65 | 1049 | 14939 |

## 3. Ledger-tool invocations via Bash/PowerShell (measured)
- shell calls invoking at least one ledger tool: 32047 (subagent 26854); result size: n=32047 median=993 p90=5677 max=29885 mean=2201 total=70555653
- a call chaining several tool invocations has its result size split equally between them
| tool | invocations | median chars | p90 | max | total chars |
|---|---|---|---|---|---|
| job_queue | 19790 | 549 | 3693 | 29320 | 27063650 |
| findings_log | 9450 | 985 | 7664 | 29267 | 25754399 |
| decide | 4981 | 1101 | 5419 | 27032 | 10890265 |
| plan_state | 3338 | 285 | 1337 | 13942 | 1914559 |
| plan_ledger | 380 | 2177 | 9753 | 28810 | 1420394 |
| session_handoff | 376 | 1473 | 8062 | 26005 | 1106575 |
| plan_maintain | 701 | 927 | 3099 | 24864 | 1088120 |
| plan_index | 389 | 596 | 4231 | 26487 | 737495 |
| idea_log | 287 | 482 | 2650 | 9868 | 299406 |
| thought_log | 246 | 364 | 1513 | 9884 | 177372 |
| build_edges | 81 | 463 | 2421 | 17482 | 97769 |
| memory_links | 2 | 5498 | 5498 | 5498 | 5643 |

### Subcommands ranked by total chars put into context (top 40)
| tool subcommand | count | mean chars | median | p90 | max | total chars |
|---|---|---|---|---|---|---|
| job_queue show | 7399 | 2298 | 1802 | 4988 | 28096 | 17007997 |
| findings_log record | 5217 | 2549 | 1091 | 6974 | 28543 | 13302559 |
| findings_log show | 1800 | 5701 | 3919 | 12949 | 29267 | 10263284 |
| decide show | 2230 | 3586 | 2513 | 7580 | 27032 | 7998744 |
| job_queue start | 3408 | 1387 | 544 | 3716 | 29320 | 4728327 |
| job_queue list | 745 | 1932 | 1006 | 4919 | 22757 | 1439522 |
| job_queue spawn | 2262 | 547 | 453 | 977 | 15014 | 1238231 |
| plan_maintain (none) | 613 | 1654 | 983 | 3249 | 24864 | 1014239 |
| job_queue (none) | 1008 | 951 | 337 | 2133 | 21640 | 959124 |
| decide list | 653 | 1378 | 807 | 3246 | 11155 | 900236 |
| decide open | 934 | 892 | 598 | 2052 | 6370 | 833163 |
| job_queue done | 3444 | 219 | 129 | 459 | 7603 | 755064 |
| plan_index (none) | 356 | 2025 | 658 | 4665 | 26487 | 721055 |
| findings_log (none) | 561 | 1274 | 236 | 3110 | 18334 | 715093 |
| plan_state note | 1958 | 324 | 190 | 687 | 6832 | 635690 |
| findings_log list | 294 | 2081 | 917 | 5357 | 21742 | 611924 |
| decide (none) | 522 | 1117 | 403 | 2125 | 26012 | 583292 |
| findings_log spawn-job | 1322 | 430 | 191 | 901 | 2846 | 569686 |
| plan_state (none) | 389 | 1239 | 665 | 3326 | 10882 | 482034 |
| plan_state show | 227 | 1556 | 948 | 3545 | 13942 | 353369 |
| session_handoff rollup | 115 | 2964 | 1396 | 8245 | 20496 | 340945 |
| decide rule | 311 | 1001 | 639 | 2478 | 7006 | 311612 |
| job_queue add | 442 | 668 | 544 | 1341 | 8519 | 295525 |
| session_handoff latest | 23 | 12808 | 13221 | 19939 | 26005 | 294586 |
| job_queue defer | 432 | 575 | 405 | 1141 | 4991 | 248765 |
| session_handoff new-path | 130 | 1384 | 733 | 3254 | 11581 | 179922 |
| plan_state lint | 327 | 519 | 354 | 1158 | 6527 | 169875 |
| session_handoff list | 62 | 2403 | 2159 | 3264 | 13902 | 148997 |
| plan_state set | 283 | 491 | 361 | 937 | 7469 | 138993 |
| findings_log python | 81 | 1621 | 828 | 3683 | 8475 | 131320 |
| decide reopen | 143 | 841 | 446 | 2118 | 4282 | 120299 |
| idea_log show | 48 | 2396 | 1997 | 5042 | 7038 | 115011 |
| thought_log add | 159 | 718 | 431 | 1412 | 9884 | 114313 |
| session_handoff (none) | 37 | 2815 | 2049 | 6164 | 14180 | 104157 |
| build_edges (none) | 69 | 1318 | 416 | 2934 | 17482 | 90991 |
| idea_log add | 117 | 752 | 573 | 1610 | 5818 | 88033 |
| job_queue python | 126 | 620 | 299 | 977 | 10662 | 78135 |
| plan_ledger actions_expansion | 8 | 9174 | 11373 | 24289 | 24289 | 73397 |
| decide python | 48 | 1425 | 650 | 2947 | 21215 | 68442 |
| plan_ledger memory_levels_plan | 7 | 9605 | 7627 | 28810 | 28810 | 67241 |

### Subcommands ranked by count (top 25)
| tool subcommand | count | median chars | total chars |
|---|---|---|---|
| job_queue show | 7399 | 1802 | 17007997 |
| findings_log record | 5217 | 1091 | 13302559 |
| job_queue done | 3444 | 129 | 755064 |
| job_queue start | 3408 | 544 | 4728327 |
| job_queue spawn | 2262 | 453 | 1238231 |
| decide show | 2230 | 2513 | 7998744 |
| plan_state note | 1958 | 190 | 635690 |
| findings_log show | 1800 | 3919 | 10263284 |
| findings_log spawn-job | 1322 | 191 | 569686 |
| job_queue (none) | 1008 | 337 | 959124 |
| decide open | 934 | 598 | 833163 |
| job_queue list | 745 | 1006 | 1439522 |
| decide list | 653 | 807 | 900236 |
| plan_maintain (none) | 613 | 983 | 1014239 |
| findings_log (none) | 561 | 236 | 715093 |
| decide (none) | 522 | 403 | 583292 |
| job_queue add | 442 | 544 | 295525 |
| job_queue defer | 432 | 405 | 248765 |
| plan_state (none) | 389 | 665 | 482034 |
| plan_index (none) | 356 | 658 | 721055 |
| plan_state lint | 327 | 354 | 169875 |
| decide rule | 311 | 639 | 311612 |
| findings_log list | 294 | 917 | 611924 |
| plan_state set | 283 | 361 | 138993 |
| plan_state show | 227 | 948 | 353369 |

### Extra: shell commands touching ledgers/plan dirs directly, with no ledger tool (cat/python -c/grep etc.)
- n=8009 median=861 p90=7342 max=29862 mean=2577 total=20643518

## 4. Planning-estate share of all tool-result characters (measured)
- **all transcripts** (n=4601 with tool results): all tool results 422834971 chars; estate 157233184 chars; overall share 37.2%; per-transcript share median 34.9%, p90 89.6%; transcripts touching the estate 4077 (89%); among those, estate chars median 17334, p90 98862, share median 40.2%
- **main sessions** (n=201 with tool results): all tool results 48901556 chars; estate 16720229 chars; overall share 34.2%; per-transcript share median 33.2%, p90 59.5%; transcripts touching the estate 198 (99%); among those, estate chars median 49354, p90 182782, share median 34.0%
- **subagents** (n=4400 with tool results): all tool results 373933415 chars; estate 140512955 chars; overall share 37.6%; per-transcript share median 35.0%, p90 90.6%; transcripts touching the estate 3879 (88%); among those, estate chars median 16562, p90 93742, share median 40.6%
- **last-30-days files** (n=2365 with tool results): all tool results 132400156 chars; estate 40450123 chars; overall share 30.6%; per-transcript share median 34.3%, p90 97.0%; transcripts touching the estate 2138 (90%); among those, estate chars median 9649, p90 37277, share median 38.5%

| source | total chars | share of estate chars |
|---|---|---|
| tool | 70555653 | 44.9% |
| read | 64508105 | 41.0% |
| shell_direct | 20643518 | 13.1% |
| grep | 1525908 | 1.0% |

## 5. Evidence of trouble (measured)
- read: n=4073, is_error=109, markers: {'exceeds maximum': 84, 'File content (': 84, 'truncated': 1}
- grep: n=1322, is_error=10, markers: {'too large': 6, 'persisted-output': 6, 'truncated': 1}
- tool: n=32047, is_error=1973, markers: {'too large': 217, 'persisted-output': 214, 'truncated': 135}
- shell_direct: n=8009, is_error=302, markers: {'too large': 153, 'persisted-output': 153, 'truncated': 18}
- Read calls on estate docs that errored for size: 84, on 7 distinct files
| file refused for size | times |
|---|---|
| docs/staged/world_store_write_fence.md | 67 |
| docs/plans/lane2_the_witness.md | 7 |
| docs/findings.jsonl | 5 |
| docs/staged/geometry_tuple_index.md | 2 |
| docs/plans/the_consciousness_program.md | 1 |
| docs/plans/train_split_merge.md | 1 |
| docs/plans/memory_multiway_linking.md | 1 |

- results >= 25,000 chars: reads 941, tool calls 65, greps 0
| tool subcommand with truncation/persisted marker | count |
|---|---|
| findings_log show | 61 |
| job_queue show | 60 |
| findings_log record | 55 |
| decide show | 33 |
| plan_maintain (none) | 30 |
| job_queue start | 27 |
| job_queue list | 8 |
| plan_index (none) | 8 |
| decide open | 7 |
| decide list | 6 |
| plan_state (none) | 5 |
| job_queue add | 4 |

- assistant text blocks (within 3 text blocks after an estate read) matching stale|outdated|superseded|out of date|contradict|too long|too large: 140

## 6. Subagents (measured)
- subagent transcripts with tool results: 4400; loading any estate material: 3879 (88%)
- estate chars per subagent, all: n=4400 median=13358 p90=86372 max=884344 mean=31934 total=140512955
- estate chars per subagent, among those touching it: n=3879 median=16562 p90=93742 max=884344 mean=36224 total=140512955
- all tool-result chars per subagent: n=4400 median=44708 p90=221015 max=885861 mean=84984 total=373933415
| source (subagents) | total chars | share | subagents using it | median chars when used |
|---|---|---|---|---|
| read | 61725552 | 43.9% | 1242 | 30386 |
| tool | 60901165 | 43.3% | 3749 | 10935 |
| shell_direct | 16551421 | 11.8% | 1958 | 3857 |
| grep | 1334817 | 0.9% | 496 | 1224 |

| subagent reads by dir | reads | total chars |
|---|---|---|
| docs/staged | 1629 | 29707498 |
| docs/plans | 1641 | 28719648 |
| ledger-jsonl(read) | 147 | 1112466 |
| docs/reviews | 97 | 946606 |
| docs/ROADMAP.md | 165 | 895790 |
| docs/plan_history | 35 | 257538 |
| docs/session_handoffs | 9 | 86006 |

| subagent tool subcommand (top 15 by total chars) | count | median | total chars |
|---|---|---|---|
| job_queue show | 6925 | 1799 | 15637674 |
| findings_log record | 4495 | 1178 | 12529946 |
| findings_log show | 1703 | 4000 | 9919478 |
| decide show | 1910 | 2534 | 6735441 |
| job_queue start | 3308 | 566 | 4641849 |
| job_queue spawn | 2163 | 482 | 1201533 |
| job_queue list | 459 | 919 | 813419 |
| decide open | 747 | 647 | 722975 |
| job_queue done | 3132 | 127 | 630867 |
| job_queue (none) | 682 | 294 | 628619 |
| findings_log list | 262 | 1121 | 590691 |
| findings_log (none) | 423 | 184 | 582303 |
| plan_state note | 1781 | 188 | 578065 |
| decide list | 377 | 910 | 541037 |
| plan_index (none) | 216 | 1118 | 523292 |

| subagent top files by chars loaded | chars |
|---|---|
| docs/staged/world_store_write_fence.md | 9748342 |
| docs/plans/lane2_the_witness.md | 5936119 |
| docs/plans/social_world_school.md | 3444404 |
| docs/staged/living_world_upgrade.md | 2522089 |
| docs/plans/train_split_merge.md | 2394677 |
| docs/plans/memory_multiway_linking.md | 2344323 |
| docs/staged/cat_overhaul.md | 2175865 |
| docs/staged/actions_expansion.md | 2121754 |
| docs/staged/dosed_coupling.md | 1720105 |
| docs/plans/the_consciousness_program.md | 1669462 |
| docs/staged/data_store_hygiene.md | 1616547 |
| docs/staged/memory_as_a_service.md | 1340680 |

## 5b. Sample assistant snippets near plan reads (measured: 140 matching blocks; keyword split stale 91, superseded 18, contradict* 27, out of date 3, too long 1)
Keyword hits include some false positives (e.g. "stale" describing a job or a code path, "contradicts" as an edge name). 15 hand-picked from a random 34, each cut to 200 chars or less:
1. (item_and_population_factories.md) "The plan is stale on one of its two open gaps. It was last touched on 2026-09-27 and has no jobs or decisions filed s..."
2. (lane2_the_witness.md) "Plan header is stale: the plan-state block says shadow and `LANE2_LIVE` False, but the code has it True."
3. (shore_creatures.md) "Stale in the doc - 'What we need' and 'What we're doing next' still describe 09-26."
4. (literal_will.md) "LIVE vs. PARTIAL: plan docs are stale; the code and data disagree with them. All four upgrade plans..."
5. (pursuits.md) "SUPERSEDED/DEFERRED: the doc's own header still says STUCK and 'blocked on a founder call,' but that cal..."
6. (music_learning.md) "Compositions are landing (the plan's 'next' is stale)."
7. (session handoff 11-20) "Stale `next:` lines: 18 plans still carry questions that are already ruled."
8. (idle_executive_plan.md) "never updates the `verified` stamp itself, so the tool keeps reporting it as 32-days-stale forever"
9. (lane2 review brief) "Three were flatly stale (the founder call already happened, the job just never got resynced)"
10. (friction_and_self_evidence_plan.md) "J-0149's briefing was stale. `core/sitting.py` already had the full felt-shift dwell-release mechanism"
11. (books_have_a_place.md) "J-0970's own frozen briefing text calling it 'OPEN' was stale"
12. (world_store_write_fence.md) "read `core/study_note.py` in full first to see the real call chain (never trust stale line numbers)"
13. (investigation_deepening.md) "The stale piece is just its memory-file description, correctly caught by the flag."
14. (actions_expansion.md) "I left the Tier 1-3 body text alone, including the stale 'no `cat` family' bullet in Tier 1, since that is the original design record."
15. (plan_history/world_store_write_fence.md) "train_split_merge.md (150 KB, stale 'verified 09-04' stamp over 40+ entries)"

Recurring themes in the sample (inferred from 34 snippets, not counted): stale `next:`/header/state block versus code; stale frozen job briefings; stale line-number references; stale memory-file descriptions.

## Method, scope and caveats
- **Scanned:** every `*.jsonl` under `C:\Users\USER\.claude\projects\C--Nascence\` (top level = main sessions, subfolders = subagents). No 30-day restriction was needed (280 s); a last-30-days line is given in section 4. A "transcript" is one file; a main session and its subagents are counted separately.
- **Skipped:** 21,218 `api-request-blob` lines (duplicate request bodies that would double count); `.meta.json` files; non tool-result context (system prompt, CLAUDE.md, MEMORY.md, skill bodies, and the briefing text a parent pastes into a subagent prompt). So the true planning load on a subagent is higher than section 6 shows: pasted job briefings are not measured.
- **Dedup:** tool_use and tool_result ids are deduplicated globally, so resumed sessions are not double counted.
- **Sizes are characters of the tool_result text**, not tokens. Read results include the line-number prefix (roughly 7 chars per line). The Read tool caps at about 25k tokens, which is why the max read is about 70k chars: larger files error or need paging.
- **Partial** = `limit` given or `offset` > 1. Line metadata (`toolUseResult.file`) was present for only 344 of 4,073 reads, so the "share of file returned" line rests on that subset.
- **Repeat reads** count any 2nd read of the same path in one transcript, including paging through a large file in chunks. Paths in job-run worktrees are folded onto the same `docs/...` key.
- **Ledger-tool classification** is a regex on the shell command. "(none)" = the script name appeared but no subcommand parsed (flags first, a mention inside a quoted string or briefing, or a different quoting style); "python" = parse artefact from chained commands. A command chaining several tools has its output split equally; the output of other chained commands (e.g. a `git diff` after `job_queue done`) is attributed to the ledger tool, so per-subcommand sizes are upper bounds. This probably inflates `findings_log record` (a write command with a 2.5k mean result) - inferred, not checked.
- **shell_direct** = Bash/PowerShell commands that mention a ledger `.jsonl` or `docs/plans|staged|plan_history` without a ledger tool; it is a loose match and includes git and python one-liners.
- **Trouble markers** are searched only in the first and last 600 chars of a result (and for Reads only when errored or short), to avoid matching the words inside document content. is_error on ledger tools (1,973) mixes real tool refusals (e.g. `verified` without evidence), path errors and non-zero exits; not broken down.
- `plan_ledger <slug>` rows show the slug as subcommand because that tool takes the plan name first.
- Files that no longer exist (moved, renamed, compacted) still appear in read counts; e.g. 80 distinct `docs/plans` paths were read versus 61 present today.
