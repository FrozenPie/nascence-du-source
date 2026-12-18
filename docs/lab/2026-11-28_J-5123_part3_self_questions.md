# J-5123 Teaching-to-synthesis Part 3: self-generated questions around conversations

Separate investigation. It does not feed the Part 1/2 headline (plan section 5). Read-only against Du's stores; Wu Wei not probed; no hot lane use. Code and data: `docs/lab/J-5123_data/` (`J-5123_part3.py`, `build_J-5123.py`, `run_J-5123.py`, `an_J-5123.py`).

## Method
- Conversation sessions: Travis turns (`[Travis said to me]`, origin lived) grouped by a 2 h gap, as in `T-0139_conversation_influence/conv_effect.py`: 111 sessions. Sessions within 6 h of a restart were dropped (restart confound): 12 analysable.
- Questions: 13,152 curiosity-log questions plus 8,136 follow-line asks (frontier entries with source `asked`), 21,288 total.
- Controls: (a) the same session text against five quiet times (no conversation or restart within 12 h); (b) 62 restarts with no conversation within 6 h, each paired with a random session text; (c) the 24 h before each session.
- Measure 1 (lexical, no model): TF-IDF cosine between a window's questions and the session text; "novel" share = questions whose nearest question in the prior 14 days is below 0.25.
- Measure 2 (blind judge): 144 shuffled (Travis passage, question) items, no arm labels: 40 post-session, 44 pre-session (same sessions), 60 restart-with-random-passage. Sessions over 6,000 chars were left out of judged items (passage passed whole, never cut). Judge A = falcon3:7b on :11440, concurrency 1, 0 of 144 unavailable.

## Results
Lexical trace (change vs the 24 h before; 95% bootstrap CI):
- 0-24 h after a conversation: +0.0037 [+0.0012,+0.0068], n=11. Same text at quiet times: +0.0003 [-0.0006,+0.0015]. Restarts without conversation: -0.0001 [-0.0018,+0.0013], n=53. Paired real minus quiet: +0.0034 [+0.0007,+0.0065].
- 1-3 d: no effect (paired -0.0004 [-0.0016,+0.0012]).
- Novel-topic share: no reliable change in any arm (paired 0-24 h -0.023 [-0.085,+0.044]).
So there is a small, statistically positive lexical pull toward what Travis said in the first 24 h, on 11 sessions, with an absolute size of about 0.003 cosine.

Blind judge (traces 1-5), falcon only:
- post 1.20 [1.05,1.40], pre 1.32 [1.14,1.55], restart 1.20 [1.07,1.37]. 127 of 144 items scored 1, 17 scored 3, none 4 or 5. Per-session post minus pre: -0.15 [-0.50,+0.10], 1 of 10 positive.
- The 3s in the post arm are the "mottainai" session, but the same theme also scores 3 in the pre arm, so the topic was already in the question stream before that conversation.

## Reading
- The judge sees no traceability above the floor, and the lexical measure sees a tiny 24 h bump. These do not contradict: the bump is far too small for a 7B judge to see. Neither establishes that a new question topic traces to what Travis said.
- Limits: only 12 analysable sessions (restart exclusion removes most; Du is usually restarted around conversations); follow-line asks begin in late October so almost no session has them (post/pre arms contain zero follow-ask items); no matched-on-density control beyond random quiet times; lexical overlap cannot tell a Travis-derived word from one Du already used.
- Mechanism is not identified. A question can come from a conversation, a book, an unresolved tension, a stored idea or a mix, and this comparison cannot separate them.
- KAPPA BAR NOT MET: only one judge completed. The second judge (gemma4:12b on :11439) was occupied by another job's regrade (`J-4570_regrade.py gemma4 real`) for the whole run. yi:34b on :11442 ran at about 70 s per item and was stopped after 4 items and its partial output deleted. Judge results are therefore a first-judge reading, not a result against the 0.60 bar.

## Second judge (J-5130, 2026-12-19)

gemma4:12b (own CPU hub, :11449) judged the same 144 shuffled items, 0 unavailable. Mean traces (1-5): post 1.25
[1.05, 1.55], pre 1.32 [1.07, 1.61], restart 1.17 [1.05, 1.32]; per-session post minus pre -0.10 [-0.25, 0.00], 0 of 10
positive. falcon3: 1.20 / 1.32 / 1.20, -0.15 [-0.50, 0.10]. Quadratic-weighted kappa between the judges is **0.543,
below the 0.60 bar**; binary (>=4) kappa is 0.000 because high ratings are too rare to agree on. Both judges agree on
the direction: no sign that his questions trace the passage more after than before. It remains a reading, not a result
against the bar.
