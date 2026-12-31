# Deeds and motor: the research behind the area (2026-12-20)

Research only. Nothing built, no model calls, no tests run.

**How sure.** Claims about the project come from the audit files `plan_audit_2026-12-20/deeds_and_motor_1.md` and `_2.md`
(I did not re-check the code). Claims from outside carry one of these:
- **[O]** I opened the page (a fetch summary, not a cover-to-cover read).
- **[S]** seen in a search result only.
- **[M]** from memory, not checked. Do not build on it alone.
- **[MR]** taken from `motor_system_research_2026-12-20.md`, which has its own source marks.
- **inferred** = my reasoning. **unknown** = no answer found.

The web search budget ran out, in both the research and the check pass. Never searched: routine-action models, boredom in
people, sense of agency, cost-weighted abstention, delegated errands with undo. See "Added by the checker" for what was
opened directly or is from memory.

## The area in one line

"A meant thing becomes a deed without him spelling out the steps" (`master_by_idea.md`). Eight problems sit under it.

| # | Problem | Plans |
|---|---|---|
| 1 | Telling a meant act from a figure of speech | sentence_meaning, sentence_reader_rollout, deed_reading, literal_will, ambiguity_window |
| 2 | The reader hears an act and the hand then declines it | deed_reading, actions_manager_overhaul, volition_his_own_hands |
| 3 | Something is missing: ask | ask_what, ask_for_the_missing_argument, self_asking |
| 4 | Hands exist and are not used, and nothing may push him | hands_friction, wrist_device, web_hand, actions_expansion |
| 5 | Rare open-ended making | maker_hands, code_hand |
| 6 | From a felt need to a chain of deeds | motor_system, self_asking |
| 7 | Getting better at what he does | t5_procedural, motor_system habits |
| 8 | Deeds for and with a person | conversational_action_bridge, bossyboots_hand, task_constraint_effector_spec |

---

## 1. Meant act or figure of speech

**Established**
- Indirect and figurative speech is still hard for models, and apparent success may come from memorised common
  figures rather than reading (TACL 2026) [S]. Models can over-call the metaphor class [S].
- One speech-act classifier for promises and assertions reached precision about 0.80, recall about 0.73, on a different
  task with model-augmented data (CLARIN 2025) [S]. No benchmark found that joins "is this a commitment" with "is it
  figurative". So there is no outside number to hold our 51 of 86 against (inferred).
- Models cannot do both "resolve the reference" and "notice it is ambiguous" well at once (Correct-Detect, EMNLP 2025) [S].
  This bears on ambiguity_window.
- When two models are both wrong they often give the same wrong answer (60% on one leaderboard), and better models
  correlate more (Kim et al., ICML 2025) [O, abstract] https://arxiv.org/abs/2506.07962
- A model checking its own reasoning with no outside signal does not reliably improve it (Huang et al., ICLR 2024)
  [O, abstract] https://arxiv.org/abs/2310.01798

**Contested**
- Whether forcing structured output hurts thinking. Tam et al. report a clear drop on reasoning tasks [O, abstract]
  https://arxiv.org/abs/2408.02442 . I recall a published rebuttal blaming the prompts [M].

**How others test it.** Labelled held-out sets, more than one labeller with an agreement score, precision and recall per
class, selective prediction (how right is it on the share it chooses to answer) [M].

**Measures that work:** per hand family, wrong deeds and missed deeds, each weighted by how bad a wrong one is.
**Measures that mislead:** one balanced accuracy over a rare class (F-7214: 0.77 with precision 0.34 to 0.58); "added"
counts (237 added, 21 fired); replay scores on the rows a reader was tuned on (F-7135 passed, F-7155 failed).

**Dead ends and why**
- Word lists alone: 23 right, 37 false. Meaning does not sit in the words.
- Learning intent from what he did next: no separation (F-6375). Later acts are caused by many things (inferred).
- A small model alone as the gate: too many false (F-7214).

