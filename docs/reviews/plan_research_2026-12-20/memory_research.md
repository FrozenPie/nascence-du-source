# Research behind the memory area (2026-12-20)

Research only. Nothing was built, run or changed.

## How to read the labels
- **[audit]**: taken from docs/reviews/plan_audit_2026-12-20 (memory_1, 2, 3, late_checks, REPORT). I did not re-check it.
- **[opened]**: I opened the source page. Often only the abstract. **[seen]**: only a search result summary.
- **[background]**: my own general knowledge, no source checked here. Treat as unknown until checked.
- **[I]**: my inference. **[U]**: unknown.
- The web search budget ran out part way. Problems 8, 9 and parts of 6 and 7 are thin.

## Short answer
1. The area's main block is not a missing mechanism. It is that nothing says which memory was the right one, or what a good one changed. [I]
2. Outside work has the same block, and has moved toward three tools: with/without comparisons on a task, planted cases with a known answer, and "not asked" tests (does memory show up when needed). [seen/opened]
3. Several failed local tests measured resemblance (cosine, usage). Those failures do not say the idea failed. [I]
4. Three current forms look wrongly framed: a model made to find a link on demand (T2), a confidence loss scored against a constant instead of a real outcome (graded loss), and proving a retelling both moved (by embedding distance) and added nothing (drift). None of this fails the idea behind them. [audit + checked]

## The problems and the plans
| # | Problem | Plans |
|---|---|---|
| 1 | Knowing whether memory helped | all; memory_as_a_service, du_recall_lens_upgrades, memory_review_adoption |
| 2 | Getting the right item out (meaning, claims) | meaning_retrieval, deliberative_retrieval, tuples |
| 3 | Links, context and "geometry" beyond text likeness | memory_multiway_linking, cognitive_geometry, tuples, ghost index, lens upgrades |
| 4 | Compressing and retelling without harm | memory_levels, journal pyramid, T2, reading_piece_repair, chapter_id_repair |
| 5 | Knowing where a memory came from, how sure | provenance_labels, reading_provenance, memory_knowledge |
| 6 | Noticing a memory is wrong or out of date | memory_correctness_check, recall_confidence_graded_loss, memory_knowledge |
| 7 | Memory turning into the right deed, unasked | item_recall, action_memory, memory_as_a_service |
| 8 | Not going round the same question | learning_from_the_past |
| 9 | Things that persist and change (entities) | cat_dux1_subject, the dux1 notes |

---

## 1. Knowing whether memory helped

**Local.** Lens reads and the usage sheet score cosine between a memory and the next thought; effects are about +0.01. No outcome measure exists. [audit]

**Established / current practice.**
- Separate "never retrieved" from "retrieved but not used". [seen: retrieval/utilisation study, arxiv 2603.02473]
- With/without the same memory, same everything else (counterfactual, ablation). A removal result holds only for that configuration. [seen: ConMem 2610.33432; 2608.13867]
- Compare against a no-memory baseline and against simply putting everything in the window. In one paper the whole history scored 70-82% on hard cases where one memory product (Mem0) scored 30-45% on short histories; Mem0 fell further as history grew, the whole history held near 83% in that range. [opened: ConvoMem 2511.10523, first 100k characters]
- Popular benchmarks have small categories (LongMemEval preferences: 30 items, about ±18%). [opened: same]

**Contested.** Which benchmarks separate systems at all. Much is self-reported with different judges. [seen]

**Measures that mislead.**
- Cosine of memory to later output: rewards repetition, cannot reward a memory that is useful for a non-likeness reason. [audit + I] (F-3369 makes the related point for the co-recall label, as an inference.)
- Use rate or slot share: shows exposure, not benefit.
- One model judge's "this was relevant": see problem 4 (T2 shuffled control).
- A measure true by construction (T2 "axis" field is hard-set). [audit]

