# Phase R brief 1: self-initiated action when nothing external prompts

Plan: `docs/staged/spark_and_loops.md` section 8 topic 1. Written 2026-11-24. Informs Q2 and Q7 (touches Q3).

**Verification level.** Every cited source below was opened by me (URLs in the list at the end). For most journal papers the page I could read was the abstract, so claims are limited to what the abstract says. Anything I could not open or that came only from a search snippet is marked UNVERIFIED. None of this is evidence that Du needs human-style drives; it is a map of competing explanations and where each one stops transferring.

## (a) Established versus contested

**Reasonably established (abstract level).**
- People's minds drift off the present task very often: a smartphone sampling study found drifting to absent or hypothetical situations nearly as frequent as being on task [S4]. Mind-wandering is not purely a failure; it has costs and has been linked to future planning and creativity [S5], and in one study it was mostly future-directed and often autobiographical planning [S6].
- External rewards tied to a task lower later free-choice engagement with it, per a 128-study meta-analysis; positive feedback raised it [S2]. Intrinsic motivation is tied by SDT to needs for autonomy, competence and relatedness [S1].
- Boredom has been proposed to push a person toward new goals when the current one stops paying; the authors themselves call the evidence limited [S7].
- A normative account exists in which seeking reward equals keeping internal variables near set points, so need states can drive action without any external prompt [S8].

**Contested or unresolved.**
- What counts as intrinsic motivation: Oudeyer and Kaplan argue the psychological definitions are not operational and sometimes inconsistent [S3]. Kidd and Hayden say curiosity has no agreed definition and recommend studying information-seeking in context [S9]. Gottlieb and Oudeyer separate sampling (reducing uncertainty on a known task) from open-ended search, and say both depend on individual preferences about cognitive states [S10].
- Mind-wandering is not one thing: it splits into intentional and unintentional kinds, and earlier findings may need re-reading in that light [S11, S12].
- Whether idleness is aversive: one paper reports people prefer doing something, even a mild shock, to sitting with their thoughts [S13]; a published commentary argues the same data show thinking rated near neutral and shocks rare and mild [S14].
- Timing of a spontaneous act under weak drive: a stochastic-accumulator model says the moment of crossing a threshold is mostly set by background noise, and offers this as an alternative to reading the readiness potential as planning [S15]. It is a model that fits data, not a settled account of volition.
- The link from spontaneous thought to an act. I found no verified source that explains the conversion step. Christoff and colleagues frame spontaneous thought by its dynamics and its relation to large-scale networks [S16], but the abstract says nothing about what converts a thought into an act. Their claim about automatic and deliberate constraints was only in a search snippet: UNVERIFIED.

## (b) Candidate mechanisms in Du, as competing options

Du: idle thought about every 40 s, stateless between calls, `hands_trace.jsonl` rows carrying `intention`, `act_kind`, `acted`.

| Mechanism | Source family | Where it would sit in Du | Transfer limit |
|---|---|---|---|
| M1 Accrued pressure crosses a threshold (boredom, need, curiosity gap) | SDT/need states [S1, S8]; boredom as goal-switch push [S7]; Generative Agents trigger reflection when summed importance passes 150, about 2 to 3 times a day [S17] | a counter in `core/boredom.py` or a loop's salience; only the crossing costs a model call | Human needs rest on a body and on relatedness; Du has no set points except ones we author. An authored threshold is system-authored provenance (plan Q3 second axis) however it is worded. |
| M2 Noise crossing a weak-drive threshold | [S15] | the idle thought's own sampling randomness decides which tick acts | Motor timing task in humans; shows only that no deliberate trigger is needed, not that Du acts this way. |
| M3 Content carries the act (an open, specific, forward-looking thought) | [S6, S5] | the thought's own `intention` field and open step | Planning findings are about autobiographical goals; Du's thoughts are generated text, and its "goals" are prompt-conditioned. |
| M4 Aversion to doing nothing | [S13], disputed by [S14] | would be a gate on idleness | Weakest transfer: needs an affect that makes idleness costly. Du has none unless authored. |

Relevance to D-1034: M2 and M3 need no authored imperative at all. M1 can stay compliant only if the accrued state is delivered as salience, not as a "do X" line. The undermining result [S2] is a human finding, but it is the closest empirical analogue to why an outside imperative may replace self-direction rather than add to it; treat as a hypothesis for Du, not a result.

## (c) One prediction Du's own logs can test

