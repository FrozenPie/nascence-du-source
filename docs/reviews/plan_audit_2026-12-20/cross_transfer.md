# Cross-transfer: results that travel between plans (2026-12-20)

Lens: a test or measurement in one plan that answers, partly answers or rules out a question another plan is still asking.
Read-only. No model calls, no process changes.

Labels: **V** = I checked it myself today (what I opened or ran is stated). **R** = taken from a group report, not re-checked
by me. **I** = my inference. **U** = not checked.

I did not read all 32 group reports whole. I worked from the digest, searched the reports, and checked the sources for the
transfers below. Treat the list as strong examples, not as complete.

## 1. The big one: the 12-10 boot changed the engine and the wording together, and the effect was blamed on the wording

**What I ran (V):**
- `data/monologue_log.jsonl`, my own script, per window.

| window | n | near-repeat of last 10 (word Jaccard >= 0.5) | a whole sentence repeated | causal words | unresolved | opens "The" |
|---|---|---|---|---|---|---|
| 11-29 to 12-09 (ollama, old prompt) | 3563 | 0.3% | 0.3% | 7.6% | 66% | 56% |
| 12-10 22:23 to 12-11 21:30 | 248 | 1.6% | 2.4% | 1.6% | 83% | 71% |
| 12-11 21:30 to 12-13 | 924 | 2.4% | 2.3% | 1.4% | 79% | 77% |
| 12-13 to 12-20 | 3018 | 2.3% | 1.8% | 2.1% | 85% | 73% |

- `data/nascence.log`: "Nascence is awake" 12-09 07:30, then 12-10 22:23, then 12-11 21:31. A llama.cpp 503 on :11433 at
  12-11 08:41 confirms the engine before the 21:31 boot.
- `data/idle_prompt_samples.jsonl`: samples from 12-11 00:30 to 08:44 already carry the voiced prompt ("No one is speaking
  to me right now...") and the new closing ask. `data/flow_switch_log.jsonl`: `idle_first_person` set 12-09 13:48, after the
  07:30 boot, so 12-10 22:23 was the first boot that could load it.
- `data/hot_lane_engine.txt` = llama, written 12-09 22:15 (D-1422).
- Ollama's `qwen3.5:9b` params blob: `presence_penalty 1.5, top_k 20, top_p 0.95`. Running llama-server `/props`:
  `presence_penalty 0.0, top_k 40, top_p 0.95, min_p 0.05`. `_hot_llama_payload` (core/model_client.py) sends temperature
  and max_tokens but none of these; `_hot_llama_spec` (scripts/supervisor.py) has no sampler flags.
- D-1422's revisit condition names JSON errors, think leaks, card fit and speed. It does not name text behaviour.

**What follows:**
- F-7041 compares 11-29..12-09 with 12-11 21:30 onward and reads it as the voiced prompt. Its "before" is ollama + old
  prompt, its "after" is llama + new prompt. Both changed at 12-10 22:23, a boot earlier than the one it names. (V)
- F-7298 could reproduce only about half of the causal-word fall by replaying old against new wording. Its old-wording
  replay gave 4.6% against 7.6% live. Both arms of a replay made after 12-10 run on llama, so the engine could not show in
  it. The unexplained part fits an engine effect. (I)
- thought_stream_1 already found the sampler gap and tied it to train repetition, but still dated the voiced prompt to
  12-11 21:30. That part is wrong. (V)
- Plans that read "before/after 12-10" and should not treat it as clean: idle_prompt_first_person, prompt_manager (F-7298
  closing ask), factory_flow (lists first_person as a switch that raised repetition), train_split_merge, spark_and_loops
  (acting rise), output_lane (reply/thought ratio 2.81 to 2.01 "since 12-10", put down to J-5807; the Voice runs on :11433
  qwen3.5:9b, V from llm_latency.jsonl), and loop_metabolism (concentration re-reads). (I for each effect)
- Not proven: that presence_penalty is the cause. The same boot also loaded uncut lists (J-5816) and other code. Ollama may
  not have applied the penalty as written. Observational data cannot separate these.
- **The one test that answers it for all of them:** an offline replay of saved idle prompts on the hot lane with two arms,
  current settings and ollama's three settings sent in the request. Needs a model-call window. Nobody holds it (U: I did not
  search every job).

## 2. Added structure has not beaten plain text similarity, five times; whole text did help

- F-7144 (V, read): features and tuple labels do not pick a better memory than wording. Scrambled controls score the same.
- F-7101 (V, read): use of relationally added memories 0.37 against a 0.39 shadow baseline.
- J-5219 (R): no typed relation passed the held-out retrieval gain rule.
- J-2535, F-4782 (R): no experienced coordinate beats text similarity; tag chords recall worse than one key.
- J-6260/J-6261 (R, memory_2): recall@10 went 22.8% to 36.5% when long texts were embedded whole.

