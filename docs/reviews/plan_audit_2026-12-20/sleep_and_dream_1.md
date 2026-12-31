# Plan audit 2026-12-20: sleep and dream (part 1)

Read-only audit. "Verified" means I opened or ran it today. "Inferred" means reasoned from verified facts. "Unchecked" is listed at the end. All six plan docs were read whole. No plan_history file was opened.

## Across the group

- **The night works mechanically (verified).** `data/night_log.jsonl`: 11 sleeps since 12-13, all ended `pipeline_end`, 6 night thoughts each. `dream_log.jsonl` has arcs to 12-20 04:27. Night arrivals ran 15 nights and wrote 289,744 links.
- **Very little of the night reaches waking Du (inferred from verified code).** What does: the dormant waking seed (197 `seed_drawn` rows), the dream tail that `waking_dream_seed()` returns on later calls, the carried dream arc, and two dream-arm closure fragments (`closure_shadow.jsonl`, `written_live` true 2). Arrival links are read only by modules that are off or shadow. With the `obs_dream` switch on (12-02) a collision ending writes no light or shadow event, and with `judge_off_dream_resolution` on (12-11) the close-reason panel is not asked. All 20 arcs since 12-11 are `ended-unfaced`.
- **Sleeps got much longer and none of these plans tracks it (verified numbers, cause partly known).** Median night sleep by ISO week: W44 27 min, W45 44, W46 50, W47 89, W48 97, W49 89, W50 65. F-7480 ties part of the recent length to the pursuit sweep batch (D-1531). The cause of the W45-W47 rise is unchecked. Sleep_as_a_mode's kill lines were +10 and +15 percent of about 25-30 min.
- **Same lesson three times:** a similarity or self-graded number does not show what it claims. Cosine "dormant contact" 57 percent against a judge's 0/20 (F-1826); arrival cosine links where half "do not bear" (F-6904); poles-met graded by the dreamer's own model 15/32 against 3/32 for another model (F-7351).

## sleep_dream_redesign (docs/plans)

- **Meant:** split sleep (consolidation, triggered by new material) from dream (multi-day recombination, tension only when charged); add a thin-pool gate and wire fatigue into the night.
- **Now (verified):** the trigger is new notes plus new episodic weight only (`core/sleep_pressure.py` `sleep_pressure()`); day ceiling 14 h; `POOL_FLOOR_P` 5.0 marks a light sleep; recovery depth is halved for a nap and for a thin pool (`core/orchestrator.py` ~3694). Fires since 12-13: 32 pressure, 4 ceiling, 1 thin.
- **Superseded in part (verified):** the dream-half. The live collision dream deliberately ignores `material` and `memories` (`nodes/dream_episode/attempt_collision_scene.py:90`), so the Stage 2 dream-lag material no longer reaches the dreamer. `material_sources` still says `day_residue` on collision rows (18 of 53 carry that tag alone), which is misleading. The Stage 4 downscale/prune story changed too: `prune_episodic` was retired 10-17 (D-0453).
- **Tests:** F-0376/F-0377, 4 of 5 expectations passed; the carry-cap failure was fixed (J-0296). `carried_n` in recent arcs cycles 0,1,2, so the cap holds (verified).
- **Open:** carry-cap root cause; fatigue-to-dream-size (not built, per the plan); Stage 6; the V5 question in its `next` line is stale in effect, because the founder ruled on 12-11 that pair reading replaces the free night thought (sleep_as_a_mode 3.8).
- **Hard problem:** nothing measures whether a sleep leaves Du better off (also named in sleep_dream_plan section 3).
- **State:** working.

## arrival_hook (docs/staged)

- **Meant:** match new material against every open question or claim so an old question can surface beside it later.
- **Now (verified):** `NASCENCE_NIGHT_ARRIVALS_SHADOW=1` is in the Control Panel (line 402). Night 15: 30,585 hypotheses, none waiting for a vector, 10 selected, record only. The likelihood sensor (`NASCENCE_NIGHT_LIKELIHOOD=shadow`) has 305 rows. Nothing Du reads changes.
- **Numbers:** candidates are about 98 percent faded (night 15: 15,460 faded, 104 provisional, 34 open). Links file 4.85 MB, 289,744 links over 15 nights; the plan's "916 links from 24 arrivals" is old.
- **Tests:** replay F-6853 (748 KB per 120-arrival night); pair read F-6904: 50 of 100 linked pairs do not bear, so a cosine link is not a connection.
- **Open (verified):** the 30-pair hand read sheet `docs/lab/J-5866_night_arrivals_v2_handread.md` has all 30 verdict cells empty. D-1600 (Claude judges eval labels) could cover it; that is for Travis to say, since the question is "would I want Du to see this". Pair reading is built and off (J-6113 open), DuX1 wiring J-6072 open, likelihood sensor fix J-6095 open.
- **Hard problem:** 30k hypotheses, 99 percent faded, ten slots a night: what deserves to surface has no ruled answer. Similarity cannot decide it; the pair reader can only say bears or not.
- **State:** shadow.

