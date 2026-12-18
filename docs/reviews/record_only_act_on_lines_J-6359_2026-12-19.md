# Act-on lines for the 12-18 record-only instruments (J-6359, written by Claude 2026-12-19)

Source of the criticism: the 12-18 paste sweep (Perplexity text, model output): a record-only row with no stated point at
which it turns into action. Linked from `cognitive_state_integrity_audit.md`. The numbers below are Claude's proposals
unless marked "ruled". Travis decides every change that alters what Du holds or does; Claude only reads and reports.

## First: three of the six will never collect a row as things stand (SEEN)

`NASCENCE_ANSWER_KIND_TAG`, `NASCENCE_MOVE_ATTEMPT_ROW` and `NASCENCE_FOLLOW_LINE_STRICT_YES` are read from the
environment only, default off, and no launcher line sets them (searched `*.ps1`, `*.py`, `*.bat`). Their data files
(`data/answer_kind_log.jsonl`, `data/move_attempts.jsonl`) do not exist. The launcher was not edited tonight.
Owner of the flip: Travis (three lines in `Nascence_Control_Panel.ps1`; the strict-yes one is ruled his call by D-1568).
On: goal origin (launcher line 429; no rows yet, Du has not run on it), stand shape tags (`creation_facts` switch),
settle_overlap (`SETTLE_OVERLAP_SHADOW = True`, 252 rows).

## The lines

| Instrument | Rows needed | Number that triggers | Change | Who decides |
|---|---|---|---|---|
| answer_kind (closing lines) | 7 days of closes and at least 100 rows (D-1569 says "about a week"; the 100 is proposed) | metaphor or empty-cargo closes are 25% or more of closes ("a large share" in D-1569, 25% proposed), or the tag changes a close (ruled) | reopen D-1569 option (b): a close needs a judged or anchored ground | Travis |
| move_attempt | 100 attempts | "unresolved target" over 10% of attempts, or a hand read of 30 finds the code moved him to a place the intention did not name in 3 or more | move only on a named target; otherwise he is told it is unresolved (audit area 4 step 2) | Travis |
| stand shape tags (J-6302) | 300 new stands (ruled, D-1571 defeater) | regrade of 50: one provenance group (`made_by`, `words`, `form`) is worthwhile at least 15 points more often than the whole | offline replay of a narrower scan definition with Du down, then decide | Travis (D-1571); the regrade is a Claude job |
| goal origin | 200 origin rows, then `scripts/goal_origin_census.py` | share of goals from his own thought, dream or curiosity under 25%, or `other` over 20% | under 25%: a design talk on where goals start (test 6 of the capability assessment). `other` over 20%: fix the source map first, no decision | Travis for the first; Claude job for the second |
| strict yes (`yes_weak`) | 50 settled-yes lines after the flip | `yes_weak` over 40% of yes lines, or open frontier questions up by half over the week before | switch it off again (D-1568 defeater: frontier grows past what he can carry) and reopen | Travis |
| settle_overlap | at least 30 new closes hand-graded (ruled, D-0945) | keeps under 80% of hand-yes or rejects under 70% of hand-no at 0.15 (ruled) means drop it; meeting both on a second reader means propose the live gate | live gate or delete the row | Travis |

Notes on settle_overlap: the two criteria were already met on 35 held-out rows by one Claude grader (F-5685, second read
owed). Since then returns grew from 900 to 23,600 characters and saturate the score (F-7414), so any new read must use
`score_q_only` (logged beside it) and must re-fit the threshold; the 0.15 figure belongs to the old score.

## Reading rule for all six

A read that reaches its row count records a finding with the number and either opens the decision or closes the
instrument. An instrument that has its rows and triggers nothing for two reads is a candidate for removal.
