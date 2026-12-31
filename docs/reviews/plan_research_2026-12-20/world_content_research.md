# World content: the research behind the area (2026-12-20)

Research only. Nothing was built, run or changed apart from this file.

**Labels.** V = verified (I read it in the audit files or a page I opened). S = seen in a web search result only, page not opened. I = inferred. U = unknown.
Repository facts come from the audit files in `docs/reviews/plan_audit_2026-12-20/`; a second pass re-checked some (see Checked, at the end).
**Search limit.** The shared web search budget ran out partway. Problems 3, 4, 6 and 7 are thinner because of it (see the end).

## Plans covered
Rows with area "world content" in `plan_matrix.csv`: item and population factories, living world, sound world, wood upgrade, cat hole, cat overhaul, shelf gap, books have a place, garden (living, upgrade, audit), shore (creatures, upgrade), wood creatures, study upgrade, tide, weather, cat audit, factory candidates and census, world factories P0, epistemic substrate, world-material consolidation.

Founder's expectation (V, `master_by_idea.md`): "The world answers truly and never leads." Test: "No world line proposes an act; every act gets a consequence."

## Short answer
1. The founder's test is about the **world**. Several plan sheets test **Du** (does he sow, chop, name, hypothesise). Those are two different claims and need separate verdicts. (I)
2. I found nothing showing the idea "a truthful, consequential world" has failed. What has failed or cannot be read are several measures. (I)
3. The outside evidence does weaken one hope: that a language-model agent will find and use abilities, explore, or form hypotheses just because the world allows it. Plan for that not happening by itself. (I, from P2 and P4)
4. Some content is false (73 problem rows of 250 creature rows: 24 range, 20 major, 29 minor, V). "Answers truly" is failing now, and that is fixable without any research.

---

## P1. Does a richer world change what he thinks or does?
Plans: living world, garden, shore, wood, sound world, factories.

**State (V).** Built and on. Of the D-0885 uptake pair, T1 failed (49.5% against 80%); T1 tests whether the world text differs between two spots, not what Du takes up. T2, the word-overlap uptake read, shows none at 37 arrivals, under its own minimum of 40, so it is not yet adjudicated. Move share fell at 09-28 (boredom recalibration) and has partly come back. Sighting targets per species were never set.

