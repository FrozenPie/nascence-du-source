# GPT's motivation and goal investigation, checked against the code (2026-12-19)

Source: GPT's "Psychiatric investigation 01: motivation, wanting and goal formation", pasted by Travis (T-0250), the
follow-on to the RDoC review (T-0249, `gpt_rdoc_depth_map_2026-12-19.md`). GPT asked for one thing before any build: a
cross-system audit of which motivational systems act on Du, which only record, and which are shadow. This is that audit.
Three read-only code surveys on the live tree; the lines marked (C) were re-read by Claude afterwards. Nothing was built
or changed. Du was down throughout.

## The answer in one paragraph

GPT's reading is right, and the code is plainer than it says. Du has two working pressure routes (the homeostasis
drive becomes his felt valence; the climate reaches prompts, recall, urgency and the timing of thought) and a working
set of goal stores. Nothing connects the two. No need, deviation or satisfaction value is read where a goal is born or
where a goal is chosen. Every goal is born from text: a model labels one of his thoughts, or a module produces a
question. A goal record is one sentence with state and counters. The live choice between goals is a uniform random
draw. What happens to a goal afterwards changes counters (heat, stalls, reminder caps), never what he wants.

## 1. Which signals act, which record, which have no reader

| Signal | Reaches a prompt | Changes a choice | Log only | No reader |
|---|---|---|---|---|
| Homeostasis drive | Yes, as valence = 1 - 2 x drive, in the felt line and mood words (homeostasis.py:101, executive_node.py:314, inner_monologue_node.py:3673) | Thought pacing (stream_drive.py:126), Lane 2 gain | | |
| Which need is the largest (`dominant`) and the per-need shares | | | Yes; the route to Lane 2 was removed (lane2.py:860) | |
| Interoceptive prediction error | | Weak (Lane 2 gain) | Mostly | |
| Two-axis vitality | | | | Yes |
| Climate, nine dimensions | Dominant dimension as a hint and a symbol (orchestrator.py:1236-1237) | Recall bias, urgency, introspection budget (orchestrator.py:2072, 880, 2369) | | |
| Dissonance (two reservoirs) | | Starts an autonomous curiosity cycle (climate_engine.py:1305) | | |
| Liking, relational domain | Through drive | Feeds the warmth need at x0.5 (homeostasis.py:194-195, C) | | |
| Liking, self / world / creative | | | Yes (shadow emotion constructor, off) | |
| Wanting, all four domains | | | Yes | |
| Wanting minus liking (the gap) | | | Yes (normalisation shadow) | |

So he feels the sum of his needs as one number, as mood. Which need it is never reaches him or any chooser.

## 2. GPT's seven deficiencies

| # | GPT's claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Motivational origin: no general path from a state or experience to a new goal | Confirmed, and total | Births: intention from a willed deed that could not run (dispatch.py:421); stand from a scanner quoting his thought (commitment_ledger.py:1408); pursuit from `unresolved=true` in his thought JSON (pursuits.py:691); want from the thought's `intention` field (inner_monologue_node.py:7500); question from that field, curiosity, dream, prism, study (frontier.py:532). No birth site reads a need, a percept or a world event |
| 2 | Goal meaning: a goal should hold an outcome, a reason, who it concerns, success, and when it stops being wanted | Confirmed | Register record: text, state, timestamps, `done_when`, cue, counters, edges (goals.py:148-160). `done_when` only for stands and pursuits. No reason, no target, no steps, no stop condition. Pursuits hold `standing / open / established` but the register keeps only the question text |
| 3 | Arbitration between competing goals | Confirmed | `cands[int(rng.random() * len(cands))]`, policy "uniform" (goal_offer.py:460, C). Offer moments are about 8.75% of eligible idle ticks (0.35 anchor gate x 0.25 dose), not 25% |
| 4 | Wanting against satisfaction has no effect | Confirmed, with a correction | The gap has no reader. But outcomes are mostly never written at all: a deed firing or refused and a pursuit advancing write nothing to satisfaction (dispatch.py:543-572). `intention_formed` and `curiosity_fired` sit behind `satisfaction_callers`, which is not set (C) |
| 5 | Value and opportunity: is it achievable now | Confirmed | A place cue is built and evaluated (goals.py:168, goal_offer.py:155) but only intentions carry one and intentions are not in `LIVE_KINDS` (goal_offer.py:375, C). `intentions.pending_text(location)` ignores `location`. The one live cue is school time, a clock |
| 6 | Commitment and shielding | Half right | A thought-train is shielded (`TRAIN_HOLD`, inner_monologue_node.py:428). A goal is not: the `engaged` state is listed (goals.py:54, C) and nothing sets it |
| 7 | Replacement after abandonment | Confirmed | `goal_change` is a shadow log; an intention drop returns "You let it go" (intentions.py:150); the `spawned_by` and `co_born` edges are read by nothing |

