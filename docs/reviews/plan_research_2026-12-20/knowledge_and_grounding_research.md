# Knowledge and grounding: the research behind the area (2026-12-20)

Research and recommendations only. Nothing was built or run.

**Labels.** V = verified (I opened the source, or the audit says it was verified). I = inferred. U = unknown.
**Sources.** [o] = I opened the page (usually the abstract or a summary of it, not the whole paper). [s] = seen only in a search result. [t] = from my training, not checked today; treat as a lead, not a citation.
**Limit.** The shared web search budget ran out part way. Items marked [t] are mostly in the second half of each problem.
Project facts come from the area audit (`plan_audit_2026-12-20/knowledge_and_grounding_1.md` and `_2.md`). The first pass did not re-check them in code; see "Checked" at the end.

**Plans covered:** emissary_lane2, error_pathway (and charter), executive_world_grounding, web_hand, knowledge, object_epistemic_loop, object_permanence, own_act_grounding, thought_grounding, epistemic_state_spec, contradiction_rearchitecture.

**The area's own expectation** (master_by_idea): "A wrong belief weakens after a consequence and is not asserted again." No plan can show this today (I). The psychology file adds "recall by situation, with source, after days", "when memory and percept disagree about now, the percept wins" and "he stops a habitual act when it no longer serves". The steps are: a claim is made, it is noticed, something tests it, the result changes its standing, the change reaches his next thought. Each step is thin somewhere.

## Short answer

