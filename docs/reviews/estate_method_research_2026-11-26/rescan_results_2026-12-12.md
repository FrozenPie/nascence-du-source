## Scan scope (measured)
- transcript files scanned: 6403 (253 main sessions, 6150 subagent), 5.54 GB, scan time 165s
- mtime range: 2026-08-28 .. 2026-12-12; files modified in last 30 days: 3699
- api-request-blob lines skipped (duplicate request bodies): 36667; unparseable lines: 0
- unique tool_use ids: 36011; unique tool_result ids: 36010

## 1. Read calls on the planning estate (measured)
- total reads: 401 (main 41, subagent 360; last-30-days files 401)
- result size, chars (includes the line-number prefix the Read tool adds): n=401 median=4227 p90=15537 max=37917 mean=6699 total=2686662
| directory | reads | distinct files | partial % | median chars | p90 chars | max chars | total chars |
|---|---|---|---|---|---|---|---|
| docs/reviews | 298 | 89 | 45 | 5510 | 15537 | 37917 | 2304457 |
| docs/staged | 89 | 44 | 83 | 1756 | 11674 | 25787 | 322907 |
| docs/plans | 9 | 7 | 100 | 881 | 16552 | 16552 | 38985 |
| docs/guidelines | 2 | 1 | 100 | 6176 | 6176 | 6176 | 12080 |
| docs/session_handoffs | 1 | 1 | 100 | 2489 | 2489 | 2489 | 2489 |
| docs/ROADMAP.md | 1 | 1 | 100 | 1394 | 1394 | 1394 | 1394 |
| docs/plan_history | 1 | 1 | 100 | 4350 | 4350 | 4350 | 4350 |

- partial (offset>1 or limit given): 221 (55.1%); whole-file request: 180 (44.9%)
- of 40 reads with line metadata: 8 (20.0%) returned the whole file; median share of file lines returned on the rest: 14%
- whole-file-requested reads that came back cut by the 2000-line default: 0
- size of whole-file reads: n=180 median=4549 p90=14610 max=37917 mean=7374 total=1327339
- size of partial reads: n=221 median=3877 p90=15537 max=35031 mean=6150 total=1359323
- repeat reads: 341 (session,file) pairs; 46 (13.5%) read more than once; 60 reads (15.0% of all) are 2nd-or-later reads of the same file in the same transcript
- same file requested WHOLE more than once in one transcript: 1 of 179 pairs (0.6%)
- transcripts with at least one estate read: 187 of 6403; of those, 44 (24%) re-read some file

