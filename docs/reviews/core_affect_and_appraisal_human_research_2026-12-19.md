# Core affect and appraisal: human research check (J-6414, 2026-12-19)

For plan `docs/staged/core_affect_and_appraisal.md`, section 6 A. Written by Claude from sources opened on
2026-12-19. GPT's part B digest (`docs/reviews/gpt_human_research_values_affect_2026-12-19.md`) was treated as one
source to check. This is evidence for founder calls, not a design.

**How deep each source was read.** [F] = full text opened. [A] = abstract only (publisher page blocked; abstract
read through the Europe PMC record). [S] = seen only in a search result, so weak. Nothing is confirmed from memory.

## Verdict on GPT's checked claims

| GPT claim | Verdict | Note |
|---|---|---|
| Russell and Barrett 1999, core affect is not emotion | CONFIRMED [A] | JPSP 76(5):805-819. Core affect = pleasure and activation, always present. |
| Scherer and Moors 2019, appraisal checks | CONFIRMED as a paper [A]; list of checks confirmed from Moors et al. 2013 [F] | Annu Rev Psychol 70:719-745. The 2019 full text would not load. |
| Barrett et al. 2025, dispute is open | CONFIRMED [F, first third] | But this is one side's paper. It says the two theories are "intrinsically irreconcilable", which is stronger than "open". |
| Barrett and Simmons 2015, body state is prediction constrained by signals | CONFIRMED [F] with a correction | It is a proposed model (EPIC). The authors say it still needs testing. GPT wrote it as fact. |
| Sterling 2012, regulation is anticipatory | CONFIRMED [A] | Physiol Behav 106(1):5-15. |
| "About 80% of emotions back to baseline within an hour" (diary study) | NOT FOUND | Not in Verduyn and Lavrijsen 2015 [F, pp. 1-3], nor in the abstracts of Verduyn 2009 and 2011. Do not use this figure. |
| Important or intense events last longer; same-valence thoughts prolong | CONFIRMED [A] | Verduyn et al. 2009; Verduyn et al. 2011 (three of four emotions). |
| 2022 systematic review of mood-congruent memory | CONFIRMED [F, first quarter] | Faul and LaBar, Psychol Rev, online 2022, print 2023. The "spiral" is the authors' suggestion, not a tested result. |
| Berridge 2023, wanting can detach from liking | CONFIRMED [A] | Trends Cogn Sci 27(10):932-946. |
| Schultz 2016, prediction error = received minus predicted, a learning signal | CONFIRMED [F] | The paper does not discuss pleasure. "Not pleasure" is GPT's inference, supported by Berridge. |
| Reappraisal and resilience r = 0.47, 55 studies, 29,824 people (2024) | CONFIRMED [A] | Stover et al., Clin Psychol Rev 110:102428. 64 samples. Correlational. |
| Self-determination theory: three needs, with criteria | CONFIRMED [F] | Nine criteria: five basic, four associated. Read in the 2020 journal paper by the same authors, not the handbook chapter GPT named. |
| Belongingness (Baumeister and Leary) | CONFIRMED [A] | Psychol Bull 117(3):497-529. |
| Maslow's ordering is not established | NOT VERIFIED | Tay and Diener 2011 [A] shows needs relate to well-being separately; the abstract as read does not settle ordering. |

## Q1. Core affect, appraisal, constructed emotion

**Settled.** Feeling good or bad and feeling activated or calm are a constant background state, distinct from an
emotional episode (Russell and Barrett 1999). An episode has a cause and unfolds in parts.

**Appraisal theories** say the layer in between assesses what an event means for the person's concerns. Moors,
Ellsworth, Scherer and Frijda (2013) [F] report wide agreement on a core set: goal relevance, goal congruence
(does it help or block), certainty, coping potential or control, and agency (who caused it). Some theories add
novelty, expectedness, urgency, fairness and fit with one's norms. Two points GPT did not make:

- Appraisal is defined against **concerns**: needs, attachments, values, current goals, beliefs. It needs to know
  what the person cares about. A drive total alone does not carry that.
- Appraisal is not one mechanism. The paper describes rule-based, associative (learned) and sensory-motor
  (unlearned) routes, and says appraisal "often proceeds automatically". It can also be slow and deliberate.

**Constructed emotion** (Barrett et al. 2025) says an emotion category is built on the spot from prediction, body
signals, context and learned concepts. Pleasant and unpleasant are not properties of a signal alone.

**Contested.** Whether named emotions are natural kinds. Whether appraisal causes the other parts or is one part
among them (Moors et al. list this as unresolved). Whether checks run in sequence or in parallel.

