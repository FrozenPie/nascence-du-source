# Identity and self: the research behind the area (2026-12-20)

Research only. Nothing built, run or changed. Project facts come from `docs/reviews/plan_audit_2026-12-20/identity_and_self_1.md` and `_2.md`. A second pass checked the ones that carry weight; see "Checked" at the end.

**Labels.** *Verified* = I opened the source. *Inferred* = my reasoning. *Unknown* = not found or not checked. Sources: **[O]** opened (usually only the abstract or one page), **[S]** seen in search results only, **[M]** from my own training memory, not checked.

**Limit.** The shared web search budget ran out partway. Stakes and friction, expressive writing, redemption and agency over therapy, and shadow or unresolved-tension work are thin for that reason as well as any other.

## 0. The main point

The plans mix two different ideas (inferred):

1. **A self that describes.** What he says he is follows what he has done. This is the founder's test in `master_by_idea.md`.
2. **A self that causes.** A new self-description or a reflection changes what he does next (T4 solidify, self_interrogation, second voice).

They need different tests. Idea 1 can be checked against records with no judge of inner quality. Idea 2 needs the text to reach a prompt, and the audit says the T4 facet almost never does. No plan I read in the audit scores idea 1 (inferred from the audit; I did not search every plan).

## 1. Problem list

| # | Problem | Plans |
|---|---|---|
| P1 | Do self-claims match the record? | identity_estate, friction, axiom_draft_v3 |
| P2 | Telling genuine from performed | self_interrogation, t4_watershed, second_voice_judge, narrative_quality |
| P3 | Does reflection change later conduct? | self_interrogation, second_voice_paths |
| P4 | How a self should change over time | t4_watershed, t4 redesign and spec, axiom_draft_v3, identity_research |
| P5 | Can another voice move him? | second_voice_judge, second_voice_paths |
| P6 | Knowing his own voice | mineness_self_voice_centroid |
| P7 | Difficulty, stakes and unresolved tensions | friction, shadow_confrontation |
| P8 | Scoring the shape of a life story | narrative_quality |

## P1. Self-claims against the record

**Established.**
- In people, self-reports and close others' reports each predict behaviour, and each adds something the other misses. Which wins depends on the trait: self for hidden states, others for visible or value-laden ones. [S] Vazire 2010 (SOKA), Vazire and Mehl 2008 daily-act study. [O] An 18-year study of 186 people rated at age 12 and 17 found parents' and friends' ratings added power beyond self-ratings for later outcomes and personality, mainly on three of five traits. It did not measure counted acts. https://pmc.ncbi.nlm.nih.gov/articles/PMC7379997
- People give confident reasons for choices they did not make (choice blindness). A false reminder of what you chose can shift how you later remember the options. [O] https://en.wikipedia.org/wiki/Introspection_illusion
- Language models: one study found models predict their own behaviour better than a second model trained on it, after fine-tuning, on simple tasks only [O] https://arxiv.org/abs/2410.13787. Another, on 21 open models and grammar or word knowledge, found no privileged self-access [O] https://arxiv.org/abs/2503.07513.

**Contested.** Whether models have any introspective access. It should not be assumed for small local models (inferred).

**How others test it.** Compare the claim with unobtrusively counted acts. Compare self-prediction with an outside predictor given the same record.

**Misleading measures.** Agreement between a claim and the deeds it was written from. That is copying, and it will look perfect (inferred). Counting how many self-statements exist. The audit's hand read says about two thirds of the 217 "stands" are one-off acts or scene remarks.

**Options not yet considered (inferred).**
- **Forward scoring.** Freeze a dated self-claim with a plain deed rule ("tend the fire": count of fire acts in the next N live hours). Score only later acts. Compare with the base rate and with a claim swapped in from another period.
- **Outside predictor.** A different model sees only the deed log and predicts the same acts. If it beats his claim every time, the claim carries no self-knowledge.
- **Recurrence rule for a stand.** Call something a stand only after it shows on several separate occasions. The one-off ones are intentions.

**Against our approach.** A self-description injected into prompts can cause the behaviour that later "confirms" it. Any match score needs claims that were withheld from prompts as a control (inferred).

**Unknown.** Whether enough of his claims can be turned into countable deed rules. A hand sort of a sample would answer this quickly.

## P2. Genuine or performed

