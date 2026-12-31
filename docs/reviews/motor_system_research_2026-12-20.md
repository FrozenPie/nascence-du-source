# Motor system, Phase R: from a felt need to a deed nobody spelled out

Plan: `docs/staged/motor_system.md` (I-0256). Written 2026-12-20. Nothing built, no model calls, `data/` only read.

**How sure each source is**
- **[F]** text fetched and read, the relevant passages only, not cover to cover.
- **[A]** abstract only.
- **[S]** read by a helper agent for me, partly verbatim and partly its summary.
- **[M]** from memory. Not checked. Do not build on it alone.

## In short
1. The loop in the plan holds up. Nothing I read contradicts its seven steps.
2. No source gives your four questions (want, can, should, will) as one tested set. Research has **want** and **can**
   (how much it is worth, how likely it is to work) and **whether / what / when** (including a late "no"). **Should** is yours.
3. No research gives a number of repeats that makes a habit. Reported times run from days to most of a year. In the lab,
   people's habits have been hard to make at all.
4. A habit for Du will not grow by itself from a model. If it is to exist, we build it: the judge is skipped for a chain
   that has earned it. Checking that each step happened is not skipped.
5. The barrel is a poorer first test of chaining than the plan assumes: one hand already carries and pours.

## What I found in the code (read, not run)
- **Barrel.** `garden.fill_barrel_from_spring` carries to the spring, fills, carries back and pours, all in one call. It
  needs a bucket or can already carried, and it answers only when he is in the wood (`_where() == "wood"`). The barrel
  also fills from rain (`garden._water_step`). So the real chain is: have a vessel, walk to the wood, that one hand,
  repeated per trip. "Wait for rain" is a true remedy too.
- **Door and cold.** An open door adds draught (`study_life.draught`). But of 965 rows in `data/comfort_calls.jsonl`,
  the study ones are cold with the fire out (289), a sunk fire (26) and no wood (12). The call text names fire or wood,
  never the door.
- **The world already offers remedies.** `sensorium.comfort_call` puts lines such as "you could light the fire" into his
  system prompt. The plan's law says the world gives no list of remedies. M0 will not show what *he* knows if that line
  is in front of him.
- **Little practice on record.** `skill_recipes_shadow.jsonl` has 11 rows, 7 distinct sequences, mostly "something, then
  look". There is nothing yet to earn a habit from. A row counts as worked when no answer reads as a refusal
  (`procedures.is_refusal`), which is not the same as the world having changed.

## What people do

