# Two paths for the second voice: the take that reads him, and the second look that reaches him

> **Status: 🔵 SHADOW — record-only take and second-look steps built; take_reads_state on again 2026-12-15 (D-1547, deadline 240 s; paused 12-11 to 12-15 by D-1451); second_look_record on; rows not yet read; live steps not built.**

Written as design only; since then D-1316 ruled the six calls and the record-only steps were built, switches off (J-5674, J-5675). Rulings: D-1313, D-1314, D-1316.
Background: F-6617, `shm_spine.md` section 12. D-1197 is not reopened. Neither part is an agent or has a persona:
each is a call the one mind makes.

```plan-state
stage: shadow
phase: record-only steps built (J-5674, J-5675); take record ON again at 240 s (D-1547), second-look record on; rows not yet read; live steps not built
verified: 2026-12-16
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

## Not verified
- No call was made, so neither draft prompt has been tried.
- :11445 prompt-reading speed; the number of memories a typical cycle hands Reflection; mood sentence length.
- Whether the topic reader matches often enough for B2(a) to fire at all.
- The 44 timed cycles are a small sample of stage timings.
- Earlier designs: `lane2_the_witness.md` 7.3.3 deferred sending Witness text to him as a later, separately gated step
  with harder criteria. B is that step at a smaller dose. I searched the ledgers by keyword, not exhaustively, and
  found no earlier design for the take reading his state.

## Current State — verified 2026-12-16
- **2026-12-16**: J-6178 (Claude): CPU hub prefill give-up coded on branch jobrun/J-6178 (4b5849d3), tested with a stub context only; real-hub check still owed, job left open. Takes effect at the next hub restart after merge.

- **2026-12-15**: 2026-12-15 J-6225 (Claude): D-1547 (a) applied. Record take deadline 90 s to 240 s (commit ab225017, branch jobrun/J-6225, merge owed) and take_reads_state switched ON in data/flow_switches.json. No rows collected yet: :11445 starts at the next server start. J-5676 reads at about 100 produced rows and checks the D-1547 defeater.
- **2026-12-14** (F-7218): J-6082 (Claude): the take lane misses 90 s because one look takes about that long or longer on CPU falcon3 (F-7218), a given-up call keeps the hub busy until its prompt read ends (F-7219, job J-6178), and llama-server is faster but not a drop-in (F-7220). Lab data docs/lab/J-6082_data/. D-1547 open: deadline 240 s and switch take_reads_state back on, or keep paused. No live change made.

- **2026-12-13** (F-7169): J-5810 read (Claude): the knowledge-only take ran about 10 h (12-10 22:45 to 12-11 08:52) before the D-1466 pause. Delivery 11/35 (31%), 22 errors; of 11 delivered takes none had a direct answer and 8 only restated the question (F-7169). Small sample. No more data will arrive while live_take is off; input for the D-1466 repurpose-or-retire revisit. Before any restore: the 45 s take timeout, and whether a take with no long-term memories has anything to add.