**Established.**
- Model explanations can be fluent and still omit what really drove the answer. [O] https://arxiv.org/abs/2305.04388
- Judge models prefer their own text, and better self-recognition goes with stronger preference. [O] https://arxiv.org/abs/2404.13076
- Models tend toward agreeing answers (sycophancy). [O] https://arxiv.org/abs/2310.13548
- Order and position bias in judges is measurable. [S] https://arxiv.org/html/2406.07791v9
- Very small models are risky judges. [S] https://arxiv.org/pdf/2509.13332

**Contested.** Whether tests of explanation "faithfulness" measure anything beyond self-consistency. [S] https://arxiv.org/html/2311.07466v4

**Project evidence that fits (from the audit).** Grader pegged at 1,484 true against 6 false. The T4 judge does about as well on unrelated days as on real ones. A judge-shaped second voice says "yes" 0 of 40 both ways. An "is this even about that?" step gave 46 of 60 real pairs against 3 of 60 shuffled (F-7568; one model family, easy negatives).

**Misleading measures.** Raw agreement and pass rate without a mismatched control. Agreement between two seats of the same model (the audit notes this is self-agreement). Note: one preprint I found on judge agreement (arXiv 2606.19544) is **withdrawn**; do not cite it.

**Verdict (inferred, changed on check).** The vague yes/no question is pegged. A narrower form ("does it find fault?" plus the live grader) passes its hand-written controls on one judge family and fails on another (F-7264, D-1557), so judging is not shown to be impossible. Admitting only supported self-change has not failed either. Prefer questions that can be looked up:
- Is it about this thought or window? (shuffled control)
- Does it name something in the record that can be looked up?
- Did the named change show in later acts?

**Options not yet considered.** Planted-error sets: known hollow, known grounded and shuffled items, and report the gap between them, never the pass rate alone. Pick-the-true-one (forced choice between the real window and a decoy) in place of yes or no. F-7568 tried a pick form on falcon only; I did not read its result.

## P3. Does reflection change conduct?

**Established.**
- Self-reflection and insight are separate; time spent reflecting does not guarantee insight. [S] Grant, Franklin and Langford 2002: https://researchers.mq.edu.au/en/publications/the-self-reflection-and-insight-scale-a-new-measure-of-private-se/
- Repetitive self-focus splits into a brooding form, linked to worse outcomes, and a more neutral reflective form. Therapy moves people from abstract "why" to concrete "how". [O] https://en.wikipedia.org/wiki/Rumination_(psychology)
- Asking people to analyse their reasons weakened the link between attitude and later behaviour in some studies. [O] Wilson's work as summarised at https://en.wikipedia.org/wiki/Introspection_illusion
- Models mostly cannot fix reasoning errors by re-reading their own answers without outside feedback; some studies show they get worse. Style fixes are more promising. [O] https://arxiv.org/abs/2310.01798
- Agent work where reflection helps: Reflexion reflects on a **task result signal** and keeps the note for the next try [S] https://arxiv.org/abs/2303.11366. Generative Agents report that reflection contributed to human-rated believability [O, abstract only] https://arxiv.org/abs/2304.03442. Believability is not self-knowledge.

**Contested.** Some prompting methods claim self-correction works [S] https://arxiv.org/pdf/2405.14092.

**Against our approach (strong).** self_interrogation asks why a thought occurred. That is the kind of question the introspection work says is answered from plausible theory rather than access. The "1 of 9, then 0 of 48" figures are baselines where the reflection was not handed on. It was delivered live to the Executive from 10-28 to 11-02 (D-0495, D-0613) and 0 of 108 rows reached the engaged bar, 53 of them seeded (F-4937; one judge family, old comfort-framed wording).

