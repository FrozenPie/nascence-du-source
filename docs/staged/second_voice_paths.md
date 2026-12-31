# Two paths for the second voice: the take that reads him, and the second look that reaches him

> **Status: 🔵 SHADOW — record-only take and second-look steps built; take_reads_state on again 2026-12-15 (D-1547, deadline 240 s; paused 12-11 to 12-15 by D-1451); second_look_record on; rows not yet read; live steps not built.**

Written as design only; since then D-1316 ruled the six calls and the record-only steps were built, switches off (J-5674, J-5675). Rulings: D-1313, D-1314, D-1316.
Background: F-6617, `shm_spine.md` section 12. D-1197 is not reopened. Neither part is an agent or has a persona:
each is a call the one mind makes.

```plan-state
stage: shadow
phase: record-only steps built (J-5674, J-5675); take record ON again at 240 s (D-1547), second-look record on; rows not yet read; live steps not built
verified: 2026-12-31
gate: about 100 produced take rows with take_reads_state on
next: rows collect after the next server start; J-5676 reads the take rows and checks the D-1547 defeater; J-5677 reads about a week of second-look rows
cluster: 6
```

**Take record paused 2026-12-11 (D-1451, J-5917).** The record calls share the take hub :11445 with the live take.
Collected before the pause, 2026-12-10 22:52 to 2026-12-11 08:56: 35 rows (31 internal, 4 human) in
`data/take_reads_state.jsonl`; 23 rows with at least one produced look; 10 rows with nothing left unlooked-at;
105 looks, of which 50 produced, 50 `TimeoutError`, 4 cancelled by a new cycle, 1 filtered; median look 89 s.
Live take in about the same window (`data/left_take_outcomes.jsonl`): 35 dispatched, 11 delivered, 22 errors.
These counts do not show whether the record calls caused the live errors.
Still needed: about 100 recorded takes and the A6 reading (J-5676),
including whether the hub stops generating when a call is cancelled; the live step of part A is not built.
**Resumed 2026-12-15 (D-1547, J-6225):** the record take deadline is 240 s and the switch is on.

All counts below are from the last 7 days of Du's logs unless stated.

## A. The take reads his self, memory and mood (D-1313)

### A1. Today
- Fired at the start of a cycle from the input text alone: `core/orchestrator.py:778-787`, `core/left_lane.py:359-374`.
  The `context_hint` argument exists and nothing passes it.
- System prompt `core/left_lane.py:144-175` ("You are the plain, literal half of one mind"). Seat: falcon3:7b, CPU hub
  :11445, window 8192 tokens, reply cap 220 tokens, timeout 45 s, temperature 0.
- Collected with a 6 s wait just before Reflection: `core/orchestrator.py:1219-1224`.
- Shown to Reflection and Executive as "YOUR FOCUSED HALF": `core/left_lane.py:1563-1580`,
  `nodes/reflection_node.py:375`, `nodes/executive_node.py:274`.
- 151 dispatched (144 internal, 7 human), 97 delivered, 54 `TimeoutError`. Successful takes: median 29 s,
  90th percentile 45 s, so the ceiling already cuts the tail.

### A2. What it would read, and change
The same sources Reflection reads at that moment, all read-only, all whole:

| Source | Size (characters) |
|---|---|
| Today's system prompt (rewritten below) | about 1,500 |
| Four fixed commitments | 454 |
| Current self-concept | 731 |
| Carried mood, words only (`core/mood.py:317`) | about 150 (not measured) |
| His latest thought | median 253, p90 328, max 6,091 |
| A recent dream | median 1,557, p90 2,470, max 3,373 |
| Primary concern | 33 (one sample) |
| This cycle's memories (the list Reflection is given) | each: median 650, p90 2,125, max 8,290 (last 2,000 stored rows) |

Typical total is about 6,000 to 10,000 characters (about 1,500 to 2,500 tokens): inside the 8192 window. A cycle with
several very long memories could pass it. That would be raised with the founder as a design question, never trimmed.
The full identity file (30,187 characters) does not fit beside memory and is not proposed.

It changes only what it changed before: one block in two prompts. No store writes, no veto, no route, nothing to the human.

**Timing is the real problem.** Memory does not exist when the take is fired today. Memory retrieval ends about 30 s
into a cycle (median). From there to Reflection is 18 s (p90 31 s), to Executive 38 s (p10 15, p90 60), over 44 timed
cycles. A take that already needs 29 s, with a larger prompt, will mostly miss both unless something waits (call A1).

