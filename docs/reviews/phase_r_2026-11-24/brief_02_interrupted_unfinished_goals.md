# Phase R brief 02: interrupted and unfinished goals

Date 2026-11-24. Plan: `docs/staged/spark_and_loops.md` section 8, topic 2. Informs Q2, Q4, Q5, Q8, Q11.
Source rule: a URL is listed only if I opened it. "SNIPPET" means the claim reached me only as a search-result summary, the page itself being blocked or unreadable; treat it as UNVERIFIED until the primary is read.

## (a) Established versus contested

**1. The reviewer's citation is real; its headline holds; its exact numbers are only second-hand.**
- Ghibellini and Meier (2025), "Interruption, recall and resumption: a meta-analysis of the Zeigarnik and Ovsiankina effects", *Humanities and Social Sciences Communications* 12. The abstract (opened) reports no memory advantage for unfinished tasks and a general tendency to resume them. It calls the Ovsiankina (resumption) effect general and the Zeigarnik (memory) effect not universally valid. The authors suggest the old memory effect depended on conditions now rarer: experimenter authority, performance pressure, task involvement, individual differences. https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html
- The "about 67%" is confirmed only through a secondary article that cites the paper in detail: recall ratio 0.99 over 37 later studies; resumption 66.79% over 20 studies (67.00% with Ovsiankina's own data); individual studies range about 36% to 100%; 50% treated as the neutral baseline; authors call the rate indicative, not absolute, because resumption was measured differently across studies. https://glasp.co/articles/zeigarnik-effect  **The Nature full text was not readable (cookie redirect), so these figures are UNVERIFIED against the primary.**
- The same secondary article says all included studies used experimenter-imposed interruptions. If true, nothing in this meta-analysis tests resumption of a self-chosen stopping point. UNVERIFIED (secondary only).
- Wikipedia agrees with the headline and notes earlier replication failures (e.g. Van Bergen 1968). https://en.wikipedia.org/wiki/Zeigarnik_effect

**2. Which properties make resumption likely or fade: mostly NOT established.**
- Moderator claims I saw (resumption drops when participants are paid for taking part, or when the new task resembles the interrupted one; closeness to completion predicts resumption) came only as SNIPPETS from the Nature PDF and a weak aggregator. UNVERIFIED. I found no checked source on specificity, personal relevance or self-chosen status as resumption predictors. Treat these as open empirical questions, not findings.
- Cost of resuming: Altmann and Trafton's activation-based "memory for goals" model says suspended goals are retrieved when cues prime them, and resumption time varies with interruption length and demand (SNIPPET only; PDF unreadable). UNVERIFIED.

**3. Plan-making substitutes for completion (partly checked).** Masicampo and Baumeister (2011): unfulfilled goals produced intrusive thoughts, raised goal-word accessibility and hurt later anagram performance; making a specific plan removed these effects, tracking how serious the plan was (PubMed abstract via SNIPPET; page blocked). A secondary article confirms the headline: a specific plan frees capacity for other goals. https://www.psychologytoday.com/us/blog/dont-delay/201111/the-power-of-a-plan  A follow-up reportedly shows plans can sometimes hinder (same page, "in press" mention only).

**4. Implementation intentions.** Gollwitzer and Sheeran (2006), 94 tests, d about 0.65 over goal intentions alone (SNIPPET via search; the Konstanz page I opened had no abstract). UNVERIFIED. Later domain meta-analyses report smaller effects (SNIPPET).

**5. Prospective memory (checked).** Retrieval of a deferred intention runs by two routes: effortful monitoring (a measurable cost to ongoing work) and cue-triggered spontaneous retrieval, which is likelier when the cue is processed in the way it was encoded (focal). More intentions or greater importance push people toward monitoring; suspended intentions still intrude when cues appear. https://www.frontiersin.org/articles/10.3389/fnhum.2015.00392/full

**6. Attention residue (abstract checked).** Leroy (2009): people must stop thinking about a previous task before they can focus on the next; failure to disengage hurts the new task, and merely finishing the first task is not enough; time pressure on the first task helped disengagement. https://ideas.repec.org/a/eee/jobhdp/v109y2009i2p168-181.html

**7. Failure modes (secondary, checked).**
- Rumination: goal-progress theory treats it as repeated thought about unattained higher-order goals; accessible goal information makes it likelier; cueing an unresolved personal goal produced persistent ruminative self-focus (Roberts, Watkins and Wills 2013); abstract "why" processing is linked to unproductive rumination and concrete "how" questions to progress. https://en.wikipedia.org/wiki/Rumination_(psychology)
- Premature closure: the need-for-closure account (Kruglanski and Webster 1996) names an urgency tendency (seize an early answer) and a permanence tendency (freeze on it). https://en.wikipedia.org/wiki/Need_for_cognitive_closure
- Paralysis: no checked source found. UNVERIFIED.

## (b) Candidate mechanism in Du it maps to

- **What transfers is the cue route, not the tension route.** Du is stateless between calls, so an open item "pulls" only if its trace is in the next prompt (carry text, recall seed, a loop-state line). That is the spontaneous-retrieval analogue; there is no standing monitoring. Persistence is therefore an assembler property, and the human Zeigarnik "tension" account (no replicated memory effect) gives no support for assuming one.
- **Open item as a stored plan.** Masicampo suggests the loop state worth keeping is a specific, his-own next step plus the cue that should bring it back, which also lowers pressure while dormant (maps to Q9's "dormant is not dead"). Under D-1034 the plan text must be his own earlier thought, not system-written.
- **Residue** maps to carry text lingering in the next prompt; disengagement would be a deliberate "put down" record, not deletion.
- **Rumination** maps to a loop whose cue re-enters every tick with no progress; the concrete-versus-abstract finding suggests the failure is abstract open questions, not open items as such.

## (c) One prediction Du's logs can test

E7 (F-5631) found that a dropped question's topic resurfaces above a far-question control, but no more than the same thought's statement words. Prediction from the plan and cue findings: among dropped questions in `data/hands_trace.jsonl` idle thoughts, those that end in a concrete, self-stated next step (a "how"/"I could check X" form) resurface within the next N thoughts at a higher rate than abstract "why" questions, **after matching on shared content words with the same thought's statements**. Refuted if the concrete-minus-abstract difference is within the bootstrap CI of zero after that match, or if the matched statement words predict resurfacing as well as the question does (the E7 result extended). Classify form with a fixed rule written before the run; report both resurfacing and repeat-without-progress (the rumination signature).

## (d) Questions informed

- **Q2:** the evidence that an open step alone, without accrued state, drives return is only experimenter-imposed and unverified here; keep both routes open.
- **Q4/Q11:** minimum state should hold a specific next step and its return cue; specificity is the best-supported property (items 3 to 5), others unproven.
- **Q5:** a plan can cognitively stand in for completion, so "complete" need not be binary.
- **Q8:** goal discrepancy plus accessible goal information are what start persistent thought (secondary); an interrupted-but-unchosen item may differ from a self-born one, untested.