## Q2. Interoception, allostasis, setpoints

**Settled.** The body regulates ahead of need, not only after an error (Sterling 2012; Schulkin and Sterling 2019
[A]). Chronic adjustment has a cost, called allostatic load: wear from repeated or prolonged adaptation (McEwen
2006 [A]).

**One theory's view.** That felt body state is mostly the brain's prediction, corrected by signals (Barrett and
Simmons 2015). Proposed, not established.

**What GPT missed.** The drive formula under study comes from homeostatic reinforcement learning (Keramati and
Gutkin 2014 [F, first half]). In that model:

- Drive is distance from a setpoint. Reward is the *drop* in drive an outcome causes.
- The setpoint is **fixed**. The authors name an adaptive setpoint as future work, linked to tolerance and addiction.
- The model can learn to act ahead of a predicted challenge, so anticipation does not require a moving setpoint.
- The authors say it "only applies to rewards that have a corresponding regulatory system". They state that social
  and novelty rewards are not covered.

So the source model was built for regulated body variables such as temperature and glucose. Applying it to
coherence, warmth and novelty goes beyond what its authors claim.

Juechems and Summerfield (2019) [A] argue the wider case: animals track current and desired states on several
dimensions and act to close the gap. That supports the general shape, as an opinion paper.

## Q3. Mood against emotion

**Settled.** Emotion episodes vary from seconds to hours or longer. Importance and starting intensity lengthen
them. Same-valence thinking and rumination prolong them (Verduyn 2009, 2011; Verduyn and Lavrijsen 2015). Sadness
lasted longest of 27 emotions in recalled episodes.

**Mood-congruent recall** is real but not universal: 41 of 66 encode-and-retrieve experiments found it for at least
one mood; 24 found nothing (Faul and LaBar). Recall of opposite-mood material also occurs and looks like repair,
more so in people who regulate well.

**What GPT missed.** Mood can be modelled as a running average of recent *surprises*, not of outcomes (Eldar,
Rutledge, Dolan and Niv 2016 [F]). Momentary happiness tracked prediction errors, not earnings, replicated in
18,420 people (Rutledge et al. 2014 [A]). In this account mood then biases how the next outcome is perceived, which
makes a feedback loop. The authors tie that loop to instability and to persistent low mood. Emotional inertia,
feelings that resist change, goes with low self-esteem and depression (Kuppens et al. 2010 [A]).

**Contested.** The spiral is modelled and suggested, not shown directly.

## Q4. How affect changes cognition

**Settled in outline.** Emotions change judgement and choice in regular ways (Lerner et al. 2015 [A], a review of
35 years). Arousal sharpens the contest between items: what already has priority is remembered better, the rest
worse (Mather and Sutherland 2011 [A]).

**Affect as information** (Schwarz 2010 draft chapter [F, pp. 3-5]; Schwarz and Clore 1983). People consult their
feeling as evidence about the thing being judged. In the original studies the effect of a sad mood on rated life
satisfaction disappeared once people attributed the mood to an irrelevant cause. Two consequences: the path from
feeling to judgement is an inference, and its effect depends on what the feeling is taken to be about.

**Affect from rate of progress** (Carver and Scheier 1990 [S only]). A second loop watches how fast a gap is
closing. Slower than expected gives negative feeling and more effort; faster gives positive feeling and coasting.
This is the closest human account of a change-in-drive signal. Note it compares the rate to an *expected* rate.

**Contested.** Direction of effects on effort. GPT's "no simple rule" stands; I could not open a primary source on
mood and effort.

## Q5. Wanting, liking, learning, drive

**Settled.** Dopamine neurons signal received minus predicted reward (Schultz 2016). Wanting can separate fully
from predicted enjoyment (Berridge 2023).

**What GPT missed.**
- Drive reduction and prediction error are joined in Keramati and Gutkin: reward is drive reduction, and learning
  runs on its prediction error. They are not rivals inside that model.
- Curiosity does not fit a fixed setpoint. Preference peaks at intermediate novelty and falls off on both sides
  (Kidd and Hayden 2015 [F]). Gottlieb et al. (2013) [F] note the reference point for information seeking is not
  known in advance; learning progress is a candidate signal.
- Panksepp's SEEKING system is an appetitive state that energises approach in general, not a deficit in one
  variable (Alcaro, Huber and Panksepp 2007 [A]).

## Q6. Regulation and recovery

**Settled.** Reappraisal goes with resilience (r = 0.47, correlational). Experiments show it also works causally,
with a smaller effect: d = 0.36 across the cognitive-change studies in 306 comparisons (Webb, Miles and Sheeran
2012 [A]). GPT gave only the correlation.

