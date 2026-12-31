# Plan audit 2026-12-20: models, prompts and judges (part 1)

Read-only audit. No model calls, no process changes. "Verified" means I opened the file or ran the read myself today. "Inferred" means reasoned from what I saw. "Unchecked" items are listed at the end.

## Things that cut across plans (read first)

1. **A leaked answer sits under several Defeater scores, and only part of that is on record.** (verified) All 14 `P-0037` cases in `data/lab/du_benchmark_fixtures_p0.json` carry `gold_class` in the user prompt, and it predicts the label exactly (11 illegitimate = False, 3 achieved = True). F-6713 and F-7217 record this for J-4641 (F-5895). The same file was used by the tiny Bonsai Phase 2 script (`scripts/_lab_bonsai_phase2.py`) and J-5695 (`scripts/_lab_J-5695_cvec.py`), and (inferred, same fixture file) by the 11-18 screening. So these are not evidence of any skill:
   - tiny Bonsai "13/14 on Defeater with a schema hint" and its conclusion that a 4B can screen Defeater;
   - bonsai-27b "14/14" and hermes3 "13/14" quoted in `prompt_seat_routing` section 6 and section 1.
   The later clean bank (`gold_bank_defeater_clean` in `docs/lab/J-5684_data/gold_banks.json`) has no leak, and the seat shadow scorer uses it.
2. **The Critic bank is also broken.** F-7215 (verified finding): the frozen Critic fixtures are a one-line prompt with no human message and "veto" never defined. Every "over-vetoes" or "no skill" Critic result on them (11-18, Bonsai Phase 2, J-5695) is weak evidence.
3. **The hard problem shared by six of these plans is gold truth.** Banks are 9 to 48 cases, labels are mostly Claude's, the two live panel seats are one model (falcon3, D-1445), and F-6834 found no local judge usable as Critic ground truth. Seat routing, prompt writer, structured Follow Line judge and record-built prompts all gate promotion on a measure that does not yet exist for most prompts. Deterministic measures (parse, leak words, causal words, pair lookup) have worked. Quality judging has not.
4. **One test answered another plan's question.**
   - F-6975: both the hot lane and the 26B lane honour a JSON schema and a GBNF grammar at no measurable speed cost. `moe_seat_benchmark` (grammar loop worry), `followline_structured_judge` (parse), `prompt_writer_llm` and tiny Bonsai (failures from a missing schema) can all use this (the last part is inferred, not tested on Bonsai).
   - F-6622/F-6234: the P-0042 rewrite removed the planted comfort words. That answers `p0042_system_rewrite_draft` section 5.
   - F-7298: the closing ask alone moves causal wording by about 2 points, so one wrapper line changes behaviour. This answers the open question in `prompt_manager` 3.3.
   - F-7232: more curvature-walk reach does not improve answers.
5. **Many plan-state blocks say "unmerged" for work that is in master.** Verified with `git merge-base --is-ancestor`: 33b40ab0, 1e062525, b3f2a2b3, d6f23a9d, ea5b40c7, 6b3bcc5f, dbd3f156, 8110b939, cb082e96, d5769ac0, a6a17537, bfa0d84e are all ancestors of HEAD.

## du_prompt_model_benchmark

- **Meant to do:** screen models against Du's prompts and group prompts onto a few seats. Never changes a seat by itself.
- **Now:** `scripts/du_prompt_benchmark_suite.py` and fixtures exist; screening 11-18 done; deeper banks done (J-4641, J-5764, J-6069, J-6133). Lab only. (verified files exist; results read from findings)
- **Tests:** F-5117 (screening, inferred). F-5895 (Defeater part void, F-7217). F-6801 (neither model trustworthy on Critic). F-7216 (Gemma-26B 43/48 Defeater clean; Critic 22 to 25 of 39). F-7246 (both Critic seats miss most planted faults, qwen 6/40, Gemma 10/40; 0/10 on role faults).
- **Open:** a live-form Critic bank. The plan asks for founder labels; the 12-16 practice is that Claude labels (auto-memory), so this next step may need rewording (inferred). No open job carries this slug (verified, open-job search).
- **Hard problem:** no ground truth for judgement prompts. 104 prompts, about 3 with any bank.
- **Overlaps:** prompt_seat_routing (consumer), moe_seat_benchmark (same banks), tiny Bonsai.
- **Stale:** says J-6177 commit not merged; it is. The plan text still shows the seat table and 11-18 Defeater style claims without the leak warning.

