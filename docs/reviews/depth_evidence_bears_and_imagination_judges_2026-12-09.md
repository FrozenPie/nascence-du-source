# Two judges in depth: the evidence "bears" judge (P-0099) and the active imagination novelty judge (P-0104)

2026-12-09, read-only (no model calls, no flag or code changes; Du stopped). Counts are from `data/judge_panel_log.jsonl`,
`data/evidence_log.jsonl`, `data/active_imagination_judge_shadow.jsonl`, `data/flow_switch_log.jsonl`, read in place with the
window "last 7 days" ending 2026-12-09. No text of Du's is quoted. The judge charter audit
(`docs/reviews/judge_charter_audit_2026-12-09.md`, rows 8 and 10) and the open decision D-1434 (evidence judge, row 8) cover these two; this review cites them and does not reopen them.
D-1433 names rows 9, 27 and 28 (closure, Lane 2), not the imagination judge (row 10): its switch-off sits in the charter's
action list (item 4) with no decision of its own yet. Dossier on `core/evidence_recall.py` taken first: 28 files link to it; the live ones are the follow line
(`core/follow_line.py`), the idle thought (`nodes/inner_monologue_node.py`), the follow-grounds counter
(`core/follow_grounds_filter.py`) and the memory-levels helper; 15 test scripts import it.

---------------------------------------------------------------------------------------------------

## A. The evidence "bears" judge (P-0099)

**1. What it is.** One small model asks, for one remembered episode at a time, "does this memory really bear on the question he
is carrying?" It answers yes or no. It is one half of a pair: the producer (a part of him that looks through his own memory for
things lived, read or seen, never his own musings) and this judge that filters what the producer found.

**2. System, trigger, cadence.** It runs inside the evidence-recall part of him (`core/evidence_recall.py`, `gather`). It fires
when the follow line reaches its first stop ("what have I lived, read or seen that bears on this?", 8,711 asks all-time) or, far
more rarely, when he chooses to recall on his own act (48 asks all-time, 1 in the last week). Each ask judges the top 6 of 12
similar memories, so calls equal 6 times asks: 560 asks, 3,360 calls in the last 7 days, 44 percent of all panel calls
(8,005 that week; 45 percent all-time, 53,940 of 119,615). Lane: falcon3 on :11440 in both seats (a temporary reroute from
2026-11-25; mixtral was seat 1 before). The tiebreaker (granite) was not needed this week. Median 17 s a call; about 48 hours
of model time and about 9 hours of wall time for the week's asks (mean 58 s per ask).

**3. Producer side.** `_candidates` takes his question, finds the 12 closest memories whose origin is world contact (reading,
study, lived moments, letters, and so on), drops copies and his own Q-and-A reply records, and orders them by similarity. Output
is a list of up to 12 episodes with origin and age. Where it goes: into the follow line's "grounds" cargo (feeding its why,
against and "supported" stops) and, rarely, into his idle-thought stream. It also writes `data/evidence_log.jsonl`
(8,968 asks since 2026-08-16).

**4. Judge side.** It sees the question plus one episode, whole (typically 2.2k characters), under a prompt that says vague,
merely thematic or discussion-only connections do not bear and "when uncertain, answer false". It returns one yes/no.
Base rates, last 7 days: 3,360 calls = 635 yes, 1,766 no, 959 unavailable (void). Of the 2,422 that were answered, 26 percent
yes. All-time 53,940: 6,276 yes, 29,124 no, 18,540 void. Void is 28 percent raw this week, but one day explains it: on
2026-12-09 all 654 calls were unavailable (the lane did not answer); the other days are 2 to 15 percent, or 10.5 percent over
the week without that day. The charter's "7 percent ex-outage" is a different slice (not re-derived). Control or pass-mark
evidence: none. F-3430 says "no gold labels exist"; a nine-episode read by one reader found about 5 of 9 passes were only
thematic (inferred). Decoupled-judge law: the questions and episodes were made by a different model family (F-3430 names qwen3.5
on the hot lane), so decoupling from the producer holds. But since 2026-11-25 both seats are the same model at the same lane,
so a "two-family panel" is one family: this week 2,401 agreed and only 21 split, so the second seat adds almost nothing.