**One theory's view.** A generally non-negative appraisal style is the common mechanism of resilience (Kalisch et
al. 2015 [A]). Resilience is a different path from recovery: many people show only brief, minor disruption after
loss (Bonanno 2004 [A]).

**Supports GPT.** Return to a fixed baseline is not the test of health. Setpoints of well-being can shift (Diener
et al. 2006 [A]).

## Q7. Basic needs

**Settled within self-determination theory.** Three needs: autonomy, competence, relatedness. A candidate must be
psychological, essential (satisfaction helps *and* frustration harms), inherent, distinct, universal; and also
pervasive, content-specific, directional and explanatory (Vansteenkiste, Ryan and Soenens 2020 [F]).

**How candidates fared (same paper).**
- Novelty and novelty-variety: passed first tests. Doubts remain on universality (people differ in how much they
  want novelty) and on whether effects last.
- Morality: passed first tests.
- Beneficence: satisfaction helps, but frustration added nothing beyond the three needs. Classed as a well-being
  enhancer, not a need.
- Self-esteem, meaning, self-actualisation: classed as **outcomes** of need satisfaction, not needs.
- Security: a substitute that becomes salient when real needs are frustrated.

**Contested.** The list itself. No theory-neutral list exists.

## A. Setpoints: evidence for the founder call

1. **Fixed is the source model's own choice**, made for body variables with a real regulator. Its authors flag
   adaptive setpoints as an open extension.
2. **Targets that move with predicted demand** are the allostasis position. It is well supported for physiology.
   It needs a prediction of demand; it is not the same as drifting toward recent values.
3. **A target set at the variable's own typical value is adaptation level.** The human literature on this is the
   hedonic treadmill: lottery winners were no happier than controls (Brickman et al. 1978 [A]). The revised view
   (Diener et al. 2006) says set points are not neutral, there are several, and they can move. The lesson for a
   median setpoint: it makes the usual state read as "no deficit" by construction. The signal then measures how
   unusual things are, not how good they are. A chronic shortage becomes invisible once it is typical.
4. **A setpoint that tracks recent experience can drift into pathology.** Koob and Le Moal (2001) [A] describe
   addiction as a chronic shift of the reward set point.
5. **Human feeling tracks surprise and rate more than level** (Rutledge 2014; Eldar 2016; Carver and Scheier).
   The reference is an expectation.

Options this leaves, without choosing: (a) fixed targets justified one variable at a time by what the variable is
for, not by its median; (b) adaptive targets, accepting that tonic valence then means "unusual" and adding a guard
against drift; (c) targets that move with predicted demand, which needs a demand model; (d) keep level and change
as two signals, with change measured against an expected rate. A separate question the literature raises: whether
novelty belongs in a setpoint scheme at all.

## B. The five variables: evidence for the founder call

| Variable | Closest human construct | Literature treats it as | GPT said | Check |
|---|---|---|---|---|
| Relational warmth | Relatedness; need to belong | A need. Strongest case of the five. The 2020 paper defines relatedness as "warmth, bonding, and care". | Need | Agrees |
| Novelty | Novelty need candidate; curiosity | A candidate need, not admitted. In curiosity research, an intrinsic reward with a preferred middle band and no fixed reference point. | Appetite | Roughly right. The band shape is supported. The fixed setpoint is not. |
| Vitality | Subjective vitality | An **outcome**: Ryan and Frederick (1997) [A] call it a reflection of well-being. If the variable reads physical energy, it is a physical need, which the theory keeps separate. | Resource | Partly wrong. Outcome is the better-sourced label. |
| Coherence | Meaning; the organism's pull toward integration | An outcome and a tendency. The 2020 paper lists meaning among outcomes of need satisfaction. Meaning is common (Heintzelman and King 2014 [A]). | Organising function | Agrees, with the addition that it is an outcome. |
| Commitment integrity | Goal progress monitoring; autonomy (acting as self-endorsed); morality candidate | A self-regulation monitor. In Carver and Scheier the feeling comes from the *rate* of progress, not the level. It also touches autonomy and the morality candidate. | Property of self-regulation | Agrees, but incomplete. |

Three things follow from the sources. One of five is a clear need. Two of five (coherence, vitality) are treated
as results of need satisfaction, so summing them with needs may count the same thing twice. And the two
best-supported needs other than relatedness, **competence and autonomy, have no counterpart** in the five.

## Summary table

