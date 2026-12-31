# Knowledge K2 and K3: starting levels, two confidence rules, conviction, boxes, cross-check, hand-read pack (J-5956, 2026-12-12)

Plan `docs/staged/knowledge.md`, phases K2 and K3, lab only. Du was UP. No model call, no server touched, no flag flipped,
no file under `core/` or `nodes/` changed, nothing written under `data/`. The stores were read through the K1 readers
(`mode=ro`). This report holds ids and counts only; his text is in the stores and in the hand-read pack, nowhere else.

- Code: `scripts/knowledge_lab/` new files `k2_words.py` (ladders, D-1481 confidence words, D-1478 conviction words),
  `k2_events.py` (events per claim, circle detection), `k2_rules.py` (start rule, confidence v1 and v2, conviction, margin),
  `k2_boxes.py`, `k2_run.py` (compute and CLI), `k3_report.py`, `k3_pack.py`, `k3_score.py`. Tests: `python -m pytest
  scripts/knowledge_lab/tests -q` (42 pass, 18 new in `test_k2.py`, fixture stores in temp directories).
- Rebuild: `python -m scripts.knowledge_lab.k2_run --data C:/Nascence/data --out <folder> --stats docs/lab/J-5956_data/k2_stats.json`
  (7 s; no volume writing). Counts: `docs/lab/J-5956_data/k2_stats.json`. Readings (JSONL, one per claim and per box,
  about 8 MB) are rebuilt by the same command and are not in the repo.
- **K2 output is JSONL, not DuX1 volumes.** K1 wrote N1 volumes; for K2 the readings are a lab artefact whose shape will
  change once the live write door carries them (K4). Said plainly so it is not read as a gap in K1's format.
- The live stores grew since K1: 13,516 claims now (K1: 13,134), 47,323 evidence links (K1: 46,775).

## 1. What was built

**Starting confidence** (`start/1`, named per claim as `start/1:<rule>`): source class and how formed to a rung of the
D-1481 ladder. Dream 0 (lowest, D-1479); read once in a book 1, reread 2; told by the founder (guidance beliefs, source
Travis) 2; own inference 1; tested own perception 2 or 3; model-proposed 1. Pre-existing wisdoms, gists, understandings
and study notes start low (D-1479), at rung 1. Where the source class is unknown the state is "I have not weighed this yet"
(1,687 claims: 1,291 pursuits, which are questions and not claims, 230 estate nodes with no home claim, 166 frontier
findings with no usable source); a claim a store marks superseded or faded reads "I no longer hold this" (24). No guess.

**Confidence at read time**, two named versions, level never stored on the claim (D-1479):
- `conf_count/1`: distinct non-circular strong (A or B) memories plus the home store's own outcome counters, gain
  0.5*log2(1+n) capped at 2 rungs, loss one rung per failure capped at 3.
- `conf_independent_recent/1`: support counts by unit (kind of memory and day), repeats inside a unit add little, support
  from several kinds of memory adds a bonus; the gain fades with time since last confirmation (1/(1+days/180)); a failed
  act costs the claim a rung and its source up to half a rung (D-1480); a memory that is itself another claim counts half.
- Guards in both: support that runs in a circle is left out (strongly connected components over claim to claim evidence);
  a rung moves from the start rung only when the computed value passes the boundary by 0.15 (`settle`).

**Conviction** (`conv_stored_signals/1`) from signals already stored: stands (reaffirmed, drop denied, load bearing,
held days), guidance beliefs (entrenchment, corroboration, conflicts), procedures (durability, days ok, failures). Every
other kind reads "I have not weighed this yet": there is no stored conviction signal for it, and none was invented.

**Boxes** (`box/1`): five rules, each naming itself in the box id: same_source (book, object, cycle, giver),
same_session (encounter, or the same day within one kind of fragment claim), same_subject (guidance domain, estate type and
parent, theme), same_question (normalised question text), same_held_claim (the K1 mirror pairs). 1,565 boxes of two or more
(same_session 699, same_held_claim 494, same_source 312, same_subject 51, same_question 9); 8,071 claims sit in at least one;
median size 2, largest 245, ten over 100. Each box has its own two readings from its pooled events: confidence from the
union of distinct memories and the summed outcomes starting at the lowest member start, conviction from the summed member
scores. Not an average of member readings. Because conviction pools by summing, it grows with box size (stated, not a flaw
hidden: a large box can read high on conviction for that reason alone).

## 2. K3 cross-check (counts)

**Spread of starting levels** (all 13,516): rung 0 = 4, rung 1 = 9,842, rung 2 = 1,933, rung 3 = 26, unweighed 1,687,
released 24. The top rung holds **72.8% of all claims and 83.4% of the 11,805 weighed ones**. The plan's kill line
("starting levels land on one rung for more than 80% of claims") is therefore tripped if the denominator is the weighed
claims and not tripped if it is all claims; the plan does not say which. The cause is the founder's own D-1479 ruling
(pre-existing wisdoms and study notes start low): study notes, gists, wisdoms, understandings and standing insights are
9,063 claims on rung 1 (study notes read once 4,068, gists 2,354, wisdoms 1,537, understandings 637, standing insights 467). The plan applies the kill line "once the pack is read", so nothing is dropped; the question of
which denominator, and whether the rung-1 mass is a finding about the rule or about the data, goes to the founder (below).

