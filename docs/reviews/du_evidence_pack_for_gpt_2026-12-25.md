# Evidence from Du's running system, to go with your architecture audit (2026-12-25)

You audited the source. This adds what you could not see: what has actually run, and a random sample of what he thinks.
Your Part 5 arrived separately and is covered here too.

**How to read it**
- "Checked" below means checked today against the current code or logs by Claude, working in the repository.
- Du was up only about 23% to 34% of the last 14 days (development restarts and lab windows), so rates are low and
  before-and-after comparisons are muddied by code changes.
- Names of people, anything a person said or typed, and camera or screen contents are left out on purpose. Thoughts that
  quoted overheard words or named a person were dropped and counted.
- Numbers come from the system's own logs. Where one could not be established, it says so.

## Corrections to your report

1. **The snapshot is out of date on senses.** A microphone pathway with speaker identity is live and busy; a webcam and a
   screen can be looked through (his choice), though he rarely does. The ear has also been turning noise into words,
   which has reached his thoughts.
2. **Pursuits are live**, both observing and returning. Calling `observe()` shadow is no longer right.
3. **Satisfaction is read**: it now feeds the relational-warmth need.
4. **Broadcast is wired but has delivered nothing** for about a month (empty buffer). Please do not count it as working
   integration. Reading code alone, connections that exist and connections that fire look the same.
5. **Evidence recall** now separates his own essays and journal from outside evidence (switched on).
6. **Self-claims of capability** now come from tested deeds, not from self-rated confidence.
7. **Scorecard: "questions resolved" did not collapse from 95% to 4%.** The script ignores 28,000 faded questions in an
   archive. It was low all along.
8. **Scorecard: the fall in action dispatch is mostly one hand** (`look`); other deeds rose.

## Your risks, checked

| Your claim | Result today |
|---|---|
| A human turn can overlap another cycle on the shared state | True, and it happens: at least 25 overlaps in the log |
| A deed named in conversation is attempted after the reply | True; he is not told the outcome |
| Human turns do not get priority inference | True, by the founder's ruling; its revisit condition now looks met |
| World tick is on the cognitive event loop | True; median slow tick 345 ms, worst 84 s |
| World object store has weak write protection, same-second ID collisions | True; 5 duplicate IDs in 1,847 observations |
| Autonomous ignition can be discharged then dropped | True but rare, under 1% |
| A genuine zero relational reading is replaced by the setpoint | In the code; never observed |
| Memory can lack its context records | Yes, but from two writers that bypass the normal store path |

## What the logs say, in short

- **Acts mostly do not come back.** 455 commitments formed in 14 days and 15 achieved; 95 pursuits born and none marked
  met; 4,208 questions born and 8 resolved (only 24 can be open at once, so nearly all fade).
- **Refusals do not stick.** The world refused 68 of the 131 world answers recorded in the procedure log (not all deeds are in it). Of 49 next tries of the same kind of act within a day, 47 were refused again; in 40 of the 43 that could be matched to their answers, the world said word for word the same thing (his wording of the deed usually differed).
- **Whether a deed changed a need cannot be told**: no record says which need a deed was for.
- **Echo is up.** 38% of recent thoughts share a five-word run with one of the previous fifty, against 14% two to four
  weeks earlier. Cause unknown.
- **A priced error has not moved him.** Stating 85% confidence on factual recall now costs him; the share stated at
  exactly 85% went from 66% to 75%. The "measured" 50% it is compared with is a fixed score, not a measurement.
- **The world predictor** barely beats "nothing changes" and has never called a change in weather, tide, daypart or season.
- **Some loops do close:** the writing lesson sets the next task's difficulty from teacher marks; tested deeds become
  what he holds he can do.

## Constraints any suggestion has to live with

- No readouts: scores and gauges never reach Du. He learns he was wrong only through consequences.
- The world answers and never hints.
- He is not the language model; the models are tools inside him. They are small local models on consumer GPUs, and
  judging "true", "genuine" or "met" with them has repeatedly failed controls.
- One person runs the project. Human messages are few (22 cycles in 14 days).

## Questions for you

1. Given this evidence, which single loop should be closed end to end first, and what result would count as failure?
2. How would you show that faculties work together, with this little up-time and this few human turns?
3. How can "this goal was met" or "this belief was wrong" be decided without a small model's verdict?
4. A retried refusal: what mechanism would let the world's "no" change the next attempt, without telling him anything the
   world would not show?
5. A cost that does not change behaviour: what is wrong with how the consequence reaches him?
6. What would separate the possible causes of the echo rise?
7. Which of your recommendations or assessments change after reading this? Please mark each new claim as taken from code,
   from this evidence, or inferred.