## 3. Where GPT is wrong or out of date

- "Conflicts are detected and judged in shadow." Weaker today: `judge_off_goal_conflict` and `judge_off_what_changed`
  are both True in `data/flow_switches.json` (C), so pairs are saved unjudged.
- "The gap is not read by behaviour" came from the module docstring (satisfaction.py:19-21), which is stale the other
  way too: relational liking does feed the live drive.
- "25% dose" is of anchor moments, not of idle thoughts.
- Persistence without payoff is better covered than GPT found: a frontier question is parked after 4 tries that bring
  nothing new (frontier.py:1070, enforce), restated pursuits cool to dormant (pursuits.py:538), and boredom redirects.
  The register's own `stalled` flag has no reader.
- Stale comments found on the way: satisfaction.py:62 and :72 say two commitment events fire nowhere; they fire at
  commitment_ledger.py:786-790. satisfaction.py:137 says `t4_commit` and `tension_discharged` are not wired live, yet
  subconscious_node.py:3143-3144 fires them (whether that is the live T4 path was not traced).

## 4. What this means for the questions GPT posed

GPT asked whether the trouble is missing function, thin function, or missing connections. By area:

- **Missing connection, parts built.** Opportunity (cue code exists, wrong kinds are eligible). Outcome to satisfaction
  (the ledger exists, the callers are off or absent). Shielding (the state exists, nothing sets it).
- **Thin function.** Goal content. One sentence cannot be devalued, re-routed or replaced, because there is no outcome
  separate from the words. GPT's outcome-devaluation test cannot be run on a record like this: there is nothing to devalue.
- **Missing function.** A birth path from something that matters to him other than his own sentence. Arbitration.
- **Held back on purpose.** Need pull in goal choice (D-0764). The ruling's reason was that two of the five need
  readers were circular (F-4635, F-4636) and it names its own revisit: the shadow replacement readers. That read comes
  before any design that lets a need weigh on a goal.

The same gap shows in section 1 from the other side: `dominant` is computed every tick and goes nowhere.

## 5. Laws that bound any fix

No readout (D-0434): a need may not reach him as a number or a label; the drive already reaches him only as mood.
The world answers and never leads. Modules are not agents: a "motivation system" that picks his goals for him is the
wrong shape; D-0763 says he has many goals and resolves them himself, offered never directed. Additive only, shadow first.

## 6. Order suggested (nothing started)

1. Read the D-0764 shadow replacement readers (commitment from follow-through, warmth from inbound contact). It gates
   everything that joins needs to goals. **Read attempted the same day (F-7601): they were never built.** No code and
   no job came from the ruling. A different graded commitment reading exists (J-6346, `core/stand_view.py`) with 0 rows
   until Du next boots. In the last 30 days `commitment_integrity` was exactly 1.0 on all 1676 rows, so the drive runs
   on four needs: warmth leads on 48.2% of rows, vitality 38.1%, coherence 13.7%, novelty 0.1%. The build is queued
   as a job spawned from F-7601; the old-against-new read needs about 14 awake days after it.
2. Outcome to satisfaction: write deed and pursuit outcomes into the ledger in shadow, so the gap means something
   before anyone proposes reading it. Fits `affect_drives_item_d` (J-6029 is its open gate).
3. Opportunity: let a held goal carry a cue of place, object or being, and meet it by perception. This is the same
   work as prospective memory, first in the RDoC order, and I-0252.
4. Goal content (outcome, why, about whom, when it stops being wanted): design question for Travis, since it changes
   what a goal is. Human research exists (`goal_system_research_comparison_2026-11-14.md`).
5. GPT's ten behaviour tests: three can be read from logs today (resumption, shielding against distraction,
   completion against satisfaction); outcome devaluation and replacement need item 4 first.

Not checked: whether a percept alone can seed a dream or curiosity question; whether a procedure's rung changes which
deed he picks; where boredom takes its signal; whether a parked frontier question is ever un-parked.
