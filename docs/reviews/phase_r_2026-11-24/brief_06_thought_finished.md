# Phase R brief 06: how people know a thought is finished (informs Q5)

Written 2026-11-24 for `docs/staged/spark_and_loops.md` section 8, topic 6. "Opened" means the page was fetched and read this session; where only an abstract or search snippet was seen it says so. Paraphrased throughout. D-1034 holds: nothing below proposes a loop that supplies an imperative, a menu or an action opportunity.

## (a) Established versus contested

**Stopping is a threshold that moves.**
- Simon's satisficing: search until an option meets an aspiration level, and adjust that level if nothing qualifies. Opened a secondary description only (https://en.wikipedia.org/wiki/Satisficing). Simon's 1956 paper itself and the Gigerenzer 2022 survey were NOT opened (403), so the claim "satisficing beats optimizing under uncertainty" is UNVERIFIED.
- Ackerman's Diminishing Criterion Model: in complex problem solving people work toward a confidence goal, but the goal relaxes the longer they invest. In five experiments, confidence and time spent were negatively correlated, and an offered "don't know" option did not remove that (opened abstract: https://cris.haifa.ac.il/en/publications/the-diminishing-criterion-model-for-metacognitive-regulation-of-t/). Established for lab problem solving; untested for open-ended thought with no answer key.
- Foraging analogy: leave a patch when its marginal yield falls to the average yield (https://en.wikipedia.org/wiki/Marginal_value_theorem). That page does not address cognition, so the cognitive use is my analogy, not a finding.

**The "aha" or felt-done signal is informative but fallible.** In 1,778 magic-trick answers with no feedback, correct answers got stronger aha ratings on average, yet about 37% of wrong answers rated above the correct-answer average. Pleasure, suddenness and certainty drove the feeling for both (https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2016.02077/full). Small student sample, one task type. The neuroscience-of-insight review (Kounios and Beeman 2014) was seen only as search-result abstract text: UNVERIFIED.

**Unfinished lines pull back, but not through better memory.** A 2025 meta-analysis found no memory advantage for unfinished tasks (Zeigarnik) and a general tendency to resume them (Ovsiankina); the memory effect plausibly depends on authority and involvement (https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html). That page gives no study count; the auditor's "59 publications" figure is UNVERIFIED. This confirms the audit-round-1 claim in spec section 8.

**An open line can be released without finishing it.** Six studies: unfinished goals produced intrusive thoughts, faster goal-word recognition and worse anagram performance, and making a specific plan eliminated these effects. The abstract does not say the plan had to be executed (Masicampo and Baumeister 2011, via https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:21688924%20AND%20SRC:MED&resultType=core&format=json). The same authors' later finding that plans narrow attention to alternatives was seen only in a search snippet: UNVERIFIED.

**Never finishing has a cost.** An unfinished task makes it hard to disengage and hurts the next task; finishing alone did not guarantee disengagement, and time pressure helped (Leroy 2009, abstract: https://ideas.repec.org/a/eee/jobhdp/v109y2009i2p168-181.html). A ready-to-resume-note follow-up was seen only in a search summary: UNVERIFIED.

**Contested or not found:**
- Closure cuts both ways. Need for closure has an urgency tendency (conclude fast) and a permanence tendency (keep the conclusion) (abstract only: https://terpconnect.umd.edu/~hannahk/NFC-KW96.html). Premature closure is a real human failure mode; the abstract does not define "seizing" or "freezing".
- Rumination: repetitive thought about unattained goals can be constructive or not, reportedly depending on content, context and construal level. Only a truncated abstract was opened (https://ebusca.uv.mx/Record/pubmed-2672052); the determinants are UNVERIFIED.
- I found no verified source on how people abandon a line silently, with no feedback, which is the case Q5 and Q9 care about. That is a gap, not a finding. Also not verified: the 2026 "opt-out" stopping rule and the 30% consensuality threshold reported in search results.

## (b) Candidate mechanisms in Du

Today: a judge Du never sees decides completion (closure law, live for the Follow Line arm only); the idle train ends when he stops emitting "?" (mean 2.35 thoughts per spec).

1. **Moving criterion, held by the judge, never shown.** The DCM suggests the judge's bar should relax with a loop's age and invested thoughts, so a loop is neither frozen open nor sealed on the first plausible answer. The no-readout rule stays intact and no imperative is added.
2. **Release by his own commitment.** The plan-making result suggests a loop can be put down when Du's own thought states a specific next step, executed or not. The loop would record that his line did this; it would not write the step for him. Maps to "dormant is not dead" (Q9) and inhibition (Q11).
3. **Felt completion is a fallible input, not the verdict.** Aha-type certainty is cheap to generate and sometimes wrong, so a felt-closure state, if built, must not be the sole stopper. This fits the founder rule: he learns a closure was wrong only through consequence (the loop reopening, the world answering otherwise). Answer to Q5 from this evidence: both, judge as a check, verdict never displayed.
4. **Persist the open line in the store.** Resumption is a tendency, not a memory advantage, so do not rely on an unfinished line being remembered (Q10, Q11).
5. **Single-"?" stopping is a crude rule:** one feature, no relaxation, no abandonment path.

## (c) One prediction Du's logs can test

`data/hands_trace.jsonl` (70,262 rows; fields ts, cycle, thought, intention, act_kind, act_object, acted, hands, unanswered_deed). If a "?" in a thought really marks an open line that the next thought takes up, the next thought's content-word overlap (words of 5+ letters, Jaccard) with a "?" thought should exceed its overlap with a non-"?" thought by a clear margin, say 0.03 or more.

Crude pre-check run today (same cycle id, gap under 10 minutes): overlap after a "?" thought 0.111 (n=8,576) against 0.107 after a non-"?" thought (n=58,981). The margin is about 0.004, so the prediction as stated is refuted at this crude level: "?" does not visibly carry the line forward in this stream. Caveats: the `cycle` id groups about 26 thoughts on average, not the idle train (so the unit does not match the spec's 2.35), and logged text length varies (mean 240, max 1,200), so this needs the real train boundaries before it counts. DCM-style follow-up once they exist: the chance a train ends should rise with its length even when the last thought still carries a "?".

## (d) Questions informed

- **Q5** (main): both a judge and a felt state, the felt state treated as fallible.
- **Q9**: release without completion; research gap on silent abandonment.
- **Q10, Q11**: persist open lines; a criterion that moves with age.
- **Q6**: too-urgent and too-permanent closure are two separate failure modes.
- **Q3 and D-1034**: mechanisms 1 and 2 expose or relax state only; none writes the next act.