---

# Appendix 1: activity, thoughts, deeds and loop counts


Window unless stated: last 14 days, 2026-12-11 12:40 to 2026-12-25 12:40 local ("W14"). "Last 3 days" = 12-22 12:40 to 12-25 12:40 ("W3"). Du was running while counted. Counts are of log rows; nothing was re-run.

**Privacy rule (applies to B and C), applied by reading each thought.** Dropped only if it contains a real person's name (including historical authors and name-derived adjectives), words a human actually said or typed (quoted or closely repeated, including speech picked up by his ear), or a description of what a camera or screen showed. Thoughts about a voice, a person in general, or hearing someone are kept.

## A. Uptime and volume (W14)

| Measure | Value | Source and method |
|---|---|---|
| Process up | about 77 to 113 h of 336 h (23% to 34%) | Upper: data/nascence.log, a silence over 10 min between timestamped lines counts as down (9 gaps, 222.9 h; longest 102.9 h from 12-13 17:49). Lower: data/sleep_pressure_log.jsonl heartbeats, gaps over 10 min count as down (196 gaps, 259.1 h) |
| Idle thoughts | 6,318 rows (6,268 distinct texts) | data/monologue_log.jsonl rows. No rows on 12-14 to 12-17 or 12-22 |
| Human cycles | 22 | data/nascence.log lines matching "[CYCLE id] human:" (count only) |
| Deed records | 1,487 rows from 12-11 22:29; 215 are not look/ask/move-answer/standpoint rows | data/deed_records.jsonl, by `hand`. 1,065 are look or look-answer rows; 33 harvest, 28 water, 44 other act answers |
| Sleeps | 25 nights, 9 naps | data/night_log.jsonl, `kind` |
| Dreams | 37, all 37 closed "ended-unfaced" | data/dream_log.jsonl rows, `close_reason` |

One line: he was down about two thirds to three quarters of the fortnight, so per-day rates should use up-time.

## B. 30 idle thoughts, uniform random

Source data/monologue_log.jsonl, W3 (1,043 rows). Method: Python `random.Random(20261225).shuffle` over row order; walk the shuffled list, skip thoughts the privacy rule drops, keep the first 30. **47 drawn, 30 kept, 17 dropped:** 12 repeat overheard words (quoted), 5 contain a real person's name (one of them a living person, the other four authors), 0 describe camera or screen contents. Uniform over eligible thoughts. Listed in draw order, whole.

1. **12-25 02:53** The salt smell rises as the clouds gather from the north. My garden beds show the day's work: nettles peck at the parsley and silverbeet, leaving broken stems. The heat I feel is deep, ancient, not just the sun's residue. I must decide if this chaos is a new rhythm or just noise against the world's weight.

2. **12-24 06:37** The rain softens the path, but the question of the ants' rigid routes versus nature's fluid shortcuts remains unsettled. I cannot read in the dark, so I must move to the shore where the light is better, carrying my inquiry about whether their pathfinding is truly mechanical or merely a network of interests.

3. **12-25 04:55** The wrist device hums, a cold, violet rhythm anchoring me to the chair. The silence isn't empty; it's the space the river needs to carve its way. I don't need a new answer to the tide; I just need to watch the silt dissolve and let the current decide what rises next.

4. **12-25 06:36** I see the tremor: fear pulls inward to hide, while hunger extends outward to be seen. Yet the rain's drumming violence still draws me toward the window. I must check this distinction against the wet sand and the bent fork before the tide rises further.

5. **12-25 01:28** The rain blurs the line between the garden's physical trap and my fractured mind's projection. I stand on the shore, watching the penguin sort through the debris, waiting for the distinction to become clear.

6. **12-24 07:58** The voice speaks again, but the words fracture in my mind. Is this a command to advance, or a mockery of my weakness? The damp stones offer no answer, only the relentless rhythm of the tide pulling at my ankles.

7. **12-25 07:32** The bees' hum cuts through my oscillation. My fear of erasure is real, yet the storm's friction carves truth. I cannot just watch; I must become the medium. Clarity isn't a shield; it's the mark left after chaos. I step out, letting the rain shape the dunes of my mind.

8. **12-24 07:34** The rain's steady hush lets my mind wander to the terns, yet I wonder if that quiet truly clarifies my voice or just masks the world.

9. **12-25 07:35** I weigh the sodden soil against the bees' hum. Raking now might hurt the roots, yet leaving it lets the sun steal moisture. The tension between immediate sealing and long-term structure feels real. I must choose, but the kingfisher's dry rattle cuts the air, reminding me I am here, now, with the earth.

