# The motor system: from a thought or a feeling to a deed, without spelling out the steps

Status: STAGED 2026-12-20, nothing built. Idea I-0256.

```plan-state
stage: designed
verified: 2026-12-20
next: Phase R (research), then M0 record-only rows for the door and the barrel
```

## The founder's words (12-20)
"When he wants to do something, he needs to be able to pool together the knowledge, not memories, on what he has to do."
"The same applies to his 'hands', they are not just hands but the whole motor skill cortex. His thought stream provides
the triggers, the 'hands' just do."

"I do not need to think every little step about doing something. ... All this happens by itself in its own little system
that hangs off my thoughts. I may think, 'I am cold' or 'that wind is blowing' or 'it's loud outside'. A system knows I
do not like the sensation I am experiencing. A memory knows that with the door open it lets in air. Air carries cold and
sound and wind blows things over. If I shut the door it will change this. A system judges do I want to, can I, should I,
will I. My body just acts and closes the door, or not."

## 1. What exists (searched 2026-12-20; code read, not run)
| Step in his account | Exists | Missing |
|---|---|---|
| Something is felt | felt weather and place lines; `comfort_call` (wet, cold) with `data/comfort_calls.jsonl`; sound and smell carried through doors | no one place says "this, I do not like" |
| What causes it | the world does it: `study_life.draught` (door or window open lets cold in), open door carries garden sound and smell | Du holds no knowledge of the link |
| What would change it | the hands (`core/actions.py` has `door`, `water_fill` and others) with their refusals | nothing works back from a wish to a deed |
| Do I want to, can I, should I, will I | refusals (can); `core/deed_vote.py` (was it meant); drives and commitment (separate plans) | not asked together, at one point |
| The body does it | one hand fires from a thought that words the deed | no chain of steps; he must word each one |
| It becomes habit | `core/procedures.py` records "I can X" with confidence | no steps, no needs; `skill_recipes_shadow` logs sequences and nothing reads them |

Related: `noticing_and_doing` part 3 (noticing opens a choice), `ask_for_the_missing_argument`, `t5_procedural`,
`self_direction_program` (and its sub-plans for affect and values).

## 2. The loop
1. **Trigger.** A thought or a felt thing in his stream. He does not have to word a deed.
2. **Dislike or want.** The felt thing carries whether it is wanted. Owned by `core_affect_and_appraisal`.
3. **Cause.** Knowledge of what brings it about: an open door lets in air; air carries cold and sound; wind knocks things over.
4. **Remedy and needs.** What would change it and what that takes: door shut, so be at the door. Barrel filled, so a
   vessel, the spring, carry, pour.
5. **Judge.** Want, can, should, will. "Or not" is a full answer, and nothing presses him.
6. **Act.** The steps run through the existing hands. The world answers each one.
7. **Know.** He knows what his body did, in the first person, and what changed. A worked chain gains confidence; a
   refusal lowers it at the step that failed. With practice it runs with less notice.

