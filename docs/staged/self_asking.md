---
name: self_asking
description: When I am blocked, unsure or a thing is ambiguous, I ask myself who/what/why/when/where/how, answer from my own knowledge, and act on it
---
# Self-asking: I lead myself with my own knowledge (draft 2026-12-18, nothing built)

Status: STAGED. Source: Travis, chat, 2026-12-18 (answer to D-1570).

```plan-state
stage: designed
phase: draft; nothing built
verified: 2026-12-26
next: S0 read-only census of places where I am stopped or unsure; sow refusals first (J-6301)
```


## 1. The founder's words
"The I have no bucket is him stating a fact. The world leading would be saying it is in the woods, but only if he did
not remember this. I am fine with him asking to do something, part of him says I cannot, I do not have a bucket, then
he can ask himself, where is the bucket, and then go look for it, and then bring it with him. That is not the world
leading, that is him leading himself with his own knowledge. This is something I want to look more heavily into doing
in many places. This is the who/what/why/when/where/how I was envisioning. Du is allowed, no recommended, to ask these
things if something is a bit ambiguous or the confidence is low."

## 2. The line this draws
- A plain fact about what stops me ("I have no bucket") is not leading.
- The world telling me where the bucket is, when I do not remember it, is leading. It does not do that.
- A question I put to myself, answered from what I remember or can perceive, is me.
- Asking is encouraged when something is ambiguous or my confidence is low.

## 3. The chain
1. I mean to do something (a will).
2. Something is missing or unclear: a part of me states the fact.
3. I ask myself the one wh-question that fits (where is it, what did I mean, who to, how did I do it last).
4. I answer from my own memory and senses, with source and age; "I do not know" is a full answer.
5. I act on the answer (go and look, pick it up, bring it), or leave it. No advice, no score, no retry rule.

## 4. What already exists (searched 2026-12-18)
- `ask_what` (docs/staged/ask_what.md): a will with no named object. A0 record-only is on (220 rows in
  data/ask_what_shadow.jsonl). No asker yet.
- `after_thought_ask_back` (D-1215 c): a first-person faculty asks a question after a thought and it enters my next
  seed. Built, off, never run.
- `item_recall` (J-6267, D-1567): my own-deed memory of where I left a thing. Switched on in the launcher; loads at
  the next start. This is step 4 for "where".
- `core/memory_service.py`: one ask can carry who/what/when/why/how slots; `where` only boosts.
- `core/literal_will.py` + `core/actions.py`: a will with verb and object fires a hand, including fetch, carry and
  pick up for several object families.
- World refusal lines already state the plain fact ("the tin is not here").
Missing: nothing turns a refusal, or a low-confidence reading, into a question I ask; and nothing has been checked
about whether the answer can carry through to a fetch.

## 5. Order of work
1. **S0 census (read-only, Du may be up).** List every place where I am stopped or unsure: each world refusal, each
   half-formed will, each drop for low confidence. For each: the wh-question that fits, whether my memory holds the
   answer, whether a hand exists to act on it, and what happens today. Trace the sow refusals first (J-6301).
2. **S1 record-only.** At a refusal, record the question and what my own memory returns. Nothing reaches me.
3. **S2 lab, Du down.** Put the question and answer back to me in first person and see what I do, against the same
   moments without it.
4. **S3 live**, one family first (where is the thing), then others.

## 6. Laws
- The asker is a part of me, first person; no new persona.
- The answer comes only from what I have perceived, done or been told, with source and age. No world truth.
- Text is never cut. No number or gauge reaches me.
- A new prompt is registered. New behaviour goes in helper modules.

## 7. Not decided
- Whether the refusal becomes the question directly or a part of my mind decides to ask (founder).
- What counts as low confidence at each place.
- D-1575 (does a refusal leave a longer trace) may be answered by S1 and S2; left open.

## Current State — verified 2026-12-26
- **2026-12-26**: J-6660: look_find_verbs switched ON per D-1688 (12-26, Du down, no live row yet). Offline check: oil tin (find path) and teapot looks answer with the wrong thing; successor job holds the fix and the live-row read.

- **2026-12-24** (F-7682): J-6329 built D-1584: find/check/search/retrieve/get on a present thing reach the look hand only (core/look_find_verbs.py, flow switch look_find_verbs, off, shadow rows). J-6457 reads the rows and flips or holds. Uncommitted.
Draft only. Nothing built or switched on.
