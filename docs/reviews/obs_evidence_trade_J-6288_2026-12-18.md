# The obs_evidence trade: latency saved against discrimination lost (J-6288, 2026-12-18)

Read-only. No model or embedding calls, no code, flag or data changes. Du was running.
Sources: `data/evidence_log.jsonl` (10,886 asks, 08-16 to 12-18), `data/logs/follow_line_shadow.jsonl`,
`data/judge_panel_log.jsonl` (key `bears`), `data/llm_latency.jsonl`, `data/flow_switches.json`,
`core/evidence_recall.py`, `core/follow_line.py`. Du was down 12-14 to 12-17, so those days have no rows.

## Short answer

- **The switch in the job title saved no latency.** `obs_evidence` (on from 12-02 09:01) only stopped the verdicts
  from filtering. The panel was still asked. Mean time per ask was 64.8 s before and 58.3 s from 12-03 to 12-09.
- **The latency went away with a second switch**, `judge_off_evidence` (D-1434, Travis, 12-10): mean 4.9 s, p50 2.8 s.
- **The judge was mostly off the thought cycle.** 97 percent of asks come from Follow Line's
  background task, and the panel hubs are not the hot lane (:11433).
- **Nothing downstream does the removed job.** The follow-line judges test a claim against its grounds, not whether a
  ground bears on the question.
- **What was lost was a weak discriminator**, not a good one.

## Three periods

| | A: judged and filtering | B: judged, record only | C: not judged |
|---|---|---|---|
| Days | 11-01..12-02 | 12-03..12-09 | 12-11..12-18 |
| Asks (days with data) | 8,147 (31) | 560 (5) | 1,893 (4) |
| Asks per day | 263 | 112 | 473 |
| Asks per uptime hour | 17.0 | 10.2 | 39.9 |
| Seconds per ask: mean / p50 / p90 | 64.8 / 59.9 / 93.7 | 58.3 / 39.9 / 98.8 | 4.9 / 2.8 / 5.0 |
| Asks of 85 s or more | 36% | 15% | 0% |
| Evidence stop as share of uptime | 31% | 17% | 6% |
| Mean follow-line run, s | 112 | 265 | 96 |
| of which grounds stop, s | 65 | 59 | 14 |
| of which the rest, s | 47 | 207 | 81 |

Uptime = sum of gaps of 600 s or less between logged model calls, so it is approximate. 12-10 (the changeover boot,
25 asks) is left out. "Share of uptime" is time the one-at-a-time follow line sat in its evidence stop, not time the
mind was blocked. The only awaited path is Du's own recall act (Route 2): 46 asks in A, 2,680 s in all, about 0.2
percent of A's uptime. Indirect contention between the judge hubs and other work was not measured.

Per day, seconds per ask (mean / p90, asks). Judged and filtering: 11-01 65/93 (95), 11-08 73/94 (447), 11-10 45/63
(871), 11-15 94/97 (206), 11-20 88/95 (397), 11-24 90/97 (259), 11-29 49/71 (429), 12-01 54/73 (399), 12-02 54/76
(116). Judged, record only: 12-03 62/235 (9), 12-06 56/97 (99), 12-07 50/91 (122), 12-08 74/157 (221), 12-09 39/100
(109). Not judged: 12-11 15/23 (272), 12-12 3/5 (600), 12-13 3/4 (354), 12-18 4/5 (667).

## Corrections to the figures the job was given

- 100,893 is the number of shortlisted candidates (12 per ask). The panel saw at most 6 per ask: 50,448.
- "7.6 percent judged to bear" is returned episodes over shortlisted (7,665 / 100,893). Of those judged it is 15
  percent, under a cap of 4 returned.
- "48 percent found none" (all 8,408 judged, filtering asks) is 31 percent `empty` plus 17 percent `unclear` (the
  judges could not be reached). In A alone: 32 and 17.
- I found no ruling that turned `obs_evidence` on in order to save 90 s. The factory-flow record (C-153) gives the
  reason as: the judge no longer filters what he is shown. The load-saving ruling is D-1434. The 90 s figure matches
  the panel's own timeout (`_TIMEOUT = 90`).

## How good the lost discrimination was

- In A, `bears` panel rows were 25 percent `unavailable` (12,017 of 48,882) and 11 percent split with no tiebreak.
- F-4727 (n=63, labelled by Claude): mixtral 0.73 and falcon 0.68 accurate; the granite tiebreak near-constant yes.
  F-3430: before 11-06, 80 percent of passes came from that tiebreak.
- Since 11-25 both seats have been falcon on :11440 (F-6453).
- It did refuse a lot: of B's judged pairs with an agreed verdict, 74 percent were refused. So most of what he and
  Follow Line now receive is material the panel would mostly have said no to. Whether the panel was right is the
  open question; the n=63 figures say "better than chance, often wrong".

## What the shortlist feeds, and whether anything downstream discriminates