This answers, for retrieval only: cognitive_geometry's edge question, memory_knowledge improvement 2 (link ranking),
dux1_edge_writer, tuples_in_a_new_light, du_recall_lens_upgrades, jsondu's typed links. It does not touch DuX1's stated
purpose (knowledge and links, not retrieval, founder 11-30). It also means retrieval numbers measured before the whole-text
re-embed were measured on cut vectors and should not be compared with later ones (I).

## 3. Mismatched-pair controls answer "can this judge tell?" and most gates have not run one

- F-7352 (V, read): falcon + gemma agreement passed 0 of 600 shuffled achievement pairs, but only 1 of 42 real ones.
- F-7568 (V, read): a separate "is this about this thought" step accepts 46/60 real and 3/60 shuffled. The finding says the
  negatives are easy and it cannot catch a hollow reflection on the right thought.
- F-7343 (V, read): requiring the line to be supported by the thought cut invented checkable acts from 56 to 5 of 100.

Where this applies (I): the T2 contradiction gate (43 of 43 syntheses passed, R), own_act_link ("I asked" 0 of 10 real,
echoes of his own phrase, R), self_relate (found a connection 114 of 114, R), T4's judge (54% against 39%, R). All share one
fault: a model asked to find a link finds one. A shuffled arm is cheap and tells which gates are empty.

Also: F-6896 (V, read): since 11-25 both live seats are one falcon model (99.2% agreement). So F-7352's two-family result is
a lab result. It does not describe the live panel.

## 4. Word triggers fail; a better reader already exists

- F-7582 (V): cue wording for literal against metaphor: 3 of 24 blocks were right.
- F-7448 (V): on 150 held-out sentences, word gate 3 right / 0 false; spaCy + embedder 8 / 0; qwen 15 right / 14 false.
- F-7563 (V): the current tension rule gave 0 real pairs in 12.
- R: affect labelling recall a few percent; challenge_comes_back has stored nothing; task_constraints 0 hits in 465 human
  turns; thought_grounding friend picker 0 matches in 22,406 thoughts.

Transfer (I): these are one problem. The sentence reader is the built asset, but it was tested on deeds only. Nobody has
tried it on corrections, challenges or naming a feeling (U). Its recall is still low (8 of 26 in the gate test).

## 5. One night-judge queue explains several "nothing came back" results

**V (counted files today):** `data/follow_line_night` 2,377 waiting; `data/commitment_night` 1,447 waiting. 467 follow-line
files queued on 12-12 are still waiting. Queue order is oldest first (core/night_queue.py). The log shows 13 to 20
follow-line and 36 to 85 commitment items judged per pass, about three passes a night. 478 follow-line items were queued
today alone.

So follow-line verdicts are now about 8 days late and the gap grows. This feeds: follow_line, question_cargo (fading), study
claims (study_notes_plan), capacity_to_commit, and the curiosity_goals_dreams pre-fire check that sits behind the commitment
queue (R for those links). Any gated read that counts night verdicts is reading old days only. Plan the queue before the
reads. (I)

## 6. "Ignition starts a thought, not a deed" answers part of the promotion question

F-5629 (V): the thought after a climate ignition acts 28.7% against 24.6%, but goes nowhere more often (2.8% against 2.7%),
and the write lift is most of it. spark_and_loops' re-run puts the lift at +2.5 with the interval touching zero (R).
ignition_promotion_build and regulatory_loop_closure ask whether promoted extra cycles are worth it. For deeds, expect
little. This does not answer whether they are better thoughts. (I)

## 7. What has been shown to change the next step, and what has not

Changes the next thought: a felt state line (F-6754, V: move+world 2.1% to 29.2% in replay), a goal offer (F-4986, V: on-goal
next thought; R for 23.3% against 1.6%), the walk line (R, confounded).
No clear effect: the founder-recall line (F-6754, V), loop-state lines (R), naming the hands (R), the ask-history line (R).

Use (I): motor_system, noticing_and_doing and spark_and_loops can start from "a state tied to a possible act moves him for
one step". No plan has shown it lasts past that step. The felt note that works best is in about 0.4% of prompts (R) and
D-0663 would retire that kind of note. Those two facts should be put side by side before either is acted on.

**Method transfer:** text-similarity "was it used" tests fail (F-7557, V: 0.54 to 0.58 on 151 internal cycles). With/without
replay on the same prompt (F-6754) does detect an effect. transport_manager, idle_freight and own_act_link should use the
second method.

## 8. Self-stated confidence is ruled out in one test and looks dead in live data

- F-7304 (V, read): forced-choice self-rating failed all four arms on falcon3 and qwen (falcon drill pick 0.625 against 0.5,
  p 0.077). Gemma not tested.