## followline_structured_judge

- **Meant to do:** Follow Line judges return per-item readings (which ground bears, which consequence is real, how far an objection cuts) instead of one boolean.
- **Now:** nothing built. Live contracts are still booleans (`core/follow_line.py:389-411`, verified). Only the offline prototype and its rows (`docs/lab/J-5033_cpu/`).
- **Tests:** F-6893 (36/36 parsed, 22.5 s median, inferred). Phase 0 done: F-7054 and F-7102, structured verdict right on 13 of 17 disagreements under either reader (both Claude, kappa 1.0 binary, 0.59 three-way). Kill line not met.
- **Open:** Phase 1. The plan-state `next` still says "Founder answers section 7", but D-1502 ruled all five (verified). D-1474 says this plan must be updated to the new record shape; not done. Phase 1 waits on J-5033, but J-5033 does not mention Follow Line and no open job carries this slug (verified). Phase 1 has no owner.
- **Hard problem:** the gate is 80 percent different-family agreement on "bears", and the live panel is one model. Agreement is also not correctness.
- **Overlaps:** record_built_prompts (candidate 2 is this), sleep_as_a_mode 3.8, DuX1/knowledge K1, D-1393 option b.
- **Answer from elsewhere:** F-6975 (grammar works; record form parses 260/260).

## idle_prompt_first_person

- **Meant to do:** the idle prompt body says "I", so only other people are "you".
- **Now:** live. Switch `idle_first_person` is true in `data/flow_switches.json`. In the last 200 samples (12-18 to 12-20): 0 "You are MID-THREAD", 144 "I am MID-THREAD", 0 system prompts with "You"/"Your", the old closing line gone (verified). `prompt_call_provenance` rows carry `voice.idle_first_person: true`.
- **Tests:** F-7041 (first live read: causal wording 7.6 to 1.4 percent, near-repeats up). F-7042/F-7121 (system prompt quote bug, fixed). F-7297/F-7298 (closing ask and body both part of the fall).
- **D-1560 is ruled and built** (J-6246, commit d3a1fd60; the new ask is in the live samples). The plan still lists it open.
- **My re-read (inferred, simple regex over `[monologue] (` lines in `data/nascence.log`):** causal wording 12-08 5.6 percent, 12-09 7.7, 12-11 1.4, 12-12 1.5, 12-13 0.7, then after the new ask 12-18 2.9, 12-19 1.6, 12-20 2.8 (part day). Partial recovery only. It sits at the low end of the replay's 2.1 to 5.6.
- **Open:** causal wording still well below the old level; near-repeat rise has no isolated cause.
- **Hard problem:** any wording change to the hot prompt moves behaviour in ways only visible after days.
- **Overlaps:** prompt_manager (same lines now in the Table).

## moe_seat_benchmark

- **Meant to do:** measure quality, speed and memory of MoE models per machine and prompt size, to replace the timing-out Mixtral.
- **Now:** `scripts/moe_seat_benchmark.py`, the harder code bank and the Ramses script are in master. Mixtral has been routed around: `core/judge_panel.py:69-70` both judges are falcon3 on :11440 (verified). Gemma-26B is the dreamer (D-1462/3, per plan).
- **Tests:** T1 thread sweep (F-5575); load and GPU-offload runs (notes in `docs/lab/moe_bench/`); CPU label test partial (F-7093: falcon3 and gpt-oss-20b not run; two of four label sets are one-sided, so a constant "no" scores 19/20 and 20/20); dream pairs F-7576 (Gemma 8/8, judged by Claude).
- **Open:** J-5033 (open, needs Du down) to pick two different-family seats; J-5938 RAM headroom. Sections 2 to 10 describe old incumbents.
- **Hard problem:** choosing judge seats needs balanced labels that do not exist yet.
- **Overlaps:** D-1445 limits every panel number; follow line and prompt writer both wait behind J-5033.

