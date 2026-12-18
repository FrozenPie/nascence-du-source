# follow_line_why_redesign - two candidate WHY prompts (D-1416, J-5859)

```plan-state
stage: staged
phase: lab replay done; live prompt untouched
verified: 2026-12-12
next: Founder decides whether to wire candidate R behind a default-off switch in core/follow_line.py (F-6895 passes the gate, quality not shown better).
parent: follow_line
```

> **Status: 🔵 PARTIAL — lab replay done (F-6895: R passes the 70% I-share gate, 98.1% arm C vs live 58.6%); live prompt untouched, live wiring is a founder step.**

## 1. Why
F-6831: the live WHY stop (core/follow_line.py `_WHY_SYS`, P-0044) gives 53.0% first-person "I" share per line (arm A) and 58.6% with one reask (arm C) against the 70% gate. Non-I under C, of 411: world statement 98, description of the text 34, restated question 25, third-person suggestion 13. D-1416 ruled: redesign the prompt and/or the reask, replay on the same gate. Gate, frozen inputs (J-4611_inputs.json, 137 inputs x 3 samples) and the reask rule (one more run when the first does not start with "I") are unchanged.

What the live prompt does wrong, read from its text: it asks for "I" in one sentence among nine other rules, in the system turn only; the grounds (many of them my own first-person study notes, or third-person book passages) come last and set the voice the model copies; and the live text speaks about "he / his" thinker, not "I / my". The model answers in the voice of the grounds.

Prompts live in `docs/lab/J-5859_why_redesign_replay.py` (`SYS`, `TAIL`), patched in the replay process only. Both are first person ("I / my"), pass grounds whole, and add a short tail after the grounds (the last thing the model reads).

## 2. Candidate S "stem" (reason: remove the choice)
The JSON key is `"I"`, and its value is the words that come after "I" ("I found ..."). The code joins `"I " + value`. The opening word is fixed by structure, not asked for; the model can still write a bad sentence, but cannot open with a world statement or "The text". Cost for wiring: one line in `_stop_why` to build text from the key (live parse change, founder step). Risk: an "I" opening that is still a world claim ("I think nature runs on luck"); the gate counts that as I, so the pilot sample is read by eye for that.

## 3. Candidate R "scratch" (reason: give the non-I urge a place to go)
Keys in order: `grounds_say` (plain note of what the grounds I lean on say), then `why` (my sentence, first word "I"), cites, supports. Describing the text and stating the world are the two largest failures (132 of 170); the first field absorbs them, so the next field is the part about me. Cost: more output tokens, no parse change (the extra key is ignored). Risk: the model skips the order or opens `why` from the note anyway.

## 4. Results
F-6895 (verified, 2026-12-10): candidate R passes the gate on all 411 inputs, arm A 95.1%, arm C 98.1%, 0 errors. The gate is weak evidence of quality (most lines are "I see/think + a world or text claim"); the founder dropped S as 100% by construction. Data: docs/lab/J-5859_data/.

## 5. Live wiring (founder step, not done)
Only if a candidate passes the full 411 at 70% arm C (arm A also reported): a switch in `core/follow_line.py` choosing `_WHY_SYS` and, for S, the parse line, default off, plus a launcher line or "SHADOW, stays off, because X" in the close note.

## Current State — verified 2026-12-12

### What we have
- Replay script `docs/lab/J-5859_why_redesign_replay.py`; data in `docs/lab/J-5859_data/` (100-row pilots and 411-row replays for both candidates).
- F-6895: R (scratch) 95.1% arm A, 98.1% arm C against live 53.0% / 58.6% (F-6831). S (stem) was dropped by the founder.
- Live `_WHY_SYS` in `core/follow_line.py` is untouched.

### What we need
- A read of whether R's WHY sentences are better, not only first-person; the gate does not show that.
- A founder call on wiring.

### What we're doing next
- If wired: a default-off switch choosing the prompt, plus a launcher line or "SHADOW, stays off, because X" in the close note (section 5).