### Top 30 files by read count (measured)
| file | reads | transcripts | partial % | median chars | total chars |
|---|---|---|---|---|---|
| docs/reviews/factory_flow/agent_rules.md | 33 | 33 | 0 | 3635 | 119955 |
| docs/reviews/factory_flow/build_plan.md | 26 | 16 | 96 | 15537 | 302568 |
| docs/reviews/factory_flow/build_rules.md | 19 | 19 | 0 | 3475 | 66025 |
| docs/staged/jsondu.md | 18 | 16 | 100 | 2393 | 79780 |
| docs/reviews/factory_flow/builds/wave0.md | 14 | 14 | 0 | 14030 | 196420 |
| docs/reviews/pending_restart.md | 13 | 9 | 77 | 11956 | 121156 |
| docs/reviews/old_geometry_revisit_2026-12-02.md | 10 | 6 | 80 | 3877 | 62450 |
| docs/reviews/jsondu_format_spec.md | 10 | 5 | 100 | 7936 | 79458 |
| docs/reviews/factory_flow/stream_schema.md | 9 | 9 | 0 | 2337 | 21033 |
| docs/reviews/factory_flow/switches.md | 7 | 7 | 57 | 12638 | 95881 |
| docs/staged/deed_reading.md | 7 | 5 | 100 | 1756 | 19413 |
| docs/reviews/startup_flips_2026-12-09.md | 7 | 5 | 57 | 5936 | 51423 |
| docs/reviews/founder_test/section_c.md | 7 | 2 | 100 | 15688 | 98634 |
| docs/reviews/plan_sort_2026-12-08.md | 6 | 3 | 33 | 16241 | 73812 |
| docs/reviews/prompt_purpose_judges_2026-12-09.md | 6 | 3 | 83 | 4458 | 60987 |
| docs/reviews/jsondu_memory_tiers_2026-11-22.md | 5 | 3 | 100 | 1043 | 14651 |
| docs/staged/second_voice_paths.md | 5 | 4 | 40 | 13683 | 44550 |
| docs/reviews/prompt_purpose_idle_2026-12-09.md | 5 | 3 | 80 | 7331 | 34011 |
| docs/reviews/prompt_purpose_sleep_memory_2026-12-09.md | 5 | 3 | 80 | 3519 | 44331 |
| docs/staged/layered_goals.md | 4 | 2 | 100 | 1186 | 4641 |
| docs/reviews/plans_in_dux1_view_2026-12-09.md | 4 | 3 | 75 | 7605 | 28232 |
| docs/reviews/lab_queue_2026-12-09.md | 4 | 4 | 75 | 15099 | 38643 |
| docs/reviews/last_run_error_census_2026-12-11.md | 4 | 4 | 100 | 4248 | 13263 |
| docs/reviews/nascence_writeup_for_gpt_2026-11-16.md | 3 | 3 | 67 | 4004 | 24559 |
| docs/reviews/factory_flow/builds/1b.md | 3 | 3 | 33 | 9326 | 25277 |
| docs/reviews/dux1_multidimensional_math_2026-12-02.md | 3 | 3 | 33 | 14610 | 31077 |
| docs/staged/factory_flow_plan.md | 3 | 2 | 100 | 3174 | 12069 |
| docs/reviews/flags_unaudited_60_2026-12-02.md | 3 | 2 | 100 | 3352 | 11420 |
| docs/staged/cat_overhaul.md | 3 | 2 | 100 | 1062 | 2891 |
| docs/staged/shm_spine.md | 3 | 3 | 67 | 841 | 12793 |

- distinct estate files ever read: 144; top 30 files hold 62% of reads; files read exactly once: 82

## 2. Grep calls on the estate / ledgers (measured)
- total: 1053 (subagent 1027); result size: n=1053 median=651 p90=5482 max=18566 mean=1861 total=1959674
| target | calls | median chars | p90 | max | total chars |
|---|---|---|---|---|---|
| ledger:job_queue.jsonl | 374 | 1717 | 8552 | 18566 | 1176607 |
| docs/reviews | 252 | 1058 | 4526 | 18244 | 463797 |
| ledger:findings.jsonl | 194 | 276 | 2582 | 7947 | 154537 |
| docs/staged | 92 | 536 | 2148 | 5804 | 80185 |
| ledger:decisions.jsonl | 84 | 81 | 1267 | 10465 | 36341 |
| docs/plans | 24 | 410 | 3531 | 5433 | 23218 |
| docs/plan_history | 10 | 693 | 2619 | 2619 | 7497 |
| docs/ROADMAP.md | 8 | 275 | 3381 | 3381 | 6453 |
| docs/guidelines | 8 | 398 | 3863 | 3863 | 9525 |
| docs (root, whole tree) | 3 | 77 | 137 | 137 | 291 |
| ledger:ideas.jsonl | 2 | 65 | 65 | 65 | 124 |
| docs/session_handoffs | 1 | 1034 | 1034 | 1034 | 1034 |
| ledger:thoughts.jsonl | 1 | 65 | 65 | 65 | 65 |

| output_mode | calls | median chars | p90 | total chars |
|---|---|---|---|---|
| files_with_matches | 9 | 77 | 786 | 1961 |
| content | 979 | 800 | 5824 | 1948179 |
| count | 65 | 66 | 365 | 9534 |