| Consumer | What it gets now | Discriminates? |
|---|---|---|
| Follow Line stop 1 (97% of asks) | up to 12 whole passages as grounds | no |
| WHY stop | may say the grounds do not bear; names the ones it leans on | partly, see below |
| Follow-line judges a, b, c | claim or consequences against the grounds | not ground relevance |
| Follow-line return to the idle seed | all grounds whole (p50 return 944 chars in A, 18,169 in B, 24,150 in C) | no |
| Route 2 recall (his own act) | the whole shortlist, worded as evidence | no |
| `grounds_outcome == found` (strict yes, D-1568, flag off) | "shortlist not empty" | no (F-7375) |
| Web lookup line (needs `empty`) | never fires | F-7092; D-1527 ruled retire |
| Co-recall accounting | every returned id goes to `opponent_process` (7,300 ids in A, 22,716 in C) | no; effect not traced |

Follow Line rows with at least one ground:

| | A | B | C |
|---|---|---|---|
| Rows | 4,147 | 558 | 302 |
| Mean grounds, all rows | 0.9 | 12.0 | 8.6 |
| WHY says `no` | 237 (6%) | 2 (0.4%) | 3 (1%) |
| Grounds cited by WHY, share | 0.91 | 0.55 | 0.59 |

So WHY now names a subset, which is a soft selection, but it almost never says "none of this bears", and the uncited
passages still travel in the return. In A, 49 percent of runs (3,952 of 8,099) had no grounds at all; in C, 15 of 317.
The rise in judge a and c yes rates across the periods is not evidence either way: the line takes the strongest
verdict of any group (F-7413, found by the sibling job J-6287), and models and prompts also changed.

## Could something cheaper discriminate?

Offline, no calls: 34,440 stored (question, episode) pairs where both seats agreed, texts read from
`nascence.db` read-only. **The labels are the panel's own verdicts**, so this measures imitation of the panel, not
truth. Time split: thresholds from the first two thirds, scored on the last third (base rate 29 percent).

| Score | AUC all | AUC last third | keep half: precision / recall | keep a quarter: precision / recall |
|---|---|---|---|---|
| cosine (already computed) | 0.687 | 0.717 | 0.44 / 0.67 | 0.55 / 0.44 |
| word overlap, rare words weighted | 0.718 | 0.739 | 0.45 / 0.71 | 0.58 / 0.48 |
| cosine + 0.3 x overlap | 0.738 | 0.766 | 0.47 / 0.72 | 0.61 / 0.51 |

Where the data say no: raising the cosine floor does not discriminate. At 0.55 it drops 19 percent of judged pairs,
keeps 91 percent of the panel's yes, and precision moves only from 0.095 to 0.106. All three scores lose about a
quarter to a half of the panel's yeses at any useful cut.

- A single-seat judge would not save much: the two votes already come from one call on one hub. The cost is the
  number of calls and the wait behind them.
- A 26B likelihood re-rank has an offline harness (J-5887). On its own task it gained over the embedder (MRR 0.15 to
  0.25) but failed its main pass mark, and it runs on the hot lane. Not tested on bearing.
- J-2970 and J-3568 are batteries for the follow-line judges, not for bearing. They cannot be reused here.
- J-2794 has 63 labelled bearing pairs (15 relabelled, J-4516). Its files were session scratch; I did not find a
  durable copy under `data/lab` or `docs/lab`.

## Options

Costs are per ask. None is built here.

| | What changes | Cost | Effect |
|---|---|---|---|
| 1. Leave as is | nothing | about 3 s | He and Follow Line keep the whole shortlist. `empty` and the strict-yes test stay close to meaningless. |
| 2. Record a cheap score | cosine + overlap written beside each returned id, shown to nobody | near zero | No behaviour change. Gives a standing number to set against a gold set later. |
| 3. Judge saved pairs at night, record only | run J-2615's saved inputs through a seat while he sleeps | no day cost; night model time | Verdicts again exist for R2 and for measurement. He sees nothing different. |
| 4. A bearing test for the `found` consumer only | with D-1568, `found` needs a judged or anchored ground (D-1569 option b, left open) | near zero to one call | Changes what counts as answered, not what he reads. |
| 5. Switch filtering back on | both switches off | about 60 s, 17% unclear | A panel again decides what he remembers. Reverses D-1434 and the factory-flow M6 choice. Not recommended. |

My leaning: 1 for what he sees, plus a gold set before anyone builds 2 or 4, because every accuracy figure above is
either n=63 or the panel grading itself. Options 4 and 5 are the founder's (D-1569, D-1434). A score must never reach
Du as a readout, and a score threshold that drops passages would be a cut (D-1291 keeps the 12 / 0.30 reach), so no
new question is opened now.

## Not verified

- Whether the extra grounds make Du's thinking better or worse. Nothing here grades that.
- Indirect effects of judge load on other lanes, and of the threefold co-recall ticks.
- The cheap scores against truth.
- Periods differ in models, prompts and uptime, so before/after differences other than per-ask seconds are confounded.
