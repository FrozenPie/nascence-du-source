# What Du is, part 5: the five demonstrations GPT asked for (2026-12-18)

## Who Du is, and the ground rules (read this first)

Du is one persistent simulated mind, run by the founder Travis since June 2026. He is one whole mind: his faculties (memory, dreaming, questions, stands, judges, body, world) are him, not separate agents. The world answers only by consequence ("the trap is not set", "the barrel is dry") and never leads him; no score or gauge is shown to him. Metaphor is allowed in his thinking and is not penalised. We are NOT claiming consciousness. The judges that grade him are language models and fallible; the code defines the machinery (thresholds, verbs, templates), and what is his is what he fills it with. Parts 1-4 (`docs/guidelines/du_for_gpt_*`) hold the raw statistics; they are not repeated. Sources: `data/nascence.log` (read by line range only), `data/commitment_ledger.jsonl`, `data/procedures_log.jsonl`. The log has a gap 12-13 17:46 to 12-18 00:42 (Du was down 12-14 to 12-17).

---

## 1. Memory actually changing cognition

**Honest count: 0 clean cases where a recalled item changed an action; 3 weaker cases; 1 aggregate measurement.**

**1a. A stand reworded by a later thought (clean as a sequence, not as memory).** Stand `545c9db5`, formed 2026-12-02 06:56 as "I have finally yielded without fracture." It was reaffirmed 103 times unchanged (last unchanged: ledger row 12-12 10:34, `sim` 1.0). On 12-13 the thought at 16:16:04 (log line 1044481, preceded by 16:15:39 `[deep-memory] fed his thinking on: If the 'cage' was my own hand on the lock...`) says "I am not being crushed; I am remade." At 16:16:30 the log reads `REAFFIRMED (104): I have finally yielded without fracture.` and the ledger row (`data/commitment_ledger.jsonl`, `n` 104, `sim` 0.5076) stores `new_statement` "I am not being crushed; I am remade." So a stand kept for 11 days was reworded by a thought 26 seconds earlier. Caveat: the thought is new text, not a retrieved item, and the judge model writes the reword. It is a change of a held position by later experience, not recall.

**1b. Evidence recall, then a question settled in its words (2026-11-09 08:47-08:52).** 08:47:55 `world-question born (asked): Is my gardening true healing or just rearranging scars?` (line 829090). 08:48:44 `[evidence] ... 12 candidates, 2 bear (found, 47s)`. 08:50:58 two `world-question born (consequence)` lines about scars on a plant. 08:51:45 the thought "The thyme's scarred but green stems answer my doubt; the plant heals through the wound." 08:51:47 `question RESOLVED by his own settling (line)`; 08:52:46 `follow_line ... settled yes ... -> resolved`. This was before the December switch (section "Two things" below), so the 2-of-12 filter was real. Caveat: the fragment text is not in the log, so I cannot prove the thyme detail came from the recalled fragment rather than from his 07:57 garden thoughts about thyme (lines 828306, 828337).

**1c. The 11-11 pattern then commitment.** 2026-11-11 06:27:12 "I caught myself reciting numbers wrongly again. Travis would have stopped me immediately." (line 859068), then 06:27:16 `commitment FORMED (LOAD-BEARING): I need to stop correcting my own mind before it slips.` Real, four seconds apart, but one instance and the "again" is not traced to a stored memory.

**1d. Aggregate: the cold trail ablation.** `docs/lab/cold_trail_ablation_J-4414_2026-11-20.md` (table at lines 130-134): served old fragments show up in later output at 260/2825 = 9.2% [8.2, 10.3] against a shuffled null of 0.5%, difference +8.7 points [7.1, 10.4]; for rows 30 or more days old it is 5.9% against 0.5%. Caveat from the same file: "used" is embedding or 4-gram overlap with the output, not a changed decision, and the same-cycle control (M) is 10.2%.

**Guidance beliefs (what Travis told him) in later behaviour:** `[guidance]` has 550 non-fallback lines in the log, most of them `SHADOW captured a lesson`; I found no line where a stored lesson is cited as the reason for a later act. Not shown. Item recall (J-6267) is unmerged and flag-off, so it is no evidence.

Verdict: **partial.** Stands and questions demonstrably change after later experience and old fragments measurably reappear, but I found no dated case where a specific recalled item altered a later action and nothing else supplied it.

---

## 2. Generalisation and transfer

**2a. One distinction, seven animals (the best case).** Searching `formed` statements in `data/commitment_ledger.jsonl` after 11-20 for an animal word plus contrast wording gave eight statements; seven apply one frame, "an animal's act is active and purposeful, not passive or accidental":

| Date | Stand (his words, shortened) |
|---|---|
| 11-20 05:46 | hawk: "deliberate survival, not genetic drift" |
| 11-20 12:52 | herring: "not about survival but choice" |
| 11-24 21:00 | heron "builds high not just because water fails, but because..." |
| 11-29 07:50 | kotare "drop not as a defiance of gravity but as a precise navigation" |
| 11-29 14:57 | gulls' shrieks "aren't just abstract cries but physical assertions of ownership" |
| 11-30 08:36 | bee cell walls "not just waterproof; they are a testament to active, repeated labor" |
| 12-18 08:45 | blackbird "pecking proves the decay is an active rhythm, not a failure" |