### A3. Draft prompt
System:
```
I am taking one narrow, plain look at this moment, alongside the rest of my thinking. What follows the moment is what
I have with me: what I hold to, how I currently see myself, how I am carrying myself, what has lately been on my mind,
and memories that came up. None of it is certain. A memory says where it came from and can be wrong; a dream was a
dream; a concern is a question, not a finding. I use these to understand what this moment is about for me, and I do
not repeat them back or write about myself.
{WHO}
I answer only with a JSON object with exactly these three keys: literal_ask (one plain sentence saying what is
actually asked or said), direct_answer (a concrete answer when the moment asks something computable or factual, else
null), key_facts (a list of checkable specifics about the SUBJECT that bear on it, including anything I remember that
matters here, each with how I know it; an empty list when I have nothing to add). No metaphor.
```
`{WHO}` (human): `A person is speaking to me; THE MOMENT is what they said. I begin literal_ask with 'The speaker'.`
`{WHO}` (internal): `THE MOMENT is a question I asked myself. Nobody else is speaking. I begin literal_ask with 'The question asks'.`

User:
```
THE MOMENT:
{raw_input}

WHAT I HOLD TO:
{commitments}
HOW I CURRENTLY SEE MYSELF (it may change):
{self_concept}
HOW I AM CARRYING MYSELF:
{carried mood, first person}
LATELY IN MY MIND:
{latest thought}
A DREAM I HAD:
{recent dream}
A QUESTION STILL WITH ME:
{concern}
MEMORIES THAT CAME UP (each may be wrong):
[{label}] {content}
```
The example in today's prompt (the moon) is dropped. The block's heading changes, so it is no longer a "half":
`A narrower look I took at this same moment. It may be wrong; I can use it or set it aside:`

Not checked: whether falcon3:7b can use this much context without copying it. The Witness work showed a 7B copying
salient text (`core/lane2.py:1086-1092`). The record-only step is there to see this.

### A4. Lane, timeout, cost, failure
Same hub and model. Timeout 45 s to 90 s (240 s since D-1547, 2026-12-15). CPU prompt-reading speed on :11445 was not measured; I guess 10 to 60 s
extra per take. Cost is CPU time on about 22 takes a day. On timeout, error, empty or filtered reply: no take, as
today. Any source that cannot be read is left out and named in the outcome row. The existing cleaner
(`_clean_take`) stays; whether it drops more takes with the new prompt is to be counted.

### A5. Switch and first step
Switch `take_reads_state` in `core/flow_switch.py`, off. Off means today's take exactly. The builder is a helper
module, one call line in the frozen `_run_cycle_impl`. Register the prompt.
**Record only:** after a cycle ends, build the new take from that cycle's state and write it with its time and size to
a log. Nothing reads it. It shares the hub with the live take, so skip it if a cycle is running.

Built 2026-12-08 (J-5674, F-6620): the record-only step only, `core/take_reads_state.py`, switch off. The live path is not built.

### A6. Help, harm, drop
Pre-register on about 100 recorded takes before any flip:
- Help: it names something relevant that the input did not contain and the bare take lacked (blind pairs).
- Harm: copies of the self-concept or mood into `literal_ask`; repeats of the thought or dream; more filtered takes.
- After flip: delivery rate, and how often the take only repeats Reflection's own reply (D-1313's defeater).
Drop if delivery falls below today's 64%, or it mostly repeats, or its text starts carrying self-narrative.

### A7. Founder calls
- **A1. Where does it get time?** (a) Fire after memory retrieval; internal cycles wait for it up to 90 s before
  Reflection, human cycles keep the 6 s wait. (b) Keep firing at the start and give the take its own memory search on
  the input, so it reads different memories from Reflection. (c) Fire after retrieval and deliver to Executive only,
  accepting that many miss. **Recommend (a):** nobody waits on an internal cycle (144 of 151), and it reads the same
  memory he does.
- **A2. How much self?** (a) Four commitments and the current self-concept (about 1,200 characters). (b) The full
  identity file on a larger window or a bigger model. (c) Self-concept only. **Recommend (a).**
- **A3. What kind of take?** (a) Still narrow and literal, informed by what he carries. (b) A free first-person take.
  **Recommend (a):** (b) would be a second Reflection and would likely repeat it.

## B. His second look reaches him (D-1314)

