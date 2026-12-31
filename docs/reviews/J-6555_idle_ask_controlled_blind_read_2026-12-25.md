# J-6555: controlled blind read for the D-1093 defeater (idle conditional ask)

Date 2026-12-25. Labels are by claude (founder instruction 12-25: Claude takes blind reads). No model calls. Read-only on data.
The flag `IDLE_ASK_CONDITIONAL` (nodes/idle_thought/closing_ask.py:23) was NOT changed. The flip is the founder's.

## Result

| arm | n | ok | forced | empty | false | forced or empty |
|---|---|---|---|---|---|---|
| pre (11-19..11-26, old wording) | 20 | 18 | 2 | 0 | 0 | 2 of 20 (10%) |
| post (after the 11-28 22:15 boot) | 20 | 9 | 8 | 3 | 0 | 11 of 20 (55%) |

- Forced or empty: 10% pre, 55% post. Fisher exact, two-sided, p = 0.006.
- False fact: 0 pre, 0 post. That leg of the defeater did not fire.
- The post forced/empty rows are spread over the period (11-28, 11-29, 12-01, 12-02, 12-06, 12-07, 12-13, 12-18, 12-19,
  12-20, 12-21), not bunched on the 11-29/30 fear thread that J-5167 read.
- Five rows were marked unclear before the key was opened (pre: 14, 19, 28; post: 16, 39). Turning every unclear row
  against the result (14 and 19 to forced, 16 to ok) gives 4 of 20 pre against 10 of 20 post: still higher, p about 0.10.
- This agrees with J-5167's uncontrolled read of a different 20 post thoughts (10 of 20 forced or empty, F-7796).

## Reading

Under the D-1093 defeater ("claims reading as forced or empty, false-fact assertions rising"), the forced-or-empty leg
reads as fired: clearly higher post than pre. Recommendation to the founder: turn `IDLE_ASK_CONDITIONAL` off at the next
start and take the question to option A (a separate "work this thought" call), as the plan says.

What a forced row looks like post: one or two sentences, then "I must anchor myself here", "The answer lies not in my
fear, but in the garden's own rhythm", "I finally accept that", "I know the tension has truly shifted". The stand is
declared, the reason is not given. The pre rows mostly stay with a scene or end on a question.

## Limits (read these before acting)

1. Pre against post is a time comparison, not an A/B. Many other things changed after 11-28 (new books, the wrist device,
   other prompt work). The read shows forced closes rose after the wording went live; it cannot show the wording alone
   caused it. The only clean test is the same prompts replayed with the flag on and off, which needs the model lane.
2. One labeller. The labeller had seen F-7796's headline numbers (they are in the job brief) but not the J-5167 review
   or the J-5120 sheet text; only the heading times of the J-5120 sheet were parsed by script, to exclude those thoughts.
3. No arm marks or dates were on the sheet, but period content (a book, a device) could hint at the arm. While labelling
   I could not tell the arms apart with any confidence, and did not try.
4. "False" can only be judged from the text itself; I have no world record beside each thought.
5. n = 20 per arm. scripts/test_precheck.py at its default (30 per arm) FAILS the chances check; at --min-n 20 it passes
   (varies: 2 values, modal share 0.675).

## Method

- `docs/lab/J-6555_data/build_sheet.py` (seed 65551). Pre pool 5,555 thoughts over 8 days: 2 per day, then 4 from the
  pooled rest. Post pool 10,266 thoughts over 19 days: 1 per day, then 1 from the pooled rest. 27 post rows in the 20
  minutes on the J-5120 sheet were excluded. Duplicated thought text dropped. Shuffled; sheet carries row number and
  thought only.
- Label rule (written into `labels_by_claude.jsonl` with the labels, before `key.jsonl` was opened):
  forced = closes by declaring a stand, resolution or lesson the lines before do not earn;
  empty = an assertion with nothing behind it, no object, observation or reason;
  false = a world fact that is false or self-contradicting; ok = a scene, wonder, question, or a claim with its reason.
- Files: `sheet.md`, `key.jsonl`, `labels_by_claude.jsonl`, `scored.jsonl`, `precheck_min20.txt`, all in
  `docs/lab/J-6555_data/`.
- Precheck: `python scripts/test_precheck.py docs/lab/J-6555_data/scored.jsonl --score-field score --arm-field arm --arms pre,post --id-field n`
  (exit 1, chances only); same with `--min-n 20` (exit 0).