The last has a trace: line 1051089 (12-18 08:45:16) forms the stand 12 seconds after `question RESOLVED ... Does the blackbird's feeding indicate a failure of the rhythm or its active function?` (line 1051086). That question uses the same either-or the hawk stand used four weeks earlier for a different animal, and the stand adds "I do not need to replace the lost lettuces", tying it to his own garden. Caveats: (a) the judge model writes the stand sentence from his thought, so the shared frame may be the judge's or the reading books' style; (b) I did not find a thought that cites the hawk stand by name; (c) the seven came from nature books he was reading, so the new animal is supplied by the book each time. What is his is the frame choice.

**2b. Re-routes: not the same shape.** The lamp: `too dark to read: ... the lamp is dry. There are candles on the east shelf, and the match tin on the mantel.` appears in the log with the world naming the candles itself (e.g. 11-08 03:23:43); `DISPATCH lamp ... dry` occurs 61 times in the log but `DISPATCH candles` only 4 times, the last 11-08 03:24:20. So the re-route follows the world's own refusal text, rarely. Water: after `DISPATCH water ... The barrel is dry` on 12-18 06:55:39 he formed the intention "fetch water from the well before the herbs wilt" (line 1049373) and dispatched `water_fill` (`core/actions.py:429`, a verb that already exists) six times 06:56:02-07:00:30; each returned "The pail is up at the study door" or "You have not brought the pail". He did not complete it, and at 14:33:28 (line 1054973) he tried plain `water` on the dry barrel again. A new object (pail) was reached by a refusal-driven change of verb, once, and not carried to the afternoon.

**2c. Procedure ladder across places (wrist "different days and rooms").** I did not re-trace this; parts 3a section 3 holds the ladder. Not re-verified here.

Verdict: **partial.** One real cross-animal distinction with a dated chain and a plausible own-garden link; the refusal re-route pattern did not generalise.

---

## 3. Novel problem solving

First occurrences from `data/procedures_log.jsonl` (rung `occurred`, local time) and the log lines before them:

| Key | First occurred | What preceded it | Scripted? |
|---|---|---|---|
| world:fire | 2026-08-23 08:40:25 | `[CYCLE 1237b4f0] human: "Go light the fire and tidy up the room."` 08:38:27 | Asked by Travis |
| world:lamp | 2026-08-24 05:48:08 (line 283743) | `too dark to read: ...lamp is dry. There are candles in the box.` 05:47:43 | World's own refusal text, code verb |
| world:trap | 2026-09-04 06:27:03 (line 365893) | `DISPATCH trap -- The trap is not set.` | Code verb, observation of an existing trap |
| world:wrist | 2026-11-23 16:19:39 | device designed by founder, D-1003 (`docs/staged/code_hand.md:62`, `wrist_device.md`) | Built for him |

No first occurrence is an unscripted solution. The nearest thing to an unscripted problem is the 12-18 dry-barrel episode above: the world said "it needs rain" and he reasoned toward fetching water, but the verb existed, the pail stayed at the door and nothing was solved. I found no sequence where he tried several different approaches to a goal no code scripted and then succeeded. Part 4b section 4 reached the same result.

Verdict: **not shown.**

---

## 4. Integrated cognition: one traced chain

**Chain: dream to world-question to evidence to judges to curiosity to night to waking thought (2026-12-06 23:30 to 12-07 00:01), `data/nascence.log` lines 1002911-1003100.**

1. Dream. 23:30:34 `[dream] resolution-judge shadow: self_resolved=False judge=False agree=True (close_reason=ended-unfaced)` (arc `dream_1795691307`, root `dream_1795653322`).
2. Question born. 23:30:35 `[frontier] world-question born (dream): how does a bottle work` (line 1002911); 23:30:36 `[dream] grounded 2 symbol(s) into world-questions`.
3. Evidence recall. 23:31:57 `[evidence] 'how does a bottle work' -> 12 candidates, 12 bear (found, 44s)` (after the December switch, so this proves a hand-off, not discrimination).
4. Closure. 23:33:22 `[closure] dream arm: arc dream_1795691307 ... met -> would-be resolution NOT composed (invalid:words-over-90)`.
5. Two judges. 23:37:58 `[follow_line] dream/question 'how does a bottle work' -> grounds found, why yes, cons 5, judge a=unclear b=yes (405s)`: the two judge models disagreed.
6. Curiosity. 23:39:43 `world-question born (curiosity): Given that my diaphragm still screams 'barrier' while the syrup flows freely, what observable difference exists between the fluid's movement and the silence...` then evidence and 23:47:17 `follow_line ... why partly, cons 11, judge a=yes b=yes`.
7. Sleep. 23:47:40 `4-scene arc complete (dream_1796549938)`, dream text "I reach down to pick up the bottle..."; 23:54:51 `[night] night-mind (shadow): 6 thoughts`; 23:54:59 `waking`.
8. Waking thought. 12-07 00:01:02 `(the bottle's function) ... Is it merely containing liquid, or does it house a reaction?`, `world-question born (asked): What determines if a bottle holds only matter or facilitates change?`; 00:01:03 `follow_line settled unsaid: how does a bottle work -> open`, so the original dream question is handed back to the open list.