Store: `data/hands_trace.jsonl` (70,262 rows, 2026-08-22 to 2026-11-24). Define a thought as acting if `acted` is non-empty. Compute the probability that the next thought acts, as a function of how many consecutive non-acting thoughts precede it, within day and restart-epoch strata, against a permutation null that shuffles `acted` within day.
- M1 (pressure accumulates) predicts the hazard rises with run length.
- M2 predicts a flat hazard.
- M3, or a regime/burst structure, predicts a flat or falling hazard, and a higher hazard when `intention` is non-empty.

A quick, unstratified descriptive pass I ran (not a test): 15,631 of 70,262 rows have `acted` non-empty (22%). The hazard falls with run length: 0.27 after zero non-acting thoughts, about 0.23 at runs of 3 and 4, 0.19 at 5 to 9, 0.16 at 10 to 19, 0.11 at 20 or more. Rows with a non-empty `intention` act more often (0.39) than rows without (0.22), though only 2,830 rows have an intention. This is confounded by gate periods, outages and restarts, so it only says plain accumulation looks unsupported in the raw log, and the stratified run could reverse it. Refutation rule: a positive slope with an interval excluding zero after stratifying revives M1.

## (d) Questions informed

- **Q2:** the main input; M1 versus M2 versus M3 are separable in the logs, and the answer decides whether an accrued state is needed at all.
- **Q7:** under M1 and M2 the spark itself costs no model call between crossings, and cadence only sets the hazard per tick; Generative Agents' trigger fires a few times a day, far below one per 40 s [S17], an option to compare, not a target.
- **Q3 (indirect):** M1's threshold is the "trigger provenance" issue.

## Not verified by me (UNVERIFIED)

Hull-style drive-reduction theory; Loewenstein/Berlyne information-gap accounts (not fetched); a boredom and exploration paper by Geana and colleagues (title search returned no record); the label "learning progress" for a category of the Oudeyer-Kaplan typology (search snippet only); Christoff's automatic/deliberate constraints (snippet only); any default-mode-network claim that a particular network turns drifting into action.

## Sources (opened 2026-11-24; abstract level unless noted)

Europe PMC REST base: `https://www.ebi.ac.uk/europepmc/webservices/rest/search?...&resultType=core&format=json`
- S1 Ryan & Deci 2000, Contemp Educ Psychol: query `TITLE:"Intrinsic and Extrinsic Motivations" AND AUTH:"Ryan" AND PUB_YEAR:2000`
- S2 Deci, Koestner, Ryan 1999, Psychol Bull: query `TITLE:"A meta-analytic review of experiments examining the effects of extrinsic rewards"`
- S3 Oudeyer & Kaplan 2007: query `TITLE:"What is intrinsic motivation" AND AUTH:"Oudeyer"` (the PMC page itself would not load)
- S4 Killingsworth & Gilbert 2010: query `TITLE:"A wandering mind is an unhappy mind"`
- S5 Smallwood & Schooler 2015, Annu Rev Psychol: query `TITLE:"science of mind wandering" AND AUTH:"Smallwood"`
- S6 Baird, Smallwood, Schooler 2011: query `TITLE:"Back to the future" AND TITLE:"autobiographical planning"`
- S7 Bench & Lench 2013: query `TITLE:"function of boredom" AND AUTH:"Bench"`
- S8 Keramati & Gutkin 2014, eLife: query `TITLE:"Homeostatic reinforcement learning for integrating reward collection and physiological stability"`
- S9 Kidd & Hayden 2015, Neuron: query `TITLE:"The psychology and neuroscience of curiosity"`
- S10 Gottlieb & Oudeyer 2018: query `TITLE:"Towards a neuroscience of active sampling and curiosity"`
- S11 Seli et al. 2018, Trends Cogn Sci: query `TITLE:"Mind-wandering as a natural kind"`
- S12 Seli et al. 2016: query `TITLE:"Mind wandering" AND TITLE:"intention" AND AUTH:"Seli"`
- S13 Wilson et al. 2014, Science: query `EXT_ID:24994650 AND SRC:MED`
- S14 Fox, Thompson, Andrews-Hanna, Christoff 2014: `https://www.frontiersin.org/articles/10.3389/fpsyg.2014.01427`
- S15 Schurger, Sitt, Dehaene 2012, PNAS: query `TITLE:"accumulator model for spontaneous neural activity"`
- S16 Christoff et al. 2016, Nat Rev Neurosci: query `EXT_ID:27654862 AND SRC:MED`
- S17 Park et al. 2023, Generative Agents (full text, first 100k characters): `https://ar5iv.labs.arxiv.org/html/2304.03442`; abstract at `https://arxiv.org/abs/2304.03442`