## 3. Ledger-tool invocations via Bash/PowerShell (measured)
- shell calls invoking at least one ledger tool: 8505 (subagent 7373); result size: n=8505 median=1707 p90=6350 max=11943 mean=2474 total=21049487
- a call chaining several tool invocations has its result size split equally between them
| tool | invocations | median chars | p90 | max | total chars |
|---|---|---|---|---|---|
| estate | 3775 | 2142 | 6683 | 11927 | 10587594 |
| job_queue | 4393 | 676 | 3073 | 11855 | 5415117 |
| decide | 1366 | 892 | 3439 | 11874 | 2020179 |
| findings_log | 1726 | 370 | 1906 | 11105 | 1387220 |
| plan_state | 1258 | 423 | 1716 | 10556 | 994215 |
| idea_log | 159 | 558 | 4366 | 10289 | 224752 |
| session_handoff | 96 | 622 | 5789 | 10126 | 171125 |
| thought_log | 98 | 532 | 5870 | 10792 | 147265 |
| plan_maintain | 33 | 614 | 2714 | 11858 | 50295 |
| plan_index | 32 | 429 | 3018 | 6377 | 37794 |
| build_edges | 10 | 618 | 1443 | 1443 | 6739 |
| plan_ledger | 3 | 1384 | 3298 | 3298 | 5544 |
| memory_links | 1 | 1643 | 1643 | 1643 | 1643 |

### Subcommands ranked by total chars put into context (top 40)
| tool subcommand | count | mean chars | median | p90 | max | total chars |
|---|---|---|---|---|---|---|
| estate get | 1387 | 3108 | 2186 | 7564 | 11914 | 4311236 |
| estate (none) | 734 | 4154 | 2745 | 9782 | 11872 | 3049642 |
| estate brief | 860 | 2845 | 2776 | 4370 | 11927 | 2447085 |
| job_queue start | 853 | 1631 | 1113 | 3721 | 11747 | 1391288 |
| decide show | 506 | 2204 | 1581 | 4838 | 11874 | 1115619 |
| job_queue (none) | 602 | 1833 | 1016 | 4649 | 11568 | 1104031 |
| job_queue show | 513 | 2136 | 1625 | 4348 | 11291 | 1095851 |
| findings_log record | 1102 | 513 | 240 | 1257 | 5970 | 565380 |
| findings_log show | 226 | 2362 | 1900 | 4688 | 11105 | 533916 |
| estate find | 263 | 1756 | 1108 | 3930 | 11899 | 462074 |
| job_queue add | 407 | 1102 | 757 | 2551 | 7785 | 448766 |
| job_queue list | 199 | 1859 | 980 | 4669 | 11855 | 370031 |
| job_queue done | 882 | 368 | 195 | 919 | 7696 | 324618 |
| decide (none) | 211 | 1447 | 637 | 3907 | 10056 | 305393 |
| plan_state (none) | 207 | 1431 | 983 | 3350 | 10556 | 296294 |
| plan_state note | 610 | 466 | 301 | 1059 | 2910 | 284786 |
| decide open | 308 | 776 | 650 | 1484 | 5362 | 239130 |
| decide list | 163 | 1304 | 920 | 2733 | 9416 | 212653 |
| job_queue spawn | 286 | 735 | 493 | 1522 | 5318 | 210217 |
| plan_state show | 81 | 1859 | 1099 | 5106 | 5971 | 150634 |
| findings_log (none) | 132 | 1055 | 412 | 2843 | 9864 | 139369 |
| estate cards | 297 | 465 | 170 | 1403 | 5241 | 138197 |
| plan_state set | 208 | 612 | 427 | 1295 | 5885 | 127320 |
| idea_log show | 43 | 2901 | 2127 | 6162 | 10289 | 124773 |
| decide rule | 135 | 833 | 576 | 1434 | 9503 | 112460 |
| job_queue update | 181 | 611 | 331 | 1339 | 6032 | 110726 |
| thought_log show | 18 | 5218 | 6383 | 9986 | 10792 | 93930 |
| session_handoff new-path | 37 | 2493 | 1609 | 5957 | 10126 | 92263 |
| job_queue release | 183 | 464 | 175 | 1071 | 8845 | 84923 |
| job_queue head | 51 | 1637 | 979 | 3709 | 7794 | 83501 |
| findings_log spawn-job | 158 | 521 | 314 | 1236 | 2333 | 82471 |
| plan_state python | 43 | 1500 | 498 | 5192 | 9485 | 64520 |
| job_queue python | 73 | 862 | 464 | 2356 | 4420 | 62984 |
| session_handoff resume | 11 | 5081 | 5065 | 6149 | 6788 | 55894 |
| estate check | 106 | 519 | 146 | 1193 | 11441 | 55115 |
| plan_maintain (none) | 32 | 1554 | 1033 | 2714 | 11858 | 49747 |
| job_queue defer | 57 | 847 | 600 | 1877 | 4324 | 48316 |
| estate python | 25 | 1741 | 1159 | 4097 | 5758 | 43533 |
| plan_index (none) | 27 | 1384 | 868 | 4946 | 6377 | 37373 |
| idea_log (none) | 19 | 1948 | 847 | 7963 | 8728 | 37029 |

