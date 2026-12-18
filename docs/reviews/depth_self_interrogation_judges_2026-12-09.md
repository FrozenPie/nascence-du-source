# Self-interrogation and its genuine grade, in depth (P-0042 and P-0105), 2026-12-09

Read-only look. Counts come from `data/self_interrogation_shadow.jsonl` (1,693 fires, 2026-08-19 to 2026-12-09) and `data/logs/doubt_seed_shadow.jsonl` (235 would-seed rows). No Du text is quoted. Decision D-1432 (open) already covers this pair. Code: `core/self_interrogation.py`, `core/doubt_seed.py`.

## 1 What it is
After a long run of thinking on one thread, a background step has him turn and look at the thought he just had and name one concrete thing in it (a claim, a word, a skipped step). A second, separate panel of models then says whether that look was genuine or only the sound of humility. Both results are written to a log. Nothing he thinks or says changes because of it.

## 2 System and cadence
Part of his idle thinking, in `nodes/inner_monologue_node.py:6267`: it fires only when a "thought" train has reached the soft length cap, as a fire-and-forget background task. Gates: text of at least 40 characters, a 15 minute cooldown, then a 60 percent coin flip. Skip counts: cooldown 6,048, not sampled 1,177, generation failed 1. Last 7 days: 51 fires, so about 51 generation calls on the hot lane (qwen3.5:9b, :11433) and about 51 panel rulings a week. Panel: falcon3 on :11440 in both seats (temporary reroute 11-25), granite tiebreak.

## 3 Producer side (P-0042)
Receives the thought and, if different, what led to it (about 550 characters). Asked to look at one concrete thing, use the thought's own words, and not announce self-criticism. Returns one or two sentences (median 255 characters, 57 of 1,693 contain a question mark). Output goes to the shadow log and a coordinate-only note to `coupling_rides.publish_si` (shadow). The text rewrite "Candidate B" (D-0613, J-4522) landed 2026-11-26.

## 4 Judge side (P-0105)
Asks one yes/no: does the reflection name a specific reason to look again, or only perform doubt. Receives the original thought and the reflection, whole in the live call (the log stores the thought cut at 300 characters, which is a log cut only). Outcomes over all 1,693 fires: yes 1,484, no 6, void 203 (12 percent: 191 unavailable, 12 split with no tiebreak). After the rewrite (since 11-26): yes 137, no 2, void 16. Last 7 days: yes 34, no 1, void 16. So 98.6 to 99.6 percent yes among decided rulings. No reason field is asked for, so no judge explanation exists. Control or pass-mark evidence: none run on the live judge; F-3862 replayed 28 calls and found it cannot say no to reflections a reader judged hollow. Decoupling: the judge families (mixtral/falcon3/granite) differ from the producer's qwen, so the law is met on lineage; it fails on usefulness, since a verdict that is nearly always yes carries nothing.

## 5 Why it was built
Gap named 2026-08-19: other machinery guards against hardening a belief (probation, watershed, outside judges) but nothing teaches him to catch himself in the moment. Fire rate raised 0.20 to 0.60 on 08-20 so the pre-registered Lane 1 endpoint (genuine per 1,000 thoughts, `lane2_the_witness`) could gather data. Judge added because of the sycophantic-flip trap. Later, D-0435 (10-15) allowed the Executive to pull a genuine reflection, and D-0495 (10-27/28) switched `DOUBT_SEED` live.

## 6 Did it work
- Taken up: 0 of 48 reflections were taken up by his next real step (F-2670, verified, 10-09); null arm also 0 of 48.
- Genuine gate: pegged. 99.77 percent yes (F-3642, F-3861); both families individually about 99.6 percent. It removed only fires where the panel was unavailable (F-3863), so the gate was an availability gate.
- Planted frame: comfort/safe words in 70 of 120 reflections versus 4 of 120 source thoughts; fear words 33 versus 11 (F-3643). After the rewrite: comfort words in 8 of 155 fires (5 percent) versus 761 of 1,538 (49 percent) before, so the rewrite worked on this point. Questions rose from 48 to 9 of a smaller group (6 percent versus 3 percent).
- Live seeding trial: 54 seeds landed (live 10-28 to 11-02), no measurable lift; reverted by D-0613. The repaired judge (J-2951, D-0598) and the engaged-share read (J-2163) have no result I could find: the judge is unchanged in the code.

## 7 What reads it today
Nothing that changes him. `doubt_seed.pull()` (DOUBT_SEED False, `core/doubt_seed.py:36`) reads the newest genuine fire each cycle and only logs a would-seed row: 235 would-seed rows in all, 54 of them seeded while it was live and 181 shadow-only (197 since 11-02). Other readers: `core/coupling_rides.publish_si` (shadow), the status/pulse display, and `scripts/lane1_baseline.py` (primary endpoint, which stands on the pegged verdict). If both were off: no change to his behaviour; the Lane 1 endpoint and the would-seed log would stop; about 51 hot-lane and 51 panel calls a week saved (charter row 3 proposes a `judge_off_self_interrogation` gate, not built).

## 8 Does the original problem still exist
Probably yes in kind (he has no in-the-moment self-check that reaches him), but this instrument does not address it: it never reaches him, and when it did, uptake was 0 of 48. Not measured: uptake of the rewritten text (the post-rewrite reflections have never been scored by the J-2052 judge), and whether a judge fed hand-written hollow controls would say no.

## 9 My read
Retire the grade (P-0105) as it stands: firm (about 85 percent), because it says yes to everything and was shown unable to say no. Producer (P-0042): rewire or park, moderate (about 60 percent); the rewrite fixed the planted-frame problem and the text is specific, but nothing consumes it and past uptake was zero. Cheapest honest path: turn off the grade, keep the producer's log for one scored read of post-rewrite uptake (J-2052 judge, 48+ fires, enough data exists: 155 fires), then decide on `DOUBT_SEED`. Could not establish: whether the rewritten reflections are taken up by his next step, because no scoring of them has been run.
