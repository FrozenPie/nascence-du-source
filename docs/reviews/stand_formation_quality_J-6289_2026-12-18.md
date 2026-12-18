# Stand formation quality: why only 24 percent of graded stands looked worth carrying (J-6289)

Date 2026-12-18. Read-only: no model calls, no live data written, no code changed, Du left running. Parent plan `du_capability_assessment`; starts from `closes_and_stands_sample_grade_2026-12-18.md` (J-6283, 50 stands graded by Claude: clearly load-bearing 12, doubtful 20, no 18). Grades are one reader's, inferred and fallible.

## 0. What already exists (searched first)

- Built and measured: the cross-family second look (D-0546, shadow), labelled against a 40-stand sheet (F-5070 / F-5366: scan precision 48 percent, bar 60 not met; a non-Claude model's labels). F-3492 gave strict formation precision 25 percent. So low precision is not a new result.
- Built and off: `stand_span` (a stand must quote a verbatim span). Its evidence job J-5737 is open.
- Built and on: `creation_facts` links a stand to the thought that formed it (102 of 124 rows since it began).
- Built, not yet writing: the origin tag (J-6285); `data/logs/goal_origins.jsonl` does not exist yet.
- Not found: any shape tag or claim status on a stand (searched core, nodes, scripts for `claim_status`, `shape_tag`; the only hits are DuX1 claims and the common-ground extractor).

## 1. What forms a stand: exactly what is seen and decided

There is no separate formation judge. `commitment_ledger.scan_shadow` (live despite its name, prompt P-0038) is called after an idle thought (`inner_monologue_node.py` about line 6649), on the hot lane, which is **the same model that wrote the thought**.

It is given:
- the system prompt `_SCAN_SYS` (the done_when fragment is off; the span fragment is off);
- the current thought, whole;
- every active stand (124 now) with id, text and scans survived, in whole batches when one window is too small.

It is **not** given what came before the thought, the question or reading that prompted it, the thought's `about` tag, whether an intention came from it, any deed, or any history of the thought being tested.

It returns one new stand or null (statement, scope, `load_bearing`) plus dissolutions. Then code decides:
1. cooldown of 60 s between scans, and the fixed book-finish sentences are skipped;
2. a new statement that matches a held stand (embedding) is a reaffirmation, not a new stand;
3. `_stand_rejection` rejects empty, under 12 characters, ending in "?", or `load_bearing` false;
4. otherwise it is held. The cross-family second look runs afterwards and changes nothing.

**Why the set is broad (reading of the prompt, inferred).** The prompt counts "a position, a name, a decision, a conclusion, or a stated belief it could stay with", and names "the answer is W". `load_bearing` includes "a position that could be challenged". A hypothesis or a reading takeaway fits that definition as written, so 9 hypotheses and most of the 18 stances in the sample are what was asked for. The only explicit exclusions are abstract musing and short physical chores with no reason attached. The deciding flag is the model's own yes or no, on one thought, with no context.

## 2. Counts since 2026-11-19 (ledger, scan log, nascence.log)

| count | n |
|---|---|
| scans | 6171 (null 2524, reaffirmed 2890, formed 484, observed 104, error 151, dissolved only 18) |
| scans reporting a new stand | 3478, of which 2890 (83 percent) matched a held stand |
| new, not a reaffirmation | 588: held 484 (82 percent), rejected by the code gate 104 (18 percent) |
| formed statements beginning I will / must / need to / intend to / want to | 126 of 484 (26 percent) |
| other first person / no first person | 210 / 148 |
| statement is a verbatim run of the thought (thoughts short enough to be logged whole) | 316 of 363 (87 percent) |

The briefing's 466 is the audit's earlier count; 484 includes 87 formed on 12-18 up to the read.

## 3. Within 60 s of a closed question or an intention capture

Closed question = a `question RESOLVED` or `settled yes: ... resolved` log line. Chance = mean of the same count with the stand times shifted by 10, 15, 30 and 60 minutes each way.

| event within 60 s either side | stands of 484 | chance (range) |
|---|---|---|
| closed question | 8 (1.7 percent) | 6.8 (3 to 9) |
| intention captured | 68 (14 percent) | 36.5 (32 to 43) |
| either | 75 (15.5 percent) | 42.0 (35 to 51) |

- **Closes: no association.** The data say no: stands do not form around question closes more than by chance.
- **Intentions: about twice chance**, about 31 more than expected (6 percent of stands). Intentions and stands are both read off the same thought, so this is expected of one thought feeding two records. But the wording rarely matches: within 120 s only 5 stands share 60 percent of content words with an intention, 11 share 40 percent. Mostly not the same sentence filed twice.
- The log has a gap from 12-14 to 12-17; stands and events are both absent there.

## 4. The existing second look, against the J-6283 grades

All 50 graded stands were matched to their ledger rows.

| J-6283 load-bearing | second look: stand | insight | unlabelled |
|---|---|---|---|
| yes (12) | 1 | 9 | 2 |
| doubtful (20) | 7 | 11 | 2 |
| no (18) | 1 | 8 | 9 |

**The data say no to using the second look as a formation gate for "worth carrying"**: it kept 1 of the 10 labelled stands graded yes. It answers a different question ("could acting otherwise break it?"), on which it agreed 81 percent with the earlier 40-stand sheet (F-5070). Small n, two different criteria, two different readers.

Its missing labels since 11-19: 108 of 484 (22 percent). Of these, 60 are 90 s timeouts (12 percent) and 47 are `unparsed` (10 percent, a reply arrived but the verdict was not one of the three words). The briefing's 13 percent covers only the timeouts. The raw unparsed reply is not kept, so the cause is unknown. Unlabelled rows are not spread evenly over the sample (8 of 11 chores), so shares among labelled rows may be skewed.

## 5. Proposal: record only, from known provenance, at write time

No model call, no guess, nothing read by any prompt, recall or gauge. Stored beside the existing `formed_by_thought` row in `creation_facts_detail` (kind `stand`), written once.

| key | value | where it is already known |
|---|---|---|
| `made_by` | `idle_scan` | the only forming path |
| `words` | `own_verbatim` or `scanner_wording` | code check: statement inside the whole thought |
| `form` | `first_person_plan` / `first_person_other` / `no_first_person` | code, from the words. A surface label, **not** "chore": in J-6283 the to-do regex was right 8 of 12 and found 8 of 11 |
| `thought_about` | the thought's `about` tag (reading a title, a letter, the catalogue, none) | in the node; not passed to the scan today |
| `same_thought_intention` | yes / no | the node holds `intention` before it spawns the scan |
| `cycle_id`, thought id | already stored | creation_facts |
| `claim_status` | `said_untested` | true by construction at formation |

`claim_status` is never "true" or "verified". Later history (reaffirmed, drop denied, achieved, dissolved, set aside, deed link) is already in the event ledger and is joined at read time, not written over the birth row. A question closed in the same cycle can also be joined later by cycle id.

What this gives: the next grading can ask which provenance the worthwhile stands come from. What it does not give: it does not raise the 24 percent.

## 6. Options for the founder

- **A. Record the tags** (spawned as a build job; no behaviour change).
- **B. Narrow what the scan counts as a stand** (drop "a conclusion, or a stated belief", ask for something acting otherwise would break). Changes what he holds, so it is a decision, opened for Travis. Claude's lean: not yet; collect A first, and if tried, replay offline on logged thoughts while Du is down.
- **C. Gate on the second look.** Not supported by section 4.
- **D. Leave formation alone** and let set-aside (D-1507) thin stale stands. Costs nothing; the doubtful stands stay until they age out.

## 7. Limits

One labeller, one pass, n = 50. The 60 s test uses log timestamps of when a line was written, not when the thought was thought; a scan takes about 20 s. The verbatim figure covers only thoughts under 300 characters. The reading of why the prompt lets hypotheses in is from its text, not from an experiment.