**Established**
- Judging agent worlds by "believability" is weak. A 2025 review of generative agent-based models says validation is poor: 15 of 35 papers used only subjective validation, most used a single run, and none did the sensitivity analysis the authors consider necessary (V, opened: [Larooij et al.](https://arxiv.org/html/2504.03274v1)). It advises testing the parts that drive behaviour, not text style.
- Novelty alone is a bad driver: a novelty seeker can be captured by endless random variety ("noisy TV"). Learning-progress signals are the usual fix ([GRIMGEP and related, S](https://arxiv.org/pdf/2008.04388v3.pdf); [Learning Progress Monitoring, S](https://arxiv.org/html/2509.25438v1); [Oudeyer review, V abstract only](https://arxiv.org/abs/1802.10546)).

**Contested.** Whether environment richness by itself changes an LLM agent's behaviour. I opened no study that tests it. U.

**Measures**
- Misleads (I): word overlap after arrival. It counts echo, misses paraphrase and changed choices. One benchmark reports models show keyword repetition without deeper priming ([ImplicitMemBench, S](https://arxiv.org/pdf/2604.08064)).
- Better candidates (I): (a) does the next choice differ between arrivals where the place changed and where it did not; (b) offline paired replay of the same moment with and without the world line, several samples each; (c) sightings per species against a target written down first.
- (b) measures "can the line change the output". It does not show it did so in life.

**Against our approach.** Adding species adds variety, not learnable structure. If nothing he does changes what he later sees, more content may behave like the noisy TV: new and unlearnable. (I)

**Not considered.** Score content by whether it has learnable regularity (same creature, same place, same tide, so expectation can form and be broken). Count "expectation broken" events, not words.

**Recommendation.** Keep the idea. Read the pre-registered T2 once it reaches 40 arrivals (it is 3 short, so changing the measure first would be post-hoc). After that, stop using word overlap as uptake evidence; do not retire any plan. Write targets before the next read. Treat "the world is truthful and responds" as passed or failed separately from "he takes it up".

## P2. Abilities built and never used
Plans: wood (chop), garden (sow, stake, save seed), shore (sand writing, fire, cave, shellfish, dig), study (kettle, tea), books (carry), cat hole (door shut).

**State (V).** Several hands have never fired. Chop: 38 thought rows mention axe or chop, 0 match the chop grammar. Sow was blocked for months by a missing tin. Books: no take in 120 recent lack episodes. The shore/garden/wood deed floor (D-0455) has tripped for W43 to W50.

**These are four different causes, not one** (I)

| Cause | Example | What would show it |
|---|---|---|
| World blocked it | sow (tin missing) | refusal reasons |
| Words did not reach the hand | chop | intents that miss the grammar |
| No chance arose | cat hole, some sounds | count of chances |
| Chance, words ready, not chosen | carry a book | chances with no intent |

**Established**
- Language models alone propose actions poorly fitted to what is possible; robot work grounds them with learned "can this be done here" scores ([SayCan, V abstract](https://arxiv.org/abs/2204.01691)). Large text worlds have huge action spaces where few actions do anything ([S](https://arxiv.org/pdf/2303.09031.pdf)).
- Exploration does not come free. In bandit tests, models "do not robustly engage in exploration"; only GPT-4 with summarised history, step reasoning and a suggestive frame did ([Krishnamurthy et al., V](https://arxiv.org/html/2403.15371v3)). Bandits are not a living world, so carry over with care.
- Agents that do explore widely were given a driver for it: Voyager has an automatic curriculum and a skill library ([V abstract](https://arxiv.org/abs/2305.16291)). That curriculum is a form of leading.
- Acting on a held intention is hard for LLM agents: best score 65.1% F1, and no one method won across models ([PM-Bench, V abstract](https://arxiv.org/abs/2607.12385)).
- In people, if-then plans help act on goals, but the one meta-analysis opened here covers only the combined method (mental contrasting with if-then plans): g = 0.34, about 0.24 after bias correction ([Wang et al. 2021, V](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149892)).

**Dead ends** (I): waiting longer for a hand whose grammar never matches; reading "never fired" as "does not want to".

**Against our approach.** "No hints" removes the thing outside systems use to get actions used (action lists, affordance scores, curricula). Under that rule, low use of rare verbs is the expected result, not a surprise. (I) I opened no study comparing an LLM agent with and without an action list.

**Not considered**
- Honest affordance in the look answer: the world states what is there and what state it is in ("limbs still joined to the trunk"), without proposing an act. Founder's call where description becomes leading. D-0455 (founder) ruled no affordance nudge, so this needs his ruling first. Design writing separates an affordance (what can be done) from a signifier (a sign showing where to do it); Norman, via [Wikipedia, V](https://en.wikipedia.org/wiki/Affordance). State lines sit between the two.
- A shadow read of intents that nearly match a hand (the chop near misses), for all hands at once.
- A body-level route: a need that makes the deed matter (cold, hunger) before expecting it. Belongs with motor system and self-direction.
- A scripted non-LLM or bare-model player as a baseline: proves the hand is reachable.

**Recommendation.** Before any "park" or "build", run the four-cause sort above over every unused hand. Only the fourth row is evidence about Du.

## P3. Caring for a creature without being asked
Plans: cat overhaul, cat hole, cat audit.

**State (V).** Named Smoke-Root, bond 0.59. All fish tins empty, last fed 12-09, no order made. A world line said she had no name yet, shown 144 times before he named her. Gauge 0.52 against a target near 0.33, not readable while she starves (I).

**Established.** People bond with virtual and robot creatures; the support I found is weak ([Tamagotchi effect page, V, poorly sourced](https://en.wikipedia.org/wiki/Tamagotchi_effect)). The toy's death-if-neglected made owners attend to it (same page, no source given there).

**Contested / unknown.** Whether an LLM agent forms anything like care rather than care-sounding text. Long-run novelty decay with pet robots: I could not search it. U.

**Measures** (I). Misleads: affectionate words, name uses. Better: deeds that cost him something for her, taken before her state is shouted; time from first visible sign of hunger to any action; whether she is mentioned when absent.

**Dead ends** (I). A co-location target while hunger drives her to the doorstep (F-6964): it measures her, not him.

**Against our approach.** Feeding needs an intention held across days (order, wait, open). That is the weakest skill in P2's prospective memory evidence. Her starving may show a memory limit, not indifference. (I)

**Not considered.** Split the two claims: (1) she behaves like an animal with needs; (2) he cares. Test (1) in a harness. For (2), check first that the need is perceivable and the act is reachable in one step.

**Leading.** The naming line breaks the founder's own test. Count the naming as prompted until shown otherwise. It does not make the name worthless, but it is not evidence of unprompted care. In the one study I opened, persuasion during a conversation had weak, non-significant effects, but a belief stated in the task prompt cut searches by about 27% ([Persuasion propagation, V](https://arxiv.org/html/2602.00851v2)). A world line in the prompt is closer to the second case, so do not assume its effect is small. That study does not test world text (small models, five claims per task family), and ours was repeated 144 times.

**Recommendation.** Keep. Audit all world lines for invitations ("yet yours to", "could", "waiting for"). Founder should know the cat is unfed (already noted under D-1497, delegated).

## P4. Learning causes and kinds by himself
Plans: garden (cause bindings), shore and wood (nameless creatures), epistemic substrate, factories (graduation).

**State (V).** 2 garden bindings, 0 revisions. About 7 of 25 shadow thoughts state a cause, the strict matcher misses some. 11 inferences, no scorer for the 8 metrics. Creatures are found by looking at places (224) far more than by description (5).

**Established**
- LLM agents struggle with the full loop of hypothesis, test and conclusion ([DiscoveryWorld, V abstract](https://arxiv.org/abs/2406.06769)). A newer causal benchmark blames experiment design and inference, since enough signal was present ([CausaLab, S](https://neurips.cc/virtual/2026/173057)).

**Contested.** Whether an LLM inside a world "learns" a cause it already knows from pretraining. (I) Rosemary and overwatering are common knowledge to the model.

**Measures** (I)
- Misleads: counting causal words; matching a stated cause that is merely common knowledge.
- Better: causes that are **local to this world** (a rule the model cannot know, e.g. one bed floods). A right binding then has to come from experience. This is the CausaLab idea of hidden structure (S).
- Score only claims that predict something checkable; leave musings unscored.

**Against our approach.** Waiting for unprompted, checkable hypotheses may give too few cases to ever judge. And real NZ biology is the worst test material for learning, because the model already has a (patchy) version of it.

**Not considered.** Implicit tests: what he does differently (waters less) instead of what he says. A few invented local regularities as probes, kept truthful within the world.

**Recommendation.** The idea is untested, not failed. Do not build the 8-metric scorer until there is a source of checkable claims. Built-in knowledge should be labelled as such (founder rule 12-11).

## P5. The content must be true
Plans: shore and wood creatures, weather, tide, living world.

**State (V).** 73 problem rows of 250 (24 range, 20 major, 29 minor, after 20 rows were retried); many passes checked only one or two fields, from web summaries with no second reader. North Island species are live against D-0655; the shore animal he sees most is one (shore skink, 84 looks). D-0668 live weather was ruled and never built.

**Established**
- LLM species ranges are unreliable: against IUCN country lists, about 45.6% accuracy, precision 23%, recall 21% ([V, opened](https://arxiv.org/html/2510.02830v1)).
- Presence-only records can support presence but cannot easily prove absence; program checks against them are awkward ([S](https://par.nsf.gov/servlets/purl/10549098)).

**Measures.** A "pass" must say which fields were checked. Missing record is not proof of absence.

**Against our approach.** The wood cast header says its biology is general knowledge and was not checked against a reference (V), so errors are expected and recall cannot check them. The LLM range figure above is a global country-list task, so it is an analogy, not an error rate for our rows.

**Not considered.** Keep a source and checked-fields list per row. A small local-presence filter from an occurrence database. Leave unsure fields blank, so the world says less rather than something false. Decide what happens to what he already learned about a wrong species: correct it through the world, not silently (founder's call).

**Recommendation.** Highest priority in this area and needs no more theory. Fix list first, founder decides on the skink.

## P6. Reading things that are rare or never happen
Plans: sound world, tide, weather, cat hole, factories.

**State (V).** Several "never heard" keys had zero exposure. King tide line 0.994, tested only on weather change; 0 samples since 12-12. Graduation threshold passes almost nothing (1 crossing in 73 scans).

**Established.** If something happened 0 times in n independent chances, the 95% upper bound on its rate is about 3/n, good for n over 30 ([rule of three, V](https://en.wikipedia.org/wiki/Rule_of_three_(statistics))). Here n is **chances**, not days. Ticks are not independent, so count episodes. (I)

**Method** (I): for each feature record chances, then firings. Zero chances: unreachable or untested. Many chances, zero firings: look for a fault. Use a forced-state harness to prove the rail works; use live time to learn the rate.

**Against our approach.** Some thresholds were set with no expected rate, so no result can count against them.

**Not considered.** Compute each gate's expected firings from the code before shipping. A feature expected less than once a year should be said so.

**Recommendation.** Adopt F-6963's "exposure first" as the area rule. It already answers part of cat hole (door open, so no chances; the door has been shut often before, so it is not dead). The king tide coupling looks like a real design fault (I).

## P7. Books: will new knowledge reach him and change anything?
Plans: shelf gap, books have a place, world-material consolidation.

**State (V).** 676 books; the librarian searches the Gutenberg catalogue list, never `data/books`, so filling the shelf cannot move the no-stack number. Filed book notes cannot be reopened by "revisit". Shelved local books are reached by ordinary reading: `reading_state.json` shows Buller vol. 2 (240 sittings) and a New Zealand garden pest manual both read to 100%. A study note from Buller states who incubates the kiwi egg wrongly (audit).

**Established.** When a document and a model's built-in knowledge disagree, there is no fixed winner. It depends on coherence, framing and setup ([Xu et al. survey, V](https://arxiv.org/html/2403.08319)).

**Measures** (I). Misleads: hit counts, no-stack rate (wrong path here), number of books. Better: paired replay, same question with and without the passage, scored on whether the conclusion moves; use facts the model does not already know.

**Against our approach.** Old public-domain books on NZ are thin and dated. The model may already know more, or the old book may pull him to outdated claims. (I)

**Not considered.** Source date shown with the passage. Local observation as the main source for local topics, books second.

**Recommendation.** The idea stands; the measure is wrong. Shelved local books are reached, so ask next: are the notes faithful to the book, and does a note from it change a later conclusion.

## P8. Individuals and keepsakes (what deserves to be a "thing")
Plans: item factories, factory census and candidates, world factories P0.

**State (V).** Built. Both "given" keepsakes are figures of speech. World manifest and ghost index have few or no readers. One census item (code hand) has never run.

**Established.** I opened no research on graduation rules. U.

**Measures** (I). Hand-check a sample of triggers: was it a real gift, a real return? The 30-look count is mostly real returns (V).

**Against our approach.** Text patterns cannot tell a metaphor from a deed. Infrastructure without a named reader tends to stay unread.

**Recommendation.** Keepsakes: graduate from world deeds, not from wording (founder's call). World factories P1 to P4: wait for a named reader. That is "no consumer yet", not "idea failed".

---

## Links between plans
- **Exposure first** (sound world) serves cat hole, tide, factories, shelf. (I)
- **One intent-miss read** serves wood, garden, shore, study, and the motor system plan. (I)
- **One paired replay harness** serves living world uptake, shelf books and leading-line checks. (I)
- **One shortage in three places:** too few checkable claims (garden bindings, substrate inferences, described looks). (V from audit)
- **Prospective memory** is under cat food, seed orders and uncollected boxes. It belongs to the typed recall and self-direction work. (I)
- **World line audit** applies to every plan with look text. (I)

## Idea failed, or test failed?

| Item | Verdict (all I) |
|---|---|
| Truthful world with consequences | Idea stands. Truth has known faults |
| Living world changes him | Untested; T2 not yet at its minimum; word overlap is weak |
| Unused hands | Sort by cause first |
| Cat care | Untested; need and act may not be reachable |
| Cat hole gap | Not testable while door is open. Waiting, not failed |
| Causal learning | Untested; wrong material and too few cases |
| Shelf fill lowers no-stack | This claim failed: code path cannot do it (V) |
| Graduation by looks | Works rarely; no expected rate was set |

## What future sessions can do at once (no research needed)
1. Wrong and out-of-region creature rows (P5).
2. World lines that invite an act (P3).
3. Never-fired list sorted into the four causes (P2).
4. Write target rates before any "too few / too many" read (P1, P6).

## Takes time
Behaviour uptake, care, causal learning, and seasonal or rare events (winter night sounds need winter).

## Where the evidence is thin
- No opened study of richer environments changing an LLM agent over months.
- No opened study of agents with "no hints" using abilities; P2 rests on neighbouring work.
- Care for artificial creatures: weak sources; long-term novelty decay not searched.
- Spontaneous hypothesis making (children or agents) and single-subject experiment design: not searched (budget). Single-case designs with randomisation are worth a search, since there is one Du.
- Graduation and keepsake rules: none.
- Most web sources are recent preprints. Several pages were read as abstracts or by a summarising fetch tool, so check numbers before relying on them.

## What an outside expert would add
- **One subject needs single-case methods**: reversal, alternating-treatments or multiple-baseline designs, with replication; a before/after (AB) alone does not show cause ([Wikipedia, V](https://en.wikipedia.org/wiki/Single-subject_design); that page does not cover randomisation). Applies to every "did the world change him" read. (I)
- **Source fidelity** (P7): check notes against the book before asking whether they change him. (I)
- **Confound for P4**: he has read a local garden pest manual, so a garden cause may come from a book, not the bed. (I)
- **Invented local rules** (P4) may collide with "the world matches the real place"; founder's call. (I)

## Checked (second pass, 2026-12-20)
**Opened and matching (summarising fetch tool):** Larooij review, Krishnamurthy bandits, PM-Bench, Wang MCII, LLM species ranges, persuasion propagation, knowledge-conflict survey, DiscoveryWorld abstract (says "strong baseline agents"; the abstract does not say LLM), SayCan abstract, rule of three, Tamagotchi page (its death-if-neglected claim is unsourced). Long pages were read to about 100,000 characters.
**Changed:** review wording; T1/T2; MCII scope; persuasion reading; creature counts; P7 reach; D-0455 limit; expert section.
**Not checked:** all S-marked sources; Oudeyer and Voyager abstracts; pet-robot novelty decay, randomised single-case designs, graduation rules (web search budget used up).
