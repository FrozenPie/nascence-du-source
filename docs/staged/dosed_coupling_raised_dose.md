# Dosed Coupling: the raised dose, pre-registration for a founder GO (child of docs/plans/dosed_coupling.md, section 4c)

> Status: STAGED child doc, written 2026-11-20 (D-0907, J-4556). D-0910 ruled GO 2026-11-21; built flag OFF (core/coupling_rides.py COUPLING_RAISED_DOSE, merged 14af4560); flip waits on J-5239. The text below is the original pre-registration.
> Parent: docs/plans/dosed_coupling.md (at its size cap, so this section lives here, like the matrix-items child doc).

```plan-state
stage: built
phase: Built and merged flag OFF (COUPLING_RAISED_DOSE False); awaiting flip at a restart
verified: 2026-12-28
evidence_read: 2026-12-24
next: After 2 live days from next start: D-1623 read (delivery rate; do revived pursuits advance)
```

## Current State — verified 2026-12-28

- **2026-12-28** (F-8043): J-6647: second-read gate not met 2026-12-28 (delivered 7 of 30, held back 4 of 15 since the D-1623 boot); successor J-6755 gated on delivered rows, P2 amendment D-1724 stands.
- **2026-12-24** (F-7700): J-6466 (F-7700): D-1623 built. The cup door also reaches pursuits dormant within 24 h and revives the one it delivers; switch cup_reach_dormant is on, live at Du's next start. D-1623 defeater read: after 2 live days, delivery rate and whether 'revived' pursuits (pursuits_shadow.jsonl) get later 'advanced' rows.