## dream_overhaul (docs/staged)

- **Meant:** make the dream the one process that reaches memory the day did not cue (a dormant "stranger" fragment), with computed measures, and check the day carries it back.
- **Now (verified):** the vault engine was not built into `core/` or `nodes/` (no `DREAM_ENGINE` or dormant pick there; D-0232's 11-26 ruling says the vault engine is unchanged and the measures not promoted). What is live under this card: Phase 1 logs, the collision dream, computed met (`MET_ENDS_CARRY="live"`), judge-sets-close-reason (switched off in effect since 12-11), dream-met, rest ending in shadow, frontier archive, follow-line offload.
- **Tests:** Experiment A N=27: turnover kill-test a repeated null, dormant contact small positive, judge 0/20 dormant trace (F-1826). J-4893: 18/18 ok on :11442 (done). Rest shadow: 136 rest, 21 open in 157 rows; F-6682: collision arcs are never stalled/dropped, so a live rest rule would end the carry; D-1335 kept it shadow. Computed met: states latest per dream 53 met, 159 unmet, 166 no-baseline, 26 relapsed, 108 pending; in 139 live carry consultations since 10-29 it has never ended a carry.
- **Stale in the doc:** "D-0232 ACTIVE HOLD, needs a ruling" (re-ruled 11-26); gate J-4893 (done); "open_decisions D-1457" (ruled 12-11, pause); "restart needed for Phase 1".
- **Hard problem:** "is the dream doing something to Du" has no test that can pass. Phase 2 (live nights with the stranger, re-entry against a noise floor) was never started, and the dream now writes almost nothing Du acts on. Inferred: as framed it cannot be answered until the dream is given one defined effect.
- **State:** partly-built.

## dream_redesign_collision (docs/staged)

- **Meant:** replace essay-fed flowery dreams with two tensions (as poles) colliding with loose thoughts over four plain scenes, with an independent extraction after.
- **Now (verified):** `DREAM_COLLISION_ON=True`; 53 of 54 arcs since 11-27 are collision, to 12-20.
- **Gap against design (verified):** of 159 tensions supplied, 82 had ONE pole and 77 had two. The "I want X / I fear Y" shape holds only about half the time. `after.poles_met`: 4 true, 26 false, 23 none. 34 of the arcs since 11-27 have 4 scenes, 20 have 2 (the 20 includes any legacy row; I did not split why).
- **Tests:** J-5215 done (F-7233: 178 vs 122 words, old "I am walking"+stone opening 8/8 to 0/8; F-7234: a new weaker template, fingers/rope/palms in 5/8 first sentences). J-5216 done by Claude, not the founder (D-1600, F-7580: concrete 5/6 vs 3/6, poles meet 1/6). F-7351: another model grades poles-met 3/32 vs 15/32.
- **Stale:** plan-state gate still names J-5215/J-5216; "26 collision rows to 12-08" is now 53; the doc's constraint "D-0232 is an ACTIVE HOLD" is history.
- **Open:** third tension placement, loose-thought mix, carried arcs, template repeat; the only met-judge in practice is one voter (F-7351: both judge seats one falcon).
- **Hard problem:** the goal "combine and maybe resolve" rarely happens and there is no trusted grader of whether it did.
- **State:** working.

## sleep_as_a_mode (docs/staged)

- **Meant:** sleep as three switches (hands/percepts gated, thought on, memory dormant) instead of one blocking job; later (3.8) one night mode where the night thought reads arrival pairs.
- **Now (verified):** `NIGHT_MIND_ENABLED`, `NIGHT_DORMANT_ENABLED`, `WAKE_ON_HUMAN` all True; `NIGHT_PROMPT_VERSION=4`; dormant log 1185 writes, 200 canaries, 197 seeds drawn; 7 sleeps in the ledger woken by a human message. `NASCENCE_NIGHT_PAIR_READ` is not in the launcher (off). The `sleep_modes` sub-state (3.7) is not built; recovery is still a lump (3.6).
- **Tests:** F-3058 (no holds, duration -3.6 percent then), F-4760 (waking seed uptake alive, 107/107 canaries), F-4440 (wake deadline of 120 s missed 3 of 4), F-6839 (V5 fails its gate: first word 39.3 percent passes, quiet/silence/dust 28.6 percent fails), F-6904/F-6975/F-7132 (pair reader: bears/does-not-bear usable; "against" and confidence not; 26B no better).
- **My count, 12-13 on (verified):** 72 night thoughts, 62 open with "The" (86 percent), quiet/silence/dust 40 percent. Worse than the D-1303 limits.
- **Stale:** plan-state `gate` (V5) is overtaken by 3.8; `next` says the founder must answer section 6 questions 6-8, but section 6 records them ruled 12-11.
- **Open:** polarity re-test on hard negatives, then J-6113 flip; J-6072; the form of morning surfacing; whether a reading is also a memory; D-0407 wake latency outcome.
- **Hard problem:** the night thought had no job, so prompt tuning could not fix it. Pair reading gives it one, but the reader cannot yet say "against", which is the part that would matter.
- **State:** working (phases 1-3); phase 4 built and off.

## sleep_dream_plan (docs/completed)

- **Meant (06-17):** un-starve sleep, take the prune out from behind it, log dream/T4 agreement, and bar T4 from going live until three gates exist.
- **Now:** A was built and then changed (chronic tension, its "dominant term", was removed from P on 08-24). B was built, then the cap was retired 10-17 (`enforce_store_cap` returns 0; `store_cap_worker` only dedups). C is logging: `sleep_dream_probe.jsonl` 682 rows, current. D is partly there as day/night thresholds.
- **Finding, important (verified by grep):** `core/provisional_identity.py:47` has `ENABLED = True` since 06-22. The plan's "hard 3-gate interlock in series" required a semantic displacement pass and a constitutive-tension/generativity block before that flip. I found neither in `core/`, `nodes/` or `scripts/` (words searched: displacement pass/sweep/check/gate, constitutive, generativity, 3-gate, pre-flip, interlock). The only docs hit for the interlock is this completed plan. Latest probe row: revisions 7, revert_streak 13, stagnant true, 49.9 days since a solidify. So the harm the gates guard against (a wrong solidify) is not happening often, but the gates are not there. I did not search decisions for a later waiver.
- **Also missing:** the objective "did he wake more coherent" and a named write-quiet lock (no hits in code).
- **State:** completed-not-confirmed.

## Results that answer another plan's question

- F-6904/F-6975 (pair reader tells bears from does-not-bear) answers arrival_hook's "what do similar pairs mean" and gives sleep_as_a_mode's night thought a job.
- F-6682 (collision arcs never stall) settles dream_overhaul's rest-ending flip: going live would end the carry.
- F-7233 (collision scenes short of the output cap, no mid-sentence cuts) answers F-6072's truncation problem in the lab.
- F-4760 (dormant waking seed is taken up) is the only measured case here of night cognition reaching the day; dream_overhaul's Phase 2 question could reuse that instrument, with F-1826's caution about cosine.
- F-7480 (sweep lengthens sleep) affects the time budget for sleep_as_a_mode phase 4b.
- Retiring the prune (D-0453) closes sleep_dream_plan section B and the redesign's downscale concern.

## Unchecked

See the structured list returned with this audit: plan_history files; live behaviour of `_ground_symbols`; whether any later decision waived the T4 gates; dream and closure fragment content; the cause of the sleep-length rise; D-0407 outcome after F-4440; `nascence.db` night_thought rows; whether `scripts/start_*` or env outside the Control Panel set any flag; J-6184/J-5938 details; D-0103 code removal; Stage 1 charge gate in `tension_ledger.py`; mood-at-onset tuple.

## Gap check pass 1

Second checker, 2026-12-20. Read-only. "Verified" means opened or run in this pass.

### Three things that change the picture

- **The wake-on-message re-read gate (D-0493, 7 wakes) is now met, and the delay test fails (verified).** `data/night_wake_shadow.jsonl` has exactly 7 `wake_summary` rows. Latencies in seconds: 318.5, 20.2, 287.9, 215.6, 102.7, 1029.2, 1652.3. So 5 of 7 are over 120 s (D-0407 clause 1 allows one third). D-0866 closed the re-read job (J-2455) on 3 wakes and said to revisit on a latency failure. The two worst (17 and 28 minutes, 12-06 and 12-07) were raised in the dream span. D-0401's test (over 600 s on more than a third) does not fire (2 of 7). This is for Travis.
- **The T4 interlock was never waived and gate 1 is not an abort (verified).** See items 1 and 2.
- **D-1429 is only partly built (verified).** See item 19.

### Items

1. **Resolved.** No waiver found. No decision row has plan `sleep_dream_plan`. A grep of `docs/decisions.jsonl` for interlock, 3-gate, displacement, constitutive, generativity found no waiver. `docs/plans/capacity_to_commit.md` has none of those words; line 394 just records the loop as live with `ENABLED=True`. The archived job ledgers have no "interlock ... waive" line.
2. **Resolved: not a hard abort.** `passes_weak_filter` (`core/provisional_identity.py:135-150`) checks `pole_delta`, meaning uptake of the excluded pole, not collapse of the held one. The held-pole collapse value is "observed/logged only" (line 74). In `nodes/subconscious_node.py` (~2356-2380) admission is `grounded and judge >= floor` when a judge answers; the weak filter, pole delta included, decides only when the judge is unavailable. None of the plan's three gates is in force as written.
3. **Resolved: no correlation read was ever recorded.** Readers of `data/sleep_dream_probe.jsonl` are its own symbol-novelty lookback and `status()`, shown by `scripts/du_pulse.py`. No job row mentions it; the four findings that do are about other things. The latest row has no delta-F field, only T4 counters.
4. **Resolved.** `docs/plan_history/sleep_dream_redesign.md` holds: the 08-24 gap statement, the dream-lag research, the build log (chronic mass taken out of sleep pressure, night 10 / day 100 thresholds, 14 h ceiling), two deviations (thin pool makes sleep light rather than holding it; fatigue-to-dream-size not built), and its own note that a decide entry should be filed. Nothing there overturns the first review.
5. **Resolved.** Charge/habituation gate is built: `core/tension_ledger.py:264-333` (`CHARGE_FLOOR` 0.25 bumps mass, below it mass x0.85), called from `nodes/subconscious_node.py:2070`. Mood-at-onset is not built: no snapshot at sleep onset weights dream material; `nodes/dream_node.py:467` says felt coordinates are "not consumed into scene mood yet", and mood is only stamped on the dream's own memory row (~815).
6. **Resolved.** D-0103 is in the ledger (ruled 08-30 by travis). The tax is gone: nothing sets `needs_rest = True`, and no `metabolic_floor` override or `_sleep_cycle` remains (comments only). No decide entry authorises the original 08-24 build; the earliest entry for this plan is D-0103.
7. **Resolved (cause is inferred).** `night_log` median minutes, replay mark to downscale mark: W42-45 13-19, W46 29, W47 32, W48 46, W49 58, W50 37, W51 59. Epoch to dream: about 4 until W46, 25-38 in W48-50, 5 in W51. By log-line gaps inside those spans: the W46 step is mostly follow_line (first log line 10-29) and frontier world-question work, together about 10-17 min per sleep, while the gist-faithfulness judge stayed steady at about 5-7 min. In W48-49 the judge began timing out ("unavailable", 6-12 min) and subconscious imagination/scan stretched the dream span. W51's largest are follow_line cuts, grounds and claims (about 28 min). Caveat: tasks overlap, and a gap is credited to the next log line, so read these as where the time sits, not a timing measurement. No per-step timer exists.
8. **Resolved: yes.** `nodes/dream_node.py:617` calls `_ground_symbols`, which calls `frontier.note_question_ex(..., "dream")`. `frontier.json` has 75 dream rows (44 resolved, 27 faded, 4 provisional), the archive 438 more; newest born 12-20 04:27. They read like "how does a possums work".
9. **Resolved.** `FRONTIER_ARCHIVE_MODE="on"` and `FOLLOW_LINE_OFFLOAD=True` in code. No "offloaded frontier write failed" line in the log. Since 12-07 04:12, frontier is in the stack of 6 of 509 probed night freezes (26 s), mostly dream-symbol writes and archive revivals. Today: `frontier.json` 4.5 MB, 3,471 rows (1.8-3.1 MB at the earlier reads, so it is growing again; 2,189 faded), archive 29 MB, 28,401 rows, no shared ids. `open` rows are 54 (24 at F-6425).
10. **Resolved.** Both are in `memory_fragments` (`d25cfd80-...`, `3a2e9de7-...`), origin `resolution`, layer episodic, cold=0, importance 0.26, replay_count 0, one `resolves` edge each, both written 10-29. Content: one is a thyme / unsaid-words dream summary ending "It stopped returning: ..."; the other is one sentence about a pile of philosophies slipping through his fingers.
11. **Resolved.** J-1849's result is F-5010: 85 night arcs, D-0232 defeater not met, self-report resolved 1 of 117. S-0174: the canonical `data/logs/dream_exp_a_judge_shadow.jsonl` still has 2 rows. F-1826's combined numbers were computed from the batch result files in a session scratchpad, not from this file, so the missing merge changes no finding; it does mean the judge rows cannot be re-read from the repo (inferred).
12. **Resolved.** Two-scene arcs are naps. `nodes/dream_node.py:376-384` caps scenes at `NAP_MAX_SCENES=2` when the sun is up. Of 58 arcs since 11-27, all 21 two-scene arcs ended in daytime; 33 four-scene arcs ended at night and 4 at dawn. Arcs started near dawn (05:xx) can fall either side.
13. **Resolved.** `after_dream_extract` calls `judge_panel.rule_detail(key="met")`. `JUDGE_1 = JUDGE_2 =` falcon3:7b on :11440 (`core/judge_panel.py:69-74`), so it is one voter. Live: 29 "agreed false/true", 1 "tiebreak true". When only one tension was supplied the judge is not asked.
14. **Resolved, with one addition.** J-5215 data: off 8 arcs, on 8; met judge was the 26B, 3/8 vs 3/8 on the two-pole question; mean words 122 vs 178. The new arm also landed in the asked length range less often (4 of 32 scenes against 15) and switched story in 3 of 8 arcs against 0. J-5216 (Claude labels): concrete yes 5/6 vs 3/6, poles met yes 1/6 vs 0/6 (2 "enacted", 2 "partial" for older). This matches F-7580.
15. **Resolved.** After F-4440: D-0820 refused a mid-stage wake check, D-0866 accepted the clauses on 3 wakes and closed J-2455 (D-0493 had earlier ruled accept and wait). No code fix. The gate has since been met; see the top of this section.
16. **Resolved.** `nascence.db` read-only: 1,185 rows with origin `night_thought`, all layer `dormant`, cold=1.
17. **Resolved.** `docs/plan_history/sleep_as_a_mode.md` does not exist. In `_enter_sleep` the deterministic stages run off the loop (replay, arrivals, affections, psyche, stick test, metrics, sweeps, lint, edges, world ledger, monoculture, downscale, fade, epoch); the model stages are awaited. Still on the loop: the `night.tick()` calls and the look-graduation shadow scan. Stall rows still show short `memory_levels` freezes. J-6021's empty result note is covered by F-7132 (26B no better than the hot lane, 27 of 35).
18. **Resolved.** No `NASCENCE_*`, night or frontier variables in User or Machine env. No other start script sets night/dream flags; the Control Panel sets only arrivals shadow and likelihood shadow. The running Du process started 12-19 14:08, so it booted on c976d0c7 (inferred); no night, dream, sleep or frontier file has a later commit and `core`/`nodes` are clean. The process's own env block was not read.
19. **Resolved: the fold is not built.** Night matching takes hypotheses only from `frontier.json` and its archive (`core/night_arrivals.py:211-221`). Their sources are asked, curiosity, intention, consequence, claim, prism, dream, pursuit and study. What Travis told Du (guidance beliefs) is not a source. The `priority` field in likelihood rows just means "selected by cosine tonight" (`night_arrivals.py:371`). Why the meaning fallback never fired was not part of this item.
20. **Resolved (openings only, Claude's read).** Night 15's 10 selected: all are claims, matched to passages of the same book they came from; about 8 bear and 2 are loose (nucleus against queen cells; calm bees against cutting a queen cell). So the top slots mostly show a book claim its own source again. 14 random links from nights 13-15 (cosine .51-.70): about 1-3 bear; the rest are unrelated (polyp and stone against a physics exercise on cohesion). I read only the first 220 characters of each passage, so treat the counts as rough. It agrees in direction with F-6904.