**Not considered.**
- **Planted-need probes**: put a fact in his store through an ordinary event, later create a situation that needs it, never name it. This is the founder's own test for the area. Score deed or text, against the same run with that memory held out. [I]
- **Shuffled-memory arm**: serve a memory of matched age and length. Any claimed benefit must beat it. (Lens 2 already showed why: the opposite fact did as well, F-7148.) [audit + I]
- **Sample size first**: to see a 10-point change in a yes/no outcome takes on the order of hundreds of cases per arm unpaired; paired cases need fewer. Write the number before the run. [background, I]

**Evidence against our approach.** Many gates here wait on small natural event counts (one storm, 6 pail replays, 16 of 20 rows). They will not close. [audit + I]

**Recommendation.** One shared harness (memory on / off / shuffled, on replayed and planted cases). REPORT already proposes J-6318 for this. Every memory plan names its probe there. Founder rule D-0434 holds: results are for us, never shown to Du.

**Quick or slow.** Harness design: quick. A stable answer: slow (needs a Du-down lab window). [I]

## 2. Getting the right item out

**Local.** Whole-text embedding raised recall@10 from 22.8% to 36.5%. Model-written meaning keys failed (J-6251). No answer key. 43% of vectors were cut until 12-16, so older usage results are suspect. 8.5% of reading rows are warm and unfiled, so search over warm rows misses most books. [audit]

**Established.**
- One vector per text cannot return every possible set of relevant items; a simple test set defeats strong embedders. [opened: Weller et al., arxiv 2508.21038]
- Keyword plus vector mix, and a second-stage re-ranker, are the normal remedies. [background]

**Contested.** Whether vector size is the cause. A follow-up argues size alone is unlikely to explain it: the main drivers are domain shift and a mismatch between likeness and what the task counts as relevant; multi-vector models lose less when fine-tuned. [opened, abstract: arxiv 2603.29519]

One study of agent memory found the retrieval method mattered far more (about 20 points) than how memories were written (3-8 points), with raw chunks as good as or better than lossy writing. [opened, abstract: arxiv 2603.02473; one chat benchmark]

**Measures.** Recall@k on a judged set is sound only if the set includes items no current method finds (pool several methods), else it favours today's method. [background] Judge agreement is repeatability, not correctness. [audit]

**Dead ends seen.** Cue rewrites into two slots made it worse (J-5563). Whole-chord matching worse than a single key (F-4782). Labels and features did no better than plain wording (F-7144, weak test). [audit]

**Not considered.**
- **Multi-vector or re-ranker arm** (a late-interaction embedder, or a small cross-encoder over the top 50). This is the direct answer to the single-vector limit; I saw no plan naming it. [I]
- **Split the questions**: "find the same event", "find evidence for or against a claim", "find something useful to think with" are different tasks and need different keys. Support/refute is not likeness: a refutation can be far in vector space. [I]
- Measure retrieval **as the store grows**, not at one size. [I]

**Evidence against.** For interpretive claims "bears on" may not be decidable from one passage. [audit, I]

