---
name: project-nascence-checkup-20261006
description: 2026-10-06 checkup while Du was stopped — first two boots on the 10-04 waves ran clean; J-1642 voice bug confirmed live (16/17 cycles self-questions answered "Travis,"); Ramses lane 65% fail then 0%; valence W41 opened at -0.26
metadata:
  type: project
---

**State on 2026-10-06 (Travis's farewell at 07:27 NZDT, "on purpose").** Du has run twice on the
10-04 job-run builds: 2026-10-04 20:40 → 10-05 09:00 and 2026-10-06 01:11 → 07:30. Both clean
(F-2469): zero ERROR lines, chapters seed scan 7 s (was ~2,775 s), farewell variants rotating,
no guard_path refusals, dedup holding. The 10-05 wave-4 session (fence jobs J-1801..J-1822,
Ramses diagnosis F-2466/F-2467, D-0351..D-0354 opened) committed to git but wrote NO handoff.

**Findings filed:** F-2468 (J-1642 voice bug still live: 16 of 17 cycles in the 10-06 run were
Du's own 渡/Portuguese-literature questions, all answered "Travis, ..."; the self-question
generator is single-topic), F-2470 (Ramses :11441 65.1% fail on run 1, 0% on run 2, cause of the
clean window NOT established), F-2471 (valence W41 -0.26 / 18.1% ≤ -0.57; D-0351 defeater far off).

**Why:** the pulse looked green on the surface; the conversation count hid that Travis spoke once.
**How to apply:** when reading a run, count `human:` vs `internal:` cycle lines before reading the
replies as a conversation. Open founder items: D-0242, D-0347..D-0354; J-1830/J-1831 (Ramses) are
the highest-urgency ready jobs. Related: [[project_nascence_20261004_jobrun_waves]],
[[project_nascence_restart_shutdown_fear_20260928]], [[feedback_jobrun_live_store_leaks]].

**Decide-review 2026-10-06 (same session):** all 9 open decisions ruled by Travis, every one on
Claude's recommended option. D-0242 automate reclaim (sweeper apply + auto trash purge + scheduled
retention; Travis runs nothing by hand), D-0347 harden frontier+pursuits, D-0348 clause-first tin,
D-0349 per-type pre-affect floors + importance 0.70->~0.55-0.60, D-0350 HOLD + 26-fragment exclusion
+ gate fix, D-0351 keep B6 constant, D-0352 cap inner_thought 25% of drift pool, D-0353 DB write fence
staged log-only first, D-0354 no JSON grammar on first attempt for :11441. Build jobs J-1833..J-1840
(all ready, restart-gated); J-1781/J-1789 closed as superseded. Next: /job-run on J-1833..J-1840 plus
J-1830/J-1831, then a Du reboot.

**Deep dive (same session, 4 read-only agents + own checks), findings F-2472..F-2477:**
- F-2472 the 渡 lock is a FEEDBACK LOOP: perception frames Du's own internal question as a person's speech, that summary feeds Curiosity's themes, orchestrator always takes valid_qs[0]; and the Travis-addressee bug is THREE prompts (perception :52, executive :98, voice :246), none reading input_type. New decision opened for wording + lock-break (plan curiosity_goals_dreams).
- F-2474 0 of 197 dreams ever resolved (dreamer self-grades; judge agrees). D-0232 REOPENED (defeater met since 09-18). New decision opened on decoupling resolution (plan dream_overhaul).
- F-2475 prune no-op is designed (D-0124/D-0173) but 25x overshoot; retrieve() 0.85 s and linear in active pool -> J-1842 (SQL filter, no ruling needed); exact-dup reclaim needs a ruling (new decision, plan data_store_hygiene).
- F-2476 each boot writes the DB twice; 25 GB quarantine never purged -> J-1843 (addendum to J-1833).
- F-2473 guidance FORMATION stale flag = idle by design (backlog 0; only farewells since 09-29) -> J-1841 hardening. F-2477 reading-state anomalies are not bugs; book_gate working (254 would-block rows, none in the study).
- Housekeeping jobs: J-1844 (22 in_progress jobs, 15 stale), J-1845 (missing 10-05 handoff). Travis's own: Wrye Bash archives (58 MB) sitting in docs/.

**Second decide-review (same session):** D-0232 declined (judge panel = verdict; Phase 1 14-night read first), D-0355 (1)(a) honest framing in all three prompts + (2)(c) no selection change yet, D-0356 (B) judge sets close_reason now + (C) computed 'met' to be designed, D-0357 (a) reversible exact-dup reclaim. Jobs spawned for each; J-1642 closed as superseded by the D-0355 build.

**Round 3 threads (same session), F-2478..F-2482 + D-0358:**
- F-2478 climate pegged shadow_activation 162/162 lines, 47/47 ignitions; resolver dead since 06-13 (35,856/35,942 unresolved; 1,658 resolution_events never mark resolved). J-1365 (needs_input since 09-25) converted to D-0358 with options A-E, lean A+D.
- F-2479 school (09:00-12:45) silent since 09-30 because Du's live windows have been nocturnal; music/maths/nature/practical all quiet with it. Not a defect.
- F-2480 Du's 116 letters to Travis are 'delivered' into farewell cycles (6 of last 7); HUD mailbox shows PEER letters only. Latest letter (10-05) holds back a question about the cat. Last peer reply 09-27; all 8 peer threads end unanswered.
- Travis presence: human cycles/week 75,42,20,43,49,13,2,4,17,2 (W32->W41), mostly farewells since W37.
- F-2481 Lane 2 working, shallow, 0 errors; builds live since 09-28 (NOT 10-04) so the 13 queued 7-day reads are due now; zero 'broke' ever; ~70% predictions 'more sounds in 6 minutes'.
- F-2482 MaaS/transport/coupling all fire; 299/299 witness-cup rides empty (0 successful consumes in 18.7 h -> J-1448 read due); COURIER_TEXT_DELIVERY=True is the shipped safe value (D-0293 built, not flipped); transport fires were a boot-burst (45 of 46 in window 1).
