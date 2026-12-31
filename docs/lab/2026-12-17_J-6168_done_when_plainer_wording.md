# J-6168: done_when second-call, plainer wording replay (2026-12-17)

Claude's own labels, one labeller, arm hidden on a per-pair shuffled sheet (docs/lab/J-6168_data/sheet.txt, labels.txt, sheet_key.json).
Pre-registration: docs/lab/J-6168_data/prereg.md (written before any call). Harness: scripts/lab_done_when_replay_J-6168.py.
Hot lane :11433 (shared with another process during the run, so calls were slow; 412 of 422 pairs ran in all arms,
all 100 sampled pairs complete). T=0, max_tokens 120. No live store written.

Arms: v2 = current core/done_when.SECOND_CALL_SYS. v3 = no examples, "only what my thought says", plain escape.
v4 = examples without the writing one, "only a happening my thought names or points to", plain escape.

Automatic, about 412 pairs per arm: "I write/make/note" starts v2 166 (124 of the "write" ones with no writing word in thought or stand),
v3 3, v4 6. Empty answers: v2 0, v3 0, v4 14. Median line length 57 / 59 / 40.

Hand read, 100 sampled pairs (empties count against):
| arm | checkable | checkable and supported | checkable, not supported | vague | restates stand | empty |
| v2 | 85 | 29 | 56 | 14 | 23 | 0 |
| v3 | 26 | 26 | 0 | 73 | 83 | 0 |
| v4 | 46 | 41 | 5 | 47 | 52 | 4 |
Supported, checkable and NOT a restatement (a new, usable line): v2 15, v3 5, v4 20.

Reading: v2's 85 percent "checkable" is mostly invented acts (56 not supported). v3 stops inventing but collapses into
restating the stand. v4 keeps 20 new supported lines, drops invented acts from 56 to 5, and finally uses the "" escape (4 of 100).
Pre-registered rule: v4 beats v2 on checkable-and-supported share of all pairs (41 vs 29) and on unsupported count (5 vs 56). v3 does not.
Limits: one labeller who can guess arms; "supported" is a judgement; v4 restates more often than v2 (52 vs 23), which is by
design when the stand already names an act. Nothing live changed. Stays shadow.