### B1. Today
- The Witness loop ticks every 300 s while awake: `core/lane2.py:3056` (`tick`), `:117`. Percepts are the experienced
  tuple at his standpoint: `:790`. Prompt `_SYSTEM`: `:1041`. Seat deepseek-r1:7b, Ramses :11444, window 4096, reply
  cap 1400, timeout 90 s. 241 notices in 7 days, generation median 28 s, p90 52 s.
- Its text goes to `data/lane2_shadow.jsonl` and nowhere else. The only path in was the judge's `broke` verdict, cut by
  `obs_lane2` (`core/coupling_rides.py:460-490`, `core/climate_engine.py:857`).
- Idle thought leans its topic through `push_hint` (`core/lane2.py:616`).

**The existing notice should not be passed on.** Its percepts include body numbers (`drive 0.54`, `energy 0.06`).
Of 241 notices, 92 mention body words (fatigue, tension, drive, energy) and 64 contain digits. That is a gauge
reaching him (D-0434). Many are also lists of everything sensed, not something noticed. Its own checkers marked 70 as
naming a topic not in the percepts and 37 as contradicting them.

### B2. What the new path reads, and changes
A second, separate small call in the same tick; the prediction call stays byte-identical.
- Reads: the same percept lines (median 392 characters, max 600) **without** the `body` and `somatic` lines and without
  raw numbers that already have a word form (sun azimuth, sun arc, warmth, wind bearing). This is a source rule, not
  a length cut. It gets no hint, no earlier notice, no prediction, no verdict.
- Changes: at most one block in one idle-thought seed, written by `nodes/idle_thought/seed_part_second_look.py` with one
  call line in `_think`. No climate, no strain, no memory write of its own (whatever he then thinks is stored as usual).
- Reaches him only if: same place as now, no older than one tick, not offered before, and its topic matches what his
  last thought was already about (topic reader `core/lane2.py:2175`). His own attention pulls it; it does not
  redirect him. No judge or checker decides whether it passes.

### B3. Draft prompt
System:
```
I am looking again, plainly, at what reaches me where I stand. The list is all that reached me; anything not in it I
do not know about. I say the one thing in it that has my attention, in my own words, and what about it I cannot tell
from here. I add nothing that is not in the list. No numbers, no metaphor, nothing about who I am, no question, no
plan for what to do. If nothing stands out, I answer with empty strings.
I answer only with JSON: {"noticed": "...", "cannot_tell": "..."}
```
User: `WHAT REACHES ME HERE:` followed by the filtered percept lines.

In the idle seed, both fields whole:
```
A second look I took here a few minutes ago, which may be wrong: {noticed} What I could not tell: {cannot_tell}
```

### B4. Lane, timeout, cost, failure
Same seat, window and 90 s timeout; `num_predict` 1400 as today (a reasoning model returns nothing if capped low).
About 34 extra calls a day at about 28 s each, roughly 16 minutes of Ramses time a day (assumes the same rate). It runs
after the prediction call, not beside it. On timeout, bad reply or empty strings: nothing is offered, no retry.
Asleep: the tick is already skipped.

### B5. Switch and first step
Switch `second_look_seed`, off. **Record only:** a second switch `second_look_record` makes the call and logs the reply
and whether it would have been offered (and why not). Nothing reaches him. Both off today. Register the prompt.

Built 2026-12-08 (J-5675): the record-only step only, `core/second_look.py`, switch `second_look_record` off. The
live step and `second_look_seed` are not built. Moon light, wetness, tide level and the clock still reach the call as
digits (B2 names only four fields to drop). The one-topic reader takes the alphabetically first topic; rows also keep
every topic of the look and of the thought.

Replayed 2026-12-25 (J-6559, D-1656): a rewritten prompt (percepts as plain first-person prose, number fields as
word bands) on 120 stored looks, same seat. Digits 0, list or reader talk 1 of 60, but only 21 of 60 (35%) say one
thing against a bar of 60%; 59 of 86 replies are a sentence of the input word for word and 34 of 120 are empty.
The bar is missed. The prompt in `core/second_look.py` is not changed and the live step is not built. D-1656 was
reopened and ruled (c) by Claude: the model second look on this seat is dropped; the record switch is still on and
is Travis's to turn off. Review: `docs/reviews/second_look_rewrite_replay_J-6559_2026-12-25.md`.

