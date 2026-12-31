# Models, prompts and judges: what to do (2026-12-20)

Research and recommendations only. Nothing was built, run against a model, or changed. Read with:
`models_prompts_and_judges_research.md` (same folder) and `../plan_audit_2026-12-20/models_prompts_and_judges_1.md`, `_2.md`.

Labels: **V** = I opened the file or ran a read-only count today. **A** = taken from the audit, not re-checked. **F** = read from the findings ledger, not re-run. **I** = inferred. **U** = unknown.

## Start here (for a session with no memory of today)

1. No idea in this area has been shown to be impossible. Most open questions are stuck because the **test** cannot tell a good answer from a bad one.
2. Before running any judge, seat or wording test, apply the entry check in section 1. It needs no model call.
3. The founder's expectation: "His models are tools inside him; prompts carry his own voice, whole." Test: swap a seat or prompt and behaviour holds; judges are checked against blind samples (`docs/staged/master_by_idea.md`). Today neither half can be run: there is no noise floor, and few prompts have a trusted blind sample. (I)

## 0. New today, and corrections to earlier files

| # | What | Label |
|---|---|---|
| a | **The Follow Line Phase 0 pass does not mean what it says.** A judge that always says "no" is right on 16 of the 17 disagreements under either reader. The structured judge is right on 13, the recorded verdict on 4 (`docs/lab/J-5998_data/fl_hand_labels.jsonl`, `J-6099_data/reader2_labels.jsonl`, "partly" counted as false as in F-7102). It said a plain "yes" three times and was wrong all three, and said "partly" on the one true case. The result shows it disagrees less often with a mostly-"no" key, not that it can tell support from no support. F-7054 and F-7102 report no constant baseline. | V |
| b | The leaked answer is **gone from the fixture file**: 0 of 14 P-0037 fixtures in `data/lab/du_benchmark_fixtures_p0.json` now contain `gold_class`. `docs/lab/J-5684_data/gold_banks.json` says the keys were removed 2026-12-20. Scores made before that date are still void. The audit files say it still leaks; that was true when written. | V |
| c | A **balanced** Defeater bank exists and a local model does well on it: 24 legit / 24 not, Gemma-26B 43 of 48, fixed answer 24 (F-7216, labels are Claude's). So "no local model can judge anything" is false. | F (balance V) |
| d | A good Critic instrument exists: planted faults, matched traps and unedited drafts, frozen before any model ran (`docs/lab/J-6133_data/`). It needs no founder labels to measure misses. Both Critic seats miss most faults (F-7246). No person has scored the planted faults, so how many a human would veto is unknown (ten sampled today read as real faults). The benchmark plan's "next: live-form Critic bank with founder labels" is partly overtaken. | F, I |
| e | The seat verdict code compares a candidate only with the incumbent (`scripts/moe_seat_benchmark.py` about lines 225-230). It does fail a candidate that answers one thing every time (unless the incumbent also does), but never compares accuracy with a constant. So a weak candidate can pass beside a weak incumbent. These thresholds are Travis's ruling (D-1000). | V (code), I (consequence) |
| f | Research file, Problem 3, says no correction can rescue a judge with hit plus correct-rejection of 1.15. Too strong: the correction is defined for any value above 1.0, but at 0.15 above chance its variance is very large (roughly 40 times a near-perfect judge), so it is not practical. | I |
| g | The control-vector "no skill" result (F-7231) used the leaked Defeater bank and the old one-line Critic prompt (`scripts/_lab_J-5695_cvec.py` loads `du_benchmark_fixtures_p0.json`, P-0037 and P-0008). It is not a valid test of the trick idea. | V |
| h | The deed-vote provenance hole has a fix in the working tree (`core/deed_vote.py`, uncommitted, 14:05 today). No deed-vote row yet; it needs a restart. | V |

## 1. One shared thing: a judge and bank entry check

A written rule, not code. Use it for every judge, seat and prompt-change test, in this area and others.

1. Score "always yes", "always no" and, where it applies, "field removed". The candidate must clearly beat the best of them.
2. Both classes present, near balance.
3. The fixture is the live prompt in its current form, with no answer in it.
4. Include planted faults or shuffled pairs.
5. Report counts and an interval, not a bare fraction.
6. Say who labelled. Claude labels are allowed (founder practice 12-16); Claude agreeing with a model is still one model agreeing with another.
7. Set the pass line before running, against an **absolute floor** as well as against the incumbent.

Added by the checker (what an outside evaluator would ask; all I):

8. Keep a held-out set that was never used to pick a rule, prompt or model. F-7264 already had to set one aside for this.
9. Say what a human would score on the same cases, or say that it is unknown. A model "missing" a fault no person would flag is not a miss.
10. A balanced bank does not give live precision. Note how often "yes" really happens live, and what each kind of wrong answer costs.
11. Compare two judges case by case (paired), and repeat one arm to see run-to-run noise.

Item 7 changes D-1000 if applied to seat verdicts, so it needs Travis.

Past results this would have caught: Follow Line Phase 0 (a), the two one-sided label sets in J-5033 (F-7093), the 14-case Defeater bank where "always no" scores 11.

## 2. The ideas

Verdicts: **sound** (keep), **sound, test wrong**, **unproven**, **failed**, **record only**. Nothing is marked failed.

### I-1. Pick the model per prompt from that prompt's own evidence
Plans: prompt_seat_routing, du_prompt_model_benchmark, moe_seat_benchmark.
**Verdict: sound, test wrong.** A model's standing differs by prompt (Gemma-26B strong on Defeater, barely above constant on Critic, F-7216), which is the reason for the idea. (An earlier draft cited F-5117, which is about something else.)
**Tests now:** Defeater scores before today void (b); old Critic bank is a one-line prompt with no human message and "veto" undefined (F-7215); section 6 candidate moves in the routing plan rest on both. A pass today would mean little; a fail would mean little.
**Better test:** entry check, then paired per-case comparison on the live prompt form. Seat only prompts that visibly fail live (parse, timeout, over budget, known bad verdicts); latency and parse need no labels.
**Recommend: combine the three into one "seat evidence" plan.** Its question: "for this prompt, on this machine, which seat, and how do we know?" Benchmark supplies quality, MoE supplies speed and memory, routing supplies the table, shadow and ruling. Keep the resolver (built, lint and replay clean, A).
**Stuck point to record:** shadow rows need the switch on; D-0876 asks a ruling only for promotion to live (A, I). So the switch is a founder or owner decision about side load, not a D-0876 ruling. Shadow calls bypass the lane scheduler and hit the judge and dreamer servers (A).

### I-2. Group prompts by type, so one bank stands for many
Plan: du_prompt_model_benchmark (A1-A6).
**Verdict: unproven.** 124 fixtures cover 19 distinct prompts for 104 callable sites (A). Never tested whether a model good on one member of a group is good on another.
**Test:** pick two groups with two banked prompts each; see if the model ranking carries over. Needs a Du-down window.
**Recommend:** keep as an open question inside the combined plan; do not assume it.

### I-3. A small-active MoE model can do a CPU seat's job faster
Plan: moe_seat_benchmark.
**Verdict: sound.** The original pain (Mixtral timing out) was routed around, not answered (A). Gemma-26B-A4B is in service and strongest measured on Defeater (F-7216).
**Test:** speed prong and pre-set thresholds are good. Quality rules are incumbent-relative (e) and "within one case" on 9 to 14 cases decides nothing.
**Recommend:** keep the speed and memory measures; move quality gating to the entry check. Sections 2 to 10 describe old incumbents and should be marked historic when next edited.

### I-4. Two judges from different families give an independent check
Plans: J-5033 (moe), D-1445; used by every panel plan.
**Verdict: sound, test wrong.** Today both seats are one falcon3 server, one voter (A). But family name does not show independence: different families still share errors (research file, Problem 2).
**Tests now:** J-5033 label sets: metaphor 1 yes in 20 and set_down 0 in 20, so "always no" wins or nearly; falcon3 and gpt-oss-20b not run (F-7093).
**Better test:** on a balanced labelled set, count how often both judges are wrong on the same case, against what two independent judges would give. Where only one judge passes the entry check, use one and say "one".
**Recommend:** keep J-5033; rewrite its pass rule to error overlap. Do not expect better verdicts just from a second family.

### I-5. A local model can judge an open question well enough to gate on it
Shared by: Critic, genuineness, followline, prompt_writer, record_built, and plans in other areas.
**Verdict: unproven, and it splits.**
- Narrow, well-defined comparisons: working (c; shuffled pairs 46 of 60 against 3 of 60, A).
- "Spot the subtle fault": weak on both Critic seats (F-7246). "Is it met": the T4 judge (Gemma) says yes to 54 percent of real days and 39 of unrelated ones (A). Outside work agrees that prompted models judge poorly without outside facts.
- "Is it genuine": not uniformly weak. A two-question grader (forced choice about what the reflection does, then the grade) passed on Gemma-26B (specific 23/25, hollow 1/17 on a second held-out set) and failed on falcon3 (F-7264, F). D-1557 keeps it unwired (A). So one split-up form has worked on one seat.
- The 46/60 against 3/60 result uses easy negatives (another subject); F-7568 says it does not show hollow can be told from specific.
**Not failed.** A code-supplied fact has worked once (coherence, F-7241: Gemma false flags 7/98, planted 40/40). A pick-which-of-two form has been tried once (F-7568, falcon3, 37/60 and 3/60). The two have not been combined on a balanced set for the open questions. A result at chance there would fail that form on those models, not the idea.
**Recommend:** for each judge, write down what outside fact or consequence could ever show it wrong. If none, it stays observer-only and no plan should wait on it. The Critic's miss rate (most planted faults pass) should be read wherever a plan relies on the Critic as a safeguard.

### I-6. Judges return per-item readings instead of one boolean
Plans: followline_structured_judge, record_built_prompts (candidate 2 is the same job), sleep_as_a_mode 3.8.
**Verdict: sound as bookkeeping. Unproven as better judgement.** The boolean throws away which ground bears and why; that is true by construction. Form does not improve the verdict (F-6975), and neither plan needs it to.
**Test now:** Phase 0 fails the entry check (a). The set was chosen as disagreements where structured was mostly the stricter side, and the true answers are mostly "no".
**Better test:** a fresh set, not selected by disagreement, with at least as many items that do bear as do not; blind labels; compare with both constants and the old boolean; then check it can say "bears" on planted support and "does not" on shuffled claim and ground.
**Recommend: combine into one "judge readings as records" plan**, Follow Line as its second candidate. Do not treat Phase 0 as passed. The founder's 80 percent different-family gate (D-1502) measures consistency only and cannot run with one family. Phase 1 has no job or owner (A).

### I-7. Prompts built from records, answers written back with provenance, no repeat calls
Plan: record_built_prompts.
**Verdict: sound.** P0, P0b, P1 done (A). Parses 260 of 260; pair lookup skips 130 of 130 (F-6975).
**Test:** fair for its own claim. It beats the constant (22 of 35) with R 27 and 29, F 30 and 30. 35 labels with a run gap of about 2 cannot exclude a modest loss.
**Recommend:** keep. Judge it on calls saved and traceability. Next real step needs the DuX1 live write door. Plan text says "next P0"; that is stale.

### I-8. The idle prompt speaks as "I", so "you" means someone else
Plan: idle_prompt_first_person. Live.
**Verdict: sound.** It is a rule about whose voice it is, not a claim of better thinking.
**Tests now:** the live before and after is confounded: engine and three sampler values changed on the same boot (A). The J-6208 control shows the closing ask and body wording explain only about half the causal-wording fall (F-7298). In that 2x2, thread-mode fell from 4.3 to about 0 with the new body text and question-mode rose or fell with the ask and body together, so both modes are involved (V, `report_2x2.txt`). That replay is single shot, so it cannot show build-up of repetition over days. The planned pre-build replay (`J-5117_data/fp_replay.py`) was never run.
**Better test (Du down):** same captured prompts, old/new wording x old/new sampler values (the old engine was ollama, so llama-server with old values is only an approximation), after an A/A run for the noise floor. For repetition, a chained run where each output feeds the next.
**Recommend:** keep; do not retire on repeat or causal numbers. Treat repetition as its own problem (stream of thought area), with the sampler as first suspect (I). Causal-word rate counts words, not reasoning. When the read closes, fold into prompt_manager.

### I-9. One table owns prompt wording, with versions and provenance
Plans: prompt_manager, p0 provenance coverage.
**Verdict: sound.** Built (A).
**Test:** byte-identity tests suited the refactor; the golden test is now retired and unusable (A). Provenance stores hashes, keeps about a week, and nothing reads it (A). The deed vote seat left no row (A); a fix is now in the working tree (0h).
**Recommend:** keep. Either name a reader for the call log or call it an archive. The call log already stores model, lane, num_ctx, temperature and max_tokens; it does not store engine, presence_penalty, top_k or min_p (V, `core/prompt_call_provenance.py`). Record those with any prompt-change read.
**Note:** J-6241 (clash extraction on human Recall rows) is filed here but is a recall question; it waits on human turns (A).

### I-10. Change wording only on measured evidence
Plan: prompt_manager P3, sections 6.6 and 8.
**Verdict: unproven at full scale.** The bar (14-day soak, association, replay cause, three tests, ruling) is well made, but cannot be met for 170+ sites; small effects need hundreds of cases (research file, Problem 7).
**Recommend: reshape.** Name the top five prompts by firings times consequence and hold them to 6.6. Label all other wording as a design choice. Founder call which five.

### I-11. Every prompt is listed and checked
Plan: prompt_registry.
**Verdict: sound, working** (A: check OK, 4 caller warnings).
**Recommend:** keep as is, a tool not a research plan. Known gap: several LIVE rows are switched off (P-0042, P-0099, P-0105, P-0131, P-0187) (A).

### I-12. A model picks or writes the prompt parts
Plan: prompt_writer_llm.
**Verdict: unproven; blocked, not failed.** Design is good: must beat a scripted selector, fidelity check for invented facts, third-family judge.
**Test problems:** the control arm is old assembly (before first person, new ask, noticings) and must be refrozen; idle thought has no gold, so a win rate rests on I-5; writer may learn the judge's taste.
**Recommend:** keep, narrow. First run the parts that need no judge: remove-one-part ablation and selector, scored on repetition, uptake against a shuffled baseline (F-5585 method), budget, invented entities. Run the writer arms only if a selector gain appears. Runtime writing stays on hold (founder 11-14). Still needs the founder to confirm "stateless writer" and name the judge family (A).

### I-13. Inference tricks give a tiny model real task skill
Plan: tiny_bonsai_tricks_benchmark.
**Verdict: unproven; not yet validly tested.** The control-vector nulls ran on void banks (0g). Outside work leans against: steering did well on traits and poorly on knowledge-dependent targets ([Steering Latent Traits, Not Learned Facts](https://arxiv.org/html/2511.18284v1), opened); a different method (feature steering on Llama, not control vectors) cost accuracy ([capability trade-off](https://arxiv.org/html/2602.04903), opened). One 4B model.
**The "13/14 Defeater" claim and "can screen" reading are void** (b). Clean Defeater bank has no Bonsai score (A).
**Recommend:** park, do not close. When a model window is free, run Bonsai base and with the vector on the clean balanced Defeater bank and the live-form Critic cases. Decide after that.

### I-14. A control vector is a gentler way to carry mood
Same plan.
**Verdict: sound on the tense side** (less mood vocabulary, natural text, about half the strength); parity on calm (A). One model, one blind judge.
**Recommend:** move to the affect area as a note. Any live use needs a founder look under D-0434.

### I-15. A learned "held rate" can flag predictions too obvious to matter
Same plan, Phase 4, shadow.
**Verdict: sound idea, test wrong so far.** Live AUC 0.58 (0.46 to 0.71, 104 pairs) against 0.862 offline (A). "Held" is a model's verdict, and only judged rows are seen.
**Better test:** score also against outcomes code can check; write down now what AUC and what use would count; then read at about 200 pairs (J-5587).
**Recommend:** move to the prediction or instruments area; it is not a tiny-model question.

### I-16. Walking to bridge links gives better answers
Same plan, Phase 3.
**Verdict: unproven.** More reach, no better grade (F-7232; n=40, one small answerer, one grader).
**Recommend:** hand to the memory area with that note.

### I-17. Importance should follow consequences, not arousal
currency_reform_spec (card says completed; it is parked).
**Verdict: unproven.** Never built; recall has no use signal (A). The blocker is defining "consequence".
**Recommend:** hand to the memory area; fix the card state when cards are next edited.

### Record only
- **p0042_system_rewrite_draft_J-3488:** done. Removing planted words removed them (F-6622, A).
- **prompt_flow_map:** a 12-01 snapshot; do not read as current. Its idea (no unearned world knowledge reaches him) lives in factory_flow_plan. A hand map goes stale in days; if kept, each line of prompt text should carry its source (I).
- **prompt_manager_p0_provenance_coverage:** answered and built; needs a closing note.

## 3. Proposed shape of the area (recommendation, not done)

| Shared plan | From | What it is for |
|---|---|---|
| Seat evidence | du_prompt_model_benchmark, prompt_seat_routing, moe_seat_benchmark | Which seat for which prompt and machine |
| Judge readings as records | followline_structured_judge, record_built_prompts (shares the record with sleep_as_a_mode 3.8) | What a judge found, by whom, never asked twice |
| Prompt wording | prompt_manager, later idle_prompt_first_person; history: flow map, p0 coverage | Whose voice, which words, what changed |
| Judge entry check (section 1) | new short guideline, used by all judge plans | When a judge or bank can be believed |
| Unchanged | prompt_registry (tool), prompt_writer_llm (test arm using the seat harness) | |
| Shrink or split | tiny_bonsai (I-14 to affect, I-15 to prediction, I-16 to memory) | |

## 4. Knowable now (no model calls)

- Apply the entry check to every existing bank and mark void ones (old Critic bank, old P-0037 scores, J-5033 metaphor and set_down, Follow Line Phase 0).
- List prompts that fail live on parse, timeout or budget (includes the PROMPT OVER BUDGET lines, which are a founder design item with no owning plan).
- For each judge: what could show it wrong.
- Count engine and sampler settings per period.
- Pick the top five prompts.

## 5. Needs time, a window or the founder

| Item | What settles it |
|---|---|
| Noise floor for "behaviour holds" | A/A replay, Du down |
| Repetition and causal fall | Four-cell wording x sampler replay, then a chained run |
| Independent second judge | J-5033 rerun on balanced sets, scored on error overlap |
| Per-item judge accuracy | New balanced blind set, then I-6 test |
| Group transfer (I-2) | Two-group bank comparison |
| Surprisal prior | About 200 judged pairs (not before 12-28) |
| Clash extraction (J-6241) | 17 human Recall rows |
| Whether labels on prompt lines change behaviour | Same prompt, label present, absent, swapped (U; no outside work was searched) |
| Founder | Seat shadow switch; which five prompts; whether any founder-labelled slice is wanted; writer stateless and judge family; whether genuineness verdicts stay observer-only |

## 6. Links to other areas

- **Judge plans elsewhere** (second_voice_judge, judge_seat_reliability, T4, self-interrogation): use section 1. J-5033 alone will not unblock a question that fails I-5.
- **Stream of thought:** repetition and train length after 12-10.
- **Memory:** I-16, I-17.
- **Affect:** I-14.
- **Sleep:** one record format with I-6.
- **Instruments:** noise floor, A/A, and the constant-baseline rule apply to every gauge read.

## 7. Not checked

No model, test or benchmark was run. See "Checked" below.

## Checked (second pass, 2026-12-20)

**Verified:** 14 of 14 P-0037 fixtures carry `answer_stripped` and no `gold_class` in the prompt; clean Defeater bank is 24/24; Follow Line arithmetic (a) recomputed from both label files; J-5033 metaphor and set_down label files; seat verdict code; findings F-5117, F-5585, F-6622, F-6975, F-7054, F-7093, F-7102, F-7215, F-7216, F-7231, F-7232, F-7241, F-7246, F-7264, F-7298, F-7568 read in the ledger; D-0876, D-1000, D-1445, D-1502 are Travis's, D-1487 Claude's; J-5033, J-5326, J-5587, J-5854, J-6147, J-6241 open; ten J-6133 planted faults; J-6208 reports; J-5117_data holds no replay result; all 14 plans in the matrix for this area are covered. `master_by_psychology.md` adds two tests the files had missed: "readers of his sentences agree with blind labels" (language) and "his confidence in himself tracks what he actually did" (self).

**Changed:** (a) wording; (e) narrowed; added (g), (h) and entry-check items 8 to 11; I-1 citation; I-5 (genuine is not weak on every seat); I-8 thread/question claim and sampler replay note; I-9 what is logged; I-13 from "stop" to "park", because its null used void banks; an unsupported "outside work says" line removed.

**Idea-failed and retire check:** no idea is marked failed and no plan is proposed for retirement. The only stop-work line (I-13) was resting on a broken test and is now a park.

**Still unchecked:** anything needing a model (every rerun in section 5); J-6133 faults not read in full and not human-scored; T4 and F-6834 figures not re-run; audit claims marked A other than those listed; whether the deed-vote fix writes rows after a restart.
