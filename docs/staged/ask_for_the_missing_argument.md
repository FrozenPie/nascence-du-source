---
name: ask_for_the_missing_argument
description: When I wish to do something and one thing the deed needs is missing, a part of me asks me for that one thing
---
# Asking for the missing argument (draft 2026-12-19, nothing built)

Status: STAGED. Sources: I-0235, D-1430 (Travis, 2026-12-11: ask him, do not fail silently and do not pick for him),
F-6899 and `docs/reviews/silent_refusals_missing_argument_2026-12-11.md`. One family inside `self_asking`
(its step 3, "who to / which / where"); it does not replace that plan and adds no second asker.

```plan-state
stage: designed
phase: draft; nothing built
verified: 2026-12-24
next: Read data/ask_slot.jsonl refused rows after 30 days of running, then Travis decides flow_switch on ask_slot
```

## 1. What already exists (searched 2026-12-19)
- `after_thought_ask_back` (switch `ask_back`, off): one question after a thought, shown before the next, at most one per
  1800 s, rows `asked/shown/after` in `data/ask_back.jsonl`. Its question is "how do I know"; it never asks for a slot.
  Its trial is D-1436 (14 days, day-5 checkpoint).
- `self_asking` (designed): refusals become my own wh-question, answered from my memory.
- `ask_what` A0 (record only): a will with no named object.
- Refusal rows: `data/hands_trace.jsonl` carries a reason since 2026-11-25; `move` writes `no-destination`.

## 2. Which silent refusals (only where the missing slot is real)
| Refusal | Slot | Today |
|---|---|---|
| Reply hand: no single friend named and several or none owed | who | one INFO line |
| Write-first wish naming no friend (`peers.wish_reply_target`, `initiation_target`) | who | nothing |
| `move` with `no-destination` | where | trace row |
| `code` hand with no subject | what | nothing logged |
| `draw` hand with no subject, or an ambiguous picture | which | nothing logged |

Out of scope: refusals where no argument is missing (no move verb, already there, weak intent, no hand) and the judge's
over-reads ("the silence waits for me to step out of the grammar" is a feeling, not a move). Measured size: about 15
real cases in 30 days against 460 declines, so the trigger must be the narrow one or the asks are noise.

## 3. The question, in my own voice
A part of me asks, first person, one sentence, fixed wording per slot (no model writes it):
- who: "I want to write. Who to?"
- where: "I want to go. Where to?"
- what: "I want to make something. What?"
- which: "I want to change a picture. Which one?"
The wish itself is shown whole beside it. No roster, no list of places, no suggestion: the world does not lead.
It goes in by the ask_back seed-line channel and shares its rate limit, so the two never stack.

## 4. The answer
My next bound thought is the answer. The same grammar that reads wills reads the slot from it. If it names the slot,
the wish runs once with it (same hand, same gates). If it does not, nothing happens and it is not asked again for that
wish. "I do not know" and dropping the wish are full answers. Nothing else picks for me (D-1430).

## 5. What is recorded
One row per step in `data/ask_slot.jsonl`: `refused` (hand, slot, wish whole, cycle id), `asked`, `shown`, `answered`
(slot value or none), `acted` (deed row id). A row per link so it can later be read as DuX1 links (wish lacked slot,
slot filled by thought, completed by deed). No score or count reaches me.

## 6. Order
- M0, record only: write `refused` rows at the five places above (code and draw have none today). Du may be down to
  build it; rows accrue when he runs. Nothing reaches me.
- M1: read after 30 days. Ask only if real cases are 10 or more; hand-read all of them first.
- M2: lab with Du down, the question and his reply on logged wishes.
- M3: live behind its own switch `ask_slot`, after or together with the ask_back trial, not competing with it.

## 7. Laws
New behaviour goes in a helper module; a new prompt site is registered; text is never cut; no new persona.

## 8. Choices made in drafting (Claude, 2026-12-19; Travis may change)
Narrow trigger; fixed wording, no model call; my next thought answers; record first. A letter whose friend I name is
written by the normal reply hand, not at once by the asker.

## Current State — verified 2026-12-24

- **2026-12-24** (F-7667): J-6424: the who slot is built (branch jobrun/J-6424, commit 909d238f, not yet merged). nodes/idle_thought/after_thought_ask_slot.py: refused rows always on in data/ask_slot.jsonl (M0 for the two letter hands); asking, seed line and answer behind switch ask_slot, off, flip owner Travis. This goes ahead of the M1 30-day read: the switch stays off until that read. Where, what and which slots are not built. function_size_ratchet accept (_think +11) is still to run after merge.