| Question | Settled | Contested | Bearing on founder calls (plan section 7) |
|---|---|---|---|
| 1 Core affect, appraisal | Core affect is not emotion. Appraisal has an agreed core set of checks, defined against concerns, and runs on several mechanisms. | Natural kinds; whether appraisal causes or accompanies; order of checks. | Call 4: the literature describes both automatic and deliberate routes, so "both" matches it. Appraisal needs access to what he cares about, not only the drive. |
| 2 Allostasis | Regulation anticipates. Chronic adaptation costs. | Felt body state as prediction (a model). | Call 3: fixed setpoints are the source model's choice for body variables only. |
| 3 Mood | Duration varies with importance and rumination. Congruent recall is common, not universal. | The spiral; mood as averaged surprise. | Call 3: a level-only signal lacks what human mood tracks. Call 2: watch the recall loop. |
| 4 Affect on cognition | Affect changes judgement, memory, choice. Effects depend on what the feeling is attributed to. | Direction of effort effects. | Call 5: in people the concern arrives as a feeling about something, and its effect changes with attribution. That is evidence about form, not a ruling. |
| 5 Wanting, learning | Prediction error is a learning signal. Wanting separates from liking. | Whether novelty is a drive. | Call 2: novelty is outside the source model's stated scope. The unread change signal has a human analogue only when compared to an expected rate. |
| 6 Regulation | Reappraisal helps, by correlation and by experiment. Baselines can shift. | One common mechanism of resilience. | Call 4: revising a reading after new information is a measured human function. |
| 7 Needs | Three needs with nine criteria in one theory. Meaning and self-esteem are outcomes there. | The list. Novelty and morality pending. | Call 2: the five mix one need, one candidate, two outcomes and one monitor; competence and autonomy are absent. Call 1: no bearing found. |

## Could not source

- The "80% within an hour" figure. A search result attributes other duration figures to Scherer et al. 2004; not opened.
- Scherer and Moors 2019 full text; the component process model's exact sequence of checks.
- Carver and Scheier 1990 full text (search result only).
- Solomon and Corbit 1974 opponent-process (record has no abstract). Helson's adaptation-level theory itself.
- GPT's claim that some variables have no moving target, and its three interoception measures (accuracy,
  sensibility, awareness).
- Primary sources on mood and effort, and on mood and attention breadth.
- Whether Maslow's ordering fails.
- Martela and Ryan 2020, Prentice et al. 2020, González-Cutre et al. 2020: read only as reported in Vansteenkiste et al. 2020.
- Whether the Schwarz and Clore weather result has replicated. Not checked.

## References

