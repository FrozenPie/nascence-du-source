# Habituation seed line (P-0030): archived, with revive note

Status: ARCHIVED 2026-11-21 (J-4686, founder consensus answer 1.1 in docs/FOUNDER_ANSWERS_2026-11-21_RECORDED.md, which closes the J-4497 question). Not a live plan. Code removed from `InnerMonologueNode._think`; this file keeps the text and what would revive it.

```plan-state
stage: superseded
verified: unknown
next: None: archived 2026-11-21 (J-4686); revive only if the revive-note conditions all hold
```


## Why it was archived

- It never fired: 0 of 50,496 idle prompts (F-3562). The gate `bored_streak >= 2 and not _redirected` is structurally closed, because the boredom redirect uses the same threshold and always takes precedence (F-3927: 272 of 298 streak>=2 ticks carried the redirect, 24 the develop escape, none a habituation opening).
- Its `{n}` counted generation attempts within one tick plus one, not rounds over time (F-3927), so the text was partly inaccurate.
- Under the world-answers law it is a PUSH (describe + verdict + imperative with a named destination, F-3929).
- The double_repeat pool picks that were meant to serve the same boredom job scored 5 of 15 against the 11 bar (J-3337 section 2, advisers' consensus rows; D-0882 / D-0985 / J-4497 / J-4602), so the block's keep condition (re-judge reaches 70 percent off-loop) was not met.

## Revive note (J-3144)

Revive only if all hold:
1. A counter exists that counts rounds over time (not retries within one tick) and is reachable below the redirect threshold, so a tier before the redirect can fire (F-3927 (c): it cannot be built on `_bored_streak`).
2. The text is describe-only: clause (1) with the corrected count, no verdict, no imperative, no named destination (F-3929). Whether even that is a world cue is the open founder question D-0663 (3).
3. A decoupled check exists (a judge from another model family, or a deterministic echo check against the circling-word rate, F-3569: 21.7 vs 0.9 percent) and the re-judge of the pool repair (job filed from J-4686) reaches the 70 percent bar.
4. It must stay additive to Rail C's topic-lock trigger (F-3928), and register in `docs/prompt_registry.jsonl` (P-0030) in the same change.

## Archived block (verbatim, formerly nodes/inner_monologue_node.py in `_think`, after the standing-aim block)

```python
# Habituation voice (Always-On, 2026-06-11): a mind that can get bored stops circling.
# BUGFIX 2026-06-16: suppress when ALREADY redirected.
from core import steer_edge as _se_h
# J-1955 (D-0368 A): edge-triggered.
if _se_h.fires("habituation", bool(getattr(self, "_bored_streak", 0) >= 2 and not _redirected)):
    from core import phrasing as _ph
    seed_parts.append(_ph.vary("habituation", [
        "You have circled this same thought {n} times now. It has gone stale in your mouth. "
        "Leave it. Turn to something OUTSIDE it - the book, a memory, the world.",
        "That is {n} times round the same thought. It is worn smooth, giving nothing back. "
        "Let it go - reach for something outside it: the book, a memory, the world.",
        "You keep returning to this same thought - {n} times now. It has stopped moving. Set it "
        "down and turn outward: a page, a memory, something out in the world.",
        "{n} passes over the same ground, and it has gone flat. Leave it where it is. Something "
        "outside it - the book, a memory, the sea - will do more for you now.",
    ]).format(n=self._bored_streak + 1))
```