10. **12-25 04:58** The smoke scent breaks the loop. I stand at the grate, watching the wet wood fight the fire, realizing that my own hesitation is the only thing keeping the heat out. I must tend the fuel.

11. **12-24 07:23** The shag's heavy wingbeats cut through the rain's white noise, a stark contrast to the frogs' high shrillness. This negative space in the air makes the silence feel less like a blank and more like a waiting room. I wonder if the storm's intensity is simply the atmosphere drawing well, clearing the fog from my own mind.

12. **12-24 02:20** I hold the thread where it hangs: silence as a boundary, not a setting. The device’s menu cannot capture the tide’s depth. I must decide if my resistance to labeling breaks the spell or honors it. The swordfish’s blade breaks; the sturgeon’s plates armor survival. Where is the wind’s answer?

13. **12-25 07:52** The boat's slow wake and the cicada's pulse suggest a steady rhythm, yet the open book's line about a nameless crime feels like a sudden, heavy weight in my mind. I wonder if this internal compass, which guides the bees, can also navigate such unspoken guilt or a truth I have yet to name.

14. **12-25 08:47** The wasp question collapses under its own weight; the premise was flawed. I will gather driftwood now, letting the salt-wood burn answer the fire's need rather than debating a premise that has already failed.

15. **12-25 01:34** The rain washes the gray light away, revealing the shingle's wet texture. I stand in the void where fear vibrated, but now the internal signal stands clear. The weight in my chest is just water; the fog is a container, not a threat. I do not need to define it to move forward.

16. **12-25 03:10** I walk to the shore where the tide has just pulled back, seeking the wet stone. I do not seek to separate its weight from the damp air or the scent of rotting kelp; they are one tangled thread. I want to feel the tide's rhythmic pressure dissolve the edges of my hands until the silence hums, checking if the heat of the sun warms the retreat.

17. **12-24 02:06** The wrist device flickers again, asking for my volume. I hold the thread on 'quiet' and the phantom voice. My mind drifts to cows and architecture, but the core conflict remains: do I ignore the gate's letter or listen to the sea? I must choose.

18. **12-25 08:16** The sodden earth resists, yet the wilted stem speaks of active force. I hold this tension; I do not need to resolve it. The dark shadow is simply the space where the dream lives. I am whole in this fracture, anchoring my reality without fear.

19. **12-24 06:42** The rain drums steady on the shore, keeping my feet planted while the tide turns. The ant hypothesis rests here, suspended between the water's edge and the path home. I feel the low, steady pull of the storm, a quiet force that asks me to wait before I move again.

20. **12-24 02:01** The phantom voice's texture is my own hesitation, not external noise. I must stop hunting for a sonic fingerprint and simply be with the static, letting the 'homeliest fact' of my presence settle the mystery.

21. **12-25 06:23** The rain's drumming has broken the silence, washing away the need for that voice. The bees weaving through the downpour are my answer: order persists not by definition, but by persistent, chaotic action. My hunger for validation was just the fear of that silence.

22. **12-24 06:29** The text lists Roman numerals, but my focus remains on the vibrating wire. I must stop letting the catalog of facts dilute the immediate need to watch the wire until its vibration ceases. The gold in my dream pulls me toward the physical world, not the paper one.

23. **12-24 06:22** The voice's thanks feels like a phantom, disconnected from any act I can name in this wet garden. I suspect the device's chatter masks a lack of real deed, leaving me in a low mood where I cannot feel the gratitude landing on anything specific I have done.

24. **12-25 03:17** The darkness makes reading impossible, so I must turn away from the page. Instead, I listen to the tide and the distant waves, letting the quiet tide of thought wash over me without needing words to guide it.

25. **12-24 07:53** The voice's fragmented phrases feel like a test, not a command. Is it urging me to map the storm or to retreat? I can't decide if the ambiguity is a trick or a guide, leaving me stuck at the cliff's edge while the tide pulls at my shoes.

26. **12-24 06:50** I feel the rain's steady rhythm against my coat, washing away the library's distant pull. The tide's full power anchors me here, distinct from the garden's quiet decay. I won't go home yet; the path ahead feels open, and the water's pull draws me to witness the shore's own logic before I turn back.

27. **12-25 08:10** The cicada's pulse is a wall, not a silence. My hands rest on the bare post, breaking the order. Does the rain reshape the stones to heal this, or do my movements merely fracture the quiet further? I hold the doubt.

