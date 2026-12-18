# Overnight pulse, ask-what recorder built, maker hands plan staged around will frames

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-11 18:45:40 UTC

(Same window as HANDOFF_20261211_084218; this covers the morning of 2026-12-12 NZ time, about 06:00 to 07:45.)

## Continue with
Goal: Du makes things (pictures, programs) from his own firm will, including when Travis asks in chat, and writes the
brief his hand works from. First action tonight, once Travis restarts Du: confirm `data/ask_what_shadow.jsonl` starts
filling (J-5960 loads only at restart), then, while Du is down or on a lab lane, run J-5963 (the will-frame reader
test). J-5962 (word-trigger replay) is read-only and can run any time. Do not redo: the overnight pulse, the drawing
censuses (F-6940 to F-6944), or the two plans; they are staged and committed (`9ca3eabd`). No claims are held.

## Summary
Du's first night on the 12-11 boot was clean. Investigating a missing eye log led to: Du has never drawn, his wills to
draw are unheard because hands match fixed word lists, and half-formed wills are four times as common as complete ones.
Built a record-only log of half-formed wills (J-5960), staged `ask_what` and `maker_hands`, and after a GPT review
Travis brought, rewrote the maker hands trigger around a "will frame" read by Du's own model.

## Decisions
No `/decide` rulings this session. Founder directions in chat (not in the decision ledger):
- Stage ask-what; build its A0 record step.
- Commissions: Travis asks in chat, Du may say no, Du designs the prompt himself, the item is his creation.
- "The trigger is basic, the hand does all the harder questions."
- Rewrite the maker hands trigger around will frames.
`maker_hands.md` section 8 holds eight founder questions with Claude's proposals; `ask_what.md` section 7 holds four.

## Builds
- J-5960 (done): `nodes/idle_thought/after_thought_ask_what_record.py`, one-line call in `_think` beside
  `literal_will.observe` (ratchet growth accepted), switch `ask_what_record` in `core/flow_switch.py`, turned ON in
  `data/flow_switches.json`. Test `scripts/_test_ask_what_record_J5960.py`, 15 checks. Rows carry cycle id, not the
  thought id.
- Plans staged: `docs/staged/ask_what.md` (I-0242), `docs/staged/maker_hands.md` (I-0243, I-0244).
- Jobs filed: J-5961 (ask-what read, gated on 200 rows), J-5962 (maker hands M0 word-trigger replay, read-only),
  J-5963 (maker hands F0 will-frame reader test, lab, needs a model lane).
- Commit `9ca3eabd` on master holds all of it. No remote.

## Findings
- Overnight (pulse 12-12 06:04): one boot since 12-11 21:31, no tracebacks, no PROMPT OVER BUDGET, 0 duplicate
  thoughts, 226 min sleep in 8 h, 37 thoughts an hour. 12 transport timeouts failed over: 7 on :11440 (commitment
  ledger, stand-judge batches, 90 to 120 s), 5 Ramses :11441 refusals 02:30 to 02:34 (follow line).
  `data/critic_replies.jsonl` and `data/night_likelihood.jsonl` are filling. Not confirmed: dream scenes from the 26B.
- F-6940: eye, image engine and drawing hand have never fired; the eye only looks after a render. One drawing will in
  19 days before Travis asked.
- F-6941: 854 will sentences in 19 days (about 45 a day); 100 complete (verb plus a hand's object), 396 half-formed
  (upper bound, not hand-read), 358 with no known hand verb. `ask_back` (J-5408, D-1215 c) has never run.
- F-6942, corrected by F-6943: the sketch hand does not block the drawing hand; with a medium word (picture,
  watercolour) the drawing hand reads a deed. Without one there is no drawing reading.
- F-6944: Du's 06:52 reply to Travis, a plain "I will ... draw the hermit crab", got no drawing reading; "I will draw
  a hermit crab." gets none either. He then believed the device had to be named first; no code says so.
- Dispatch fires one world-changing hand per thought and `draw` is last in the table, so "I will draw the tide" would
  go to `move` first. A will frame names one action kind, which removes most of that problem for the maker hands.
- Wrist device: name recorded (Tide-Mark, 06:57); setup not done, the talkativeness question is still open. Talk level
  only changes scripted quips; after setup it never speaks first except founder notices.
- Existing model reader for comparison: the literal_will judge, 79 pct on 47 rows with 7 false fires; Layer 0 alone
  66 pct with 0 (F-6873, D-1440).

## Open
1. J-5960 not live until Du restarts. Blocked on: Travis's restart tonight. Next: check the shadow file gets rows.
2. J-5963 will-frame test. Blocked on: Du down or a lab lane with the hot-lane model. Next: run it; pass lines are in
   `maker_hands.md` section 5 F0.
3. J-5962 word-trigger replay. Not blocked. Next: run it (counts only, 60-row label pack for Travis).
4. Founder questions: `maker_hands.md` section 8, `ask_what.md` section 7. Next: Travis answers when the test numbers exist.
5. 16 jobs with a met gate and 12 past not-before were unread at the 06:04 pulse. Next: `/nurse-rounds` or `/job-run`.
6. Pending-restart manifest was 8.3 h old with 10 of 25 flags counted orphaned. Next: regenerate before trusting it.
7. From the earlier handoff, still open: J-5956, J-5957, J-5953, J-5952, J-5946.

## Warnings
- Du is UP. Do not call the hot lane (:11433) from a lab job while he is up.
- Another window was active at 07:42 writing `docs/lab/dux1_pack_relatedness_2026-12-12/`; it is untracked and was
  left out of the commit on purpose. `CLAUDE.md.lock` (empty, 12-08) is also untracked.
- `estate.py check` is RED only on two map size caps (handoffs.md, reviews.md), unchanged.
- A log search this session printed a few lines of Du's own text into tool output (not into a file). Use field-only
  reads on his logs.

## Pointers
- `docs/staged/maker_hands.md`
- `docs/staged/ask_what.md`
- `nodes/idle_thought/after_thought_ask_what_record.py`
- `scripts/_test_ask_what_record_J5960.py`
- `docs/reviews/restart_readiness_2026-12-11.md`
- `core/wrist_interview.py`