1. The shared hard step is deciding, after the fact and from words, that X is about claim Y and tested it. Similarity cannot do this well. Recommendation: **bind at the source** (the claim's id travels with the act) instead of matching later.
2. Confidence has nothing to move it. Before more grading work, **count the opportunities**: how often does a testable claim meet anything that could go against it?
3. A model judging its own claims is not an error signal. The literature supports the project's consequence-only stance.
4. Corrections are **weak levers** on people. Wording in a prompt does change what language models answer, but not in a predictable direction (P3). Nothing shows that a standing label will change what he writes. That is the biggest untested assumption (U).
5. Most failed reads in this area are **instrument or supply failures, not failures of the idea**.

## P1. Is this sentence about that thing or claim, and was it tested?

Plans: emissary (metaphor), object loop (hypotheses), own_act (links), knowledge (evidence), thought_grounding (bears judge). Measured: 2/11, 6/36, 3/24, 16/30 then 15/30, 31/47 (V, Claude labels).

**Established**
- Topical closeness is not support. FacTeR-Check has a semantic-similarity module and a separate inference (entailment) module [o abstract: arXiv 2110.14532; that the second follows the first is my reading; FEVER workshop 2025 s].
- One preprint reports that cosine similarity separates contradiction from duplicate at AUROC 0.59, near chance [o: arXiv 2606.26511; one team, not reviewed]. It retires stale facts by a (subject, relation, object) key instead.
- Another preprint tracks typed dependencies and passes a change of validity along them, rather than relying on relevance [o abstract: arXiv 2610.05732]. (An earlier draft said it warns that similarity wrongly invalidates memories; its abstract does not say that.)

**Contested or unknown**
- How well a small local model judges metaphor or "does this test that" on this kind of text: U. The search for metaphor detection returned nothing usable.
- Structured keys work for "the X is Y". They fit mood talk and musings badly (I).

**Measures that mislead**
- Count of links written. "Checked by me once" is set by which hand acted, not by whether anything was tested (V, audit).
- Precision with one labeller and no agreement figure. All labels here are Claude's. If two blind passes disagree, the target is not defined well enough for any detector (I).
- Pooled precision: "I met it later" 15/20 and "I asked" 0/10 are two different instruments (V).

**Not yet considered**
- **A check needs a possible "no".** Count a meeting as a test only if the act could have come out otherwise. A decline or nothing-found result is the natural "did not hold" value, which today is never written (V).
- **Expectation before the act.** When a deed follows a claim, store the claim id and what he expected, then compare. No after-the-fact matching. This meets the "explicit act that names the claim" route the audit says is untried.
- **Three verdicts with abstain** (for, against, neither), scored per verdict. "Neither" will be most rows (I).
- **Ask-back's answer as the link.** "I saw it / read it / was told / am guessing" is him naming the source (design section 7; still a self-report, see P3).

**Evidence against our approach.** Embedding-only linking (own_act option 1, the emissary cue form) is the method the sources above call insufficient. A lexical cue form already failed its test (V, F-7582). The idea of grounding by own acts did not fail; the matcher did.

## P2. How sure am I: grading and vocabularies

Plans: knowledge, epistemic_state, own_act standing words, provenance labels.

**Established**
- Memories carry no source tag in people. Source is inferred from features of the memory, and can be inferred wrongly; imagining raises belief that something happened [o: Wikipedia, Source-monitoring error, for inference from features; imagination inflation s: Mitchell & Johnson 2009 summaries].
- Repetition raises belief, even for people who know the right answer [o: Wikipedia, Illusory truth effect, citing Fazio et al. 2015].
- Model confidence: results depend on method and wording. One study finds verbalized confidence better calibrated than token probabilities in RLHF models [o: arXiv 2305.14975]. Others find it overconfident and weaker than sampling-based semantic entropy [s: arXiv 2505.23845, 2503.14477].

**What this means here (I)**
- A stored ladder moved by events is a better bet than asking a model how sure it is.
- **Recall count, restatement and lineage copies must never raise confidence.** That is the illusory truth effect built into a store. Most current evidence ties are copies or lineage (V, F-7579). Count independent origins, not links.
- The epistemic grade is constant because memory is nearly always retrieved (SUSPECT 3,537 of 3,926; GUESS 0) (V). The idea "grade by the evidence behind it" stands. "Provenance = what recall returned" failed. Grade per claim from its own links.

**Measures that mislead**
- "No rung holds over 80%" shows the ladder discriminates, not that it is right. A forced spread passes it.
- Calibration needs outcomes: do high-rung claims fail less often when tested? With almost no tests this cannot be computed (U). Say so in the knowledge plan's measures.

**Vocabularies.** Four scales exist (V). Recommendation: one record per claim with separate fields for **source** (who or what), **tests** (event list with results) and **conviction** (what he did). Words are renderings of these. Own_act standing is a test-history field; the knowledge ladder is a summary of it. Design them together.

**Older formal work.** Truth-maintenance systems keep each statement's justifications so that retraction can be traced to what hung on it [o: Wikipedia, Reason maintenance]. Subjective logic holds belief, disbelief and uncertainty as separate amounts, so "no evidence" differs from evidence both ways [o: Wikipedia, Subjective logic; the second half is a reading of the formalism]. It maps well onto "I have not weighed this yet". AGM belief revision is [t].

## P3. Correcting a belief when the world disagrees

Plans: error_pathway, retraction ledger, knowledge, contradiction work.

**Established**
- Corrections reduce but often do not remove the influence of the first claim. Meta-analysis, 52 samples, N = 6,878 [o: Chan et al. 2017, PMC5673564]. Actively arguing against the claim helped; making up reasons for it hurt. New information helped more than "that was wrong", though detail also went with more persistence. High heterogeneity and signs of publication bias.
- A second meta-analysis on science misinformation found debunking on average weak (d = 0.11) [s: Nature Human Behaviour, 10.1038/s41562-023-01623-8; page not opened].
- Fear that restating a claim while correcting it backfires is mostly not borne out, though corrections faded after a week [o: Ecker et al. 2020, PMC7447737].
- Agents copy retrieved past experience when the input is similar, so stored errors compound; the authors suggest using later task outcomes as quality labels on memories [o: arXiv 2505.16067].
- In language models, context and built-in knowledge conflict [o abstract: Xu et al. survey, arXiv 2403.08319]. Models often follow coherent outside evidence against their own memory, but favour the agreeing part when evidence is mixed [o abstract: Xie et al., arXiv 2305.13300]. In one benchmark they took wrong retrieved content over their own correct answer more than 60% of the time [o abstract: ClashEval, arXiv 2404.10198]. So a stored error that is recalled is likely to steer.
- **Markers of certainty and source do change model output.** Accuracy varied widely with the marker; high-certainty wording did worse than low-certainty; wording that names a source of knowledge helped [o abstract: Zhou et al., arXiv 2302.13439]. This is question answering with markers in the question, not labels on recalled memories, so it says "test the wording", not which wording works.

**Contested.** Errors held with high confidence are said to be corrected more readily, with the benefit fading [o: Wikipedia, Hypercorrection: easier to correct at first, the gain weakens after a week and old errors can return]. Whether anything like it applies to a model-plus-store system: U.

**Recommendations**
- Correct by **replacement in his own words** ("I thought A; I went and saw B"), not by a RETRACTED mark alone. Keep A with the time it stopped holding (bi-temporal pattern [o abstract: arXiv 2606.09900, which presents its own engine; it does not name Zep or Graphiti]).
- Retraction must follow links: gists, wisdoms and claims built from the old item (I). Today withdrawing a ledger record leaves the fragment marked (V).
- Test the end point directly: **is the old claim asserted again?** Count re-assertions before and after, not ledger rows. Allow for the base rate: repeated questions already fell from 15% to 0.8% for unrelated reasons (V, audit).

**Evidence against.** The design labels a recalled memory and changes no ranking (D-1476). Given continued influence and experience-following, the old claim may keep steering him with a label beside it (I). This is D-1476's own risk to watch, not a reason to drop it.

## P4. The error signal is real but almost never arrives

Plans: error_pathway, emissary, contradiction rearchitecture, knowledge K4, object loop.

**Established**
- Models mostly cannot fix their own reasoning without outside feedback, and may make it worse [o: Huang et al., arXiv 2310.01798]. A critical survey finds no prompted-only self-correction working on general tasks, with exceptions for decomposable tasks and fine-tuning [o: Kamoi et al., arXiv 2406.01297].

**So (I)**
- "His own model reads whether this evidence is for or against" is text classification and may work. "His own model decides he was wrong" should not be expected to.
- The legacy critic's poor precision fits this pattern (I).

**The missing measure.** Nobody has a denominator: per 1,000 thoughts, how many state something testable, how many of those meet a relevant percept or deed, and how many of those could have gone against him? Fragments exist (0 object-hypothesis candidates in 974 thoughts that name a looked-at thing; 0 real perceive-against-recall conflicts; 1 retraction ever) (V). **Recommendation: one read-only opportunity census, shared by all plans in this area, before any further gate that waits for events.** It splits "the mechanism fails" from "nothing ever happens to it".

**Where errors could come from without the world leading him (I)**
- The world changing on its own (things move, run out, decay, weather turns), so a held belief goes stale.
- His own deeds failing, which already produce decline lines.
- People, labelled and fallible.
- Lab replays with made conflicts, which test the rule without waiting. These do not feed the live mind.

## P5. Will he test anything by himself? (and will he look things up)

Plans: own_act ask-back, object loop, web_hand, thought_grounding route 3.

**Established**
- People and children mostly test where their idea predicts a yes (positive test strategy). This is often reasonable but can miss disconfirmation [s: Klayman & Ha reviews].
- Children explore more when the evidence they saw was confounded or ambiguous [s: Schulz & Bonawitz; Cook, Goodman & Schulz 2011; PDF not readable]. The trigger is a felt gap in what was just seen.
- Language model agents tend to over-call tools when tools are on offer [o: MeCo, arXiv 2502.12961]. So near-zero use here points at the offer or the setting, not a general model trait (I).

**Readings of the plans**
- web_hand: 3 lookups ever, with its prompt line off (V). The idea (the source answers, not a guess) has **not been tested**. J-6243 will measure an unoffered tool (I). Decide what the read is for: unprompted discovery, or use when offered.
- Route 3 (a friend who disagrees): offered in 111 of 367 sampled prompts, trigger matched 0 of 22,406 thoughts (V). The trigger failed. The idea is untouched. One model-to-model result says debate between model instances improved factual answers [o abstract: Du et al., arXiv 2305.14325; self-reported]. Whether a friend who disagrees helps him is U.
- Object loop: his thoughts seldom state claims about things (V). Waiting for 20 inferences measures supply.

**Not yet considered**
- Offer the test **at the moment of surprise or gap** (something seen that does not fit what he held), rather than as a standing line. This is compatible with "world answers, never leads" only if the trigger is his own earlier claim; that needs a founder view.
- Log **offered, chosen, completed, changed his view** as four separate counts for every hand.

## P6. Believing in things he cannot see; perceived against remembered

Plans: object_permanence, executive_world_grounding.

**Established / reported**
- Embodied language agents show "belief inertia": the stated belief stays although observations changed; keeping beliefs as explicit text with an estimate, verify, update step is reported to help [s: ACL Findings 2026; no link kept and not re-checked, so treat as a lead].
- Multimodal models are weak at object permanence across viewpoint changes [o abstract: REM, arXiv 2512.00736]. A 2026 survey of always-on agents argues for scoring how stored state is changed and recovered, not only answer quality [o abstract: arXiv 2606.30306; it does not discuss belief as such].
- [t] Infant work tests permanence by violation of expectation: show something impossible and see whether it draws attention. Robot mapping has persistence filters that lower belief in an unseen feature with elapsed time and missed sightings.

**Recommendations**
- The measure is **behaviour at a violation**: he held "the tin is on the shelf", finds otherwise; does he notice, search, revise? Coverage (rows for 80% of 26 items) measures how often he looks. Only the clock has rows, and some look paths never write (V): an instrument gap, so a failed coverage read says nothing about the idea.
- For perceived against recalled, do not expect the "PERCEIVE wins" instruction to be reliable (context conflicts, above). A lab replay with made, counterbalanced conflicts (swap which side holds which value and the order) would answer it. The live rows hold 0 real conflicts after J-4243 (V).

## P7. Does grounding make his thought better?

Plan: thought_grounding, and any "did it help" read in this area.

- Longer trains after a recall ask are confounded: he chose to ask, the recall adds material, and trains that do any act run longer. Against that control the gap is not shown (p 0.064) (V). Long is not true.
- The instrument overflows and returns "insufficient data" (V). Any read before a fix is void.
- **Recommendation [t for method]:** a random holdout (a coin decides whether a given ask is answered), analysed as asked, is the clean test. Outcome: what he later claims and does, not length. It needs a build and a founder call; not today.
- The judge-on and judge-off split (0.643 against 0.400, n = 10) is a hint only that fewer recalled items help (V numbers, I reading).

## What to carry into future sessions

**Answerable soon, read-only**
1. Opportunity census (P4). Highest value.
2. Second blind labelling of one existing sample, to get an agreement figure (P1). A labelling pass, no live change.
3. Count lineage-independent support per claim (P2).
4. Count re-assertions of the few retracted or contradicted items (P3).

**Needs a lab window (model calls)**
5. Does a standing label change generated text? Same prompts, label absent, true, or swapped. **Test this before K5.** No source found either way (U).
6. Made perceive-against-recall conflicts (P6).
7. Small-model judge for for/against/neither, per-class precision, against the 2 labellings (P1).

**Needs a founder call later**
8. One claim record and one standing design across knowledge, own_act, object loop, epistemic state.
9. Whether to bind claim ids to deeds with a stated expectation.
10. Random holdout of recall asks.

**Idea failed, or only the test?**

| Item | Verdict (I) |
|---|---|
| Cue-wording test for metaphor | Method failed; the need (coreference) stands |
| Grade from retrieved memory | Method failed; grading by evidence stands |
| Similarity links as "checked" | Method and naming wrong; own-act grounding stands |
| Grounder correcting from world knowledge | Stopped by ruling D-1217: its output had no user, the looping effect was not shown (F-6861), its grade was blind. Has a revisit condition. Whether grounding helps truth was never tested |
| web_hand, friend who disagrees | Not tested |
| Object permanence, object hypotheses | Starved of data; not tested |
| Error correction through consequence | Never had a live case; not tested |

## Where the evidence is thin

- Nothing found on whether a provenance or confidence label **on a recalled memory** changes what a model later asserts. Markers in prompts do change answers (P3).
- Not searched (budget): metaphor and coreference accuracy, confidence-driven information seeking, persistence modelling, holdout design.
- Most agent-memory results are 2026 preprints with self-reported numbers and no shared benchmark.
- The human correction literature is about readers given short news items, not an agent with its own store. Transfer is an analogy (I).

## Checked (second pass, 2026-12-20, sceptic)

**Opened and confirmed (abstract or page):** arXiv 2606.26511 (AUROC 0.59 is stated), 2505.16067, 2310.01798, 2406.01297, 2502.12961, 2305.14975, 2512.00736; Chan 2017 and Ecker 2020 on PMC (Ecker: first 100k characters); Wikipedia, Illusory truth effect.

**Opened and corrected:** 2610.05732, 2606.30306, 2606.09900, 2403.08319 and 2110.14532 did not say all that was claimed. Text fixed above.

**Added:** 2302.13439, 2305.13300, 2404.10198, 2305.14325; Wikipedia on source monitoring, hypercorrection, reason maintenance, subjective logic.

**Project claims:** D-1217's reason was wrong in the first draft and is fixed. Other checks are listed in the recommendations file.

**Still unchecked:** Nature Human Behaviour 10.1038/s41562-023-01623-8 (login redirect, stays [s]); ACL Findings 2026 belief inertia, FEVER 2025, Schulz and Bonawitz, Klayman and Ha, arXiv 2505.23845 and 2503.14477 (seen in search only); all [t] items; no paper was read whole. The web search budget was used up, so nothing new could be searched.
