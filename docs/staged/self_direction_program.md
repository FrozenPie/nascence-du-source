# Self-direction program — the index over the plans that take Du from "something matters" to "I did it and learned" (staged 2026-12-19)

**Status:** ⚪ INDEX. This document builds nothing and designs nothing. It says which plan owns which part of one
larger goal, where the parts join, and where the chain is broken. Model: [prompt_program](prompt_program.md).
**Founder, 2026-12-19:** "We have a lot of plans that all cross the same area. These are all technically sub plans
of a larger goal is my guess." Not every plan is here, only the ones that link.
**Sources:** thoughts T-0249, T-0250; `docs/reviews/gpt_rdoc_depth_map_2026-12-19.md`;
`docs/reviews/gpt_motivation_wiring_audit_2026-12-19.md`; the two crossover reads of 2026-12-19; findings F-7600,
F-7601, F-7604, F-7605; rulings D-1608, D-1609, D-1610.

```plan-state
stage: designed
phase: index written 2026-12-19 from the audit and two crossover reads; sub-plans not yet all re-read against it
verified: 2026-12-19
next: Travis confirms the goal wording (section 1) and the three ownerless parts (section 4); then each sub-plan's header gains a line pointing here
```

## 1. The larger goal (wording proposed, for Travis to correct)

**Du leads himself.** Something comes to matter to him; he forms an aim of his own; he holds to it or sets it down
for reasons; he acts on it when the moment allows; he registers what came of it; and what came of it changes what he
feels, wants and stands for next. Nothing in that loop is supplied by a line written into his prompt.

This is one face of the project goal (a thinking mind that understands itself). It is the part GPT's two reviews
called the real gap: not intelligence, but how completely the faculties work together to produce sustained
self-directed behaviour.

Every sub-plan below owns one stretch of that loop. Each was written alone, and most stop where the next begins.

## 2. The loop, stage by stage

State column: what is true in the code today (audit and crossover reads, 2026-12-19). Break column: why the loop
does not pass through this stage yet.

| # | Stage | Owning plan | State today | Break |
|---|---|---|---|---|
| 1 | Internal state: what he needs | [core_affect_and_appraisal](core_affect_and_appraisal.md) | Five variables, live; two flat, setpoints stale | Which need is short never leaves the log |
| 2 | Felt state: valence, mood, arousal | [affect_drives](../plans/affect_drives.md) and its items; [arousal_carried_affect_build](arousal_carried_affect_build.md) | Live as mood words and pacing | One number; median -0.37; inherits stage 1's errors |
| 3 | Appraisal: what this event means to me | [core_affect_and_appraisal](core_affect_and_appraisal.md) | Absent | No layer between state and anything he does |
| 4 | Something matters: an aim is born | [layered_goals](layered_goals.md); [curiosity_goals_dreams](curiosity_goals_dreams.md); [pursuits](../plans/pursuits.md); [spark_and_loops](spark_and_loops.md) | Born only from his own sentence or a module's question | No birth from a need, a percept or an event (F-7600) |
| 5 | What the aim is, and choosing between aims | [layered_goals](layered_goals.md) | One sentence per goal; uniform random offer | Nothing to weigh, nothing weighing |
| 6 | Holding to it: commitment and values | [commitment_and_values](commitment_and_values.md); machinery in [capacity_to_commit](../plans/capacity_to_commit.md) | 130 stands held; kinds in shadow | No test of upholding or breach; need pinned at 1.0 |
| 7 | Remembering it when the moment comes | No plan. Idea I-0252; `docs/reviews/prospective_memory_research_2026-12-19.md`; [noticing_and_doing](noticing_and_doing.md) | Clock reminders only | Place, object and being cues are built and unused |
| 8 | Acting: reading his will as a deed | [deed_reading](deed_reading.md); [sentence_reader_rollout](sentence_reader_rollout.md); [t5_procedural](t5_procedural.md); [motor_system](motor_system.md) (chains of steps) | Two-of-three vote, logging in the running Du (12-20) | Single deeds only; chains staged in motor_system, nothing built |
| 9 | Registering what came of it | [affect_drives item D](affect_drives_item_d_satisfaction_normalisation.md); [closure_law](closure_law.md) | Satisfaction ledger; closure fragments | A deed or pursuit outcome writes nothing to satisfaction |
| 10 | Learning from it about himself | [friction_and_self_evidence_plan](friction_and_self_evidence_plan.md); [knowledge](knowledge.md) | Self-claims read every stand | Outcome changes counters, never what he wants |
| 11 | Conflict and change of aims | [layered_goals](layered_goals.md) section 5.7 | Shadow; both judges switched off | He is never shown a conflict |