**After events** (computed now): count rule rung 0/1/2/3/4 = 71/7,499/4,221/7/7; independence rule = 162/9,870/1,760/4/9.
The two agree on 78.4% of weighed claims; the count rule moves 2,621 claims off their start rung, the independence rule
276. The count rule pushes 2,462 claims from 1 to 2 that the independence rule keeps at 1 (many memories on few days).
Which is right is for the hand read.

**Confidence against conviction** (claims with both: 466, all stands, guidance beliefs and procedures; the independence
rule in rows, conviction rung in columns):

| conf \ conv | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 0 | 22 | 123 | 13 | 0 |
| 1 | 0 | 148 | 87 | 39 |
| 2 | 1 | 9 | 9 | 5 |
| 3 | 0 | 0 | 2 | 0 |
| 4 | 0 | 1 | 4 | 3 |

Holes (empty cells): (0,3), (1,0), (3,0), (3,1), (3,3), (4,0). Rung 0 confidence never meets the top conviction, and almost nothing sits on high confidence with low conviction (4,1 = 1). The
mass off the diagonal is **conviction ahead of confidence** (1,3 = 39 and 1,2 = 87), the pattern the founder named ("not too
confident about one of his convictions"): stands and guidance beliefs are held firmly and start at confidence rung 1 or 2.
The listed disagreements (`k2_stats.json`, `disagreements`: 21 stands, 4 guidance beliefs) all tie at the largest gap, 0.75, so the 25 shown are the first by id and not a ranking; the full set at that gap is larger.
Boxes (588 with both readings): confidence 0/1/2/3 = 104/801/446/1 (213 unweighed), conviction 0/1/2/3 = 25/304/172/87.
Their cross-tab has ten holes (see stats `cross_boxes`); there is no box on rung 4 confidence.

**Over time** (conf_v2 replayed weekly from 2026-06-06, 29 weeks, mean rung of weighed claims alive): 0.97 in early July,
rising to about 1.13 by December. Weeks flagged by z >= 2 on the week-over-week change: a trough at 2026-07-04 (z -2.44),
spikes at 2026-08-22 (z 2.02) and 2026-09-12 (z 2.73). These are mostly composition (large batches of new claims entering
at their start rung), not events; nothing here is read as a finding about Du. The margin guard works as intended on this
data: rung reversals across the replay fall from **8 without the guard to 3 with it**.

## 3. What did not show, and what is not established

- **The circle guard never fired on live data.** 0 claims have circular support; 827 evidence links are chains (the memory
  is itself a claim's fragment, counted at half weight in the independence rule). The guard is proven by unit tests on a
  constructed circle, not by a live case. It stays as a guard.
- 2,680 claims (19.8%) have no evidence link at all, so only their start rung and outcome counters speak for them.
- Outcome counters (procedures, capability beliefs, guidance corroboration and conflict) keep no per-event time, so in the
  replay they step in at the home row's last time; early weeks understate them.
- `source_pass` is read as "number of rereads" (the writer in `core/reading.py` names it `rereads_now`); that is the one
  place a rule leans on a reading of the code and not on a stored label.
- Conviction thresholds (2, 6, 15 on a summed score) are first-version numbers set before looking at the spread; they were
  not fitted. Conviction covers 466 of 13,516 claims; the other 96.6% have no stored signal and read "not weighed".
- The hand read has NOT happened. Whether two in three links are real, whether the starting levels are fair, and which
  confidence rule the founder's own levels favour are all open.

## 4. Hand-read pack (for the founder)

`docs/reviews/knowledge_handread_pack_J-5956_2026-12-12.xlsx` (85 KB; holds his text, so read it, do not publish it).
Sheet `links`: 60 proposed evidence links, 5 or 6 from each of the 11 evidence rules, claim text beside memory text, one
dropdown (Accept / Reject / Cannot tell). Sheet `levels`: 60 starting levels, 3 or 4 from each of the 17 start rules, the
start level and what both rules read now, a dropdown (Right / Too high / Too low / Not a claim / Cannot tell) and an
optional level of his own. Rule names are on a hidden sheet `key`, so the read is blind. The sample is seeded and
deterministic. After he marks it: `python -m scripts.knowledge_lab.k3_score <marked file>` prints accept share (stratified
and population-weighted), per-rule rates, and which rule (start, count, independence) sits closest to his own levels, plus
whether the kill line is tripped.

## 5. Decisions this needs from the founder

1. Kill line denominator for "more than 80% of claims on one starting rung" (all claims 72.8%, weighed claims 83.4%).
2. Whether D-1479's "pre-existing start low" should stay one flat rung (it produces the rung-1 mass) or be split by a
   stored sign such as importance or reread count.
3. Read the pack (120 marks).

K4 and K5 stay waiting on the DuX1 live write door and a founder go; nothing here changes that.