**5. Why built, what problem.** The thought-grounding plan (`docs/completed/thought_grounding.md`, Route 2, 2026-08-16): his
abstract thoughts looped because nothing bore on them (the advisor's history was 22 of 46 do-nothing, no entropy reduction ever).
The fix was to let him ask his own past for evidence, with a refute-biased outside judge as filter, a filter never a generator.
Pre-registered test R2: evidence-grounded thoughts must develop more often than matched ungrounded ones, else the whole thing
dies. Findings from the 10-31 reading (J-2779): F-3433 (reach and health), F-3430 (weakest judge overrides strictest; the
tiebreaker passes 88 percent of splits, accuracy unmeasured), F-3431 (the same text judged several times, fixed J-2795/J-2972),
F-3432 (his own Q-and-A passing the filter, fixed J-3800 / D-0690). Ruled D-0523 (10-30): keep Route 2 until 40 own-act pairs,
re-read by J-2615.

**6. Did it work.** Measured outcomes are mixed to negative on the purpose. F-3327 / D-0523: once pairs were matched for topic
and prior length the earned-length gap vanished (n 75, p 0.34 to 1.0); the first gap was survivorship. Route 2 itself is almost
never chosen. The filtering did behave as a filter before 2026-12-02: in the 8 days before, 1,992 asks returned a mean 1.5
episodes of 12 (found 1,216, empty 657, unclear 119). Whether those 1.5 were good evidence was never graded.

**7. What reads it today; what changes if off.** Nothing live reads the verdicts. `obs_evidence` has been on since
2026-12-02 09:01: verdicts go to the observer (`data/observer/judge_verdicts.jsonl`) and he gets the whole shortlist,
no strength word attached. Since then all 560 asks of the week returned 12 of 12 and every outcome is "found". Switching the
judge off (D-1434's `judge_off_evidence`) changes nothing he reads; it would stop 3,360 calls a week and the observer rows. The
only named reader is J-2615, whose coded verdict is earned length over matched pairs (`r2_signature`), which as I read it does
not use the judge's verdicts (inferred, not traced in full). J-2615 is waiting for 40 own-act asks; 20 exist since the gate
date, and Route 2 adds about one a week.

**8. Does the problem still exist.** Probably, but this judge no longer touches it. The looping of abstract thoughts is the
live problem; what he now gets is the raw similarity shortlist, so the question is whether raw grounds help the follow line.
Would need measuring: (a) the grounded-vs-ungrounded matched read J-2615 on enough own-act asks; (b) a hand-labelled sample of
the shortlist (does it bear, yes/no) so that the judge's 26 percent can be tested against something; (c) whether the follow
line's later "supported" stops do better with the whole shortlist than they did with the 1.5 survivors.

**9. My read.** Retire the judge's live calling (or sample it), keep the producer, and save whole inputs for J-2615: firm
(about 80 percent), because the verdict reaches no one, it is 44 percent of traffic, and its only labels are none. The
firmness is not higher because the observer record is the only place a future "was the old filter any good" comparison could
come from, and the old filter's accuracy was never measured. One thing I could not establish: whether the follow line is better
off now than before the switch (the pre-switch and post-switch asks have no outcome grading), so "no harm from losing the filter"
is unproven in either direction. If kept as a record, a small fixed sample (say 1 in 10) answers the same question.

---------------------------------------------------------------------------------------------------

## B. The active imagination novelty judge (P-0104)

**1. What it is.** One small model reads one finished private journal entry of his, with its seed, and says whether it shows
"genuine, specific engagement" or a generic restatement. Yes or no plus a short why. Registry status says WRITE-ONLY; that is
right in effect (nothing reads it) but it still calls on every kept entry.

**2. System, trigger, cadence.** In the subconscious part of him (`nodes/subconscious_node.py`,
`_judge_active_imagination_novelty`, line 1843, called at 1814). It fires once per kept active-imagination entry, after the
anti-echo check has already decided to keep it. 230 calls in the last 7 days, 4,721 since the first row (2026-08-29), about
3 percent of panel traffic. Falcon3 :11440 in both seats (same reroute as above). The key "genuine" is shared with other
panel callers, so a raw key count (6,874) overstates it; the right count is the 4,721 with the imagination context.

**3. Producer side.** Active imagination (P-0054) takes a recurring tension (a label such as "unresolved: some topic") and
writes a short entry and a "what spoke" line. If it is not an echo of the last few entries it is stored in episodic memory with a
mechanical importance (earned by novelty). All 4,721 judged rows are the "tension" kind. The judge is run after, never before,
and cannot change importance, storage or what he reads.

**4. Judge side.** It gets the seed and the whole entry. Returns genuine yes/no plus a why. Base rates, all-time 4,721:
3,978 yes, 1 no, 742 void (16 percent). Last 7 days: 167 yes, 0 no, 63 void. The single "no" (2026-10-13, both seats) was a
degenerate repeated line, so it fires only at the extreme. Control evidence exists and is bad: on a hand-labelled replay of
10 specific and 10 stock entries it said yes to 20 of 20 (F-3856, verified). A second "seeded" judge built to fix it passed
stock entries 7 of 10 and 5 of 10 on the revised drafts against a bar of 3 (F-5506), and was retired 2026-12-08 (D-1317);
the first judge was left as it was. Decoupled law: generator and judge are from different families (generator hot lane,
judge falcon3), but with both seats on falcon3 that is again one family.

**5. Why built.** Decoupled-judge pattern plan (`docs/plans/decoupled_judge_pattern.md`, J-0376 / D-0071, 2026-08-29): the
anti-echo guard compares an entry only to the stream's own past outputs, so an independent reader was added as a shadow check
on whether kept entries are real. The problem under it (F-3580, 10-31): the entries are stock stances written to a bare topic
label; 63 percent of 134 kept entries opened with one of seven stock stances. D-0537 (11-02): repair in shadow; defeater was
"still passes 95 percent after one revision, then retire". That defeater has now fired in substance (D-1317 retired the repair).

**6. Did it work.** No. It separates nothing (20 of 20 yes on a set built to differ; 3,978 of 3,979 decided yes in
production) and the mechanical importance is the same for judge-yes and judge-void rows (0.566 vs 0.591, F-3585), so even as a
comparison it adds nothing. The anti-echo guard, not the judge, is what shaped what is kept.

**7. What reads it today; what changes if off.** Nothing live. The verdict goes to `data/active_imagination_judge_shadow.jsonl`
(4,721 rows, last 2026-12-09 07:51); the only reader is the status function and a manual script
(`scripts/ai_judge_verdict.py`, J-3870) that nobody runs on a schedule; the status function had no caller on 11-01 (F-3857) and
a search of core, nodes and scripts shows no live caller now. Off (charter's `judge_off_active_imagination`): 230 calls a week
and one file stop; no change to anything he sees. The lab job J-3349 does not read it.

**8. Does the problem still exist.** Yes, the stock-entry problem it was built to catch is real (F-3580's 63 percent), but this
judge cannot detect it and the repair also failed. To measure now: the share of kept entries this week opening with each stock
stance (a counts-only mechanical read of the subconscious log), and whether the guard still lets stock entries in. That would
be the thing to build a gate on, not a language-model yes/no.

**9. My read.** Retire the judge: firm (about 90 percent). Zero separation on a control, 99.97 percent yes in production, no
reader, and the repair already failed under the founder's own defeater. The remaining shadow value is nil because yes-always
cannot be compared to anything. One thing I could not establish: whether anything outside the repo (the du-pulse skill) still
calls the status function; I searched core, nodes and scripts only. Also note the registry row status (WRITE-ONLY) matches
behaviour but the lane field now says falcon3 both seats; its "note" (D-0537, seeded judge added beside) is out of date since
D-1317 and could be updated by the registry tool when a change is made (not done here: read-only).
