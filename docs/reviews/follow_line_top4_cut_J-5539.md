# Follow line: the top-4-of-12 cut (J-5132 Q4), one page (J-5539)

**Question.** Stop 1 took 12 memories by similarity, had 6 judged and passed on at most 4. Under the no-cut rule that
is a cut (ruled so in FQ-01). What replaces it?

**What is already built and on.** `obs_evidence` is true in `data/flow_switches.json`: the judges' verdicts go to the
observer and the whole similarity shortlist (up to 12 whole passages) is handed over. In the 7 days to 2026-12-08, 281
of 715 follow-line asks returned more than 4. J-5450 (uncommitted in core/follow_line.py at the time of writing) sends
the generation stops as groups of whole grounds, so the size is met by more calls, not by trimming.

**Left over.**
- The legacy path (switch off or its try fails) still ends in `[:K_RETURN]`.
- The shortlist itself is bounded by `K_CANDIDATES = 12` and `MIN_SIM = 0.30`.

**Proposal.** Keep the whole shortlist (the switch stays on). Treat 12 and 0.30 as how far retrieval reaches, not as a
cut of a text: every passage reached is passed whole. Do not remove `K_RETURN` while it only serves the fallback.

**For the founder if he disagrees.** The other choice is "everything above 0.30", which on this store means a very
large and unmeasured number of passages per question, and many more model calls per run.

## Grounds filter flip, proposed (not to be done yet)

Baseline from `data/evidence_log.jsonl`, follow-line asks, the 6 judged places per ask (not the full shortlist):
7 days, study notes 863 of 4290 (20%), all own writing 1057 (25%), 17 of 715 asks had only own writing;
30 days, study notes 14163 of 47454 (30%), own writing 15802 (33%), 416 of 7909 asks only own writing.

After a restart the shadow counts the full returned list in `data/follow_grounds_shadow.jsonl`. After about 7 days:
if few asks come out `would_be_ungrounded`, flip by filtering study notes inside `evidence_recall._candidates` (so the
places back-fill) and return other own writing as a separate list labelled "my own note" (first person, per the house
rule; the FQ-01 draft wording was "your own note").