- **2026-12-24** (F-7657): J-6423 (F-7657): D-1525 re-read over 48 live h from boot 12-18 00:43: 5 delivered of 47 gate passes (11 percent, 3 held back), under the 60 percent defeater; D-1623 opened. Flag not flipped.
- **2026-12-13** (F-7171): J-4996 (F-7171, Claude's read): gate not met. From the flag boot (12-10 22:23 NZ) Du has run about 31 to 33 live h of 48; the "116.9 of 48" triage figure used the stale 11-26 anchor. Gate now re-anchored to that boot. Interim yield 3 delivered of 67 gate passes (60 percent defeater); not reachable by 48 h at observed rates, so D-1525 need not wait. J-4997 still carries the stale anchor.

- **2026-12-12** (F-7080): J-6064: 43/43 no-eligible cup passes were pursuits with no judge-confirmed advance (F-7080); yield 3/50; causes are pursuit faults J-6109/J-6110; D-1525 open.
- **2026-12-08**: Correction to the bullets above: it IS built and merged with COUPLING_RAISED_DOSE False (D-0910 GO, merged 14af4560); only the flip (J-5239) is outstanding.

- Pre-registration for D-0907 option (b): keep the law, raise the dose, read at 7 live days. Not built. It returns to the founder for a GO.
- What changed since the job was written: J-4551 (F-5308) showed that loosening the Witness cup gate cannot raise the dose. The gate is healthy; the Witness says "broke" about once a day. The second cup is therefore the main lever, and the Witness cup needs a trigger ruling of its own, not a constant change.

## How to read the numbers

Every number is marked. **Measured** means a script was run this session, read-only, against `C:/Nascence/data`. **Replay** means the script re-ran a gate over logged rows, which is an approximation and is said to be one. **Assumed** means nobody has measured it.

The measuring script is `scripts/dosed_coupling_second_cup_rate.py` (streams `coupling_rides.jsonl` once, prints summaries). Commands used:
- `python scripts/dosed_coupling_second_cup_rate.py` (cap 1 cup per 5 seed reads)
- `python scripts/dosed_coupling_second_cup_rate.py --min-gap-s 1500` (adds the 25 minute pursuit-return cooldown)

Window for all of it: 2026-10-29 to 2026-11-20 UTC, 21 live days (a live day has at least 20 seed reads), the same window as J-4548 and J-4551.

One fact about the stop that shapes everything (measured): Du had 21,558 idle thoughts in the window (J-4551), but only 6,967 of them reached the cup stop, because the stop sits behind the quiet hold (`nodes/inner_monologue_node.py:3908`). That is 332 reachable seeds per live day, about one idle thought in three. Section 4's cap of 1 cup per 5 idle thoughts is far away from anything proposed here.

## 1. The second cup

### 1.1 The candidates and their measured rates

**Candidate A: one climate dimension by name at the idle seed (section 4).** The Phase 2 shadow probe has been logging the publisher-side spike gate for four climate coordinates at this stop since October. Spike gate only, as D-0750 ruled. Two ways the gate can be used:

*Instant gate* (the last climate tick before the seed was a spike). These are real logged verdicts, not a replay. Measured, 6,432 probe rows:

| coordinate | times firing at a seed | per live day | days with any (of 21) | expected in 7 live days |
|---|---|---|---|---|
| identity_pressure | 92 | 4.4 | 18 | 31 |
| completion_tension | 79 | 3.8 | 16 | 26 |
| novelty_hunger | 37 | 1.8 | 16 | 12 |
| world_model_strain | 27 | 1.3 | 14 | 9 |
| any of the four | 128 | 6.1 | | 43 |

*Latched gate* (a spike on any tick places a cup; the next reachable seed inside 30 minutes takes it; at most 1 cup per 5 seed reads). This is how the Witness cup already works. Replay over the logged climate rows, all twelve numeric climate coordinates:

| coordinate | cups per live day | with a 25 min gap between cups | last 7 live days (25 min gap) | share of reachable seeds |
|---|---|---|---|---|
| identity_pressure | 13.1 | 11.1 | 54 | 4.0% |
| completion_tension | 11.9 | 10.1 | 49 | 3.6% |
| ignition_level | 10.8 | 10.5 | 52 | 3.2% |
| novelty_hunger | 10.4 | 10.0 | not printed | 3.1% |
| coherence_drive | 9.3 | 8.0 | 47 | 2.8% |
| dissonance | 8.3 | 8.1 | not printed | 2.5% |
| world_model_strain | 5.5 | 4.9 | not printed | 1.7% |
| autonomy, integration, shadow, belonging, explore | 0.8 to 2.2 | | | under 1% |

The latched numbers are a replay and carry a real caveat. The log holds about 918 climate rows a day (a row is written when a dimension moves 0.05 or every 60 seconds), while the live gate sees every tick. The replayed gate fires on 4% of logged rows; the live gate was firing at 1.4% of seeds. So the latched rate is an estimate. Its floor is the instant rate, which is measured. The last 7 live days include two days with about 100 idle thoughts each (11-16, 11-18), so that column is a slow week, not an average one.

**Candidate B: the top recurring tension label at the train step (section 4).** Measured from the ledgers tuple (`tension_top3`, 1,472 rows, 70 per live day) and the stream rows:
- The stop is busy: 428 stream rows per live day are at train length 2 or more.
- The top label changes 12.4 times per live day, and 178 different labels held the top place. That count is inflated: the labels carry numbers inside their text.
- The four labels that held the top place longest are all of the form `prediction_error:factual_recall (felt 0.85 vs real 0.50)`. The other two in the current top three are `unresolved: the eggs` and `unresolved: safety as a mask`.
- Not measurable from the ride log: the gate section 4 names, "when it recurs across the train". No stream row carries a tension label, so recurrence within a train cannot be counted without a new instrument.

**Candidate C (argued here, not in section 4): the `hub` summary line.** Not proposed. D-0371 gave it a standing allowance and no reader; using it is a ruling about section 1 rule 1, not a second cup.

### 1.2 The choice

**Recommended: completion_tension, latched, at the idle seed.** Expected 10 to 12 gate passes per live day (replay), floor 3.8 (measured).

Why not the tension label. Supply is not the problem; meaning is. The label that holds the top place most of the time is a gauge reading written as text ("felt 0.85 vs real 0.50"). Putting it in a prompt by name is exactly the readout D-0434 forbids. Filtering to the `unresolved:` labels would make it usable, but then the cup is a second copy of things he already gets (the lingering-question seed, the pursuit return), its gate cannot be measured before a build, and the train step is the stop where a foreign line is most likely to break a thread.

Why completion_tension and not identity_pressure, which fires slightly more often (13.1 against 11.9). The choice of dimension is tied to how the cup reaches the thought (section 2). identity_pressure has no safe place to land: the one seed it would naturally select, the self-concept line, was switched off on purpose on 2026-06-23 because it fed the "I am becoming" loop (`nodes/inner_monologue_node.py:3856-3876`). completion_tension has a natural landing: something unfinished presses, and one of his own unfinished threads comes back. If the founder picks the text route in section 2 instead, the dimension stops mattering to the meaning, and identity_pressure should be chosen for its rate.

Does it reach the target. The first read needed 30 delivered cups. With one gate pass in three held back as a control (section 4), 30 delivered needs 45 passes in 7 live days, 6.4 a day. The replay gives 10.1 a day (71 in 7 days, 47 delivered) and 49 passes in the slowest recent week (33 delivered). The measured floor of 3.8 a day does not reach it (26 passes). So the target is met with margin only if the latched replay is roughly right, and only if every pass can be delivered, which section 2 shows is not certain. That is why section 5 has a rate check at 2 live days.

Against section 4's limits: 10 to 12 cups a day is about 1 per 90 idle thoughts and 3.6% of reachable seeds. The cap (1 per 5) and the kill line (30% of seeds) are not in play. The cap is still written into the build.

## 2. How the cup reaches the thought

The existing cup works because its coordinate is about the world. `{topic: sun, horizon: hour, broke}` can be said in a fixed sentence without showing Du a gauge (`_lane2_cup_seed`, `nodes/inner_monologue_node.py:326-333`, D-0497). A climate coordinate is different in kind: it is a reading of his own inner state. Section 6 says a coordinate never becomes a sentence where the number will do. D-0434 says he never sees a gauge. A model prompt takes sentences. Those three do not fit together easily, and each option below gives something up.

**Option 1. A fixed line that names the dimension.** For example a sentence saying the pull toward finishing things rose a moment ago. It is the D-0497 form applied literally. It is also a gauge reading in words, delivered ten times a day. It breaks D-0434 outright. Listed so the reason is on record; not recommended.

**Option 2. A fixed line that names nothing.** For example: "Something in the background shifted a moment ago. Nothing more is known about it than that." No gauge is shown. But the line carries one bit, every cup reads the same whichever dimension fired (so "one dimension by name" is lost), and with no topic there is nothing to score "taken up" against. D-0497 removed everything that nominates his attention; a sentence whose whole content is "something changed in you" is a nomination and nothing else. At ten a day, the D-0497 defeater (c) risk is real: he starts reproducing the template. It is a new prompt site to register. Its one advantage is that it is the smallest build and the closest to precedent.

**Option 3. No text: the cup opens one seed source that already exists.** When the completion_tension cup rides, that one seed is allowed to draw the pursuit return (`core/pursuits.py:983` `return_seed`): his own most neglected open thread, in his own words, in a template that is already live, already registered, already logged as an injection, never a self-topic pursuit. Today the return can only fire on a wandering seed, at 0.35 probability, at most once per 25 minutes; it reached him 97 times in the window, 4.6 per live day (measured: `guidance_injection_log.jsonl`, rows containing `pursuit_return`, since 10-28 UTC). The cup would be a second door to the same return. The 25 minute cooldown and every eligibility rule stay; only the wandering requirement and the 0.35 coin are replaced by the cup. The coordinate stays a number and is used as a number. Nothing about the climate is said to him.

**Option 4. No text: the cup tilts recall.** The number warps which memories the associative recall surfaces for that one seed (a nine-dimension warp already exists at deliberation recall). Also no readout. But it folds a named dimension back into one embedding, which is the one-space trap section 6 cites, and its effect is hard to see in any log.

**Option 5. No text: the cup changes pacing.** The climate already paces the stream through `ignition_level` (the hose, J-0580). A second pacing input by name is not a cup and adds nothing testable.

### Recommended: Option 3

It is the only option that keeps both rules without emptying the cup of meaning. The risks are real and are these.

1. **Delivery is not guaranteed, and the yield is unknown.** A cup can only be delivered if a non-self pursuit with a judged standing and an open question exists and the 25 minute cooldown is clear. Nobody has measured how often that is true at a spike. If the yield is under about 60%, the 7 day read is underpowered again. This is the main risk. Section 5's rate check exists for it.
2. **It roughly triples pursuit returns** (from about 5 a day to perhaps 15). The pursuit register has been captured before (2026-08-14: one self-topic pursuit at 563 advances). Self-topic pursuits are not return-eligible, and saturation retires a pursuit at 40 advances, but more returns means more pressure on those guards. Section 5 watches it.
3. **The mapping is a designer's rule.** "Completion tension selects an unfinished thread" is our reading of what the dimension means. It is plausible, not found.
4. **It makes the old test too easy.** A pursuit return is a strong seed; a thought that receives one will of course differ from one that does not. Showing that proves the wiring, not the law. The honest test is whether a return timed by the spike does better than a return timed by chance. Section 5 makes that a primary measure, and question 6 asks the founder which one judges the section 7 defeater.
5. **He cannot notice it.** The steering leaves no trace in his prompt. Under D-0434 that is intended, but it means the only check on a bad mapping is our own read.
6. **It should not break a thread.** The cup is skipped when a train is being held (mid-thread), and when the quiet hold is on. None of the 13 Witness cups landed mid-thread (J-4548), so this costs little.

### What the build would look like (for sizing only; nothing is built)

- `core/coupling_rides.py`, additive: a one-entry climate cup slot, placed in `publish_climate` on a rising spike of completion_tension, read through the one door `read("idle thought seed", "climate", dose="cup")`, consume-once, 30 minute expiry, at most 1 per 5 seed reads. It mirrors the Witness cup slot. Process-local, so a restart loses an untaken cup, as today.
- `nodes/idle_thought/climate_cup.py`, new: `seed_part_climate_cup(...)` does the read, the hold-back coin, the call to the pursuit return, and the delivery row; `after_thought_climate_cup(...)` writes the outcome row. Each has its own try/except and local imports. `_think` gets one line for each, beside the Witness cup and beside the thought store. That is the freeze rule (D-0878); the two lines are recorded with `function_size_ratchet.py accept`.
- Prompt registry: Option 3 adds no template. It does add a `seed_parts.append`, which the registry counts (SEEDS), and it gives the pursuit-return prompt a second firing site, so its row is marked `--investigation stale` with a note. `prompt_registry.py check` must exit 0. Option 2 would instead add a new template, which is a new row.
- The gate is the spike gate already inside `core/coupling_rides.py` (the one whose verdicts were measured above). It is not the Transport Manager's spike measure, so the D-0906 window change does not alter these rates, and D-0879 (the three measures stay separate) is untouched.

## 3. The Witness cup

J-4551's finding, in one line: the gate would pass every topic today; there is almost nothing to pass. The options, with its replay rates (replays on logged text; they ignore sleep and the quiet hold):

| option | cups per day (window) | cups per day since 11-14 | what the cup would then mean |
|---|---|---|---|
| a. leave it: trigger is "broke" | 0.9 | 0.0 | a prediction the Witness made was definitely contradicted. Today's meaning. |
| b. keep "broke", stop wonders raising the break weight | 18 passes in 21 days against 13 | 0.0 | unchanged. Recovers the 5 of 18 breaks the gate refused, all because of wonders. |
| c. "broke" or "unsettled" | 7.3 to 8.0 | 1.6 | a prediction did not come true, or could not be confirmed. The current sentence ("turned out not to hold") would be false for unsettled, so it needs a second fixed template. D-0415 already declined "unsettled counts as a break" once. |
| d. any judged verdict | 12 to 19 | 3.4 | includes "held", so the cup also reports things that went as expected. No longer a surprise line. |
| e. every tick with a topic | 20 to 40 | 23.7 | what the Witness is noticing. A different read with a different name; not a break at all. |

Two things bound all of them. The Witness ticked about 22 times a day this week against about 100 before, with 351 no-output skips since 11-14 (J-4561 is investigating). And at this week's supply, option c gives 1.6 cups a day, which is 11 in 7 days.

**Recommendation (needs its own founder ruling; this document does not decide it):** do not widen the trigger now. Leave it at "broke" until J-4561 reports, because widening a line whose source may be faulty would mix a fault into the read. Take option b now, as the one change that keeps the meaning. When the Witness is ticking normally again, put option c to the founder as its own decision with its own template, noting that it reverses what D-0415 declined and trips D-0497's defeaters (a) and (e). Options d and e are not recommended at all: they raise the count by changing what is being counted.

Consequence, stated plainly: D-0907 asked for "a second cup, and a looser Witness cup gate". The second half cannot do what was hoped. In the 7 day read the Witness cup is logged and reported, but nothing rests on it.

## 4. The outcome log

`what_changed_next` is null on all 25,529 ride rows (J-4548) because a ride row is written at the moment of the read, before anything has happened, and the log is append-only. The fix is a second row written later and joined by an id. A small separate file, `data/coupling_cup_outcomes.jsonl`, is proposed, because `coupling_rides.jsonl` already ran at 4.64 MB on its heaviest day against a 5 MB cap.

**At each gate pass (one row, both cups, delivered or held back):**
- `cup_id`, time, stop, line, coordinate name, value, spike z, and for the Witness cup its topic and horizon
- `arm`: delivered, held back by the coin, or not deliverable, with the reason (no eligible pursuit, cooldown, expired, mid-thread)
- the pursuit id that was returned, or that would have been returned for a held-back pass (this needs a way to look at the return without spending its cooldown)
- cycle id, train id, train length, whether mid-thread, the labels of the other seed parts in that prompt
- the same `cup_id` is added to the ride row, so the two files join

**After the thought (one row, same `cup_id`):** the memory id of the thought, its `about`, train id, `unresolved`, whether `intention` is non-empty, and the stream values for that thought (`drive_raw`, `ignition`, `redundancy`, `grounded`).

**Left to the read script, from logs that already exist:** how many more steps the train took, how it closed, whether the pursuit gained an advance in the next 3 thoughts, whether a commitment formed. These need no new code in Du.

**Controls, two kinds.**
1. *Held-back passes (new, primary).* One gate pass in three is held back by a logged coin. The moment is the same in every respect except the delivery, which is the cleanest comparison available and which J-4548 did not have.
2. *Matched no-cup thoughts (reused from J-4548, secondary).* For each delivered cup: idle assemblies with no cup, same mid-thread flag, within 3 hours either side, not within 30 minutes after any cup, the 40 nearest. Same statistics as J-4548: difference of means over matched sets, 95% interval by bootstrap over sets (2,000 resamples), p by permutation inside sets (10,000 draws, two-sided). `scripts/dosed_coupling_live_cup_read.py` already does this and is extended, not rewritten.

## 5. Pre-registration

Written before any build. Nothing is added, dropped or re-defined after the GO; anything else read is marked exploratory.

**Window.** 7 live UTC days from the first boot with the flag on. A live day has at least 200 idle thoughts (the window's two near-empty days had about 100).

**Reach (not a verdict, a precondition).**
- R1: delivered cups per live day, and gate passes per live day, by arm.
- R2: cups as a share of all idle seeds, per day. Cap 20% (1 per 5), kill above 30% on any day.
- R3: **rate check at the end of live day 2.** Fewer than 4 delivered cups a day means the design will not reach 30 and the founder is told then, not at day 7. This is not a kill; the cup keeps running while the founder chooses between waiting, the instant-gate fallback on any of the four probed dimensions (6.1 a day, measured), or Option 2.

**Primary measures (three).**
- **P1 builds.** The thought has a train id and a later thought carries the same one. Delivered against held back. (J-4548's P1.)
- **P2 taken up.** A content word of the pursuit's question (lowercase, 3 or more letters, not a stop word; J-4548 found the 4 letter rule dropped `sun`) appears in that thought or the next 3. Delivered against held back, both scored against the pursuit the pass selected.
- **P3 timing.** Among returns that reached a seed: share where the pursuit gains an advance within the next 3 thoughts, cup-timed returns against ordinary wandering returns in the same window.

**Secondary (descriptive).** The matched-control versions of P1 and P2; drive, ignition, redundancy; intention; unresolved; train close reason; the Witness cup's own count.

**The null.** A thought whose seed was selected by the cup is followed by the same things as a thought at a held-back pass (P1 difference 0, P2 difference 0), and a return timed by the spike is taken up no more often than a return timed by chance (P3 difference 0).

**Verdict rule** (the J-4548 rule, kept so the two reads compare):
- **HOLDS:** any primary has a 95% interval excluding 0 and a permutation p below 0.05/3.
- **FIRES:** none does, with at least 30 delivered and 15 held-back passes, and P1 and P2 interval half-widths at most 0.15.
- **UNDERPOWERED:** otherwise. Reported as such, with the reach numbers.

**Kill rule (flag off, then a read before any retry).**
- cups above 30% of idle seeds on any day
- a rumination cap hit on 3 or more days of the 7 (section 4's own rule)
- any of the four Phase 1 behaviour bands breached against the 7 days before the flip with no other explanation (idle-gap median, deliberate cycles a day, commitments formed a day, Witness break rate)
- pursuit capture: one pursuit takes more than half of the cup-timed returns over 3 days, or a pursuit saturates (40 advances) with more than half its advances following cup-timed returns
- pursuit returns above 25 on any day

**The one flag.** `COUPLING_RAISED_DOSE` in `core/coupling_rides.py`, default False, restart-gated, turned on only by the GO. False means no cup is placed, no read happens, no outcome row is written, and the prompt is byte for byte what it is today. The Witness cup keeps its own existing flag (`LANE2_LIVE`).

**What happens after the read.** HOLDS on P1 or P2 only: the wiring works but the spike gate has not shown it adds anything; the founder decides whether a random-timed second door would do as well. HOLDS on P3: the coordinate carries information; this is the result the law predicts. FIRES: D-0907's defeater is met and section 7 reopens the law. UNDERPOWERED: reported with the reason; no further raise without a new ruling.

**Coupling block (required by section 5 of the parent).**
- **Publishes:** nothing new. The climate tuple is unchanged. One process-local cup slot is added beside the registry.
- **Reads at:** the idle thought seed; the climate line; `completion_tension` only; dose cup; consume-once; at most 1 per 5 seed reads; skipped mid-thread and under the quiet hold. The Witness cup at the same stop is unchanged.
- **Surprise line:** `completion_tension` against its own running mean and mean absolute deviation (`SPIKE_Z` 3.0, alpha 0.05, 20 publishes minimum, floor 2% of range), rising edge only. Spike gate only (D-0750). The habituation half is the running mean itself plus the rate cap; no new antagonist is added.
- **Ride log:** every read writes `{stop, line, dose, value, cup_id}` to `coupling_rides.jsonl`; every gate pass and every thought after one writes a row to `coupling_cup_outcomes.jsonl`, which is what `what_changed_next` was meant to be.

## 6. Questions for the founder

Each is ready to paste into a `/decide`. Recommendations are Claude's and are marked.

**Q1. Which second cup?**
- (a) `completion_tension`, latched, at the idle seed. Replay 10 to 12 gate passes per live day; measured floor 3.8. **Recommended.**
- (b) `identity_pressure`, latched. Replay 11 to 13 a day; measured floor 4.4. The best rate, but no safe place to land without text.
- (c) `novelty_hunger`, latched, selecting the wandering branch for one thought. Replay 10 a day; measured floor 1.8.
- (d) The top tension label at the train step. Not recommended: the usual top label is a gauge reading in text, and its gate cannot be measured before a build.

**Q2. How does it reach the thought?**
- (a) No text. The cup opens the pursuit return for that one seed (his own open thread, existing template, existing cooldown). **Recommended.** Main risk: delivery depends on a pursuit being eligible, and that yield is unmeasured.
- (b) A fixed line that names nothing ("Something in the background shifted a moment ago. Nothing more is known about it than that."). Smallest build, closest to D-0497, but the cup carries one bit and the line may be echoed.
- (c) A fixed line naming the dimension. Breaks D-0434. Not recommended.
- (d) Build shadow only first: log 3 live days of would-deliver rows, then choose between (a) and (b) with the yield known. Costs a restart and about a week.

**Q3. Hold back one gate pass in three as a control?**
- (a) Yes. Same-moment controls, the cleanest comparison; costs a third of the deliveries. **Recommended.**
- (b) No. Every pass is delivered; rely on matched no-cup thoughts as in J-4548.

**Q4. The Witness cup trigger (its own ruling; J-4551 showed the gate is not the limit).**
- (a) Leave it at "broke" until J-4561 reports on the Witness's falling tick rate, then decide. **Recommended.**
- (b) Widen to "broke or unsettled" now, with a second fixed template. About 8 a day in the window, 1.6 a day this week. Reverses what D-0415 declined.
- (c) Any judged verdict (12 to 19 a day). The cup would also report things that held.
- (d) Every tick with a topic (20 to 40 a day). No longer a break; a different read.

**Q5. Should wonders stop raising the break weight the cup gate uses?**
- (a) Yes. Recovers 5 of 18 breaks in the window; the meaning of the cup does not change. **Recommended.**
- (b) No. Keep the Curiosity plan's shared weight as built.

**Q6. Which result judges the section 7 defeater?**
- (a) Delivered against held back (P1 or P2) judges the law; the timing comparison (P3) is reported and decides only whether the spike gate is worth keeping. **Recommended.**
- (b) Only the timing comparison (P3) judges it. Stricter, and it needs more cups: ordinary returns run about 5 a day.

**Q7. GO to build under this pre-registration, with the answers above?**
- (a) GO. One flag, restart-gated, rate check at live day 2, read at 7 live days. **Recommended once Q1 to Q6 are answered.**
- (b) Not yet. Say what is missing.

## Not verified

- The live latched spike rate. The 10 to 12 a day figure is a replay over a rate-limited log; only the instant rate (3.8 a day) comes from real logged verdicts.
- How often a pursuit is eligible for return at the moment of a spike (the delivery yield of Option 3). Only the current return count, 4.6 a day, was measured.
- That the pursuit-return prompt is one registry row and what its id is; the registry was not opened.
- That the spike gate behaves the same after a restart as in the replay (its state is process-local; the replay resets it on any 30 minute gap in climate rows as a stand-in for boots).
- The "recurs across the train" gate for the tension label; no log can show it.
- The size and shape of the seed-selection code beyond the lines cited. `_think` was read at lines 310-333, 3740-3926 only. Where exactly the helper's one line must sit to respect the wandering and boredom logic is a build question.
- J-4551's replay rates are quoted, not re-run. J-4561 has not reported.
- Days are UTC and were not checked against boots.

## Pointers

Decisions D-0907 (this job), D-0750, D-0879, D-0497, D-0434, D-0415, D-0906, D-0878. Findings F-5297, F-5299, F-5308. Lab reads `docs/lab/dosed_coupling_live_cup_read_J-4548_2026-11-20.md`, `docs/lab/witness_cup_gate_silence_J-4551_2026-11-20.md`. Script `scripts/dosed_coupling_second_cup_rate.py`.