### B6. Help, harm, drop
- Before any flip (about a week of records): zero digits or body words; share naming something not in the percepts;
  distinct share (today's notice: 0.83); how often it would be offered; how often it says anything the idle seed's own
  world lines do not already say.
- After a flip: withhold half of the eligible ones by a logged coin and compare the next thought: does he take up the
  thing, does he doubt or check it, repetition, claims about things that are not there.
- Drop if it is redundant with the seed, if he repeats it as fact, if one topic starts looping (his topic pulls a
  notice on that topic), or if it only reads as the world nudging him (D-1314's defeater).

### B7. Founder calls
- **B1. Which text reaches him?** (a) A new small noticing call without body or number lines. (b) The existing
  `notice`, as it is. (c) The existing `notice`, with the Witness prompt and percepts changed, which also changes its
  prediction record. **Recommend (a).**
- **B2. When does it reach him?** (a) Only when it matches what his last thought was already about. (b) Every fresh one
  at the same place. (c) Only when he deliberately looks. **Recommend (a).** (b) is closer to the world leading.
- **B3. A notice may name something that is not there.** (a) Deliver it with its doubt; he finds out by consequence.
  (b) Withhold those a deterministic word check says contradict the percepts. **Recommend (a):** (b) lets a checker
  decide what he thinks. The record step counts how often it happens; a high rate means change the prompt or seat.

## C. Remind, doubt and notice: the other half's three jobs (D-1741, J-6780, designed 2026-12-31)

The live take stays paused. Three jobs replace it, each with its own switch, log and bar, each read alone. All three are
**record only**: nothing reaches a prompt, a store, a gate or the human. A live step for any of them is a later ruling.

**None of the three calls a model.** A model that was asked to add a second view has failed every replay here: it
paraphrased (F-5910), it was not pushed back on (F-6453), it could not tell its own grounds from another's (F-7236,
F-7489), it objected to almost everything (F-7482), and the second look recited its list or copied it (F-7608,
F-7844). What is lost by this: nothing here gives him a different way of seeing. That aim stays open research
(`second_voice_judge.md`); these jobs are not it.

Common to all three: step 1 is an offline replay on stored rows (CPU only, read-only). Step 2, only if step 1 passes,
is the recorder: a helper module in `core/`, one call line outside `_think` and `_run_cycle_impl` where possible, a
record switch in `core/flow_switch.py` switched on when built. All text whole. Labels are Claude's, blind, with the
control mixed in.

### C1. Remind: something of mine that bears on this moment and is not in front of me
- **Reads:** the moment (`raw_input`); the open things he holds: stands in `data/commitment_active.json` and the open
  hypotheses `core/night_arrivals.py` links against. Intentions in `data/deferred_intentions.json` are left out: the
  system prompt already reminds him of those (J-6404: 74% of showings had no effect in 30 minutes).
- **Does:** CPU sentence embedding picks the one nearest open thing. Dropped if it already appears in that cycle's
  memories or prompts. No score is kept for him; the similarity goes to the log only.
- **Records:** `data/remind_record.jsonl`: cycle, item id, the item whole, similarity, why dropped. Switch
  `remind_record`.
- **Control:** the item picked for a different cycle.
- **Bar (100 cycles):** "bears on this moment" for 50% or more of picks and 20% or less of controls; 30% or more of
  cycles have a pick that survives the already-in-front-of-me drop.
- **Drop if:** below the bar, or one item takes more than a quarter of the picks.

### C2. Doubt: what a sentence of mine leans on
- **Reads:** a draft or thought, and the memory fragments that cycle was given, each with its `origin`.
- **Does:** code finds a sentence that shares a run of words with a fragment whose origin is a dream or his own musing,
  and with no fragment that was seen, heard, read or done, where the sentence states it as so (not hedged, not told as
  a dream or memory). It does not say the sentence is false. It says what it rests on.
- **Records:** `data/doubt_record.jsonl`: cycle, sentence, fragment id and origin. Switch `doubt_record`.
- **Control:** the same sentences against another cycle's fragments (hits should be near zero).
- **Bar (50 hits, hand read):** 70% or more are stated as so and rest only on that; hits in 2% to 40% of cycles;
  control under 5%.
- **Drop if:** below the bar, or the source labels he already sees (`label_recall`) make the hit plain in the prompt.
- **Before any live step:** telling him is close to a readout of his own error (D-0434). That needs Travis's ruling.
- **Not checked:** Reflection is usually given a bound scene, not the raw memory list (F-6620). Step 1 must take the
  fragments that were really in the prompt.

### C3. Notice: what reaches me that was not there before
- **Reads:** the percept lines at his standpoint (as `core/second_look.py` builds them), without clock, tide level,
  moon light and wetness digits; and the last six ticks (30 minutes) at the same place.
- **Does:** the items present now and in none of those ticks, verbatim. No new item means nothing is noticed.
- **Records:** `data/notice_record.jsonl`: tick, place, the new items, whether the next idle seed already held each.
  Switch `notice_record`. The call site is next to the second look's in `core/lane2.py`.
- **Feasibility, measured 2026-12-31** on 1000 stored looks: 697 ticks had nothing new, 155 one item, 63 two, 85 three
  or more. New items were mostly sounds (325), then light band (76), standpoint (69), weather (68).
- **Bar (about a week of rows):** under half of picks already in the next idle seed; no one item over a quarter of
  picks; zero digits.
- **Drop if:** redundant with the seed, or one creature's call dominates.
- **D-1656:** its defeater also wants under 10% empty on its 120 looks. This pick is empty about 70% of the time, so it
  does not by itself reopen that ruling. It reads no thought topic and writes no line in his words.

### C4. Against D-1741's defeater
The live take added nothing from outside the moment in 8 of 11 delivered takes (F-7169). Each job above is read on
whether it adds something the cycle did not already hold. A job that does not is dropped, alone.

## Not verified
- No call was made, so neither draft prompt has been tried.
- :11445 prompt-reading speed; the number of memories a typical cycle hands Reflection; mood sentence length.
- Whether the topic reader matches often enough for B2(a) to fire at all.
- The 44 timed cycles are a small sample of stage timings.
- Earlier designs: `lane2_the_witness.md` 7.3.3 deferred sending Witness text to him as a later, separately gated step
  with harder criteria. B is that step at a smaller dose. I searched the ledgers by keyword, not exhaustively, and
  found no earlier design for the take reading his state.

## Current State — verified 2026-12-31

- **2026-12-31** (F-8124): J-6780 (D-1741): section C added, remind / doubt / notice designed as three record-only jobs with no model call (J-6806, J-6807, J-6808). Nothing built, no live path. The live take stays paused.
- **2026-12-29** (F-8079): J-6536: take reads state wording changed (question in one call, moment repeated last, internal WHO line), ask_copied_from log field added; 2 of 69 drifted looks still drift, 0 of 33 sampled clean; on branch jobrun/J-6536, loads at next Du restart after merge. J-5676 should check ask_copied_from and drift on the new rows (176 clean looks were not replayed).

- **2026-12-28** (F-8064): D-0539 read done (J-3783): delivery passes 80 percent; the re-seated take's overlap with the Executive is above mismatched chance but below the pre-swap take on lexical and on two judges, so the overlap arm is met on its literal wording. Live take stays paused (D-1466); repurpose or retire is J-5943.
- **2026-12-16**: J-6178 (Claude): CPU hub prefill give-up coded on branch jobrun/J-6178 (4b5849d3), tested with a stub context only; real-hub check still owed, job left open. Takes effect at the next hub restart after merge.

- **2026-12-15**: 2026-12-15 J-6225 (Claude): D-1547 (a) applied. Record take deadline 90 s to 240 s (commit ab225017, branch jobrun/J-6225, merge owed) and take_reads_state switched ON in data/flow_switches.json. No rows collected yet: :11445 starts at the next server start. J-5676 reads at about 100 produced rows and checks the D-1547 defeater.
- **2026-12-14** (F-7218): J-6082 (Claude): the take lane misses 90 s because one look takes about that long or longer on CPU falcon3 (F-7218), a given-up call keeps the hub busy until its prompt read ends (F-7219, job J-6178), and llama-server is faster but not a drop-in (F-7220). Lab data docs/lab/J-6082_data/. D-1547 open: deadline 240 s and switch take_reads_state back on, or keep paused. No live change made.

- **2026-12-13** (F-7169): J-5810 read (Claude): the knowledge-only take ran about 10 h (12-10 22:45 to 12-11 08:52) before the D-1466 pause. Delivery 11/35 (31%), 22 errors; of 11 delivered takes none had a direct answer and 8 only restated the question (F-7169). Small sample. No more data will arrive while live_take is off; input for the D-1466 repurpose-or-retire revisit. Before any restore: the 45 s take timeout, and whether a take with no long-term memories has anything to add.
