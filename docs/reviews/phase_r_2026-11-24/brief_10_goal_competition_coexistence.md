# Phase R brief 10: competition and coexistence of simultaneous goals and thoughts

Plan: `docs/staged/spark_and_loops.md` section 8 topic 10. Written 2026-11-24. Serving question: one active thread with subordinate threads, or an ecosystem of concurrent processes (active, dormant, dependent, independent)? Informs Q4, Q6, Q12, Q14 (secondarily Q9, Q11). Constraint kept throughout: D-1034 bars loops from supplying imperatives, menus or action opportunities, so every mechanism below is read as "what state may be exposed", never "what Du is told to do".

Source tags: [S#] = a page I opened this session (list at the end). "Abstract only" means I read the abstract record, not the paper. UNVERIFIED = I could not open it.

## (a) Established versus contested

**Reasonably established (replicated lines, abstract-level check only).**
1. *Switching costs are real, preparation shrinks but does not remove them, and part of the cost is carry-over from the task just left* (lingering activation plus inhibition of the old task set) [S8]. People also abandon a task by actively suppressing it: returning to a task one just left is slower than moving to a fresh one (backward inhibition, six experiments) [S7]. Recent practice makes a task set more intrusive, so switching toward a rival of the recently used one costs more ("task-set inertia") [S8].
2. *A committed focal goal suppresses access to rival goals* (goal shielding, six studies). It is stronger with higher commitment, and stronger when the rival serves the same overarching purpose; it is weaker when the rival helps the focal goal [S4]. Shielding improved attainment [S4]. So suppression is conditional on goal relations, not blanket.
3. *Competition can be turned into cooperation.* Tempting stimuli can automatically bring up a more important long-term goal that then suppresses the temptation, without awareness and without drawing on limited resources [S5]. When several goals are active, people prefer means that serve all of them, which narrows the usable options (multifinality constraints) [S6]. So whether motivations reinforce or suppress depends on whether a shared means exists and on relative importance [S5, S6].
4. *Interrupted or unfinished items:* across a 2025 meta-analysis, no general memory advantage for unfinished tasks, but a general tendency to resume them (Ovsiankina); the Zeigarnik effect depends on situation [S2]. Making a specific plan for an unmet goal removed its intrusive thoughts and interference, and the effect depended on how earnest the plan was [S3]. Reading across 2 and 4: an open item does not hold attention by being open; a *plan or cue* decides whether it intrudes or sleeps.
5. *Selection among parallel candidates.* Cisek's affordance-competition account says several possible actions are specified in parallel, compete, and incoming information tips the balance until one wins, with prefrontal and basal-ganglia biasing [S9]. Redgrave and colleagues argue that when systems contend for one limited resource, a central switch is the efficient design and the basal ganglia fit that role [S10]. Both are well-cited hypotheses, not settled mechanisms.
6. *Return inhibition favours novelty.* After attention is drawn to a location and withdrawn, re-orienting there is slowed; the proposed function is to push search toward the new (foraging) [S11]. It is a perceptual-location result; its extension to topics or goals is my analogy, not a finding.
7. *Spontaneous versus deliberate thought is two things.* Mind-wandering has intentional and unintentional forms that can be separated [S12]. A dynamic framework puts spontaneous thought in a family with creative thinking and dreaming [S13], and the default network interacts with executive control to regulate internally directed thought [S14].

**Contested or thin.**
- Zeigarnik as a memory advantage: contested, mostly absent in pooled data [S2].
- Whether the switch cost is inhibition or inertia plus reconfiguration: abstracts mention both [S7, S8]; I did not settle it.
- A stability-flexibility trade-off: two 2026 task-switching experiments found no evidence of the trade-off, and costs moved with instructions (abstract only) [S16]. So "stickiness buys focus at the price of flexibility" is itself not firm.
- Boredom and fatigue as opportunity-cost signals (internal computation versus exploring outside) is one normative model, not consensus [S15].
- The reviewer's 2024 study claim, checked: it exists (Mildner and Tamir, PNAS Nexus 2024) but the 3,359 figure is *responses*, from 1,679 participants; 1,524 participants and 2,901 responses were analysed. Method: two-minute think-aloud reports, topic jumps found by clustering. Episodic detail peaked just after a topic jump and fell before the next one (memory optimisation); current-concern content rose *before* the next jump, the opposite of the goal-pursuit prediction. Effect sizes were small, tools only moderately reliable, one concern (COVID-19) studied [S1]. I read the first 100,000 of about 174,000 characters, so results beyond that are unchecked. Verdict: real, but "3,359 people" is wrong, and it bears on topic switching in thought streams, not on competition among persistent goals.
- The reviewer's "about 67% resumption" in the 2025 meta-analysis: the abstract confirms a *general tendency to resume* but I found no percentage [S2]. UNVERIFIED.

**What this does not settle.** Almost all of this is seconds-long lab tasks or short-lived goal primes. Nothing I opened tests day-scale, self-generated, hundreds-of-items goal sets, which is Du's regime. The answer to the serving question below is an inference.

**Serving question, evidence-based reading (inference).** The literature supports neither pole cleanly. It supports many candidate representations held at once (parallel specification, dormant-with-plan states, residue) with *one* winner per moment (central selection, shielding, backward inhibition) [S3, S4, S7, S9, S10]. That is "ecosystem of persistent states, single foreground per tick", not "one thread with subordinates" and not "all processes running". Du already takes one thought per tick, so the choice is about what persists as state, not about simultaneous execution (this echoes the plan's Q7 caveat). Dependent versus independent is where humans differ: rivals that serve the same purpose are suppressed more; rivals that help the focal goal are not [S4]. That is a reason to store the relation (parent, sibling, dependency, association, Q12) because it changes how competition resolves.

## (b) Candidate mechanism in Du it maps to

Pursuits: cap of 4 active; the rest dormant. Historical read (E8, `docs/reviews/e7_e11_historical_2026-11-24/e8_output.txt`, F-5631): over 14,135 attention events with two or more active, the chosen pursuit was the most recently touched 75.7% of the time against 42.6% by chance; highest heat did not predict (50.1% post-08-22, CI crosses zero); 555 of 976 pursuits born since 08-22 never got attention; no explicit arbiter appears in the log.

Mapping:
- **Recency-winner is task-set inertia and shielding by default.** The winner is whatever was last active, and rivals go unserved. That looks like [S8] and [S4] with no commitment or goal-relation term. Heat, the only importance-like variable, does not enter, unlike human shielding where commitment and goal relation moderate it [S4].
- **Never-attended pursuits are dormant without a plan.** Humans show intrusion fading once a specific plan exists [S3]; Du's 555 never-served pursuits have no plan and no cue, and the resumption tendency [S2] has nothing to attach to. Dormant is not dead (Q9), but a dormant item with no cue is functionally dead.
- **Selection is implicit.** Cisek and Redgrave both describe a competition with a selector [S9, S10]; in Du the idle thought is the only selector, and it is biased by recency, not by the pursuit's state.
- **Fits D-1034 only in one shape.** A loop may expose its state to the competition (its salience, how long since touched, what it depends on); it may not say "continue X". E14 matches: three competing states raised *asking* (53.1% against 35.4%) but not acting.
- **Q6 link.** Recency-winner is the attractor risk observed, in miniature: one subject keeps winning. Backward-inhibition-like decay on a just-left item [S7] and return-inhibition's novelty bias [S11] are the human counterweights; neither exists in Du.

## (c) One prediction Du's logs can confirm or refute (`data/pursuits_shadow.jsonl`)

**Prediction P10 (backward-inhibition test).** Take attention events where at least 3 pursuits are active and the chosen pursuit switches (A at event t-1, B at t, B different from A). If Du's selection were driven only by recency (as E8 suggests), the pursuit chosen at t+1 should return to A (the one just left, now second most recently touched) at the rate recency-rank alone predicts. If a human-like backward-inhibition term exists [S7], A should be chosen *less* than its recency-rank baseline (an A-B-A return cost) among triples. Test: compare observed A-B-A rate against the rate of equally-ranked third pursuits, day-block bootstrap as in E8, pre/post 08-22 separately.
- Confirms human-like inhibition if A-B-A is under baseline with CI below zero.
- Confirms pure recency stickiness (no inhibition, so Q6 needs a new counterweight) if A-B-A sits at or above baseline. I expect this one (inference), given the 75.7% figure.
- Either result is informative; a result between needs more events than the roughly 1,300 switches I would expect with 3+ active (guess, not computed). I did not run it.

## (d) Questions informed

- **Q4:** supports a loop object holding persistent state (relation links, plan or cue, last touched) rather than the idle train alone; the human evidence concerns persistent task sets, not trains [S3, S8].
- **Q6:** recency-winner is the measured attractor; shielding is human-normal and beneficial when conditioned on commitment [S4]; Du lacks that conditioning. Counterweights exist in humans [S7, S11] but only as short-timescale effects.
- **Q12:** relation type matters to competition [S4, S6]: same-purpose rivals suppress each other, facilitating ones do not. Supports storing parent, sibling, dependency and association as distinct; a plain tree would lose that. Interruption and resumption: resume tendency exists but memory advantage does not [S2], so resumption needs a cue or plan [S3].
- **Q14:** arbitration exists implicitly (recency). Human analogues use central selection with biasing [S9, S10], and importance enters through commitment [S4, S5]. Under D-1034 the arbiter must read exposed state, not issue commands; I would not hard-code a ranking formula before P10 and E8 are read together (the plan's own caution).

## Sources opened

- S1 https://academic.oup.com/pnasnexus/article/3/6/pgae230/7692437 (Mildner and Tamir 2024; first ~100k of ~174k characters)
- S2 https://api.crossref.org/works/10.1057/s41599-025-05000-w (Ghibellini and Meier 2025, abstract record)
- S3 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:21688924&format=json&resultType=core (Masicampo and Baumeister 2011, abstract)
- S4 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1037/0022-3514.83.6.1261&format=json&resultType=core (Shah, Friedman, Kruglanski 2002, abstract)
- S5 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Leading%20us%20not%20unto%20temptation%22&format=json&resultType=core (Fishbach, Friedman, Kruglanski 2003, abstract)
- S6 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22multifinality%22%20AND%20AUTH:%22Kruglanski%22&format=json&resultType=core (Koepetz et al. 2011; Kruglanski et al. 2013; abstracts)
- S7 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Changing%20internal%20constraints%20on%20action%22&format=json&resultType=core (Mayr and Keele 2000, abstract)
- S8 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Task%20switching%22%20AND%20AUTH:%22Monsell%22%20AND%20PUB_YEAR:2003&format=json&resultType=core (Monsell 2003; Yeung and Monsell 2003, abstracts)
- S9 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1098/rstb.2007.2054&format=json&resultType=core (Cisek 2007, abstract)
- S10 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22basal%20ganglia%20a%20vertebrate%20solution%20to%20the%20selection%20problem%22&format=json&resultType=core (Redgrave, Prescott, Gurney 1999, abstract)
- S11 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22inhibition%20of%20return%22%20AND%20AUTH:%22Klein%22%20AND%20PUB_YEAR:2000&format=json&resultType=core (Klein 2000, abstract)
- S12 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Mind-wandering%20with%20and%20without%20intention%22&format=json&resultType=core (Seli et al. 2016, abstract)
- S13 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Mind-wandering%20as%20spontaneous%20thought%22&format=json&resultType=core (Christoff et al. 2016, abstract)
- S14 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Mind-wandering%20as%20a%20natural%20kind%22%20OR%20TITLE:%22default%20network%20and%20self-generated%20thought%22&format=json&resultType=core (Andrews-Hanna, Smallwood, Spreng 2014; Seli et al. 2018, abstracts)
- S15 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Temporal%20dynamics%20of%20opportunity%20costs%22&format=json&resultType=core (Agrawal, Mattar, Cohen, Daw 2022, abstract)
- S16 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=AUTH:%22Goschke%22%20AND%20TITLE:%22stability%22%20AND%20TITLE:%22flexibility%22&format=json&resultType=core (Bartossek et al. 2026, abstract)

**UNVERIFIED (not opened, or content not read):** Altmann and Trafton 2002 memory-for-goals (only a search listing and a snippet; the PDF would not decode); Dodhia and Dismukes 2008/2009 interruptions as prospective-memory tasks (bibliographic listing only; none of its results read); Leroy 2009 attention residue (listing and secondary coverage only); Ghibellini and Meier "about 67% resumption" figure; Westgate and Wilson MAC model; Morris 2022; Ten 2025 "Curious U"; octopus papers (out of scope for this topic). PubMed, PMC and Nature pages were blocked (cookie or redirect), so all human-literature claims above rest on abstract records, not full texts.