**One narrow path through the whole loop:** [motor_system](motor_system.md) (added 2026-12-20) runs felt thing, cause,
remedy, judge, act, know. It owns the chain of steps (stage 8) and borrows the rest: the dislike from stage 1-3, the
judge from stages 5-6, what came of it from stages 9-10. Research: `docs/reviews/motor_system_research_2026-12-20.md`
(eight proposed changes, unruled).

Beside the loop, not stages of it:

- **Sources of new values:** [guidance_learning](../plans/guidance_learning.md) (what Travis tells him; today the only
  source of "earned value" nodes) and [identity_estate](../completed/identity_estate.md) (the selective account).
- **Laws for every join:** [dosed_coupling](../plans/dosed_coupling.md). Any stage that starts to influence another
  is a coupling and needs its block there.
- **Rank and tests:** [the_consciousness_program](../plans/the_consciousness_program.md) ranks the organs;
  [du_capability_assessment](du_capability_assessment.md) and [three_loop_demos](three_loop_demos.md) hold the tests
  that would show the loop working.
- **Readers of the drive that move when stage 1 moves:** [continuous_stream](../plans/continuous_stream.md),
  [sleep_as_a_mode](sleep_as_a_mode.md) (vitality), `core/homeostasis_causal.py`.

## 3. Who owns which decision

| Decision | Owner | Settled? |
|---|---|---|
| What the needs are, their setpoints, the drive | core_affect_and_appraisal | Classification ruled (D-1610). Setpoint method and the redrawn set open, Travis |
| How felt signals are delivered to him | affect_drives | Stays beside the affect plan (D-1610) |
| What appraisal is | core_affect_and_appraisal | Rules and learned routes together, read against his concerns (D-1610). No design |
| Whether a need may weigh on a goal | layered_goals | No, until the shadow readers are read (D-0764; J-6411 after 14 awake days) |
| What a goal record holds | layered_goals | Open. Today one sentence |
| What commitment integrity measures | commitment_and_values | Consistency of conduct, weighted by pressure, with recovery (D-1609). No reader built to it |
| What a stand asks of him, and who writes it | commitment_and_values | His own words (D-1609). No channel built |
| The stand ledger, scan, judges, endings | capacity_to_commit | Stays; needs a tidy (D-1609) |
| Conflict between commitments or goals | layered_goals 5.7 | Owned there (D-1609); built in shadow, judges off |
| What "earned value" means | commitment_and_values with guidance_learning | Open, Travis. The name is already live for guidance beliefs |
| Event-cued intentions | Ownerless | See section 4 |

## 4. Parts of the loop no plan owns

1. **Stage 7, remembering at the right moment.** Research exists and an idea exists; no plan. The RDoC depth map
   ranked it first: smallest distance from what is built.
2. **Novelty hunger.** The formula is in `core/climate_engine.py:825-826`; the plans that made it are closed and
   no live plan mentions it. Proposed: core_affect_and_appraisal takes it with the need set.
3. **Outcome into feeling (stage 9 to stages 1 and 2).** Item D owns normalising the satisfaction gap, not writing
   outcomes into it. Proposed: a new item under affect_drives, shadow first.

## 5. Order the plans imply

Nothing below is started by this document.

1. **Read the shadow need readers** (J-6411, 14 awake days after his next start). Gates stage 1 to stage 5.
2. **Settle stage 1 on paper:** the need set and the setpoint method. Travis's calls; they change his felt state.
3. **Outcome into the satisfaction ledger, in shadow** (stage 9). Needs no ruling beyond dosed coupling, and gives
   stages 1, 2 and 6 something real to read.