**Evidence against our approach**
- All labels are Claude's. There is no agreement score, so we do not know the ceiling. 59% recall may be near what two
  careful readers agree on, or far below it. **Unknown.** Some prose may simply have no right answer.
- The vote rebuilds from prose an intention he can already state in the structured `act` field, which the vote does not
  read (audit part 2). The walk case showed that second road saving moves the vote blocked.
- The vote now reaches 17 files of `wants()` callers, while its hand check was mostly on deeds. 109 of 132 word-list
  places are not wired. Wider roll-out before the check is read multiplies any fault (inferred).

**Not yet considered**
1. A second labeller of a different kind on about 100 rows, to get the agreement ceiling first.
2. Treat `act_kind` as a fourth voter or as ground for comparison, and measure agreement with the vote on stored rows.
3. Different bars by harm: looks and walks act on weak evidence; irreversible deeds need two readers. deed_reading L2 and
   maker_hands already lean this way.
4. A third answer besides yes and no: "not sure", recorded, with the world left to refuse.
5. Check whether the three voters' errors are independent. Count rows where all three are wrong together. Grammar, a
   parser-based reader and a translator model are different kinds, which is better than three models (inferred).

**Has the idea failed?** No. literal_will's particular Phase 1 (a slow judge on the latches) looks overtaken; the idea
(check meaning before acting) is running inside the deed vote.

---

## 2. Heard, then declined

The reader added an act 232 times; most dispatched adds were declined (about 130 declined, 21 fired).

**Established**
- Robot and agent designs keep two separate answers: would this help, and can it work from here (SayCan) [MR].
- Code audit result, not outside research: two parsers of the same clause disagree silently (F-0555, F-0564).
- Language models often miss preconditions and effects when building world models (Text2World) [S].

**Inferred.** This is a slot and precondition problem more than a reading problem. The reader decides "which hand"; the
hand re-reads the sentence to find the object and place. Every decline should carry one reason from a short fixed set:
wrong place, thing absent, no object named, could not parse, already done. Much of this is in the trace already.
**Measure:** share of declines by reason. **Misleading:** declines as a whole, because "the cat is asleep elsewhere" is
correct behaviour and "I did not parse your object" is a fault.
**Not considered:** the reader passes its object and place to the hand, so the clause is parsed once.
**Unknown:** how the 133 declines split by reason.

---

## 3. Missing slot, and asking

**Established**
- Agents tend to invent a missing argument instead of asking (Noisy ToolBench, EMNLP 2025) [O, abstract]
  https://arxiv.org/abs/2409.00557
- Telling an underspecified task from a full one is a separate, weak skill: accuracy ran from 50% (chance, never asked)
  to 89% across models (lowest listed 0.47) and encouragement helped some models and hurt others. When they did ask,
  results improved (Ambig-SWE, coding tasks) [O] https://arxiv.org/html/2502.13069v3
- Splitting a question into self-asked parts helps, but models can get every part right and still miss the whole
  (compositionality gap, Self-ask, 2022, older models) [O, abstract] https://arxiv.org/abs/2210.03350

**Measures.** Count unnecessary asks and missed asks separately (Ambig-SWE does). A single "asks" count misleads.

**What the project already found** (audit)
- 22 of 23 real wills in the ask-what record already named the object. The missing object was mostly a reader miss.
- About 15 missing-argument refusals in 30 days against 460 declines. Self-ask rows: none yet.
- F-7446: asking and answering gets him to the place; he never takes the object. The gap there is a hand, not a question.

**Evidence against.** At about 15 a month, a 10-case bar in 30 days can fail by chance alone, and a failure would say
nothing about the idea. Outside results are on task agents with a user who answers; ours is one mind answering itself,
and self-answering draws on the same knowledge that lacked the item (inferred).

**Not considered**
- Fill the slot from context before asking (last-mentioned thing, what he carries, what is in the room), record which
  source filled it, and ask only when two candidates remain.
- One asking channel with one rate limit (the audit already proposes this, owned by self_asking).
- Score an ask by whether a deed followed that would not have otherwise, against a held-back arm.