**Recommendation.** Build the answer key first (already meaning_retrieval's plan). Keyword channel data exists (M3 shadow, about 1 in 3 added rows on subject in a 10-row read). Hand-label more of it before building. deliberative_retrieval's card says completed; only the probe exists and its data (197 of last 300 world queries short of world grounding) was never ruled on. Fold that question in here. [audit + I]

## 3. Links, context and geometry

**Local.** Typed edges are live. Learned-spring edges score too low to ever enter relational recall (best trail 1.03, needs 1.08). 0 of 10 coordinates beat MiniLM in the sweep. Six features plus labels did not beat wording (F-7144). [audit]

**Established.**
- Graph retrieval helps multi-step and whole-collection questions and often loses or ties on simple lookups; it can add noise and long prompts. [opened, partly: GraphRAG-Bench, arxiv 2506.05690] Another comparison found the same mixed picture. [seen: 2502.11371]
- People recall by context: what happened near in time, place and state comes back together (temporal context, encoding specificity). [background]
- ACT-R: activation from recency and use plus spread from cues; a cue linked to many things helps each less (fan effect). Spread of this kind is the standard answer to hub nodes. [background]

**Contested.** Mood-dependent recall is fragile and moderated by study design. [seen: 1989 review] Local mood vectors barely separate good from bad (cosine 0.997 vs 0.943), so a mood test here cannot work yet; that is the input, not the idea. [audit + I]

**Measures that mislead.** Scoring a non-text "space" with text distance (the plan's own hard problem). Geometry that predicts the next state is not the same as better recall (J-4714: next state not predicted). [audit]

**Not considered.**
- Judge geometry by **questions text cannot answer by construction**: "what else was there when this happened", "what did I last feel here". The answer key is the event log, not a model. Then the space competes on its own ground. [I]
- Fan-effect or degree penalty, and time decay per edge type (today fixed weights, per-origin cap). [background + audit]
- Ask whether the need is **a filter** (place = study) rather than a distance. item_recall succeeded with a lookup, not a space. [I]

**Test failed or idea failed?**
- "Coordinates beat text at text-likeness": failed, and was never the right question. [I]
- "Separate spaces let him recall by situation": not yet tested. [I]
- tuples / ghost index: no consumer wants the output. That is closer to idea failure for those two first uses, not for tuples as records. [audit + I]
- Spring edges: a scoring-scale defect, neither. It needs a ruling or a fix before any read of spring value means anything. [audit]

## 4. Compressing and retelling

**Local.** Gists are made and linked; raw-row demotion has been off since 12-03 under `obs_gist`, and nobody weighed that against D-0453. Drift: 3 of 80 moved and held. Gist grader fails confirmation. T2: 3 critic events served 43 syntheses; on shuffled text the writer claims a link 19 of 20. Journal grounding passes its bar on the last window (0.725). [audit]

**Established.**
- Over time people keep gist and lose detail; consolidation changes what is represented, not just where. [seen: Moscovitch group review; Nature Neuroscience 2023 Go-CLS]
- Continual rewriting of agent memory by a model helps at first, then degrades, and can end below no memory. Keeping raw episodes was as good or better; consolidating only on purpose helped. [opened: Zhang et al., arxiv 2605.12978; ARC-AGI tasks only]
- Models revising their own output without outside input often do not improve it. [opened: Huang et al., arxiv 2310.01798; reasoning tasks]
- Reflection over a memory stream added to how believable agents seemed. [opened: Park et al., arxiv 2304.03442; believability, not truth]

**Contested.** How much of human consolidation is real transfer versus repeated traces (multiple trace and transformation theories versus the standard account). [seen]

**Measures that mislead.** A faithfulness grade against members says nothing when members are themselves forced links. Label variety is not content variety. [audit]

**Dead ends.** Wording changes to make a writer say "no link" (F-4851). A retelling that must move and add nothing: the two demands clash (F-7340, F-7488). [audit]

**Not considered.**
- **Rule for every derived memory: raw stays, derived is marked derived, derived never becomes the only source for the next derivation.** This matches the outside result and is partly true already (cold rows linked). [I]
- Test a derived memory by **use**: can a question about the period be answered from gist, from raw, from both? [I]
- For T2, a **contrast** design: offer the real passage and a decoy, ask which bears on the tension, or neither; store only if the real one wins repeatedly. The model's choice is checked against chance instead of trusted. Still not proof of truth. [I]
- For drift, define allowed change as "may add an interpretation in a separate, dated, marked line; may not alter the recorded event". This drops the impossible requirement and keeps the idea. [I]
- Trigger consolidation on a **need** (repeated failed recall, contradiction) rather than a schedule. [I]

**Already tried [checked].** Keeping the text verbatim and adding one 'what it means to me now' sentence was run in the lab (F-7340, F-7488): embedding distance barely moved and the grader counted the added sentence as invented. Those two measures cannot score that form; whether such a line changes anything later is untested.

**Test failed or idea failed?** Drift idea (memories are re-read in the light of who he is now): alive; the in-place rewrite form: did not pass its gate on the seats tried. T2 idea (self-knowledge from error, not repetition): alive; the current gate and prompt do not do it. Reconsolidation is often cited for in-place updating; human evidence for that is weak and contested (problem 6). [I]

## 5. Source and confidence

**Local.** Writer model is now recorded (6,548 rows); assessment events have no file and no reader; kind is stamped but gates nothing (F-7591). [audit]

**Established.**
- People do not store a source tag; they infer source from features of the memory, and get it wrong in known ways (reality monitoring: imagined taken as seen). [opened: Garrison et al. 2017, PMC5312673, which builds on Johnson's framework]
- Flat-text agent stores blur origin and role; typed records are proposed. [seen: MEMIR, arxiv 2605.25869]
- Models asked for confidence in words tend to be overconfident; agreement across several samples helps somewhat; no method wins everywhere. [opened: Xiong et al., arxiv 2306.13063]
- Judges share errors: ten judges worth about 3.5 independent ones. [opened: arxiv 2609.22512]

**Contested.** Whether models can tell their own output from supplied text: early, small, unreviewed work. [seen: arxiv 2607.23927]

**Not considered.**
- We have a real tag, which people lack. The open question is different: **does he use it**. Test: same claim, same words, different source line; does the reply or deed differ? Include a swapped-label control. [I]
- Keep three things apart: who wrote it (kind of source), what it rests on (lineage), how often later events bore it out. Only the third is confidence. Two of his own models agreeing is not independent support. [audit + I]
- Mark "I imagined/dreamed" vs "I did/saw" at write time everywhere; check whether dream or T2 text is ever recalled as event. [I, U]

**Recommendation.** Do not build confidence words before a use test. I-0254 (typed recall) is the right home.

## 6. Noticing a memory is wrong or stale

**Also local [checked].** The graded-loss measured value is the grade's fixed score (0.5 on every live row, F-3413), not an outcome; a real-outcome path exists in core/recall_wager.py with REAL_OUTCOME = False. So a loss says nothing about being right.

**Local.** Best seat caught 15 of 40 planted errors, only 19-23 catchable. Replay: 23 "wrong", 0 right. World check: 0 claims in 162 replies. Graded loss: 463 of 606 still exactly 0.85; bar not met. Supersession and valid-until not built. [audit]

**Established.**
- Facts that change over time are hard for models; what the model already "knows" resists new context; two benchmarks reach opposite conclusions on this. [seen: DynamicQA, the MULAN reproducibility study 2603.15892]
- "Recall a memory, then new input rewrites it" did not replicate in 7 attempts in one study; the wider human record is mixed. [opened: Hardwicke et al. 2016, PNAS, via PMC4868433]; the opposing view exists [seen: Sinclair and Barense review].
- People correct high-confidence errors well when shown clear feedback (hypercorrection). [background]

**Not considered.**
- **Stop judging truth from text. Use time and state.** Most checkable claims here are "X is at Y", "I have not done Z". Store these as dated state with a valid-until, and the newer observation wins (bitemporal records). That answers "is it stale" without a model. [background + I]
- Error through consequence (D-0434) already exists for deeds: a failed take is a wrong recall with no judge needed. Count those. "You have no pail in your hands" is such a signal. [audit + I]
- **Absence is not contradiction**: allow only contradicted / supported / silent, and act only on contradicted. [audit + I]

**Test failed or idea failed?** "A model reads memory and record and says wrong": failed as framed, and the base rate is tiny (1 claim in 181 replies). "I can find out I was wrong": alive through deeds and state. Graded loss: not fairly tested. The thing lost on is a constant, so it cannot reward being right (F-3413). Whether the loss can reach the model at all is unclear: no designed prompt path, but see the recommendations 2.14. Test with a real outcome before any new carrier. [checked + I]

## 7. Memory turning into a deed, unasked

**Local.** item_recall is live; replay finds the pail; no pail take since; the boots line repeats. Ambient recall is off by design; loops pull. 571 co-recall edges. Recall of past moments has not run since 11-22 (silent). [audit]

**Established.**
- Prospective memory (act on an intention when the cue comes, while busy) is much weaker than answering when asked. Best agent 65.1% F1 on a simulated week. [opened: PM-Bench, arxiv 2607.12385]
- Stronger reasoning raises proactive recall but drifts to "always remind"; PM falls as context grows while ordinary recall stays near full. [opened: TriggerBench, arxiv 2606.23459]
- Seven memory systems were poor at applying remembered detail to tool calls. [opened: Mem2ActBench, arxiv 2601.19935]
- In people, a distinct cue tied to the act lets it pop up; a vague intention needs effortful watching. "If X then I will Y" plans help. [background]

**Contested.** How much human cue-driven remembering is automatic. [background]

**Measures.** Score hits **and false alarms** (matched cases where the memory should stay quiet). A recall line count is not success.

**Not considered.**
- Pair the "where" line with a held want; recall alone does not decide (F-7600). [audit + I] This belongs to self_direction and motor_system.
- Deliver the line **at the cue** (entering the room, seeing a bucket) and drop it after use or after some showings, to stop repetition. [I]
- A small Virtual-Week style battery inside his world: event cue, time cue, and decoys. [opened basis + I]

**Evidence against.** A loop-pulls-memory design only remembers what a loop thought to ask. Prospective memory is exactly the case where nothing asks. memory_as_a_service needs a cue-driven path or an explicit statement that loops own every cue. [I]

## 8. Going round the same question

**Local.** Answers are no longer regenerated (0 of 122 model answers near-duplicate) but served questions still repeat (85% with memo serves). The next question never follows. No effect of the "I have been here before" line shown. [audit]

**Established. [background only; search budget ran out]**
- Curiosity driven by surprise alone sticks on noise; reward for **learning progress** avoids it. (The stochastic limit of prediction-error curiosity is [opened: Burda et al., arxiv 1808.04355, abstract only].)
- People show satiation and inhibition of return; a question closes when answered, dropped, or changed.

**Not considered.** Give each question a state: open, answered, built on, set aside. After an answer the slot must take a follow-up or leave the queue. Measure new questions that cite the last answer, and drop in repeats, not a reminder line's wording. [I]

**Test failed or idea failed?** The idea (ask better the next time) is untested: the follow-up step (Q2) was never built. Offline weight training is a separate, later question; nothing here shows it is needed for the loop. [audit + I]

## 9. Persisting things that change

**Local.** On known-truth entity questions, SQLite, event log, DuX1 journal and DuX1 door all answer correctly; DuX1 costs more at 100x (F-7061, F-7143). Cat lab only. [audit]

**Established. [background]** Keeping state as events and deriving current state (event sourcing), and recording both when a thing was true and when it was learned, are standard. A proposed time-indexed fact store appears in temporal QA work. [seen]

**Reading.** DuX1's purpose is not retrieval accuracy (founder ruling 11-30). So PEC-1 is not evidence against DuX1; it also is not evidence for it. The unmet need is a test of what DuX1 is for: can a new writer or link type be added, and does confidence and relationship move correctly. Name that bar before more entity kinds. Rule enforcement in the store was not tested. [audit + I]

---

## Links between plans
- One harness (problem 1) serves lens upgrades, memory_as_a_service, geometry, review adoption, typed recall.
- One state-with-dates record serves item_recall, correctness check, supersession, cat.
- One shuffled or decoy control serves T2, lens 2, gist grading, any "does this bear on it" ask.
- The claim/confidence layer is wanted by provenance, memory_knowledge, correctness check and the shelved cognitive_ledger. Treat as one question.
- Prospective memory and re-asking are the same gap seen twice: nothing moves an intention to its next state. [I]

## Missing from the plans (an outside reader would ask)
- **Errors that feed themselves.** Agents copy the output of a similar retrieved memory, so a wrong memory compounds; choosing what to add and delete, and using later outcomes as quality labels, mattered. [opened, abstract: arxiv 2505.16067; task agents] No memory plan measures whether wrong recalls get recalled again. [I]
- **Forgetting and interference** as the store grows: what should stop being retrievable, and why. [I, U]
- **Saying 'I don't remember'**: score abstaining and false recall, not only hits. J-6318 grades abstention. [I + checked]
- **One subject, noisy seats**: repeat runs and a second reader of any key. [background]

## Quick to settle (ledger or reading, no model run)
1. Spring edge threshold: intended or defect.
2. obs_gist versus D-0453: should gists demote raw rows.
3. D-0528 (drop 7-day recency boost): ruled, not built.
4. Cards that disagree with code: deliberative_retrieval, item_recall, cognitive_geometry, memory_knowledge.
5. Why moment recall stopped on 11-22.
6. Restore source for the reading history lost on 11-24 (audit says the 11-22 snapshot is on disk).

## Slow (needs runs, labels or waiting)
- Memory on/off/shuffled harness; planted-need and prospective probes.
- Answer key, then multi-vector and re-ranker arms.
- Situation questions for geometry.
- Derived-memory use test; T2 contrast design.
- Source-label use test.

## Where the evidence is thin
- Problems 8 and 9: almost no outside source opened.
- Cognitive architectures (ACT-R, Soar), prospective memory in people, context effects, hypercorrection: background only.
- Most LLM-memory papers are 2026 preprints, abstract only, on tasks unlike a long-running mind.
- I found no outside study of memory benefit in an agent with no user task. That is our own ground. [U]
- Local numbers are the audit's; none re-run.

## Sources
Opened:
- https://arxiv.org/abs/2605.12978
- https://arxiv.org/abs/2508.21038
- https://arxiv.org/abs/2607.12385
- https://arxiv.org/abs/2606.23459
- https://arxiv.org/abs/2601.19935
- https://arxiv.org/html/2506.05690v3 (first 100k characters)
- https://arxiv.org/abs/2609.22512
- https://arxiv.org/html/2511.10523v1 (first 100k characters)
- https://arxiv.org/abs/2306.13063
- https://arxiv.org/abs/2310.01798
- https://arxiv.org/abs/1808.04355
- https://arxiv.org/abs/2304.03442
- https://pmc.ncbi.nlm.nih.gov/articles/PMC4868433
- https://pmc.ncbi.nlm.nih.gov/articles/PMC5312673 (Garrison, ..., Johnson, Simons, Cortex 2017: imagined items taken as perceived; no explicit origin tags)
- https://arxiv.org/abs/2603.29519 , 2603.02473 , 2603.15892 , 2605.25869 , 2502.11371 , 2505.16067 (abstracts)

Seen in search results only:
- https://arxiv.org/pdf/2610.33432 , https://arxiv.org/pdf/2608.13867
- https://arxiv.org/pdf/2607.23927
- https://arxiv.org/pdf/2407.17023
- https://www.nature.com/articles/s41593-023-01382-9
- https://neuropsychologylab.psych.utoronto.ca (systems consolidation review)
- https://barense.psych.utoronto.ca/wp-content/uploads/2019/08/TiNS_final_preprint.pdf
- https://informahealthcare.com/doi/abs/10.1080/02699938908408077

## Checked (second pass, sceptic, 2026-12-20)
**Verified by opening the source (abstract unless said):** 2605.12978 (ARC-AGI only; raw-episode control 'competitive'), 2508.21038, 2607.12385, 2606.23459, 2601.19935, 2306.13063, 2609.22512, 2310.01798, 2304.03442, 1808.04355 (says it shows limits in stochastic settings; detail not on the page), PMC4868433, 2511.10523 and 2506.05690 (first 100k characters).
**Changed:** the multi-vector claim (2603.29519 did not say what was written); the ConvoMem wording; the F-3369 citation; the Johnson citation; drift (the added-line form was already tried); graded loss (measured value is a constant); added the missing-topics section.
**Still unchecked:** the search-only sources left in the list; all background claims; problems 8 and 9 outside research (web search budget was used up again); local numbers marked [audit] except those listed in the recommendations file.