- Alcaro, Huber, Panksepp (2007). Behavioral functions of the mesolimbic dopaminergic system. Brain Res Rev 56(2):283-321. [A, Europe PMC]
- Bagheri, Milyavskaya (2019/2020). Novelty-variety as a candidate basic psychological need. PsyArXiv doi:10.31234/osf.io/jv5d7. [A]
- Barrett, Atzil, Bliss-Moreau et al. (2025). The theory of constructed emotion: more than a feeling. Perspect Psychol Sci 20(3):392-420. https://pmc.ncbi.nlm.nih.gov/articles/PMC12164598
- Barrett, Simmons (2015). Interoceptive predictions in the brain. Nat Rev Neurosci 16(7):419-429. https://pmc.ncbi.nlm.nih.gov/articles/PMC4731102/
- Baumeister, Leary (1995). The need to belong. Psychol Bull 117(3):497-529. [A]
- Berridge (2023). Separating desire from prediction of outcome value. Trends Cogn Sci 27(10):932-946. https://www.sciencedirect.com/science/article/pii/S1364661323001754 [A; publisher page blocked]
- Bonanno (2004). Loss, trauma, and human resilience. Am Psychol 59(1):20-28. [A]
- Brickman, Coates, Janoff-Bulman (1978). Lottery winners and accident victims. J Pers Soc Psychol 36(8):917-927. [A]
- Carver, Scheier (1990). Origins and functions of positive and negative affect: a control-process view. Psychol Rev 97:19-35. [S]
- Diener, Lucas, Scollon (2006). Beyond the hedonic treadmill. Am Psychol 61(4):305-314. [A]
- Eldar, Rutledge, Dolan, Niv (2016). Mood as representation of momentum. Trends Cogn Sci 20(1):15-24. https://pmc.ncbi.nlm.nih.gov/articles/PMC4703769/
- Faul, LaBar (2022/2023). Mood-congruent memory revisited. Psychol Rev 130(6):1421-1456. https://pmc.ncbi.nlm.nih.gov/articles/PMC10076454
- Gottlieb, Oudeyer, Lopes, Baranes (2013). Information seeking, curiosity and attention. Trends Cogn Sci. https://pmc.ncbi.nlm.nih.gov/articles/PMC4193662/
- Heintzelman, King (2014). Life is pretty meaningful. Am Psychol 69(6):561-574. [A]
- Juechems, Summerfield (2019). Where does value come from? Trends Cogn Sci 23(10):836-850. [A]
- Kalisch, Müller, Tüscher (2015). A conceptual framework for the neurobiological study of resilience. Behav Brain Sci 38:e92. [A]
- Keramati, Gutkin (2014). Homeostatic reinforcement learning for integrating reward collection and physiological stability. eLife 3:e04811. https://pmc.ncbi.nlm.nih.gov/articles/PMC4270100/
- Kidd, Hayden (2015). The psychology and neuroscience of curiosity. Neuron 88(3):449-460. https://pmc.ncbi.nlm.nih.gov/articles/PMC4635443/
- Koob, Le Moal (2001). Drug addiction, dysregulation of reward, and allostasis. Neuropsychopharmacology 24(2):97-129. [A]
- Kuppens, Allen, Sheeber (2010). Emotional inertia and psychological maladjustment. Psychol Sci 21(7):984-991. [A]
- Lerner, Li, Valdesolo, Kassam (2015). Emotion and decision making. Annu Rev Psychol 66:799-823. [A]
- Mather, Sutherland (2011). Arousal-biased competition in perception and memory. Perspect Psychol Sci 6(2):114-133. [A]
- McEwen (2006). Protective and damaging effects of stress mediators: central role of the brain. Dialogues Clin Neurosci 8(4):367-381. [A]
- Moors, Ellsworth, Scherer, Frijda (2013). Appraisal theories of emotion: state of the art and future development. Emotion Review 5(2):119-124. https://archive-ouverte.unige.ch/unige:97856
- Russell, Barrett (1999). Core affect, prototypical emotional episodes, and other things called emotion. J Pers Soc Psychol 76(5):805-819. PubMed 10353204. [A]
- Rutledge, Skandali, Dayan, Dolan (2014). A computational and neural model of momentary subjective well-being. PNAS 111(33):12252-12257. [A]
- Ryan, Frederick (1997). On energy, personality, and health: subjective vitality. J Pers 65(3):529-565. [A]
- Scherer, Moors (2019). The emotion process: event appraisal and component differentiation. Annu Rev Psychol 70:719-745. doi:10.1146/annurev-psych-122216-011854. [A]
- Schulkin, Sterling (2019). Allostasis: a brain-centered, predictive mode of physiological regulation. Trends Neurosci 42(10):740-752. [A]
- Schultz (2016). Dopamine reward prediction error coding. Dialogues Clin Neurosci 18(1):23-32. https://pmc.ncbi.nlm.nih.gov/articles/PMC4826767/
- Schwarz (2010 draft; published 2012). Feelings-as-information theory. In Handbook of Theories of Social Psychology. https://dornsife.usc.edu/norbert-schwarz/wp-content/uploads/sites/231/2023/11/schwarz_feelings-as-information_7jan10.pdf
- Sterling (2012). Allostasis: a model of predictive regulation. Physiol Behav 106(1):5-15. PubMed 21684297. [A]
- Stover, Shulkin, Lac, Rapp (2024). A meta-analysis of cognitive reappraisal and personal resilience. Clin Psychol Rev 110:102428. PubMed 38657292. [A]
- Tay, Diener (2011). Needs and subjective well-being around the world. J Pers Soc Psychol 101(2):354-365. [A]
- Vansteenkiste, Ryan, Soenens (2020). Basic psychological need theory: advancements, critical themes, and future directions. Motiv Emot 44:1-31. https://selfdeterminationtheory.org/wp-content/uploads/2020/03/2020_VansteenkisteRyanSoenens_BPNSIntro_MOEM.pdf
- Verduyn, Delvaux, Van Coillie, Tuerlinckx, Van Mechelen (2009). Predicting the duration of emotional experience. Emotion 9(1):83-91. [A]
- Verduyn, Van Mechelen, Tuerlinckx (2011). The relation between event processing and the duration of emotional experience. Emotion 11(1):20-28. [A]
- Verduyn, Lavrijsen (2015). Which emotions last longest and why. Motiv Emot 39:119-127. https://ppw.kuleuven.be/okp/_pdf/Verduyn2015WELLA.pdf
- Webb, Miles, Sheeran (2012). Dealing with feeling: a meta-analysis. Psychol Bull 138(4):775-808. [A]