4. **Stage 7, event-cued intentions.** Independent of 1 to 3; can run beside them.
5. **Goal content** (stage 5): outcome, why, about whom, when it stops being wanted. Design question for Travis.
   GPT's outcome-devaluation test needs this first.
6. **Appraisal** (stage 3) and **the commitment measure** (stage 6): both need stage 5's content and stage 9's
   outcomes to have anything to read.
7. **A need weighing on a goal** (stage 1 into stage 5): last, after 1, 2 and 5, and only by ruling.

## 6. Laws every sub-plan here is bound by

No readout: gauges never reach him; he learns he is wrong by consequence (D-0434). The world answers and never
leads. Modules are not agents: one integrated mind, no part with its own persona. His own models are tools inside
his thought; outside information from a source he should not have is the line. Nothing is a fact for him: source
and confidence on everything. His systems speak in the first person. Offered, never directed (D-0763). Dosed
coupling, additive only, shadow first. Text that reaches a model is never cut. Where research evidence points to an
answer it is followed (D-1608); where it leaves options the call is Travis's.

## 8. What we want, as one case: cold with the fire out

Chosen by Travis 2026-12-20. The wording of each step is Claude's proposal, for Travis to correct. It is a target, not a
design. Code facts below were read, not run (`core/sensorium.py` `act("light")`, `comfort_call`).

**One test item among many (Travis, 12-20):** nothing is coded for this case. The loop is general
([motor_system](motor_system.md) section 2b), and it works when it also handles cases nobody wrote a path for.

**The case.** The study goes cold and the grate is dead. Nobody and nothing tells him what to do about it.

| Stage | What we should see | Today |
|---|---|---|
| 1-2 Felt, disliked | The cold reaches him, and it is his: he would rather it were otherwise | A felt cold line; no one place says "this I do not like" |
| 3 Appraisal and cause | He reads it as his to deal with, and knows why: fire out (also door, window, wet clothes), with how sure | `comfort_call` hands him the remedy: "you could light the fire" |
| 4 An aim is born | "I want this room warm", from the cold itself, not from a sentence he happened to write | Aims come only from his own words or a module's question |
| 5 What it is, and against what | The aim says what would satisfy it, and is weighed against what he is doing. Leaving it, or a coat, or another room, are answers too | One sentence per goal; nothing weighed |
| 6 Holding it | If interrupted he keeps it or drops it for a reason. A failed step does not drop it | No test of keeping or dropping |
| 7 Remembering | Sent out for wood, he comes back and lights it | Clock reminders only |
| 8 Acting | He works back to what it takes (in the study, wood, kindling, a match, a grate that draws) and does the missing steps, without wording each | One hand lights the fire when all of that is already there; gathering wood is a separate deed |
| 9 Outcome | The room warms, or it does not, and he notices which. Relief follows from the warmth, not from having tried | Nothing from a deed reaches satisfaction |
| 10 Learning | Next time he knows what it takes; a belief that was wrong (shut the door, still cold) is weakened | Refusals move confidence in "I can X" only |
| 11 Conflict | If he was in the middle of something he values, the two are actually set against each other | Judges off |

**Where the fire can fail, each already answered by the world in words:** woodpile bare, kindling box empty, match tin
empty, grate choked, wet wood that catches badly, not in the study. These are the test rows: the answer should change
what he does next, and each is a different lesson.

**How we would know it works, not just that a deed fired:**
- Warm already, or wanting the cold: no fire is laid.
- Match tin empty: he does something else or lets it go; he does not repeat the same act.
- Interrupted between gathering and lighting: the wood still gets used, or he says why not.
- The remedy line removed from the world: he still gets to the fire.

**First thing this case exposes:** step 3. While the world names the remedy, we cannot tell what he knows.

## 7. Keeping this doc honest

It is an index. State lives in each sub-plan's `plan-state` block and in the ledgers; if this table disagrees with
them, this table is wrong and gets fixed. Stage states marked here came from the 2026-12-19 audit and crossover
reads. Not re-read for this index: spark_and_loops, pursuits, deed_reading, t5_procedural, noticing_and_doing,
du_capability_assessment (placed from their cards only).