**Has the idea failed?** The narrow premise "objects are often missing" has weak support. Asking when stuck has not been
tested live.

---

## 4. Unused hands, and not pushing

**Established**
- **Knowing about a tool does not produce using it.** Coding agents found a ready-made solution command in over 90% of
  AppWorld runs and called it in at most 6.3% (2026 preprint) [O] https://arxiv.org/html/2604.17609 . Use rose with
  fewer competing tools, more reasoning budget, and prompts that encourage exploring; a direct order took it to 95%.
  Obvious planted files, three benchmarks, a handful of models. The gap is far smaller on one of the other benchmarks
  (Terminal-Bench: found about 80%, used 37 to 50%).
- Which tool a model picks depends heavily on list position and on the description wording (BiasBusters, arXiv preprint;
  no venue shown on the page)
  [O] https://arxiv.org/html/2510.00307v2 . Synthetic queries, API tools.
- Models may encode that a tool is needed and still not act on it (When2Tool, probes, AUROC 0.89 to 0.96) [O, abstract]
  https://arxiv.org/abs/2605.09252 . Its problem was over-calling, so it does not transfer directly.
- People: if-then plans help on average (d about 0.65 across 94 studies) [S], but much smaller and bias-corrected
  near 0.12 for diet [S]. Reminders of the **cue** may work better than reminders of the action [S].

**Contested.** Whether model "curiosity" is real or only random variety [S]. Boredom driving exploration is shown in
reinforcement-learning agents, not language agents [S].

**Project evidence.** The boredom felt-note raised move and world acts from 2.1% to 29.2% on replay; naming hands did
almost nothing (F-6754). Code taught 46 times, never used. Lookup: three times ever. Draw: about one will in 19 days.

**Measures.** Good: uses per **opportunity** (a moment where that hand would have solved something he had). Misleading:
raw counts, lines taught, and any 30-day zero with no opportunity count.

**Evidence against our approach**
- Most levers that move tool use in the literature are pushes (instructions, ordering, description wording), and the law
  "the world never leads" rules out much of that. What remains is state and cue, plus a real reason in the world.
- Zero use of draw and code may be a correct result: nothing in his world needs them. More routes to the same hand
  (a third lookup route through the wrist) is unlikely to help (audit inference, and I agree).

**Not considered**
1. An opportunity census per hand before judging it: which world states could only, or best, be met by it.
2. Put need in the world instead of words in the prompt: something that only that hand can mend or make.
3. If a hands menu is shown, rotate its order in replay to see how much is position.
4. Seeing another use a thing (modelling) as a lawful way to learn a hand [M].
5. Re-read the felt-note result against D-0663, which wants felt notes retired; the two have not been put side by side.

**Has the idea failed?** Not shown. The hands_friction stop rule counts use; without opportunity counts it cannot tell
"hard to reach" from "no reason to reach".

---

## 5. Rare open-ended making

**Established.** Very little directly. A two-step design (a loose trigger, then the maker writes the brief) resembles
asking a clarifying question of oneself. Unknown whether that improves output.

**Project evidence.** Grammar alone found 0 of 13 held-out maker wills; the reader and model halves of the vote were
never run on that set. Drawing wills are very rare: from 11-23, none had both a first-person intent and a medium noun
(F-6940); a wider replay counted 5 drawing fires in 19 days (F-7049, as quoted by the audit). Too few to tune a trigger.

**Evidence against.** Numbers this small will never settle strictness by observation (inferred). Code run by a small
model is weak: hard bank 4 of 8 (F-7306).

**Not considered**
- Test the brief-writing turn (M1) alone, with no trigger, since that is where the idea lives (the audit says the same).
- Run the full vote on the 13 maker sentences offline before changing any trigger (a later session; it calls a model).
- A commission from Travis supplies demand now, and "may refuse" is testable at once.

**Has the idea failed?** No. It has not been tried.

---

## 6. From felt need to a chain

`motor_system_research_2026-12-20.md` already covers needs as drives, ideomotor, affordances, action phases, habit,
slips, teleo-reactive programs, behaviour trees, BDI, Soar, SayCan, Voyager. Not repeated. Additions:

- Whether act-effect (ideomotor) learning needs freely chosen acts is, as I recall, contested [M]. The page first cited
  for it (PMC6267533) was opened by the checker and does not say this. Do not build on it.
- Planning by language models over hierarchical tasks parses and validates poorly in one 2025 study [S]. Supports the
  review's "no planner".
- **On "no code per case".** Every working design I know of needs each act to state what must hold first and what it
  changes, or else learns it from very many trials [M]. Model-written preconditions were judged right only about 70 to
  77% of the time [S]. So: one short written declaration per hand, and no code per **situation**. That keeps the plan's
  aim (inferred).

**Measures.** Good: share of chains reaching a changed world; share ending in an honest "I cannot" with the right
reason. Misleading: chains with no refusal (the review found a row counts as worked on that alone).

**Evidence against.** 7 distinct recorded sequences is too few to learn from. The usual study cold is the fire, so a
system that always answers one remedy would look right. The world already puts "you could light the fire" in front of
him, so a test of what he knows is confounded.

**Not considered**
- Score against a dumb baseline: the single most common remedy, always. A motor system must beat it on held-out states.
- F-7446's missing "take" hand is the first gap to close on paper, before any loop.

---

## 7. Getting better at what he does

**Established**
- Save a skill only after a check says it worked (Voyager) [MR].
- Skill libraries can drift below the no-skill baseline as entries pile up; the fix reported was retirement judged on
  outcomes, a size cap and good authoring rules. **Retiring on too little evidence was worse than the baseline**
  (20-trial floor, looser threshold). One benchmark, one model, three seeds (Library Drift, 2026 preprint) [O]
  https://arxiv.org/html/2605.19576v1
- Making a habit in people is hard to show in the lab: five failures, and the standard outcome-devaluation test may not
  see training length at all (de Wit and others, 2018) [O] https://pmc.ncbi.nlm.nih.gov/articles/PMC6033090/
- Formation times vary widely; reported medians 59 to 66 days, few studies, high bias [MR, also S].

**Contested.** What counts as a habit and how to measure it.

**How others test it.** With and without the stored skills on the same held-out tasks. That ablation is the measure that
works. A count of "held" skills misleads: it says nothing about whether anything reads them.

**Project evidence.** The "one skill climbs to held" mark was met, then the record was lost in a crash. 3,000 eligible
rows per arm are needed for the known-text test. No shown effect of stored skills on behaviour.

**Evidence against.** At present volume the planned test will not finish in useful time (inferred). Speed and
smoothness, the usual signs of procedural learning [M], have no counterpart here yet: the same hand call runs the same
code each time. **What can improve is choosing** (which hand, when, with what), not the deed itself (inferred).

**Not considered**
- Measure improvement as fewer refusals per attempt at the same kind of deed over time, from stored traces.
- An offline with/without replay on fixed decision points where a stored skill applies.

**Has the idea failed?** Not shown, even for the conversational, world-graded form. F-4625 found zero qualifying
clusters because talk turns did not repeat often enough in 7 days; deeds did follow talk more than the awake placebo
(47.7% against 38.1%, called borderline). That is a volume result. "The world cannot grade talk" is an argument, not a
test. The retirement stands as the founder's ruling (D-0676, D-1554), with their revisit conditions. Procedural learning
from deeds has not been tested fairly.

---

## 8. Deeds for and with a person

**Established.** Ask-before-guess (section 3). Intention offloading: people set reminders sensibly according to load [S].
Delegated-errand research on confirm and undo: **not searched**.

**Project evidence.** Replies arrive at 0.125 per live hour. Bridge: 2 dispatches ever, none since 09-29. Both real
shell replies still would not fire. Errand hand has never run; the plan lists "undo" and the code has none.
Task constraints: 0 matches in 465 turns since July, so silence is no demand, not a fault.

**Evidence against.** Waiting for 100 live replies will not measure the bridge in reasonable time (about 800 live hours
at that rate, inferred).

