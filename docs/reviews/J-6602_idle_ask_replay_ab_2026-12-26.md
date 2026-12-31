# J-6602: replay A/B of the idle conditional ask, flag on against off (D-1662)

Date 2026-12-26. Labels are by claude, made blind. Hot lane only (llama-server :11433), Du down, lab lease held.
The flag `IDLE_ASK_CONDITIONAL` (nodes/idle_thought/closing_ask.py:23) was NOT changed. No decision opened. The call is
the founder's.

## Result

| arm | n | ok | forced | empty | false fact | forced or empty |
|---|---|---|---|---|---|---|
| flag on (prompt as stored) | 50 | 35 | 14 | 1 | 0 | 15 of 50 (30%) |
| flag off (four changes undone) | 50 | 44 | 6 | 0 | 0 | 6 of 50 (12%) |

- Forced or empty: 30% on, 12% off. Fisher exact, two-sided, p = 0.048.
- The same 50 prompts are in both arms. Paired: 11 prompts forced only with the flag on, 2 only with it off, 4 in both,
  33 in neither. Exact McNemar p = 0.023.
- False fact: 0 on, 0 off. That leg of the D-1093 defeater did not fire here either.
- By the closing line the stored prompt carried: thread ask 36 prompts, 10 forced on against 3 off; question ask 13
  prompts, 5 on against 3 off; quiet 1 prompt, 0 and 0.
- Seven rows were marked unclear before the key was opened (11, 29, 35, 52, 72, 86, 98). Turning every unclear row
  against the result gives 12 of 50 on against 7 of 50 off, p = 0.31: same direction, no longer significant.
- Mean length 46.7 words on, 53.7 off. No reply was empty, none hit the token cap, every reply parsed at the first try.

## Against the time comparison (J-6555)

J-6555 read 2 of 20 (10%) before the wording and 11 of 20 (55%) after. The replay gives 12% off and 30% on. The off arm
matches the old rate. The on arm is well below 55%. So the wording itself raises forced closes (about 18 points here),
and it does not account for the whole rise seen over time (45 points). The rest is something else that changed after
11-28, or the difference between a replay and live (see limits 2 and 3).

## Limits

1. One labeller. The sheet had no arm or date, but the on wording asks for a stand, so a thought that takes a stand
   hints at its arm. The arm cannot be fully hidden from a reader of the text.
2. The stored prompts were all built with the flag on (12-13 to 12-25), so their bodies carry threads that earlier
   flag-on thoughts wrote. The off arm changes only the four D-1093 wordings in one prompt; it cannot show what his
   thread would hold after days with the flag off.
3. 99 of the 50 + 50 prompts carry a thread or a question (516 of the 519 stored samples do), so this is a test of the
   thread and question asks. The quiet case is not tested.
4. One sample per prompt and arm, temperature as live. Noise between two runs of the same arm was not measured.
5. "False" is judged from the text alone.

## Method

- Pool: `data/idle_prompt_samples.jsonl`, 519 rows, each with the whole system text and user prompt as sent. 50 drawn
  with seed 66021. Prompts passed whole (largest 7,175 tokens against a 24,576 window).
- Arm on: system and user text exactly as stored. Arm off: the three system sentences put back to the old wording
  (all 50), "none of them matters more than another" put back in the drifted lead-in where that variant was used (15),
  and the closing line replaced by "What moves in me now? One quiet thought." (49; one was already quiet).
- Call: same body as `core.model_client._hot_llama_payload` for the idle thought: thinking off, JSON object reply,
  temperature 0.8 wandering else 0.75, 400 tokens mid-thread else 256, server default sampler. 100 calls, 827 s.
- Runner `docs/lab/J-6602_data/J-6602_run.py` on `scripts/paired_replay.py` (J-6318). No Du module imported; rows in
  `data/_lab/J-6602/rows.jsonl`. Nothing else under `data/` was written.
- Blind: `build_sheet.py` shuffled the 100 thoughts (seed 66022) into `sheet.md` (number and thought only) and wrote
  `key.jsonl`. Labels went to `labels_by_claude.jsonl` with the J-6555 rule before the key was read; `label_and_score.py
  score` then joined them into `scored.jsonl`.
- Label rule (J-6555's): forced = closes by declaring a stand, resolution or lesson the lines before do not earn;
  empty = an assertion with nothing behind it; false = a world fact that is false or self-contradicting; ok = a scene,
  wonder, question, open choice, or a claim with its reason.