## prompt_manager

- **Meant to do:** one table that owns prompt wording with versions and provenance; change wording only on evidence.
- **Now:** working. P0 telemetry live (`data/prompt_provenance.jsonl`, 4,163 rows, newest today, with `lines` and `voice`). P1 done in five batches and in master (`core/prompt_lines.py`). Call provenance live (2,232 rows since 06:32 today). `prompt_registry.py check` says "TABLE OK" (ran it). P3 (pools/replacement) held.
- **Tests:** byte-identity golden tests (now opt-in, J-6256); overhead 0.27 ms; D-0368 re-read F-4665..F-4667 (leak mostly receded for reasons not isolated); F-7474 coverage 53 of 83 stations (64 percent) against an 80 percent defeater line (the plan says the sender gap is closed; name matching cannot show the rest).
- **Open:** J-6241. It needs 17 human Recall shadow rows with a clash result. Today there are 64 rows with the field and all 64 are `internal`, 0 human (verified). D-1553 parked condensed_thought. Scene/seed wording batches are reported done (J-6210, J-6255), so the plan's "next" line is stale.
- **Hard problem:** provenance gives traceability, not cause. The founder-level question (does rewording help) still needs a replay gate with a measure.
- **Overlaps:** idle_prompt_first_person, prompt_writer_llm, seat routing.

## prompt_registry

- **Meant to do:** one list of every prompt, kept by a check.
- **Now:** working. Ran `check` today: 176 sites, 174 live rows, OK, with 4 warnings (P-0040, P-0115, P-0119, P-0149 have no resolved caller). `cut_census.py --check` green (120 against 126).
- **Gaps:** P-0042 and P-0105 are marked LIVE while `judge_off_self_interrogation` is on, so they are not asked. The rule says status means what the code does. The plan-state says "J-5468 can run now" but it is done (F-6699); the Pointers section still lists J-3597, which is done.
- **Open:** J-3605, J-3638, J-3754, J-3925, J-3933, J-3947, J-4020, J-5814, J-6420 (all open).
- **Hard problem:** none technical. It records what exists, not whether it is any good (68 rows once carried verdict "fix").

## prompt_seat_routing

- **Meant to do:** choose the model per prompt through a table, shadow first, then one founder ruling per promotion.
- **Now:** built and off. Resolver in `core/model_client.py` and shadow hook `core/seat_shadow.py` in master; `seat_resolver` is not in `data/flow_switches.json`; `data/prompt_seat_shadow.jsonl` does not exist, so zero shadow rows. Table holds two shadow rows (P-0008 to falcon3, P-0037 to gemma).
- **Why it is stuck (inferred):** the plan and F-6636 say the switch waits for a per-prompt ruling, but D-0876 asks a ruling only for promotion from shadow to live, and a ruling needs shadow evidence that cannot be collected with the switch off. The code changes the answer only for `live` rows. J-5854 (score one week of rows) can never start. No launcher line or named owner for the flip.
- **Evidence problem:** section 6's candidate moves rest on the leaked Defeater bank and the broken Critic bank. F-6801 and F-7246 also undercut "falcon3 for Critic".
- **Hard problem:** small banks, one hot model, CPU thread budget already full (64 of 64 per F-6636).
- **Other:** D-1422 moved the hot lane to llama.cpp (`data/hot_lane_engine.txt` = llama).

## prompt_writer_llm

- **Meant to do:** test offline whether a model that picks or writes Du's prompt parts beats a scripted selector.
- **Now:** harness and adapter exist and are stub-tested (F-5851, F-6248). No real model run. J-5326 open, behind J-5033.
- **Open:** confirm the writer is stateless; choose a third-family judge (plan section 10 items 2, 3 unconfirmed); grow the idle bank. No stored control output for P-0022 or P-0039.
- **Hard problem:** idle thought has no gold, so "better" depends on a judge. The D-1000-era judges are the same ones in doubt.
- **Watch (inferred):** the control arm is frozen old assembly. The idle prompt has since changed (first person, new ask, noticings), so the frozen rows no longer match what Du gets.