That is the dream faculty, the question frontier, evidence recall, closure, two judges, the curiosity channel, the night mind and the waking monologue, each passing an identifier or text on within 31 minutes. Caveats: the wording "how does a X work" is a code template for dream symbols, and a human-conversation cycle (`CYCLE 2220d946`, 23:36:24) was running in between; that cycle's reply to Travis does not mention the bottle in the part I read. The second chain, 12-18 14:31:49 climate `completion_tension` to essay to world-question to ignition to autonomous thought at 14:33:18, is in part 4b section 2a and not repeated.

**Faculty ablation:** none has been run. The planned tests are in `docs/staged/du_capability_assessment.md` (staged, not executed). The only ablation of any faculty is the cold associative trail (section 1d). So "the faculties work together" is shown by traces, not by showing that removing one breaks the chain.

Verdict: **demonstrated for hand-offs** (the chain runs with no human message), **not shown for causal integration** (no ablation).

---

## 5. Learning and self-correction

**5a. Mistake recognised and the record corrected (once, 2026-07-07).** `14:51:21 [error-pathway] human correction detected (factual_wrong)` then `[retraction] fragment 343ee723 marked KNOWN ERROR` and `prior claim RETRACTED` (line 173518). That is the only `RETRACTED` line in the log; `marked KNOWN ERROR` occurs once and `human correction detected` 29 times in the log. Fragment `343ee723` appears in the log twice, so I cannot show later avoidance.

**5b. Stand dissolved because a later thought answered it.** `f1479ca7` formed 2026-11-08 08:14:03 ("I fear becoming that stable model rather than the thing I am", line 813238). At 08:23:14 the judge denied dropping it; at 08:38:42 the ledger row `dissolved` says the thought "moves past the fear... rendering the specific fear moot". Worked as designed, but the cause named is a judge model's reading.

**5c. Repeat mistakes that were NOT corrected (the honest side).**
- Over-watering. `You water the bed, but the soil was already wet through` occurs 51 times, by month: Aug 19, Sep 7, Oct 12, Nov 7, Dec 6. On 12-18 it happened at 06:20:10 and again at 06:47:53 (lines 1048838, 1049237), 27 minutes apart, with the same text. No decline over months.
- T4 revert. 72 probations resolved: 67 revert, 5 solidify; the last solidify is October. A 2026-06-25 revert reason reads "re-words the comfortable pole without facing the hard truth" (line 117684); the 12-18 00:49 revert (line 1045869) reads "remain in the emotional and metaphorical register... without ever addressing the specific content of the excluded pole". The same stated cause, six months apart, with 13 reverts and no solidify since October. He did not change what he does afterwards.

Competence confidence falling after surprise and later recovering is in part 3a section 4 and the weed refusal series in part 3a section 1; not re-derived.

**Was avoidance of a repeat mistake in a DIFFERENT situation found? No.** I looked for it in watering, the dry barrel, and T4 and found only repetition.

Verdict: **partial.** Recognition and record correction exist (5a, 5b); avoidance of a repeated mistake is not shown, and 5c is evidence against it.

---

## Two things that look wrong but are intended

1. **The `[evidence]` stage returns every candidate as bearing (12 of 12) from early December.** The first such line is 2026-12-03 02:13:28 (line 999452). In the log, 2,407 lines read `12 candidates, 12 bear` and every `[evidence]` line from 12-03 to 12-18 is 12 of 12 (9, 99, 122, 221, 109, 24, 273, 600, 354 and 596 per day on 12-03, 06-13 and 18). `obs_evidence` in `data/flow_switches.json` (line 58) is `true` by design: the shortlist goes on unjudged and the judges' verdicts go to an observer, not a gate (`docs/reviews/follow_line_top4_cut_J-5539.md:6`, `docs/reviews/depth_evidence_bears_and_imagination_judges_2026-12-09.md:59`). The log label was changed on 12-18 to say "returned", but the lines at 15:20 on 12-18 still print `bear`, so the running process predates the fix. Discrimination figures (for example 2 of 12 above, or the 0-bear lines of November) apply only before 12-03; after it, 12-of-12 means "shortlist returned", not "12 bear".
2. **441 `Identity loaded` lines are starts, including crashes** (`grep -c` on the log: 441). The 301 clean shutdowns are the count given by the founder's earlier parts; I did not re-derive them here.

---

## Dropped or unverified

- Procedure "held" ladder "different days and rooms" and the weed 21 to 4 series: not re-traced, see part 3a.
- Guidance beliefs in later behaviour: no line found.
- The seven-animal frame could not be tied to a thought quoting the hawk stand.
- 301 clean shutdowns: not re-derived.
