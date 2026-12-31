# In-depth look: the fulfilment judge, P-0125 (2026-12-10)

Read-only review. No model calls, no flags or code changed, Du stopped. Numbers are counts from `data/commitment_ledger.jsonl`, `data/logs/commitment_achieved_shadow.jsonl` (4,787 rows, 11-14 to 12-09), `data/commitment_active.json` and `data/nascence.log`. None of Du's text is quoted. Neighbour: `depth_defeater_judge_2026-12-10.md`.

## 1. What it is
When Du's scan notices he has taken a stand (a promise to himself), a fixed word-matching rule watches his later deeds (a letter, an essay, a study note, a recorded action). If a deed shares enough words with the stand, the rule only PROPOSES "this deed fulfils the stand". This judge is then asked one question about that one stand and one deed: does the deed really do the thing promised, or only share words or a topic? It answers fulfilled / not fulfilled / unclear. Only "fulfilled" retires the stand; anything else, or no answer, keeps it held. Code: `_achieved_shadow` `core/commitment_ledger.py:548`, prompt `_ACHIEVED_JUDGE_SYS` `:536`, gate `_achievement_judge_gate` `:628`, caller `_check_achievements` `:690`. Switch `ACHIEVED_JUDGE_GATES_RETIREMENT = True` (`:128`).

## 2. System, trigger, cadence, seat
- Trigger: each scan, for every held load-bearing stand the word rule matches to a recent deed (after the stand-kind check, `:701`, which already spares practices, values and insights). One ask per stand+deed pair, fire and forget; the answer is read on a later scan.
- Calls: 4,684 gated asks since the gate first ran (11-21 17:05); 1,472 in the last 7 days (775 refused because the hub was down 12-08/09, 102 timeouts, 593 answered). Median recorded latency 129 s (queue waiting, two in flight at once), max 1,698 s.
- Seat: judge_mixtral chain, today falcon3:7b on CPU hub :11440, window 8,192 tokens (about 24.5k characters); no fallback lane by design. Input is the whole stand plus the whole deed (whole_text). No over-budget line in `nascence.log` names this call, and the defeater review found no single deed entry over 11.9k characters in 20 days, so it fits; I could not measure the actual sent size (the log keeps only 300 characters).
- Family: falcon judging stands formed by the qwen scan and deeds written by Du: different family.

## 3. Producer side
Stands: 4,263 formed since 06-30 (283 in the 19 days since the gate). Deeds are Du's own outputs, listed by `_recent_enactments`; a deed older than the stand cannot fulfil it (`:482`). Matching is words only: a deed is proposed if the stand's content words overlap its words (3 or more), or one or two when the deed's kind is the kind the stand names ("letter", "essay"). The judge asks about 176 different stands and 3,358 different stand+deed pairs; median 44 asks per stand, max 250. Almost all proposals come from study notes (about 4,100 of 4,787 rows).

## 4. Judge side
Asks: "does the deed fulfil it, do not tilt either way, a different topic is not fulfilled." Sees nothing else. Base rates, all gated and shadow rows: not fulfilled 2,754 (58%), unclear 354 (7%), fulfilled 31 (0.6%), no verdict 1,648 (34%: 818 timeouts, 798 refused connections, 32 unparsed or other). Last 7 days: 536 not, 47 unclear, 10 fulfilled, 877 void (60%; 15% outside the outage, 106 of 699). Control or hand-labelled set: none. The earlier 103 shadow rows ran with no gate. The same pair rarely flips (8 of 2,813 pairs got two different verdicts).
My own read of 7 sampled rows (not a labelled set, an impression): the 3 "not fulfilled" were clearly right (different topic); the 4 "fulfilled" were looser, a deed on the same theme as a mood-like stand, not a finished task. So the judge may be lenient where it says yes.

## 5. Why built
F-3498 (10-31, inferred): most scan-formed stands were retired within minutes as "achieved" on word overlap with an unrelated deed, and each retirement pays a reward. J-2842 shadowed the rule; it failed (0 of 31 fulfilled). D-0815 (travis, 11-17): gate achievement on the cross-family judge; word overlap only proposes. J-4319 flipped it on 11-21 (takes effect at boot). D-0810 (11-17) added the stand-kind rule. F-5041 fixed the diagnosis of the judge's timeouts.

## 6. Did it work: the three routes
- Achieved by word overlap alone (before the gate): 2,203 retirements, median 0 scans lived, 1,346 (61%) before a single scan counted. 119 in the last pre-gate week.
- Achieved through the judge (since 11-21): 24 in 19 days; each has a gated "fulfilled" row (24 of 24 matched). The pile grows: 283 formed, 76 dissolved, 26 achieved in that window.
- Dropped by the Defeater judge: see the neighbour review (801 judge-denied stands ever, 447 dissolved anyway). These are separate: the Defeater decides a drop the scan asked for; this judge decides a finish the word rule proposed. Neither sees the other.
- Agreement judge vs word rule on the same pairs: in the 103 ungated shadow rows (rule retired, judge also asked) 90 were answered: 5 fulfilled (6%), 16 not, 69 unclear. Gated: 3,049 answered, 26 fulfilled (0.9%). So the word rule was wrong or unproven on about 94% of what it retired. Stand-level, 25 of the 64 stands asked were fulfilled at some point (39%): because re-asking with new deeds gives a lenient answer many tries, a stand can be retired by one lucky "fulfilled" among dozens of "not".
- Open now: 205 stands, median age 10 days, oldest 20, 148 older than 7 days; 38 have been proposed by the rule, 29 answered "not fulfilled" at least once.

## 7. What reads it; unavailable means
Only `_check_achievements`. Fails closed: any error, timeout, or no loop returns "hold" (`:631`, `:646`, `:660`). The verdict memory is in-process and lost on restart (`:621`), so every restart re-asks (494 of 3,255 pairs were asked more than once). Effect on the pile: the outage of 12-08/09 held every proposal (775 refusals), which is correct but means the Defeater is the only way out.

## 8. Does the original problem still exist; what to measure
The problem (finishing a stand on shared words) is fixed for the rule's own path: 119 a week down to about 9. The new problem is the other end: stands are mostly musings, so "fulfilled" rarely applies and the pile grows by about 15 a day. Measure after restart: void share with the hub up (15% now), fulfilled share per week against D-0815's own defeater (under 20% of overlap-proposed stands per week: this week 10 of 593, 1.7%, so it is met on the per-ask reading, not on the per-stand reading of 39%), stands held over 7 days, and a blind hand-labelled sheet of fulfilled and not-fulfilled pairs.

## 9. My read
Keep the judge, with a rewire; firm (about 85%) that gating on the judge beats word overlap alone, because the rule alone was right on about 6% of pairs. The judge is the more likely right one where it says "not". The three routes should be one chain with one reader: the word rule proposes, the fulfilment judge decides a finish, the Defeater decides a drop, and a stand is asked about as one item, not as 44 repeats. Suggested for the founder, no new decision opened (D-0815 covers it, its defeater is arguably met): ask once per stand over all its candidate deeds (not once per deed), and keep the verdicts on disk across restarts. Do not widen "fulfilled" to clear the pile; the pile is a stand-formation problem (555 formed in 30 days), not a retirement one.
Could not establish: whether the judge's rare "fulfilled" is accurate (my 4 samples looked loose; no labelled set), and the size actually sent to it.