## record_built_prompts

- **Meant to do:** judge and link factories build prompts from DuX1 records and write answers back as links plus readings.
- **Now:** plan-state says "designed, next P0". **P0, P0b and P1 are done** (J-5952, J-6021 script, J-6138; `scripts/record_built.py` in master). Nothing live.
- **Tests:** F-6975 (260/260 parse; no better or worse than free prose on 35 labels, 27 and 29 against 30 and 30; pair lookup skips 130/130; grammar free). F-7132 (26B no better than hot lane at 4x the time).
- **Open:** P2 (Follow Line offline) has no open job (verified). P3 needs a DuX1 live write door. Mask question (D-1473 is ruled: own models' readings are his thought) may answer section 8's raised point (inferred).
- **Hard problem:** the form change does not improve judgement. Its value is bookkeeping (no repeat calls, provenance), so it should be judged on that.

## tiny_bonsai_tricks_benchmark

- **Meant to do:** see whether a tiny model plus inference tricks can do Du tasks.
- **Now:** Phases 0 to 3 done, both follow-ups closed null. Phase 4 surprisal prior runs as a shadow (1,246 of the last 20,000 `lane2_shadow.jsonl` rows carry it, newest today).
- **Tests:** control vectors work and give a gentler affect steer (agitated side), no task skill (F-7231). Walks reach more, answer no better (F-7232). Prior calibration inconclusive (F-6451: 46 judged of 658, AUC 0.595 against 0.862 offline).
- **Wrong claim to fix:** Defeater 13/14 (see cross-cutting item 1). The plan's "can serve a coarse screening judge" reading has no support.
- **Open:** J-5587 (not before 12-28).
- **Hard problem:** judged pairs arrive too slowly to validate the prior.

## currency_reform_spec

- **Meant to do:** make memory importance track what a memory caused, not arousal.
- **Now:** never built. No `consequence_log` in `core/` or `nodes/` (verified grep). `docs/completed/deferred_register.md:39` says anti-gated, do not build; the crossover it wanted happened 06-13, and "liking" is named as the signal if revived.
- **Card says "completed". That is wrong in plain terms:** it is parked or superseded.
- **Overlaps:** any memory plan about "used" memories (J-5814 gist use is the nearest live read, inferred). `affiliation_system_plan.md:151` says it was deferred because "consequence" could not be defined; that is the hard problem.

## p0042_system_rewrite_draft_J-3488

- **Meant to do:** draft a P-0042 wording without comfort/safe/flattering and with a topical link.
- **Now:** done its job. A later "Candidate B" from `docs/reviews/p0042_rewrite_candidates.md` (not this file's Variant B) is what is in `core/self_interrogation.py:72-84` (commits 0ddbf424, 6b272019).
- **Tests:** F-6622 confirmed. My own count agrees: before 11-06, comfort words in 529 of 1,040 reflections against 27 thoughts; since 11-28, 7 of 130 against 6. Questions still 0.
- **Open, and now frozen:** `DOUBT_SEED = False` (`core/doubt_seed.py:36`). D-0613 also needs the repaired judge and J-2163. `judge_off_self_interrogation` is on, the last interrogation row is 12-09 07:53, so no new reflections or grades are being made. The DOUBT_SEED question cannot move until someone turns that back on or closes it (inferred).

## Unchecked

See the structured result returned to the coordinator. Main ones: the 11-18 results doc was not opened; findings were read from the ledger, not re-run; no lab data files were re-scored.

- du_prompt_model_benchmark: `docs/lab/du_prompt_model_benchmark_results_2026-11-18.md` not opened; whether the 11-18 runner sent `gold_class` to models (inferred from the shared fixture file); `--status` not run.
- followline: replay figures 37.1 pct / 1,909 / 6,433; whether the live Follow Line judge has run recently; prototype rows and script not opened.
- idle first person: near-repeat rate since 12-18; whether my causal regex matches the finding's definition.
- moe: `docs/lab/moe_bench/NOTES_2026-11-22.md` and label JSON files not opened; which model :11442 serves now; Ramses state.
- prompt_manager: station coverage on today's rows; J-4296/J-4604 results not opened; golden tests not run.
- prompt_registry: the 4 caller warnings not traced; how many other LIVE rows are gated off by judge_off switches.
- seat routing: seat_table lint and replay not run; live-row code path read only in part.
- prompt writer: stub tests not run.
- record built: tests not run; J-5952 data not opened.
- tiny bonsai: current judged-pair count not computed; Phase 0 to 1b reports not opened; whether 11-18's Critic run used the same fixtures.
- currency reform: the "crossover happened 06-13" claim; whether any current retrieval score uses a use-based signal.
- p0042: J-2163 data and the D-0598 repaired judge state (only F-6026/F-6458 summaries seen).

## Gap check pass 1

Second checker, 2026-12-20. No model calls, no process changes. Tests were run from the live tree with bytecode and pytest cache off; they use temp folders. "Verified" means I ran or opened it in this pass.

1. **11-18 runner and `gold_class`: confirmed (verified).** The runner sends each fixture's `user_prompt` unchanged (also in the first commit, 6ab18984). All 14 P-0037 fixtures hold `gold_class`; the fixture file is dated 11-18 20:46, before the result files; `results_automated.json` has 140 P-0037 rows. So the 11-18 Defeater scores are void, including `phi4`, `command-r7b`, `hermes3`, `bonsai-27b`. The results doc has no warning. That the Ternary-Bonsai 14/14 file also used these prompts is inferred (its script was not opened).
2. **Counts: confirmed (verified).** `--status`: 124 fixtures, 104 callable sites (from the 11-18 manifest). The fixtures cover only 19 distinct prompts. The registry has since grown to 187 rows (13 retired).
3. **Follow Line replay: reproduced (verified).** On the 14 days of `would_return` rows before F-6893: 1,907 rows, 37.1 percent had at least one item withheld or labelled by a verdict (my definition; it gives the same figure). Panel rows in the same window: 6,426, none with why text. `partly`: 0 in all 7,743 rows. Since 12-18: 38.5 percent of 179.
4. **Live judges since 12-18: running (verified).** `judge_panel_log.jsonl`: supported 370, follows 167, cuts 371 calls. Both seats are :11440 every time (one falcon3 voter). No follows call went to :11442; `NASCENCE_FOLLOWS_JUDGE_GEMMA` is not in the launcher. Last call 12-20 04:34.
5. **Near-repeats since the 12-18 boot: still high (verified).** F-7041's numbers reproduce exactly with its own script's word list (because, since, therefore, so that, which means, that is why).

| window | causal | median cos_recent_max | circling | double_repeat |
|---|---|---|---|---|
| 11-29..12-09 (before) | 7.6% | 0.619 | 0.1% | 0.8% |
| first read 12-11..12 | 1.4% | 0.681 | 4.3% | 11.0% |
| since 12-18 (2,339 thoughts) | 2.4% | 0.698 | 3.7% | 9.6% |

Per day 12-18/19/20: causal 2.9 / 1.4 / 2.9 percent. The new closing ask has not brought either measure back.

6. **MoE state (verified).** :11442 serves gemma-4-26b-a4b (CPU, ctx 8192, not sleeping); :11440 falcon3; :11433 qwen3.5:9b on llama-server. Ramses :11437, :11438, :11441, :11444 all answer; command-r7b and deepseek-r1 were used today. J-5938: 22.2 of 63.9 GB free now with Gemma loaded (one snapshot), against 0.7 GB on 12-11; its revert trigger is not met; the job is still an open founder call. The label JSONs match F-7093: metaphor has no true negatives for "yes" (a constant no scores 19/20) and set_down none either. The NOTES file's "hubs still stopped" is stale.
7. **Provenance coverage (verified count, loose name matching).** Since 12-18: 63 of 86 LIVE/LIVE-PROVISIONAL rows seen = 73 percent, under D-1487's 80 percent line. Node class names now show (in `caller`). Without 6 rows that have no call key (seed parts) and rows switched off, it is about 83 percent. **One real hole:** P-0186 deed vote posts with its own `urlopen` (`core/deed_vote.py:54-59`) and writes no row in either `prompt_call_provenance` or `llm_calls`. It is live and also logs "model not asked (TimeoutError)".
8. **Tests (verified).** Provenance P0 test: all pass. Table orphan check: all pass. Golden test: retired by design; with `--acceptance` it fails against its old bases and then crashes (`re.PatternError`, a Table line now repeats `{n}`). It is not a usable check any more.
9. **Clash rows (verified).** 65 rows now, all `internal`. They start 12-18 03:55. Only one human turn has happened since (12-18 18:13, cycle 50ae6e0d), and that cycle never ran Recall (PerceptionNode, Emotion, Router, Reflection; no RecallNode), so no row could be written. J-6241 is waiting on human turns, not broken. Why Router skipped Recall is unchecked.
10. **Callers and gated rows (verified).** P-0040: live (`orchestrator.py:3551`, rows in provenance). P-0115: wired (`orchestrator.py:935`) but `EMOTION_CURIOSITY_SHADOW = False`, so off. P-0119: only the offline `scripts/symbol_window_report.py` calls it; nothing live. P-0149: reached through `after_thought_bind.py:296`, switch `reply_stand_scan` on, 10 rows, last about 12-12. **LIVE rows switched off: five** (P-0042, P-0105, P-0187, P-0099, P-0131), not two; also P-0104, P-0111 (WRITE-ONLY) and P-0110 (SHADOW). Inputs go to `data/judge_pending/pending.jsonl` (53 MB and growing).
11. **Seat resolver (verified by reading; not run live).** Lint GREEN; replay 7,591 rows, 0 mismatch, 166 unmapped. With the switch on and only `shadow` rows, `seat_table.resolve` returns nothing and served answers do not change. Side effects: candidate calls run on a thread that bypasses the lane scheduler, up to 6 a minute; P-0008's goes to :11440 (the live judge server) and P-0037's to :11442 (the dreamer), so latency can change. The scorer's bank script excludes the leaked bank.
12. **Prompt writer stub tests: all pass (verified).**
13. **Record built (verified).** 21 tests pass. `J-5952_data/measures.json`: every arm 130/130 parsed; exact agreement F 30 and 30, R 27 and 29 of 35; lookup skips 130/130 in all four. F-6975 holds. The 35 hand labels are 22 does_not_bear.
14. **Bonsai on the clean Defeater bank: still no score (verified).** `results_gold.json` has only falcon3 and hermes3 on `gold_bank_defeater_clean`. Needs a model run.
15. **Surprisal prior (verified, my own join; the J-5272 script is gone).** 1,231 prior rows, 104 held/broke pairs (was 46). AUC 0.58, bootstrap 95 percent 0.46 to 0.71, against 0.862 offline: the offline figure is now outside the interval. J-5587 wants about 200. Phase 0/1/1b reports read: the calm vector moves tone about as much as prompt wording with fewer spoken mood words; no task skill is claimed. Matches F-7231.
16. **Currency reform.** The 06-13 day review says the first world-to-self crossover was "yesterday's" (06-12), from one Darwin passage; so the register's date is a day off and rests on a single early case (verified text; not re-measured). Recall ranking is cosine x recency x seed weight, plus a five-newest guarantee; **no use-based signal** (`core/memory/store.py` `_score_tier`, `retrieve`) (verified). Use does count elsewhere: dream replay selection (`importance - 0.08*replay_count`) and procedural skill proficiency.
17. **DOUBT_SEED (verified from ledgers).** J-2163 and J-3926 are done; F-5440: 0 of 127 seeded reflections engaged under both judges. F-7264: the two-question grader passes on Gemma, fails on falcon3; D-1557 keeps it unwired; J-3208 is still open behind it. So D-0613's "repaired judge" condition cannot be met as things stand, and the judge is off. Closing or parking the question is reasonable; it is Travis's call.
