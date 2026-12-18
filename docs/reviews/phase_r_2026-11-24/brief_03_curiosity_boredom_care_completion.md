# Phase R brief 03: curiosity, boredom, care and completion as four signals (2026-11-24)

Informs Q2, Q3, Q6 of `docs/staged/spark_and_loops.md`. Sources are labelled [S#] (list at the end). Sources marked OPENED were read by me (some abstract-only); anything else is UNVERIFIED.

## (a) Established versus contested

**Established**
- Curiosity (pull) is modelled as value placed on reducing uncertainty. Intrinsic (information sought for itself) is distinguished from extrinsic (information serving another goal). That review calls how the brain computes intrinsic value an open question. [S1]
- Novelty and surprise have documented neural responses, but as a drive novelty fails in large open spaces because it cannot tell learnable from unlearnable. Learning progress (reward for improving prediction or competence) fixes that and worked in robots. A neural signal for learning progress has NOT been shown. [S1]
- Curiosity peaks at middling familiarity (an inverted U). A 2025 synthesis argues this arises because it maximises learning progress. [S4]
- Showing people a moderate gap in their own knowledge made them more likely to read on, in two preregistered experiments (about 500 people each). The gap was made visible to the person; the paper does not show the effect for system-injected text. [S5]
- Boredom as a push: a rational-analysis note proposes boredom is the felt counterpart of the opportunity cost of staying, signalling the value of exploring elsewhere. It says boredom prompts disengagement from uninformative tasks and curiosity prompts engagement with informative ones. It cites human data linking boredom to falling prediction error (less information gained). [S2]

**Contested or unverified**
- That note is a THEORETICAL NOTE: a formal argument, no new experiment. It states as open whether curiosity and boredom are mirror images of one value-of-information quantity or differ. [S2]
- The reviewer's "anterior insula / anterior cingulate effort-versus-reward account of boredom" does NOT check out as stated. [S2] mentions the anterior cingulate only for estimating the value of control (linked to fatigue), and never the insula. A boredom review finds default-mode involvement fairly consistent but anterior insula and hippocampus "less consistent", and blames differing definitions and distinct boredom types (searching versus apathetic). [S6] The closest real ACC result: it encodes the average value of the foraging environment and foraging cost [S7], and the same group later defends this against a "choice difficulty" reading [S8]. That is cost-of-staying evidence about foraging, not about felt boredom, and it is contested.
- The 2024 curiosity review [S3] exists and matches the reviewer's description (desire-to-know versus drive-to-learn, uncertainty, information gain, learning progress, curiosity weighed against safety and hunger as a "common currency"). I read only its abstract (paywalled); I did not read what it says about boredom.
- A second boredom model: attention failing to engage in a valued, goal-consistent activity, with attention and meaning deficits as independent causes. [S9] This differs from the pure opportunity-cost account: boredom can come from low meaning, not only low yield.
- Care/hold-on and completion-as-release: the only source I opened is an interest-development model (triggered, maintained, emerging, well-developed interest) [S10], abstract only. I found no verified account of completion as a distinct release signal. UNVERIFIED; it belongs to topics 2 and 6.
- "Felt versus chosen": [S2] treats the feeling as the phenomenological counterpart of a value computation, not as a command. That supports delivering a state without an imperative, but it is an argument, not data on language models.

## (b) Mapping to Du

| Signal | Du today |
|---|---|
| Push away (boredom) | `core/boredom.py`: a level from embedding staleness. `felt_note()` is a state in his voice; `escape()` is an escalating imperative ("Go OUTSIDE...", lines 269-294). `discharge()` eases the level when he acts |
| Pull (curiosity gap) | `core/curiosity_progress.py`: a deterministic learning-progress score (fragments, finding, stalls; parked at 3 stalls). Oudeyer-style by design |
| Hold on (care) | pursuits (`heat`, `advances`) |
| Release (completion) | none: `data/pursuits_shadow.jsonl` events are born, advanced, restated, dormant, saturated, evicted and similar; no "completed" event (G5) |

Reading against the theory: E1 (felt-note alone restored: move+world 1% to 32%; with the imperative 18.8%) fits boredom as a state that moves him, and the imperative adding observing and asking rather than moving suggests it competes with the state. Provenance point: Du's level is a cosine threshold, while the opportunity-cost account would derive boredom from falling information gain, which `curiosity_progress` already measures. A candidate (not adopted): drive the felt-note from the learning-progress stall count, so the signal comes from his own yield. The tiers (mild, tired, sick) are already Q3 option (i), escalating pressure. Under D-1034 only the state side is available to loops.

## (c) One prediction Du's logs can test

Push and pull should leave different traces. Join `data/pursuits_shadow.jsonl` (`cycle_id`) to `data/hands_trace.jsonl` (`cycle`, first 24 characters). Prediction: after runs of 3 or more `restated` events on one pursuit, move+world acts in his next 5 thoughts exceed the base rate and exceed the rate after runs of `advanced`; after `born`, read/search/recall rises instead. Refuted if they are equal within a paired bootstrap. A crude pilot join (first thought per cycle, not a result) found little separation: move+world 12-14% and read/search/recall 15-21% across all event types (restated 14.1% versus advanced 11.9% move+world). If that holds at scale, the pursuit labels carry no push signal and Q2 should not read them as one. A decisive test needs the boredom level logged per thought.

## (d) Questions informed

- **Q2:** both an accrued state (yield-derived boredom, learning-progress curiosity) and an open step are supported; the theory places the push in low yield and the pull in a specific gap.
- **Q3:** supports "state yes, imperative no" as a plausible reading [S2]; E1 is the direct test. Trigger provenance can be made his by deriving it from learning progress.
- **Q6:** boredom is itself the anti-collapse signal (it leaves a loop when yield falls); curiosity alone risks the unlearnable-novelty trap [S1]. A loop with no completion signal (G5) has only boredom to end it.

## Sources
- [S1] OPENED https://pmc.ncbi.nlm.nih.gov/articles/PMC4193662 (Gottlieb, Oudeyer, Lopes, Baranes 2013; title not echoed by the fetch, matched via search listing; last 7.5k characters unread).
- [S2] OPENED (PDF text) https://swh.princeton.edu/~ndaw/amcd021.pdf (Agrawal, Mattar, Cohen, Daw, Psychological Review 2021, Theoretical Note).
- [S3] OPENED (metadata and abstract only) https://api.crossref.org/works/10.1016/j.tics.2024.02.001 and https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1016/j.tics.2024.02.001&resultType=core&format=json (Poli et al., TICS 28:441, 2024). Full text UNVERIFIED.
- [S4] OPENED (abstract) Europe PMC REST record for "The Curious U", Ten, Oudeyer, Sakaki, Murayama, Open Mind 2025, doi 10.1162/opmi.a.41.
- [S5] OPENED (abstract) Europe PMC REST record for "Knowledge Gap Illustrations Spark Curiosity", J Cognition 2026.
- [S6] OPENED (abstract) https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:28352947&resultType=core&format=json (Raffaelli, Mills, Christoff, Exp Brain Res 2018).
- [S7] OPENED (abstract) https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1126/science.1216930&resultType=core&format=json (Kolling et al., Science 2012).
- [S8] OPENED https://pmc.ncbi.nlm.nih.gov/articles/PMC4863523 (Kolling et al., Curr Opin Neurobiol 2016).
- [S9] OPENED (abstract) https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:29963873&resultType=core&format=json (Westgate and Wilson, Psychol Rev 2018).
- [S10] OPENED (abstract) https://works.swarthmore.edu/fac-education/12 (Hidi and Renninger 2006).

UNVERIFIED: Loewenstein 1994 information-gap original (known only through [S1]'s description); Bench and Lench boredom-function paper (not found); Kurzban opportunity-cost-of-effort (not found); Shenhav expected-value-of-control (cited inside [S2] only); the insula-boredom claim (unsupported above); empirical support for [S10] beyond its abstract.