- `data/logs/recall_wager_shadow.jsonl` (V): 759 of 1,083 stated confidences are exactly 0.85, none below; all 113 scorable
  outcomes are 1.0.

So recall_confidence_graded_loss cannot learn anything from this pair as it stands: almost no spread in the claim and none in
the outcome. measurement_to_action's wager has the same shape (constant 0.5, R). (I)

A varying, code-graded outcome does exist: music composition (10 of 15 fail on bar length, R). It needs no world truth and no
model judge. It is the obvious test bed for measurement_to_action arm 2, self_rating_redesign and three_loop demo B. (I)

## 9. Smaller transfers

- F-7514 (V): memory_correctness_check's world check is empty because replies do not say where things are. Waiting will not
  fill it.
- F-7240 (V): cosine near-duplicate is unsafe (17 to 23% same thought at 0.95+). Any dedup or "repetition" gate built on
  cosine inherits this, including loop_metabolism's harvest idea. (I)
- F-6840 (V): the narrower ask-back wording dropped asks from 99 to 15 of 100 with 0 inventions. It is the nearest ready
  asker for D-1430 (ask who), ask_what and ask_for_the_missing_argument. It tests claim questions, not those uses (U).
- F-7143 (R): plain stores answer the known-truth questions as well as DuX1, so cat_dux1 and the DuX1 entity plans should not
  wait for an accuracy argument.

## Where the plans are hitting one wall (not solvable as framed)

No transfer above gives Du a source that can tell him he is wrong. closure_law, measurement_to_action,
memory_correctness_check, recall_confidence_graded_loss, error_pathway and epistemic_state all need it (R). The only
candidates with a real, varying, mechanical answer are deeds and code-graded school work. (I)

## Not checked

- Whether ollama's engine actually applied presence_penalty to qwen3.5:9b.
- Whether any job already holds a sampler replay; I searched ledger text for "penalty" and "sampler" only, and saw none.
- J-5219, J-2535, F-4782, J-6260 numbers (taken from reports and finding text, not re-run).
- Night-judge rate over more than the last few passes.
- Results that travel inside the world, senses, school and social groups were mostly not searched.

## Refutation pass

A second check that tried to break nine claims from this report. Read-only, no model calls. "verified" = I opened or ran it in
this pass. "inferred" and "unchecked" mean what they say.

**1. Engine and wording changed together: HOLDS, with two nuances.**
- Verified (own script over `data/monologue_log.jsonl`): causal 7.8% before, 1.6% between the two boots (n=248), 1.3 to 2.5% after;
  whole-sentence repeat 0.3 / 2.4 / 2.2%. Night hours before the boot ran 6.4 to 9.6%, so time of day does not explain it
  (all 248 "between" thoughts are 00:30 to 08:49 on 12-11).
- Verified: `server_hot_ollama.log` was last written 12-09 22:15; a llama-server `/v1` 503 is logged 12-11 08:41.
- Nuance: F-7041 itself says "the cause is not isolated". It is the plan reading that leans on the wording.
- Nuance: the 12-09 07:30 boot (ollama, old prompt, 55 thoughts before he stopped at 08:05) already shows 1.8% causal.
  5 of 63 earlier 55-thought blocks were that low, so it may be chance. It is not reported above.
- Effects on the named plans stay inferred.

**2. Sampler settings: PARTLY.**
- Verified: ollama params blob `presence_penalty 1.5, top_k 20`; live `/props` 0.0 and 40; `_hot_llama_payload` and
  `_hot_llama_spec` send neither.
- Verified, new: `data/server_hot_ollama.err.log` prints `presence_penalty = 1.500` (4,809 calls) and `top_k = 20`, so ollama did
  apply them. This closes the first "Not checked" item above. It also prints `min_p = 0.000`; llama-server now runs 0.05.
  That fourth difference is missing from the claim and the proposed test.