### Subcommands ranked by count (top 25)
| tool subcommand | count | median chars | total chars |
|---|---|---|---|
| estate get | 1387 | 2186 | 4311236 |
| findings_log record | 1102 | 240 | 565380 |
| job_queue done | 882 | 195 | 324618 |
| estate brief | 860 | 2776 | 2447085 |
| job_queue start | 853 | 1113 | 1391288 |
| estate (none) | 734 | 2745 | 3049642 |
| plan_state note | 610 | 301 | 284786 |
| job_queue (none) | 602 | 1016 | 1104031 |
| job_queue show | 513 | 1625 | 1095851 |
| decide show | 506 | 1581 | 1115619 |
| job_queue add | 407 | 757 | 448766 |
| decide open | 308 | 650 | 239130 |
| estate cards | 297 | 170 | 138197 |
| job_queue spawn | 286 | 493 | 210217 |
| estate find | 263 | 1108 | 462074 |
| findings_log show | 226 | 1900 | 533916 |
| decide (none) | 211 | 637 | 305393 |
| plan_state set | 208 | 427 | 127320 |
| plan_state (none) | 207 | 983 | 296294 |
| job_queue list | 199 | 980 | 370031 |
| job_queue release | 183 | 175 | 84923 |
| job_queue update | 181 | 331 | 110726 |
| decide list | 163 | 920 | 212653 |
| findings_log spawn-job | 158 | 314 | 82471 |
| decide rule | 135 | 576 | 112460 |

### Extra: shell commands touching ledgers/plan dirs directly, with no ledger tool (cat/python -c/grep etc.)
- n=1153 median=2071 p90=7074 max=11905 mean=2946 total=3396847

## 4. Planning-estate share of all tool-result characters (measured)
- **all transcripts** (n=1238 with tool results): all tool results 100504408 chars; estate 29092670 chars; overall share 28.9%; per-transcript share median 31.8%, p90 90.4%; transcripts touching the estate 1177 (95%); among those, estate chars median 15041, p90 59165, share median 33.5%
- **main sessions** (n=44 with tool results): all tool results 6624664 chars; estate 2263069 chars; overall share 34.2%; per-transcript share median 28.4%, p90 66.8%; transcripts touching the estate 44 (100%); among those, estate chars median 37079, p90 98109, share median 28.4%
- **subagents** (n=1194 with tool results): all tool results 93879744 chars; estate 26829601 chars; overall share 28.6%; per-transcript share median 31.8%, p90 91.5%; transcripts touching the estate 1133 (95%); among those, estate chars median 14911, p90 56436, share median 33.6%
- **last-30-days files** (n=1238 with tool results): all tool results 100504408 chars; estate 29092670 chars; overall share 28.9%; per-transcript share median 31.8%, p90 90.4%; transcripts touching the estate 1177 (95%); among those, estate chars median 15041, p90 59165, share median 33.5%

| source | total chars | share of estate chars |
|---|---|---|
| tool | 21049487 | 72.4% |
| shell_direct | 3396847 | 11.7% |
| read | 2686662 | 9.2% |
| grep | 1959674 | 6.7% |

## 5. Evidence of trouble (measured)
- read: n=401, is_error=18, markers: {'truncated': 5}
- grep: n=1053, is_error=27, markers: {'truncated': 4, 'too large': 12, 'persisted-output': 12}
- tool: n=8505, is_error=212, markers: {'too large': 452, 'persisted-output': 452, 'truncated': 24}
- shell_direct: n=1153, is_error=29, markers: {'too large': 87, 'persisted-output': 87, 'truncated': 4}
- Read calls on estate docs that errored for size: 0, on 0 distinct files
| file refused for size | times |
|---|---|

- results >= 25,000 chars: reads 3, tool calls 0, greps 0
| tool subcommand with truncation/persisted marker | count |
|---|---|
| estate (none) | 175 |
| estate get | 139 |
| job_queue start | 51 |
| job_queue show | 38 |
| estate brief | 37 |
| decide show | 23 |
| job_queue (none) | 21 |
| findings_log show | 13 |
| idea_log show | 13 |
| plan_state show | 8 |
| job_queue done | 7 |
| estate find | 7 |