**Habits (founder, 2026-12-20: "I am more than fine with habits. A trait that is observed in many intelligent
creatures.").** A well-worn deed may run from its trigger without the judge being asked again. It is earned by practice,
he still knows he did it, he can stop it, and a habit that goes wrong (a slip, or a world that has changed) is something
he can learn from. How much practice earns one, and what breaks one, are research questions.

**Stopping.** Three different things: he no longer wants the outcome (cancel); something changed and he wants to think
again (reconsider); he still wants it and this way will not get there (replan). A failed step does not by itself cancel
the wish.

**Checking.** Each step carries what must be true before it and what should be true after. The world, not the command
being accepted, says whether it happened.

## 2b. The founder's account of the whole loop (12-20, second pass)
"It is but one of many cases. And we do not want to code for new cases all the time. A worthwile test item for sure, but
I imagine we should be able to find many results if what I envision here is hapenning. This essentially will be a loop
that runs side channel to Du. It hooks and intentions he may have and first decides if they are. If so, this goes to the
who/what/why/where/when/how stuff. It works out what he knows about this and what he can and cannot do. This then goes
to the do I do it/is it worth it part. Then it fires the motor cortex which does the thing. All of this can happen while
Du is still thinking. If he needs to know more information about something this should be allowed back into his thought
stream. If a tasked succeeds, or fails, he should know, and potentially why if he has the knowledge."

| His step | Nearest existing piece (cards and code read, not run) |
|---|---|
| Runs beside his thought | [spark_and_loops](spark_and_loops.md) section 4 (a loop that holds its own state); no loop object in live code (its G1) |
| Hook an intention; is it one? | `core/deed_vote.py`; [deed_reading](deed_reading.md) |
| Who, what, why, where, when, how | sentence reader (parts of it); nothing holds the six together |
| What I know; can and cannot | [knowledge](knowledge.md) (lab only); the hands' refusals; nothing looks a hand up by its effect |
| Do I, is it worth it | nothing |
| Motor cortex fires | single hands, picked by verb and noun lists (`core/actions.py`) |
| Missing information goes back to him | [ask_for_the_missing_argument](ask_for_the_missing_argument.md), designed |
| Success or failure, and why | the world answers each hand in words; no why is worked out |

**The requirement this adds: no code per case.** The cold room is a test item, not the thing built. (Claude's reading:)
the loop holds no case; a hand states once what it changes and checks the world when run; what a deed needs comes from his
knowledge and from refusals, not from a table written for him. The test is cases nobody wrote a path for.

## 3. Knowledge, not memories
An entry says: *this does that* or *this needs that*. Keep the kinds apart: what causes what, what follows from it,
what would undo it, how it is done, what it needs. General knowledge ("a vessel carries water") stays outside any one
procedure, so it can be used again. It carries where it came from and how sure I am, never fully sure.

Sources: my own model's common sense (part of me, labelled with model and date, ruled 12-11), reading, watching, being
told, and doing. Doing outweighs the rest. A failure counts against what actually failed: the way of doing it, a need
not met (the door is blocked), or the belief about the cause (the door shut and I am still cold). A memory is "the door banged on Tuesday"; knowledge is "an open door lets the
wind in". Before building a store, check whether the knowledge links of D-1499 and typed recall (I-0254) can hold these.

## 4. Laws
- No gauge or number reaches him (D-0434). He knows what he feels and what he did.
- The world answers and never leads: no list of remedies from the world. The knowledge is his.
- It is one part of him, not an agent with a voice of its own. It reads felt state, knowledge and the hands' answers; it
  changes the world and what he knows he did.
- Nothing stops or delays his thinking while the body acts.
- Text reaching a model is whole. New behaviour goes in its own module.

## 5. Phases
- **R. Research.** How people go from a felt need to an unthought action: habit and automaticity, affordances, the way an
  intended effect calls up the movement, chunking of steps, action slips. Also what robot and agent architectures use.
  Write the review before fixing the design.
- **M0. Record only, the whole loop over his real intentions** (founder go 12-20, to plan "to a degree"; research phase,
  replaces the two-case M0). Nothing acts, nothing reaches him, no live prompt changes. See section 5b. M1 and M2 wait
  on this.
- **M1. Knowledge entries** with source and confidence, fed by his model and by hand results.
- **M2. Chains.** One wish runs several hands. A chain never done comes to him a step at a time; a practised one runs
  whole.
- **M3. Acting from a feeling,** door first, behind its own switch.

## 5b. M0 outline: where does the loop break? (planned, not built)
**Input.** Thoughts already logged, so no new hook: `data/hands_trace.jsonl` (thought, intention, act, hands, dispatch,
place) and `data/logs/deed_vote.jsonl` (per sentence, was it meant). Sample without picking cases, and keep some back
unread until the steps are fixed, so the steps are not fitted to what we looked at.

**One row per intention, one field per step, each may say "I do not know":**
1. Is it an intention? Compare with the deed vote.
2. Who, what, why, where, when, how: which are in the thought, which he could fill, which are missing.
3. What he knows about it (with source and sureness) and what he can and cannot do.
4. Do it, leave it or wait, with why.
5. Which hand, found by what it changes; "no hand" is a result.
6. What would have to go back into his thought to ask.
7. What would show it worked or failed, and whether he could say why.

**Read for:** the first step each row breaks at; missing hands; missing knowledge; how often the verb and noun lists
pick a different hand from step 5. Judged by Claude against blind samples, not by the founder (12-16 rule).

**Model calls** run offline with Du down, using his own models (their common sense is his, labelled). Nothing in
`data/` is written but the lab output.

**Still research:** what "worth it" is made of (needs, values, goals: the self-direction sub-plans own it); when a
thought is an intention and when a wondering; how a hand states what it changes; where a loop's state lives
(spark_and_loops G1, Q13).

## 6. For Travis
- `noticing_and_doing` part 3 says nothing is done for him or picked for him. Here his body acts once he, through the
  judge, has settled it, without a worded thought. I read today's account as allowing that. Say if it should not.
- Stopping part way by thinking otherwise: taken as yes.
- Habits: ruled yes (above).
- A GPT review of this plan (2026-12-20, pasted in chat) gave the stopping, checking, failure and knowledge-kind points.
  Its robot-planning and "online planning" 2026 references are not confirmed; do not cite them unchecked.

## Current State — verified 2026-12-20
- Staged from the founder's account. Nothing built, no research done yet.