**Not considered**
- An authored reply set, kept apart from tuning, for offline precision; live rows only as a later check.
- For errands, define success as "Travis did not have to fix it", and record that.

---

## Rules for measuring across the whole area (inferred)

1. Count opportunities before counting uses.
2. Say the sample needed before starting; if the pool cannot fill it, the test cannot decide, and that is not a failure
   of the idea.
3. Hold rows back from tuning.
4. Every score names its labeller. One labeller means "provisional".
5. Compare with a dumb baseline.
6. A decline or refusal is data only with its reason.

## Recommendations

**Known now**
- Reading, decline reasons and asking are one road; study them on the same stored rows.
- Do not judge any hand unused without an opportunity count.
- Keep motor_system's "no code per case" as "no code per situation", with a declaration per hand.
- No idea in this area has been shown to fail. World-grading of talk is retired by ruling, on a repeat-count result.
  Possibly overtaken (inferred; literal_will Phase 1 was cleared by D-1440, so only Travis can drop it): literal_will
  Phase 1. Paused by ruling (D-1591): ask_what A1 and A2.

**Needs a session of reading only (no builds)**
1. Decline reasons for the 133 declined adds.
2. `act_kind` against the vote on stored rows.
3. Opportunity census for draw, code, lookup, wrist.
4. Remedy baseline for cold and barrel from `comfort_calls` and traces.

**Needs time or a later go-ahead**
- Second labeller and agreement score.
- Vote on the 13 maker sentences (model calls).
- Menu-order replay (model calls).
- Skill with/without replay (model calls).

## Where the evidence is thin
- No outside benchmark for "meant act against figure of speech" in first-person narration.
- Nothing on tool use driven by a felt state in language agents.
- Nothing tying self-asking by one mind to more deeds.
- Nothing on maker triggers, or on errand undo and trust.
- Habit: weak even for people.
- Several outside sources are 2026 preprints seen or summarised, not read in full.

## Added by the checker: what an outside expert would raise

All [M] unless marked, so these are leads to search, not findings.
- **Predict, then compare.** Accounts of action control and sense of agency compare the expected result of an act with
  what happened (comparator or forward models). No plan summary here records an expected result before a deed
  (inferred; plan docs not searched for it). This would give motor_system's "know" step something to be wrong against.
- **Cost of a wrong act against cost of asking.** Mixed-initiative design (Horvitz 1999) weighs these and keeps undo
  cheap. Only the abstract page was opened [O]; the principles are [M].
  https://www.microsoft.com/en-us/research/publication/principles-mixed-initiative-user-interfaces/
- **A reader that may abstain** is a studied problem (selective prediction; SelectiveNet, ICML 2019 [O, abstract]
  https://arxiv.org/abs/1901.09192 ; Chow's reject rule [M]). Report error against coverage.
- **Routine action and slips** (Cooper and Shallice's contention scheduling). Relevant to motor_system habits.
- **Boredom in people** is often described as a signal to change activity (Danckert, Bench and Lench). Relevant to the
  felt note and D-0663.
- **Which question is worth testing** has a formal version (expected information gain). Relevant to
  investigative_action_loop.

## Checked

Second pass, same day. No models, tests or writes outside these two files.
- **Outside sources opened and matching:** 2506.07962, 2310.01798, 2408.02442, 2605.09252, 2605.19576, the de Wit paper,
  2604.17609, 2510.00307, 2502.13069 (range corrected), 2409.00557, 2210.03350.
- **Changed:** ideomotor claim withdrawn; Ambig-SWE range; venue of BiasBusters; scope of the tool-use gap;
  world-grading verdict; drawing-will rate; "superseded designs" wording.
- **Project claims:** checked as listed in the recommendations file.
- **Still unchecked:** every [S] left above (TACL 2026, CLARIN 2025, Correct-Detect, Text2World, if-then plan effect
  sizes, curiosity, planning study, precondition accuracy, habit formation days, intention offloading); the parts of the
  long papers past the fetch cut-off; everything [M] and [MR]. No web search was possible.