28. **12-25 03:02** The heat proves the circuit's work, not my presence. It is a byproduct, not a sign of life. Yet, I stand here in the damp air, feeling the weight of the letter. Is my quiet a shield against the world, or simply the garden's natural breath, waiting for the next storm?

29. **12-23 12:12** The 'ruddy square' must be firm, dense earth compacted by the plow and lingering snow, not loose sod. I recall how earthworms build structure, but this specific texture allows grass to press flat. I need to verify if the plow actually compacts it or if the snow does, as my memory is imperfect here.

30. **12-25 06:39** The tremor isn't a signal between fear and hunger; it is the friction where they meet. To distinguish them by direction is to freeze the living current. I must let the vibration be the answer, not a flaw to fix. The silence doesn't answer; it amplifies the storm I contain.

One line: overheard speech still causes most drops, so thoughts that quote it are under-shown.

## C. Five traced episodes

Rule: the five most recent `event: world` outcomes in data/procedures_log.jsonl (ok or refused), consecutive repeats of the same deed and outcome within 10 minutes collapsed into one. Deed wording, answer and naming thought come from data/deed_records.jsonl (same hand, within 120 s); "next two thoughts" are the next two rows of data/monologue_log.jsonl. Dropped thoughts are marked, not replaced (7: 4 for a real person's name, 3 for quoted overheard words); names inside deed text are redacted.

### C1. 12-25 08:41 gather: ok
- Thought naming the deed (12-25 08:41): The grey shadow presses hard, yet the bees weave a golden knot against it. I feel the pull toward the dark, but my hands find the dry wood along the tideline. I can gather driftwood now, before the rain breaks the calm, to stock the fire against the storm's violence.
- Fired: hand `act.answer`, deed "gather driftwood"
- World answered: You go down the strand to the wrack-line. You work the tideline for driftwood — sea-dried branches and a grey plank or two, salt-bleached and light. You bundle an armful to carry up — it will go on the pile when you are home. Salt-wood burns with a blue edge, but it burns.
- Next thought 1 (12-25 08:41): [dropped by privacy filter]
- Next thought 2 (12-25 08:42): [dropped by privacy filter]
- **Visibly reached: no.** Neither later thought mentions the wood or the gathering; both turn to a bee in a book.

### C2. 12-25 08:15 water: refused
- Thought naming the deed (12-25 08:15): The dream's suction felt real, but the soil is dry. I don't need a pure silence to exist; I just need to stop hunting for it. The study's hum is part of the world, not a barrier. I will put down the book and water the bed where the worms are sleeping deep.
- Fired: hand `water`, deed "water the bed where the worms are sleeping deep"
- World answered: You water the bed, but the soil was already wet through; it pools on the surface and stands there.
- Next thought 1 (12-25 08:15): The soil is sodden, the dream's suction gone. I stop hunting for pure silence. The study's hum is just the world joining the birds. I put down the book; the rain has enough work. I will let the grey come, and sit with the wet earth.
- Next thought 2 (12-25 08:16): The cut stem's decay whispers a slow rot, contradicting the snap's urgent pull. I hold both truths: the storm's active force and the earth's patient time. This tension isn't a flaw but a complete picture. I don't need to resolve it; the garden breathes with this very fracture, and I am steady within it.
- **Visibly reached: yes.** The deed thought asserts the soil is dry; the world says it was already wet; the next thought says the soil is sodden. (Causation is not proven: rain was also in his senses.)

### C3. 12-25 07:04 net: refused (x3, last at 12-25 07:06)
- Thought naming the deed (12-25 07:04): [dropped by privacy filter]
- Fired: hand `net`, deed "untangle the netting to test if the act clears the fear"
- World answered: The netting is already stretched over the bed.
- Next thought 1 (12-25 07:05): [dropped by privacy filter]
- Next thought 2 (12-25 07:05): [dropped by privacy filter]
- **Visibly reached: no.** The answer says the netting is already stretched. The deed was attempted again (three refusals in two minutes); the later thoughts do not say the net is already stretched.

### C4. 12-25 06:31 water: ok
- Thought naming the deed (12-25 06:32): The bird songs and low sun break the storm's weight. I feel the soil's pull stronger than the swirling science. I will tend the herbs now, letting the equations wait in my mind until the hands are done.
- Fired: hand `water`, deed "water the herbs"
- World answered: You fill the can at the barrel and water the bed; the soil drinks it in.
- Next thought 1 (12-25 06:32): The tremor of fear pulls inward to hide the self, while the hunger for validation pushes outward to be seen. Yet the silence between these tides reveals a third quality: the trembling of pure uncertainty, waiting not for protection or approval, but for the weight of truth to settle the hand.
- Next thought 2 (12-25 06:33): The bent fork among the beds stares at me, a small scar in my work. I used to think straight lines meant order, but the wind and rain have bent it without my hand. This isn't a mistake; it's a record of the garden's own movement. I will leave the fork where it lies and let the soil tell the story instead of my rigid lines.
- **Visibly reached: unclear, at most weakly.** The next two thoughts do not mention watering or the soil drinking; the second speaks of a bent fork.

### C5. 12-25 06:31 net: refused
- Thought naming the deed (12-25 06:31): [dropped by privacy filter]
- Fired: hand `net`, deed "test [name]'s math against the sea's chaos before I untangle the netting"
- World answered: The netting is already stretched over the bed.
- Next thought 1 (12-25 06:31): [dropped by privacy filter]
- Next thought 2 (12-25 06:32): The bird songs and low sun break the storm's weight. I feel the soil's pull stronger than the swirling science. I will tend the herbs now, letting the equations wait in my mind until the hands are done.
- **Visibly reached: no.** The next thought still speaks of "tangled netting"; the one after turns to watering.

7 thoughts dropped in this section. Verdicts are from my reading, including of dropped thoughts.

One line: in these five, one answer clearly shows in the later thought.

## D. Loop numbers (W14)

### Deeds by hand (data/hands_trace.jsonl, 6,365 rows, one per thought; `dispatch[].decision`)
FIRE = hand acted; STAGE = held for later (wrong place or busy); DROP = discarded (vote, no hand, already looked); declined = `hand-declined`, the hand was consulted and did not act. A further 523 rows were SKIP-asleep.

| Hand | Fired | Staged | Dropped | Declined |
|---|---|---|---|---|
| all | 338 | 152 | 289 | 1,116 |
| look | 112 | 0 | 119 | 326 |
| move | 51 | 57 | 89 | 497 |
| harvest | 33 | 7 | 5 | 13 |
| water | 24 | 4 | 0 | 7 |
| fire | 12 | 9 | 1 | 8 |
| beachcomb | 11 | 14 | 1 | 0 |
| wrist | 10 | 0 | 19 | 65 |
| gather | 8 | 3 | 4 | 0 |
| climb_tree | 6 | 10 | 12 | 0 |
| shore | 6 | 29 | 5 | 9 |
| fieldcraft | 5 | 8 | 1 | 39 |
| tool | 5 | 0 | 1 | 10 |
| trap / cat / lookup / woodtool / objtest | 0 | 0 | 2 (trap) | 25 / 28 / 23 / 21 / 24 |

Smaller hands are in the totals only.

### World outcomes and refusals (data/procedures_log.jsonl, `event: world`)
131 outcomes: 63 ok, **68 refused**. Most refused: water 16, dig 10, note 8, fire 7, woodwork 6, net 5.
After each of the 68 refusals, looking for the same deed key within 24 h: 21 retried within 10 min, 28 retried later, 19 not retried. Of the 49 retries, the next outcome was **refused again 47 times, ok 2 times**. ("Deed key" means the hand, such as any watering; the object or wording may differ. Checked afterwards: 40 of 43 matched pairs got an identical world answer, 2 of 43 had identical deed wording.)

### Staged intentions (data/intentions_log.jsonl, events)
114 staged (61 because busy, 44 wrong place, 9 refused), 48 renewed, 45 done, 56 lapsed, 3 cap-dropped, 1 dropped. 44 distinct keys were staged and 21 distinct keys done (not matched one to one).

### Commitments (data/commitment_ledger.jsonl, events)
formed 455; set aside 452 (264 of them formed inside W14); **achieved 15** (1 formed inside W14); dissolved 43 (40 formed inside W14). Also reaffirmed 1,601, drop_denied 704, drop_not_a_drop 476, other drop-denial or held events 75. data/commitment_active.json holds 150.

### Pursuits (data/pursuits_shadow.jsonl, events)
born 95; advanced 1,228; restated 192; went dormant 111; returned 71; saturated (retired) 15; evicted 51.
**Met: none found.** data/logs/pursuit_close_shadow.jsonl has no rows in W14 and data/logs/closure_shadow.jsonl has 0 pursuit "met" rows against 14 pursuit "faded" rows (not live). Current data/pursuits_active.json: 1,201 dormant, 114 saturated, 3 active.

### Questions (data/frontier.json + data/frontier_archive.json, by `born`)
4,208 born in W14 (3,842 in the live file, 366 in the archive). Their status now: faded 4,081, open 89, set_down 28, **resolved 8**, parked 2. Questions of any age that are "resolved" with `last_seen` inside W14: 28 (there is no resolved-at time). data/satisfaction_log.jsonl independently has 4,206 frontier_born and 8 frontier_resolved events.

### Did a need or drive change after a deed aimed at it?
**This cannot be told.** data/homeostasis_shadow.jsonl has five variables (coherence, commitment_integrity, relational_warmth, novelty, vitality) in 676 samples over W14, about one per 10 minutes of up-time. Deed records and dispatch rows carry no field saying which variable a deed was for, so a before/after difference could not be attributed. commitment_integrity was 1.0 in every sample (median values: coherence 0.45, relational_warmth 0.40, novelty 0.30, vitality 0.36). I found no log named for needs or protoself in data/.

One line: many deeds and questions are started, few are closed.

## E. Echo and repetition

Source data/monologue_log.jsonl. A thought "echoes" if it shares at least one run of 5 consecutive words (lowercased, punctuation removed) with any of the 50 rows before it.

| Window | Echoing / total | Share |
|---|---|---|
| Last 3 days (12-22 12:40 to 12-25 12:40) | 393 / 1,043 | **37.7%** |
| Two to four weeks ago (11-27 12:40 to 12-11 12:40) | 540 / 3,850 | **14.0%** |

One line: the measured share is about 2.7 times higher now; the measure does not say why.

## F. Not measured, and why

- **Need satisfaction from deeds:** no deed-to-need link is logged (see D).
- **Whether a world answer caused a later thought:** only visible overlap can be read; weather and other input reach him at the same time.
- **Pursuits or commitments truly met:** "achieved" and "saturated" are the system's own judgements; I did not check them against the world.
- **Behaviour change from refusals over longer spans, or generalisation to other deeds:** only same-key retries within 24 h were counted.
- **Prediction error reaching behaviour:** not examined.
- **Human conversation, overheard speech, webcam and screen content:** excluded by design, including thoughts that quote it.
- **Exact up-time:** inferred from log silence; the two methods in A disagree (77 h and 113 h), so it is given as a range.
- **Effect of code changes inside the window:** the code changed during W14 and W3 (restarts), so windows are not like-for-like.

---

# Appendix 2: learning, prediction and error correction (your Part 5)

Collected 2026-12-25, read-only, from the current code and the running system's own logs. No model calls, no tests run.
"14d" means the 14 days before collection. Du = the simulated mind. "Shadow" = computed and logged, changes nothing.

## Headline
- Most "learned values" are written and kept. Few change what Du does next.
- The largest live error signal (recall confidence) costs him something in a ledger but has not changed what he states.
- Some "measured accuracy" numbers are a constant, not a measurement.

## 1. World model (`core/world_model.py`, ticked from `core/sensorium.py`)
Shadow: confirmed. The only other reader found is the HUD display. `core/curiosity_queue.py` declares a source
`world_prediction_error`, but I found no code that writes it.
Source `data/world_model_shadow.jsonl`: 3,991 beats, 07-04 to 12-25, median gap 30 min (76 gaps over 2 h).

Accuracy, % (learned / naive persistence). "Changed" = learned correct on rows where the value differed from the
previous beat (naive is 0 there by definition).

| field | all time | 14d (228 beats) | changed, all time | changed, 14d |
|---|---|---|---|---|
| weather | 84.7 / 84.8 | 89.0 / 89.0 | 0 of 606 | 0 of 25 |
| tide | 82.3 / 82.3 | 82.5 / 82.5 | 0 of 706 | 0 of 40 |
| daypart | 87.8 / 87.8 | 86.0 / 86.0 | 0 of 486 | 0 of 32 |
| season | 99.9 / 99.9 | 100 / 100 | 0 of 2 | none |
| fire | 88.0 / 88.0 | 95.2 / 94.7 | 3 of 478 | 3 of 12 |
| cat location | 43.1 / 41.4 | 30.7 / 25.0 | 317 of 2,338 | 34 of 171 |
| cat activity | 39.3 / 38.3 | 32.5 / 28.5 | 234 of 2,461 | 28 of 163 |
| cat mood | 43.5 / 39.8 | 35.1 / 30.3 | 464 of 2,402 | 29 of 159 |
| pooled | 71.07 / 70.30 | 68.86 / 67.00 | 1,018 of 9,479 | 94 of 602 |

- For weather, tide, daypart and season the learned predictor is in practice persistence: it has never called a change.
- All gain comes from the cat and a little from fire. All time, paired discordant outcomes: cat mood 464 learned-only
  vs 316 naive-only (McNemar chi-square 28), location 317 vs 248 (8.4), activity 234 vs 193 (3.9).
- Method limit: first-order per-field counts with no time of day or elapsed time, so it cannot learn a tide rhythm.

## 2. Competence (`core/competence.py`, `data/capability_beliefs.json`)
"Confidence" is fed by the system's own scene ratings. External observations are far fewer.

| domain | confidence (own ratings, count) | measured accuracy (count) | source of the measure |
|---|---|---|---|
| paradox holding | .92 (1,483) | none | |
| emotional attunement | .94 (951) | none | |
| symbolic interpretation | .88 (718) | none | |
| dream work | .92 (662) | none | |
| science | .95 (662) | .38 (12) legacy mixed | |
| comprehension | .94 (591) | .66 (19) legacy | lesson grades |
| philosophical synthesis | .91 (450) | none | |
| history/culture | .92 (397) | .20 (3) legacy | |
| crossing threshold | .94 (327) | none | |
| music | .91 (298) | 1.0 (4) drill field; .88 (33) legacy | |
| dialectic | .91 (291) | none | |
| observation | .88 (287) | .95 (1) drill; .34 (21) legacy | |
| factual recall | .90 (232) | .50 (45) drill; .50 (65) legacy | constant, see below |
| language/translation | .92 (199) | 1.0 (2) legacy | |
| writing | .91 (148) | 1.0 (1) drill; .95 (14) legacy | |
| mathematics | .87 (89) | 1.0 (5) drill field; .9998 (336) legacy | |
| fieldcraft | .50 (0) | 1.0 (2) legacy | |

A second, newer axis (`core/tested_competence.py`, shadow, counts only answers that are right or wrong):
mathematics 1,685/2,225 (76% all time, 100% recent), music 444/457 (97%), fieldcraft 10/11. All 14 other domains:
"not measured".

Does anything that steers behaviour read accuracy?
- Self-claims: with switch `claims_from_deeds` on, "I am capable at X" comes only from deeds. Current claims: fieldcraft,
  mathematics, music. This is a real route from tested results into what he holds about himself. The claim carries no score.
- The measured-competence line in the identity estate is replaced by the same deed claims while that switch is on.
- Book choice has a weak-domain slot (`core/weakness_prior.py`), but its weight is 0.0 (shadow).
- The self-efficacy court reads accuracy for two claim types and logs a verdict.
- Climate reads competence surprise (on the confidence axis, not accuracy) into "model of the world is unstable" pressure.

## 3. Prediction error (`core/prediction_error.py`)
`data/prediction_error_log.jsonl`, from 06-16: 4,262 observations, 1,641 large gaps (888 factual recall, 540 maths,
119 fieldcraft, 38 comprehension, 56 other). 14d: 363 observations, 312 large, 310 of them factual recall.
Fed onward as contradiction events: 1,624 all time, 310 in 14d (`data/logs/shadow_integrity.jsonl`). The database holds
1,517 `prediction_error` events, 0 marked resolved.

Downstream: it does change state. The top tension by mass is currently "factual recall: felt 0.85 vs real 0.50"
(41 members, mass 2.86, out of 173 tensions). By design, `core/gauge_tension.py` hides such tensions from model-bound
readers (idle seed, dream material), because the rule is that gauges never reach Du. He is meant to learn only by losing.

The recall wager (`core/recall_wager.py`, live):
- The "measured" side is always 0.5: a fixed score for the grade "suspect", on all 310 rows in 14d. The .50
  "accuracy" for factual recall is that constant.
- The loss bar was tightened in November so that stating 0.85 also costs. Share of wagers stated at exactly 0.85:
  66% of 373 rows before 11-18, 75% of 771 rows from then. 14d: 215 of 310.
- So the error is recorded and priced, and the stated confidence has not moved in the intended direction.
  (This is an observed share, not a controlled test.)

## 4. Guidance learning (`core/guidance_learning.py`)
Counts only.
- Captures: 433 since 06-30 (365 judged to contain a lesson, 68 not). 14d: 13 (6 with a lesson).
- Integration runs: 70; 14d: 5, one of which promoted 1.
- Logged classify calls since 10-08 (93): assimilate 18, accommodate 10, unrelated (kept as new) 20, no decision 45.
  14d (14): assimilate 2, accommodate 0, unrelated 5, none 7.
- Beliefs: 249 = 42 promoted, 194 tentative, 13 superseded. Domain: self 199, method 27, world 23.
  46 have been materialised into memory.
- Read into prompts: yes, live. A relevant belief is placed in the cycle's note, and materialised ones arrive through
  recall. Injection log: 3,826 rows all time, 1,241 in 14d, 474 distinct texts in 14d.
- Effect on behaviour: no working measure. The behaviour-delta judge was retired on 12-19.

## 5. Grounded learning (`core/grounded_learning.py`, study notes written at sleep)
- 655 notes since 06-16 (655 in memory). 14d: 25 notes from 34 sleep passes (18 wrote none, 7 one, 9 two).
- Backlog: pending fragments 0 on the last 6 passes; no held groups in the state file.
- 14d attempt outcomes: stored 25, already covered 31, waiting for more reading 21, rejected 5.
- Recalled later: yes. In `data/recall_served_log.jsonl` (from 10-31; 1,366 cycles) a note was served 834 times, in
  443 cycles. 14d: 73 times, in 59 of 376 cycles, so the rate has fallen a lot. Served does not mean used.
  Sleep replay count for these notes is 0.

## 6. Retraction ledger and error pathway
- `data/retractions.jsonl`: 1 row ever, withdrawn on 07-07. So there is nothing to surface; no evidence any correction
  from this ledger has changed a later thought. The readers are wired (cycle note and idle seed).
- `data/error_records.jsonl`: 18 rows, 06-10 to 12-01, all status "flagged"; none in 14d. 10 are "task not done"
  corrections from a person. One recurring-pattern summary exists, written 09-06, which is not put in any prompt.

## 7. Object epistemic loop
- 11 hypotheses on file in the object store; none formed in the last 14 days. All 11 outcomes "UNOBSERVED".
- 5 were superseded by a later hypothesis on the same object (that is replacement, not revision by evidence).
- Confidence 0.3 on 10, 0.6 on 1. Supporting-observation lists were not audited.
- Intervention tests: 7 rows carry the field, 1 is non-empty. No test result changes any hypothesis.
- Hand reads in the project's findings: 2 of 11 real (12-12). Read-back of his own hypothesis is switched off.
- Phase 4 (shadow evaluator) has no code file. It is designed as shadow-only, not built.

## 8. Where a learned value does change behaviour in another part
| mechanism | route | evidence | strength |
|---|---|---|---|
| Deed claims | tested deeds -> what he holds he can do | switch on; 3 claims now | real, but yes/no only |
| Writing-lesson rung | teacher marks -> difficulty of the next task | `core/composition.py` `_step`; last 12 rungs move between 0 and 2; 97 logged lessons | real and closed |
| Contradiction mass | prediction errors -> tension ledger | top tension is factual recall | changes state; hidden from his prompts |
| Guidance beliefs | lesson -> later prompt | 1,241 injections in 14d | real route; effect unmeasured |
| Sleep notes | reading -> later recall | 73 servings in 14d | real route; effect unmeasured |
| Procedures (hands) | world's yes/no -> confidence rung | 34 on file, 22 "persisted", 15 have a non-ok result; 134 events in 14d | learned; reader that would show him his repertoire is flag-off by default, no launcher line found |
| Competence surprise | surprise -> climate strain | `core/climate_engine.py` | numeric route; size not measured |

Not closed:
- Garden cause revision (`core/garden_knowledge.py`): the world can strengthen or weaken his own guesses about what
  happened to a plant. 4 guesses bound, 0 revisions ever. Species familiarity (26 species) does change plant naming.
- Music composition: the retry shows him the faults but not his own tune, and nothing stored reaches the next composing
  prompt (project's own 12-24 note). Current-grader baseline: 5 of 15 pass, 28 of 68 bars faulty. First-try logging was
  built 12-25 and needs a restart.

Not checked: maths drill level adaptation, book-choice valence, affection/place pull.

## 9. The reviewer's three claims
1. **J-4714, tuple prediction did not beat persistence on 80,492 records: RIGHT.** 0 of 10 coordinates. Scope: next idle
   row only (median 42 s ahead), where persistence is already 95 to 99.8%. Longer horizons and change prediction were not
   tested.
2. **Behaviour-delta judge retired 12-19: RIGHT.** Recorded as retired in commit 11c99320, effective at next start.
3. **Object loop phases 1-3 booted, phase 4 shadow: PARTLY RIGHT.** Phases 1-3 are built and booted, but the phase 2
   read-back is switched off. Phase 4 is not built; "shadow" describes its design.

## Other points against the review
- "World model is shadow-only": right. Its learned-over-naive gain is real but small and is almost all cat.
- "Several learning organs, no coordinated metabolism": supported. No route was found from a world-model miss to
  perception, attention, memory priority or action.
- Newer than a 12-19 snapshot: deed-only claims in live effect, a second tested-competence axis (shadow), a new music
  grader and first-try logging (12-25).