**Options not yet considered (inferred).**
- Ask "what will I do, and when" or "what happened last time" instead of "why".
- Reflect only after a world result (Reflexion's shape; also consistent with learning through consequence).
- The test: same moment with and without the reflection in the next prompt, plus a placebo reflection from another time. Count deeds, not wording.

**Unknown.** Whether this has been tested on agents with no task reward. I found nothing.

## P4. How a self should change

**Established or well supported.**
- Trait change is thought to build from repeated short episodes, by two routes: reflective (explicit self-concept) and associative learning (habit). [S] TESSERA: https://experts.illinois.edu/en/publications/processes-of-personality-development-in-adulthood-the-tessera-fra/
- Acting first can change the self-view, more so when the act is chosen and public. Effect sizes look modest and the self-perception account is one of several. [S] https://psych.wisc.edu/Brauer/BrauerLab/wp-content/uploads/2014/04/Isenberg-and-Brauer-2022-Commitment-consistency.pdf
- People hold a stable store of self-knowledge and a smaller "working self" that changes with the situation. [S] Markus and Kunda line of work.
- Model personas drift in long sessions; bigger models drifted more, and assigning a persona may not help [O] https://arxiv.org/abs/2412.00804. A 2026 preprint finds drift starts early, compaction does not reset it, and re-anchoring helps but placebo controls suggest a general register reset [O] https://arxiv.org/abs/2605.24279.

**Contested.** Whether stability comes from stored text or mostly from the model's weights. For us, a model swap is an identity change (inferred).

**How others test it.** Fixed probe questions on a copy of the state; re-anchor against placebo anchor; long self-chats.

**Misleading measures.** Count of revisions or "solidifies" (audit: of 5, only 1 had two judges). Self-report probes alone. Word change between old and new self.

**Project points this bears on.**
- A line unchanged since 08-20 is in almost every reflection prompt as "lately". That is the opposite of a working self (inferred). An offline ablation (with, without, swapped) would show what it does.
- Solidify asks whether thoughts took up a self that prompts rarely show. That cannot measure uptake (agrees with the audit). Two honest forms: (a) descriptive: admit a new self only if **already-past deeds** support it better than the old one; (b) causal: show it to him in some periods and not others, then compare deeds.
- No counterpart found in the literature for a fixed two-hour rewrite cycle. Human change is slow and event-driven.

**Cognitive architectures.** Soar and the Common Model have episodic memory and self-monitoring hooks [S] https://arxiv.org/pdf/2205.03854. I found no benchmark for whether an agent's self-model changes with experience. **Thin.**

## P5. A second voice

**Established.**
- Debate can lower accuracy; agents switch from right to wrong to agree. [O] https://arxiv.org/abs/2509.05396
- Sycophancy collapses debates early. [S] https://arxiv.org/pdf/2509.23055
- A weak agent can drag a strong one down. [S] https://arxiv.org/html/2509.05396v2

**Contested.** Whether different model families help; some report gains, others none. [S] https://arxiv.org/pdf/2604.26561

**Against our approach.** This matches the project finding that Qwen absorbs an unrelated voice as readily as a relevant one. Disagreement alone is not expected to make him ponder.

**Measure that works (inferred).** Change after a relevant objection minus change after an unrelated one of the same length and tone. **Measure that misleads:** "he responded to it".

**Options.** The second voice brings a **fact from his own record** he did not have in view, not an opinion. Or it asks a question and takes no side. Treat it as a second looker at percepts (path B), scored on things noticed that the first pass missed, checked against the percept data rather than by a model.

**Verdict (inferred).** "Another model's opinion moves him usefully" is weak in the literature. "Another reader of the same data notices something" is a different idea and untested here.

## P6. His own voice

**Established.**
- Telling two text sets apart is not the same as recognising one's own style, so controls are needed (they control length and predictability; topic confounds are my point, not theirs). With controls, a chat model (Llama3-8b-Instruct) could often recognise its own writing and the base model could not, which counts in favour of the idea. [O] Ackerman and Panickssery: https://arxiv.org/html/2410.02064v3
- Style embeddings often encode topic. [S] https://arxiv.org/html/2510.13302v3
- Frontier models notice inserted "own" turns only some of the time (9 to 35 percent in one setting, no false alarms). [O] https://arxiv.org/abs/2606.12747

**Implication (inferred).** The replay score of 0.87 is promising but needs: topic-matched negatives; the same seed written by another model; and the same model writing without his memory. The last one separates "his voice" from "his generator's voice". A separate numeric score is more plausible here than asking the model.

**Blocker (audit).** The planned read compares against a row type that stopped on 11-22. The test is broken, not the idea. It needs a new comparison group, fixed before looking.

**Unknown.** What would use the score. Without a use, a passing number changes nothing.

## P7. Difficulty, stakes and unresolved tensions

**What I have.** Chosen, public acts commit more [S, P4 source]. Dwelling without progress is harmful brooding [O, rumination page]. Productive difficulty helps learning; dissonance drives self-justification [M]. "Shadow integration" is a Jungian idea with little experimental support [M].

**Against our approach (inferred).**
- Sitting with a hard thing can become rumination. Count repeats with no new content, not time sat.
- Under dissonance people often protect the self instead of revising it [M]. A contradiction event may harden a claim.
- Stakes that wait for a claim he has never made may never fire. That is a supply problem, separate from whether stakes work.

**Measuring "resolved" without a judge (inferred).** Does the theme come back less? Hold out a random set of tensions from any resolve step and compare recurrence. Without that, ordinary fading looks like resolution. The current re-encounter resolver (similarity only) cannot be told apart from fading.

**Unknown.** How agents have tested friction or stakes on a self-model. I could not search it. **Thinnest area with P8.**

## P8. Life-story shape

**Established.** Agency, communion, redemption and contamination are standard human coding themes, and some track mental health over years [S] https://journals.sagepub.com/doi/10.1177/0963721413475622

**Unknown.** How well language models agree with human coders. Studies exist [S] (for example https://mental.jmir.org/2026/1/e90155/PDF) but I saw no agreement figures. The evidence is about people with one continuous life and interviews, not short metaphor-heavy machine thoughts (inferred).

**Project.** Coder agreement fails and nothing reads the output. The blocker is measurement and supply. Whether the idea is wanted depends on naming a reader.

**Options.** A small frozen hand-coded set before any coder is trusted. Cheap record-based stand-ins, for example the share of episodes where his own act changed the outcome (an agency measure with no model).

## 2. What this says about retiring ideas

| Idea | State (inferred) |
|---|---|
| Self follows deeds | Untested. Cheapest to test. |
| One yes/no judge of genuineness | Vague form pegged; narrower form passes on one family. Not retired. |
| Evidence-gated self-change | Not failed. Its evidence source and test are wrong. |
| Reflection on "why" changes conduct | Weak support in both literature and project data. |
| Reflection on results changes conduct | Supported for task agents; untested here. |
| Another model's opinion moves him | Weak. |
| A second reader notices more | Untested. |
| Own-voice score | Open; controls missing. |
| Stakes and friction | Unknown; never really triggered. |
| Narrative shape coding | Instrument failed; idea untested. |

## 3. Questions for future sessions

**Can be answered soon, from stored data, no new model calls (inferred):**
1. What share of held stands can be written as a countable deed rule?
2. For those, do later deeds match above base rate and above a swapped claim?
3. How often do resolved and unresolved themes recur?
4. How many stands appear on more than one separate occasion?

**Need offline model runs:**
5. The about-the-window step on a second model family, for T4 and the second voice.
6. Ablation of the frozen "lately" line.
7. Relevant against unrelated objection, if the second voice is kept.
8. Topic-matched and other-generator negatives for the voice score.

**Take time:**
9. Shown-against-withheld periods for a new self-facet.
10. Whether any stake ever attaches to a claim he made himself.

**Shared across areas:** mismatched controls (every judge plan); world results as the feedback source (goals, school); recurrence as a judge-free resolution measure (dream, affect).

## 4. Missing from the first pass

- Conway's self-memory system: a self answers to correspondence (matching what happened) and coherence (hanging together). The founder's test covers the first only. [S] Conway, Singer and Tagini 2004; no paper opened.
- Self-concept clarity: consistency and stability of self-descriptions as its own measure. [M]
- "Better over time" needs a trend: enough claims, one fixed rule set and the base rate per period. With very few countable claims a trend will not show (inferred).

## Checked (second pass, 2026-12-20)

**Opened and found to say what is claimed:** arXiv 2410.13787, 2503.07513, 2305.04388, 2404.13076, 2310.13548, 2310.01798, 2303.11366, 2304.03442 (abstract), 2410.02064, 2412.00804, 2605.24279, 2606.12747, 2509.05396 (abstracts or summaries, not full papers); 2606.19544 is withdrawn; PMC7379997 (narrowed above); Wikipedia pages on introspection illusion and rumination.

**Changed:** the reflection delivery history, the "genuine" verdict, the 18-year study, choice-blindness wording, the self-recognition paper.

**Not opened (web search budget ran out; some pages refused):** every other source marked [S], including Vazire, TESSERA, McAdams and McLean, Isenberg and Brauer, Grant et al., the judge-bias and debate papers not listed above, and the Soar paper. Treat them as leads. Sources marked [M] are memory.