- Too strong: that one two-arm replay answers it for all plans. A single-shot replay shrinks effects (F-7298), the chat template
  also changed (ollama's against `--jinja`), and repetition builds over chains. The penalty window is 64 tokens (log), so it is
  unlikely to explain copying of thoughts far back in a prompt, or a causal-word fall (inferred).
- Verified: no finding, decision or job mentions this for the hot lane; sampler hits are the Ramses hub only.

**3. Added structure does not beat text similarity: PARTLY.**
- Verified: F-7144, F-6076/F-7149 (no DuX1 relation gives a gain), F-3365 (felt coordinates) support it.
- Wrong support: F-7101 does not compare against text similarity. It says edge-added use (0.37) is not clearly below the 0.39
  baseline. F-4782 predicts felt tone and also loses to nearest-in-time.
- Counter-cases not mentioned: F-0545 (staged L0/L1/L2 retrieval beat single-level top-k, 98 of 113 judged pairs, model judges);
  F-5448 (spring features, small held-out gain); F-6048 (the 42,677-pair `memory_links` family was never tested).
- Whole text: 22.8 to 36.5% is in `docs/staged/meaning_retrieval.md` section 2 (not J-6260, which is the threshold job). The same
  section says that answer key was wrong (a random passage of the same book counted as correct), and it used window-averaged
  book passages, not memory picking. Weak support. Re-run unchecked.

**4. Shuffled-pair controls: PARTLY.**
- Verified: F-7352, F-7568, F-7343, F-6896 say what is quoted. F-7343 is a writer-prompt replay, not a shuffled control.
- Refuted part: `self_interrogation` has had several mismatched controls (F-2635, F-2664, F-2668, F-7200, F-7566, F-7568).
  `capacity_to_commit`'s achievement judge has too, and F-7352 has a falcon-only arm: 0 of 300 shuffled against 10 of 42 real.
  So the live one-model panel was tested there, and it can tell. "The two-family results do not describe the live panel" leaves
  that arm out.
- F-7566 also ran shuffled pairs on the guidance and left-lane judges; none passed.
- T2, own_act_link, T4: I found no shuffled control in findings or plan docs (not an exhaustive search).

**5. Word triggers fail; the sentence reader is the candidate: PARTLY.**
- Verified: F-7582, F-7448, F-7563 (the tension rule is a negation-word regex). No reader test on corrections or feelings found.
- Refuted part: `task_constraint_effector_spec` is not an example. `deeds_and_motor_2.md` says its 0 hits in 465 turns means no
  matching request was made.
- The word gate's fault in F-7448 is low recall, not false hits (0 false). The reader also has low recall (8 of 26), and on live
  text 29 of 40 acts were right (F-7449). It is already live for deeds (F-7613). Other zero counts were not shown to be misses
  (unchecked).

**6. Night-judge queue: PARTLY (follow-line is worse than stated, commitment is better).**
- Verified: 2,378 follow-line files waiting, 467 from 12-12; 1,447 commitment; oldest first, no expiry.
- Follow-line: queued count went 991 (12-18 02:04) to 2,016 (12-20 04:34), about 13 to 22 judged per pass. "A week late" is the
  age of what is judged now. An item queued today has about 2,400 ahead of it: at about 60 a day that is over a month (inferred).
- Commitment: 36 to 102 per pass since 12-18, only 4 files older than 12-18, and the queue was flat to falling 12-19 to 12-20.
  It is 2 to 5 days late, not a week, and "growing" is not shown.
- Downstream gates that wait on these verdicts: unchecked.

**7. Ignition and promotion: PARTLY.**
- Verified: F-5629. The later re-run (+2.5, interval -0.1 to +5.1, `goals_and_commitment_2.md`, not re-run by me) means the lift
  may be nothing.
- The transfer is weaker than stated. The script measures the next idle thought after an ignition, not what the ignition cycle
  itself did. Promotion would add full deliberate cycles (`ignition_promotion_build`), so their own deeds are not measured.

**8. Self-stated confidence: PARTLY.**
- Verified: 759 of 1,083 wagers are 0.85 and 113 of 113 scorable outcomes are 1.0; F-7304 as quoted.
- "None below 0.85" is by construction: only confidence at or above `CONF_BAR = 0.85` is logged as a wager
  (`core/recall_wager.py`). It says nothing about spread below that.
- Verified, supports it: drill self-rating (`data/drill_self_rating_log.jsonl`) is 0.9 to 1.0 in 165 of 166 rows.
- Too broad: gemma untested; only two arm shapes failed. `recall_confidence_graded_loss` is in `docs/completed/` (built), not
  waiting on a signal.
- Music: verified 10 of 15 compositions fail on bar length. 15 rows, one a few weeks apart, is a very small test bed.

**9. "Was it used" tests and lasting effects: PARTLY, two parts refuted.**
- Verified: F-7557, F-6754. Founder line: no rise in acting (its effect on content was not measured).
- Refuted: "text-similarity tests do not work". F-4986 found the goal-offer effect with shared content words (23.3% against
  1.6%, with permuted controls). F-7557 is a failure of one usage metric on one consumer, with a small signal above chance.
- Refuted: "no plan has shown an effect lasting beyond one step". F-7389: after sessions of 3+ messages, later thoughts echo
  the person's content words above control for 0 to 24 h (+3 to +6 points) and weakly at 3 to 7 days (+1 to +2), though new
  terms do not persist. It is observational, not a replay.

**Errors to fix above:** section 2 cites J-6260 for the recall@10 figure (wrong source) and F-7101 (does not support it);
section 3's list of untested gates should drop self_interrogation and capacity_to_commit; section 7's "No plan has shown it
lasts past that step" should be narrowed.
