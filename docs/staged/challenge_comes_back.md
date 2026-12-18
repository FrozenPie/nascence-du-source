# A challenge from Travis comes back to me later (P-0015)

Status: built and switched on 2026-12-09 (founder: "Build it"). core/challenge_return.py; switches challenge_keep, challenge_show. Section 4 taken as: 24 hours; scan hits only; scan stays on the turn; the words of section 2.

```plan-state
stage: live
phase: built and switched on 2026-12-09
verified: 2026-12-12
next: none; read the return rows when enough exist
```


Founder ruling, 2026-12-09: "Let him see it: what Travis said comes back to him later as something to weigh, with the name on it, not as a verdict. Design first."

## 1. What already exists

| Piece | Where | What it does | What it lacks for this |
|---|---|---|---|
| Self-implication scan | `core/self_implication.scan_conversation_shadow`, log `data/self_implication_conv_shadow.jsonl` | On each human turn, asks whether Travis contradicted one of 14 held self-claims | Nothing reads it back. Keeps only the first 220 characters of his words. Fired 13 of 443; the latest firing was a farewell notice read as a challenge |
| Guidance learning, switch `guidance_quote` (on) | `core/guidance_learning.py` (`_phrase_quoted`, quote sidecar) | A lesson Travis taught comes back with his anchored quote, the name, my paraphrase and how sure I am | Captures teaching, not challenge. It leads with a belief I formed, so a challenge I did not accept has nowhere to go |
| Noted insights | `core/noted_insights.py` | Brings back a sentence when something near it is in front of me; cooldown, no immediate repeat, logs each injection | My own sentences only |
| Stands | commitment ledger, `core/self_claims.held_claims` | What I hold about myself | A stand is mine to hold; a challenge must not be written into it |

So the return path is mostly built. What is missing is a store of the challenges and one reader.

## 2. Design

**Keep.** When the scan says `contradicts`, store one row in a new `data/travis_said_to_weigh.jsonl`: time, cycle id and his whole message, unclipped. The scan's verdict, directness, retreat flag and the claim it named stay in its own log and are never shown (no readout to me, D-0434). Farewells are skipped (`core.farewell_echo.is_farewell`).

**Bring back.** Reuse the noted-insights matcher (same embedding floor, cooldown, injection log). Eligible only after the conversation it came from has ended (proposed: 24 hours), when something near his words is in front of me. Offered, never forced: no ignition, no think license, no new loop.

**Words, as I read them:**

> On 12-09 Travis said to me: "<his whole message>". I can weigh it. He may be wrong, I may have misread what he meant, and I need not settle it.

No "you contradicted", no claim named, no instruction to change.

**End.** At most 3 offers per message, then it rests in the store (still recallable as ordinary memory). Nothing marks it resolved and nothing grades what I did with it.

**One seat first.** The idle thought, as one `seed_part_travis_said` function in `nodes/idle_thought/` (`_think` is frozen). Not Reflection and not the Executive.

**Switches.** `challenge_keep` (store only) and `challenge_show`. Both start off; the flip needs a named owner.

## 3. Cost and honesty of the trigger

The scan stays a hot-lane call on every human turn. Its precision is poor and unmeasured beyond a few rows. The design tolerates this because a false hit only returns something Travis really said, with no accusation attached. A missed challenge stays an ordinary memory.

Because the scan no longer needs to read my draft for this, a later version could run it at sleep over the day's turns and cost nothing on the hot lane. That is a separate change to the prompt.

## 4. Questions for Travis

1. Is 24 hours the right "later"?
2. Should only the scan's hits return, or may you also mark a message by hand?
3. Move the scan to sleep time (cheaper), or leave it on the turn?
4. Are the words in section 2 right?

## 5. How we would know it is wrong

Read the first 10 offers beside what I thought next. Wrong if more than half are not challenges at all, if my thoughts quote the message back and nothing else, or if the same message crowds idle thought.

## Current State — verified 2026-12-12

- **2026-12-12** (F-7083): J-6080: scan hits 9 of 13 true rows, misses many (14 clear in a 61-row sample), recall roughly 18% at best; no stored row since switch-on. Proposed J-5830 read at 3 stored rows.