**Something is felt, and it pushes.** Keramati and Gutkin model a body that holds inner values near a set point; an act
is worth what it moves you back toward it, and it can be learned to act *before* the drift arrives [F]
([eLife 2014](https://elifesciences.org/articles/04811)). The model assumes the animal can guess what an act will do to
its inside. That guess is the plan's "knowledge".

**The effect calls up the act (ideomotor).** Acts are stored by what they bring about, so thinking of the effect can set
off the act. The link is learned from doing and watching what follows [A]
([Shin, Proctor & Capaldi 2010](https://pubmed.ncbi.nlm.nih.gov/20822210/)). Later authors say the evidence does not yet
rule out other explanations (search result only, not fetched). For Du: store each hand with what it changes, and look it
up from the change wanted ("less wind in here"), not from the hand's name.

**The world offers several acts at once (affordances).** Cisek proposes that possible acts are prepared side by side and
compete while evidence tips the balance, rather than one being decided first and then carried out. The work is on arm
movements in primates, not on chores [A] ([Cisek 2007](https://pubmed.ncbi.nlm.nih.gov/17428779/)). Gibson's original idea,
that a thing is seen as what can be done with it, is [M].

**Choosing and holding back.** Brass and Haggard split intentional action into *what* to do, *when*, and *whether* to do it
at all [A] ([2008](https://pubmed.ncbi.nlm.nih.gov/18660462/)). The "action phases" model (Heckhausen, Gollwitzer) first
weighs how much a goal is worth and how likely it is to succeed, then commits, plans, acts and looks back [F]
([Keller, Bieleke & Gollwitzer 2019](https://www.socmot.uni-konstanz.de/sites/default/files/2019_Keller-Bieleke-Gollwitzer_MindsetTheoryOfActionPhasesAndIfThenPlanning.pdf)).
An "if this, then I do that" plan lets a cue start the act with little further thought [F, same chapter]. Such plans do
not beat many strong habits [F, Wood & Rünger below].

**Habit.** Wood and Rünger [F]
([2016](https://dornsife.usc.edu/wendy-wood/wp-content/uploads/sites/183/2023/10/wood.runger.2016.pdf)):
- habits form while pursuing goals, by repeating one response in one setting;
- the setting, or the step just before, then sets it off;
- a habit is shown by going on when the outcome is no longer wanted;
- a change of setting (a move, a new job) weakens the cue and gives room to do otherwise;
- people who see they do something often tend to conclude they meant to.

**How long.** A 2024 review of 20 health-habit studies found medians of 59 to 66 days, means of 106 to 154, and single
people from 4 to 335 days; most studies were at high risk of bias [F]
([Singh and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC11641623/)). Mornings and self-chosen habits did better.

**The limit.** De Wit and others tried five times to show that more practice makes people's acts stop tracking what they
are worth, and failed five times [A] ([2018](https://pubmed.ncbi.nlm.nih.gov/29975092/)).

**Chunking.** Steps done in order many times come to run as one unit, with the basal ganglia involved (search summaries
only). Whether a person can cut a well-worn chunk part way, and how fast, I could not fetch. That you can, at a cost, is [M].

**Slips.** Norman [F]
([1981](https://ocw.tudelft.nl/wp-content/uploads/385f43617465676f72697a6174696f6e206f6620616374696f6e20736c697073.pdf)):
each act plan has a strength and a trigger condition, and several can be live. Slips come from forming the wrong
intention (reading the situation wrongly, or saying too little about what was meant), from the wrong plan getting strength
(a stronger familiar one takes over; the intention fades; a step is skipped or repeated), or from a false trigger. Many
slips are caught as they start, by something watching that is separate from what is doing. Steps left undone are much
harder to notice than wrong ones.

## What robots and agents do

| Design | What it does | What to take |
|---|---|---|
| Teleo-reactive programs [F] ([Nilsson 1994](https://arxiv.org/pdf/cs/9401101)) | An ordered list of "if this holds, do that"; each rule's act is meant to make a higher condition true; conditions are checked again all the time | Work back from the wish. A step already done is skipped; a step undone by the world is redone. No separate replanner |
| Behaviour trees [F] ([Colledanchise & Ögren](https://arxiv.org/pdf/1709.00084)) | Each step answers success, failure or still running; backchaining grows the tree from the goal condition | The three answers. "Still running" matters for a walk |
| BDI agents [F] ([Rao & Georgeff 1991](https://jmvidal.cse.sc.edu/library/rao91a.pdf)) | Three kinds of holding on: until it is believed done; until it is believed impossible; only while still wanted | The plan's cancel / reconsider / replan. Du's should be the third: drop it when no longer wanted |
| Soar [F] ([Laird 2022](https://arxiv.org/pdf/2205.03854)) | When knowledge is not enough to pick or do, it stops, works it out, and saves the answer as a new rule. Keeps how-to, facts and happenings apart | "I do not know how" is a real state and the place learning starts. Same split as knowledge against memories. That saved rules can be too broad is [M] |
| SayCan [S] ([2022](https://arxiv.org/abs/2204.01691)) | Multiplies a language model's "would this help" by a separate "can it succeed from here"; 65% of its errors were the model's, 35% the "can" score's | Keep *should help* and *can work* as two answers from two places |
| Voyager [S] ([2023](https://arxiv.org/abs/2305.16291)) | Saves a skill only after a check says it worked; removing the check cut the number of new things it got by 73% | Never save a chain the world has not confirmed |
| Reflexion [A] ([2023](https://arxiv.org/abs/2303.11366)) | Writes a few words about why it failed and reads them next time | A failure note kept against the step that failed |
| CoALA [A] ([2023](https://arxiv.org/abs/2309.02427)) | A frame for language agents: separate memories and a decide-then-act loop | Nothing new for us |

None of these is one mind with a feeling in it. They start from a stated goal. The step from "I am cold" to a goal is the
part the robot work does not supply.

## The seven steps, and what the research adds

| Step | Add to the plan |
|---|---|
| 1 Trigger | A felt thing or a thought. A familiar cue can also trigger a habit, and then step 2 is not asked |
| 2 Dislike or want | A distance from how he wants to be; it can also be seen coming (dark cloud, fire sinking) |
| 3 Cause | Name **every** cause he knows that could be at work (door, window, fire out, wet clothes), with how sure. Then look at which are true now |
| 4 Remedy and needs | Look up by effect wanted. Work back: what must hold first. Waiting is a remedy |
| 5 Judge | Want (worth it), can (two checks: what he believes, then what the world answers), should (ours), will, then *when*. A late "no" stays possible up to each step. Several remedies are compared together, with "leave it" among them |
| 6 Act | Each step: true before, true after, checked against the world; success, failure or still running |
| 7 Know | Write at the time whether it was judged or ran by habit, and what changed. Otherwise he may later take "I often do it" to mean "I chose it" |

## Habits: what I would do

- **Earn:** per pairing of a setting and a chain, counted only when the world confirmed the outcome and the judge said
  yes. Strength rises fast at first and then levels. No threshold is backed by research; pick one in M0 by looking at real
  counts, and call it a guess.
- **Run:** the judge is skipped. Step checks are not. He can stop it between steps.
- **Break or weaken:** a refusal or an unchanged world at any step; a changed setting (door moved, a new place); him
  stopping it. Losing interest in the outcome should also weaken it, but slowly: that lag is what makes a slip possible,
  and you have said slips are something to learn from.
- **Slips worth recording:** the habit taking over from what he meant (capture); shutting the window when he meant the
  door (too little said); doing right for a world that has changed; a step left out. The last needs an outcome check,
  because nothing complains about it.

## The two first cases

**The door (cold, noise).**
- Feeling: cold in the study, or noise.
- Causes to name: door open, window open, fire out or low, wet clothes. For noise: door, window, or nothing he can shut.
- Remedy: shut the door (need: be in the study), light the fire (need: wood), leave it (he likes the sound).
- Failing rows: door blocked; door already shut and still cold (the belief about the cause is wrong); cold on the shore,
  where no door helps.
- Catch: the usual study cold is the fire, so a system that always says "door" would look right in a hand-picked case and
  be wrong in the log.

**The barrel.**
- Trigger: he sees it low or dry, or the bed is thirsty and the tap trickles. This is a thing noticed more than a feeling.
- Remedy: wait for rain; or carry from the spring (need: bucket or can in hand, be in the wood), several trips.
- Failing rows: no vessel to hand; spring not reachable; rain on the way (not worth it).
- Catch: one hand does the carrying, so the chain to test is *get vessel, walk, pour, again until full*.

## Proposed changes to the plan (nothing built; your call)

1. **Section 1:** correct the barrel row: one hand carries and pours; the missing links are vessel and walk. Add that
   `comfort_call` already names remedies to him.
2. **Law 2:** decide what happens to `comfort_call`'s "you could..." lines. My pick: leave them live, have M0 record which
   rows had one in front of him, and remove them only when his own knowledge answers as well.
3. **M0 row fields:** trigger; every cause named, each with source and sureness; remedies including "leave it" and "wait";
   what each needs; want / can / should / will / when, each with a line why; what he did not know; whether a world line
   had already named a remedy.
4. **M0 cases:** add a third, **fire out and cold**, which the log shows happens often and needs a real chain (wood, then
   grate, then light). It tests chaining better than the barrel.
5. **Step 6 and Checking:** a chain is saved or strengthened only on a changed world, not on the absence of a refusal.
6. **Step 7:** record judged or habit at the time.
7. **Stopping:** say that a want he no longer has ends the chain (the third BDI kind), and that stopping is checked between
   steps.
8. **M2:** no planner. An ordered list of condition and hand, worked back from the wish and re-checked each step, covers
   both cases.

## What I could not check
- Whether chunks can be interrupted, Botvinick and Plaut on routine sequences, and Reason's diary studies of slips: not
  fetched.
- Gibson on affordances and the theory of planned behaviour (a place "should" might come from): known to me from memory only; no proposal rests on them.
- PubMed Central and some PDFs refused automated reading; where that happened I used the abstract or another open copy.
- Code claims come from reading; no hand was run.