- assistant text blocks (within 3 text blocks after an estate read) matching stale|outdated|superseded|out of date|contradict|too long|too large: 7

## 6. Subagents (measured)
- subagent transcripts with tool results: 1194; loading any estate material: 1133 (95%)
- estate chars per subagent, all: n=1194 median=14255 p90=54316 max=216350 mean=22470 total=26829601
- estate chars per subagent, among those touching it: n=1133 median=14911 p90=56436 max=216350 mean=23680 total=26829601
- all tool-result chars per subagent: n=1194 median=59022 p90=175863 max=410480 mean=78626 total=93879744
| source (subagents) | total chars | share | subagents using it | median chars when used |
|---|---|---|---|---|
| tool | 19259655 | 71.8% | 1091 | 11778 |
| shell_direct | 3193412 | 11.9% | 376 | 5165 |
| read | 2436838 | 9.1% | 171 | 8175 |
| grep | 1939696 | 7.2% | 269 | 1455 |

| subagent reads by dir | reads | total chars |
|---|---|---|
| docs/reviews | 272 | 2100659 |
| docs/staged | 74 | 276881 |
| docs/plans | 9 | 38985 |
| docs/guidelines | 2 | 12080 |
| docs/plan_history | 1 | 4350 |
| docs/session_handoffs | 1 | 2489 |
| docs/ROADMAP.md | 1 | 1394 |

| subagent tool subcommand (top 15 by total chars) | count | median | total chars |
|---|---|---|---|
| estate get | 1273 | 2208 | 4054804 |
| estate (none) | 627 | 2941 | 2728605 |
| estate brief | 830 | 2799 | 2346786 |
| job_queue start | 824 | 1143 | 1368922 |
| job_queue (none) | 540 | 1160 | 1061813 |
| job_queue show | 485 | 1645 | 1054832 |
| decide show | 466 | 1581 | 1028205 |
| findings_log record | 999 | 274 | 541606 |
| findings_log show | 205 | 2032 | 506890 |
| job_queue add | 351 | 889 | 409492 |
| estate find | 198 | 1133 | 365966 |
| job_queue done | 838 | 197 | 314223 |
| job_queue list | 145 | 1022 | 284559 |
| plan_state note | 578 | 302 | 273249 |
| plan_state (none) | 190 | 1033 | 269996 |

| subagent top files by chars loaded | chars |
|---|---|
| docs/reviews/factory_flow/build_plan.md | 277306 |
| docs/reviews/factory_flow/builds/wave0.md | 196420 |
| docs/reviews/factory_flow/agent_rules.md | 119955 |
| docs/reviews/pending_restart.md | 111571 |
| docs/reviews/factory_flow/switches.md | 83243 |
| docs/reviews/jsondu_format_spec.md | 77700 |
| docs/staged/jsondu.md | 75965 |
| docs/reviews/plan_sort_2026-12-08.md | 73812 |
| docs/reviews/factory_flow/build_rules.md | 66025 |
| docs/reviews/old_geometry_revisit_2026-12-02.md | 62450 |
| docs/reviews/prompt_purpose_judges_2026-12-09.md | 60987 |
| docs/reviews/job_triage_2026-12-09.md | 53995 |

## J-5060 extra counts (rescan_extra_2026-12-12.py, tool_use timestamps >= 2026-11-29)
- Read of docs/ROADMAP.md, AWAITING_EVIDENCE.md, skill_index.md without offset/limit: 0. One partial Read of ROADMAP (subagent).
- estate.py get on any of the three: 0.
- Shell sed/head/cat touching them: 24, all bounded line ranges, edits or git add (none a whole-file dump found on inspection of the first 160 chars).
- Plan-doc reads (docs/plans + docs/staged): 97 (main 14, subagent 83 = 86%).
- findings_log show: 392 commands, 74 with --full (19%); main 7 of 45, subagents 67 of 354.
- Main scan window: tool_use/result timestamps >= 2026-11-28. estate.py output is counted as "estate text" here (it was not a category in the 11-26 baseline); without it estate text is 18.4 percent of all tool-result chars.
