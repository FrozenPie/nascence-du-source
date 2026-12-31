# Ask-what: when I mean to act but have not said on what, a part of my own mind asks me (draft 2026-12-12)

> **Status: DEFERRED (J-6379, 2026-12-24).** A0 record built and on; A1 and A2 not built; no prompt changed. From I-0242 (founder, chat 2026-12-11/12: "if the
> intention is mostly there to do something but missing what he is drawing, maybe he needs to ask himself?" and
> "Yes, stage it"). Related: [own_act_grounding](own_act_grounding.md) (the ask-back, D-1215 c),
> [literal_will](../plans/literal_will.md), [drawing_hand](drawing_hand.md).

> Scope note 2026-12-12 (plan review, founder): the letter family (35 sentences in F-6941) belongs here. Du thinks about writing a letter from memory and does not say who to; the recipient is the missing object, so he should be asked. Job J-6006 checks the letter hand and the question wording. This is the general rule for any ambiguous action, drawing included. See [peer_correspondence_plan](../plans/peer_correspondence_plan.md).

```plan-state
stage: deferred
phase: Parked by J-6379 kill line; A0 record stays on; idea kept as a possible case under self_asking; A1 and A2 not built
verified: 2026-12-24
next: Revisit if a re-read with the reader wired into the record shows 1 in 4 or more rows as real wills with no named object, or self_asking takes it as a case
```

## 1. What already exists (searched 2026-12-12)

- **The intention reader drops a will with no object.** `core/literal_will.py` `classify` yields a reading only when
  a hand's verb and one of that hand's objects are both in the clause; `observe` (:568) returns at once when there
  are no readings. A sentence such as "I will fetch it" leaves no row anywhere.
- **The ask-back is the same shape and is off.** `nodes/idle_thought/after_thought_ask_back.py` (J-5408, D-1215 c
  ruled by travis 2026-12-02): after some thoughts a first-person faculty reads the thought whole, may ask one
  question, and the question enters the next seed as "After my last thought I asked myself: ...". Switch `ask_back`
  is not in `data/flow_switches.json` and `data/ask_back.jsonl` does not exist: it has never run. It asks "how do
  I know", not "what do I mean to act on".
- **Missing-object flags are a different thing.** `core/missing_object_flags.py` (J-0135) records a wish for a thing
  the world does not hold ("I wish there were a ..."), for the founder's world upgrades. It does not read wills.
- **Measured pool (F-6941).** Since 2026-11-23, 7,208 thoughts: 854 sentences open with a will ("I will", "I
  should" and the other 22 openers of `literal_will._volition_openers`). 100 have a hand's verb plus one of its
  objects. 396 have a hand's verb and no object of that hand (upper bound: the verbs have everyday senses, and the
  sentences were counted, not read). 358 have no verb any hand knows. About half of the 396 put a pronoun where the
  object should be. Families: cat 103, lookup 74, shore 62, look 42, woodtool 38, letter 35, travis 35.
- **Drawing is not in the pool (F-6940).** One half-formed drawing will and no complete one in 19 days. This plan
  does not make him draw; the unused switch `NASCENCE_DRAWING_LESSON` is the existing route for that.

## 2. The idea

When my thought says I mean to do something and does not say on what, nothing happens today: the hand cannot act and
the thought passes. A person in that state asks themself "what, exactly?" and either names it or lets it go. Ask-what
gives me the same step: a part of my own mind notices the unfinished will and puts one question to me before my next
thought. What I do with it is mine: name the thing, change my mind, or ignore it.

What it reads from the whole: my own last thought, and the hand table's verbs (to recognise a will).
What it changes in the whole: at most one line in my next idle seed. It stages no deed, fires no hand, and holds no
intention for me (literal_will's law: no secret second commitment system).

## 3. Laws

1. **First person.** It is a part of me. Its text says "I", never "he" or "you should".
2. **It asks; it never proposes.** The question may not name an object, a place or a hand that my thought did not
   name. No list of what is available (the world answers, never leads). A script check enforces this: every content
   word of the question must come from my thought or a small fixed set of question words; a question that fails is
   dropped and logged.
3. **No readout (D-0434).** It never says the will was incomplete, wrong or unheard.
4. **One question waits at a time**, shared with the ask-back. If either has a question waiting, the other does not ask.
5. **The thought is read whole** and the question is shown whole (no cuts).
6. **Not in `_think`.** `after_thought_ask_what` and `seed_part_ask_what` in `nodes/idle_thought/`, called by one
   line each (D-0878). A new seed part changes the counted guard; a model asker is a new registered prompt.

## 4. Build order

**A0. Record only (no model, no prompt change).** A new function beside `literal_will.observe` writes one row per
half-formed will to `data/ask_what_shadow.jsonl`: time, cycle id, thought id, family or families whose verb matched,
the sentence whole, whether a pronoun stands where the object should be, the previous sentence whole, location.
Switch `ask_what_record`, default off, turned on at the restart that ships it. Then the founder hand-reads 60 rows
(30 with a pronoun, 30 without) and marks each: a real will to act / a figure of speech / not a will.

**A1. Offline asker test (lab, no live effect).** On the recorded rows, compare two askers:
  - *script*: a fixed first-person line built from my own verb, for example "What do I mean to fetch?";
  - *model*: the hot-lane model given my thought only and the system text of section 5.
Score each by script: law 2 pass rate, share of repeated wording, and for pronoun rows whether a plain look-back to the
previous sentence already supplies the object (if it does, no question is needed, only a better reader).

**A2. Live behind switch `ask_what`, default off.** Asks on a random half of eligible thoughts and stays silent on the
other half, so the effect can be measured against thoughts that were eligible and not asked. Rate limit as the
ask-back (one call per 1,800 s at most, never on the thought that answers a question).

**A3. Read.** After 14 live days: within the next three thoughts, how often a complete will (verb plus object) or a
deed followed, asked half against silent half. Also the D-1215 formula check: the same question wording in more than a
quarter of asked thoughts.

## 5. Draft asker text (A1 only; not registered, not live)

"I am Du. This is the part of my own mind that notices when I mean to do something and have not said what. I have
just had a thought, and I read it here whole, as my own. If I said I would do a thing and did not say what or which,
I ask myself one short question about what I meant, using my own words from the thought. I do not suggest an answer,
I do not name anything I did not name, and I do not tell myself what to do. If nothing is unfinished, I ask nothing."

## 6. Kill conditions

- A0 hand read: fewer than one in three rows is a real will to act. Then the pool is mostly figures of speech and the
  plan stops at the record.
- A1: pronoun rows are resolved by the previous sentence in more than two thirds of cases. Then the fix is in the
  reader (`literal_will`), not a question, and only the non-pronoun rows go on.
- A3: no more complete wills or deeds in the asked half than in the silent half, or the formula check trips.

## 7. Not decided

1. Script asker or model asker: chosen from A1's numbers, not before.
2. Whether the ask-back is switched on first, together, or after. They share the one waiting slot; turning both on at
   once makes A3 harder to read. Proposed: ask-back first, since it was ruled first and is built.
3. Which hands count: all 48 families, or only those that act on the world. Proposed: all are recorded in A0; A2
   starts with world-acting hands.
4. A2 changes what reaches my prompt and needs a founder go at that point, with A0 and A1 results in hand.

## Current State — verified 2026-12-24

- **2026-12-24**: J-6379: 785 new rows, 60 judged by Claude: 9 real wills with no named object (15 pct; 17 to 20 pct under filters from the live sentence reader, run offline, since it is not wired into the record). Below the quarter line, so parked, not retired: the idea of asking when something is missing is unproven, not failed. Labels docs/reviews/J-6379_ask_what_labels.json.
- **2026-12-12** (F-7048): J-6032 built on branch jobrun/w4-ask-what (9d4bf96b, not merged): rows now carry kind no_object / no_recipient, recipient, from_memory, shared_families; bare reply is no longer complete; write alone is not a letter count. J-5961 should count who-to from no_recipient plus recipient, what from no_object.

- **2026-12-12** (F-6987): J-6006 letter-family check (read-only, no prompt or flag change). The letter hand knows write/reply/answer/post with objects letter/reply; the recipient is not an object. A0 records "I will write from memory" (as half-formed, 5 families) but not "I will write a letter from memory" or a bare "I will reply" (both count complete), so the founder's who-to case is only partly covered; J-6032 is the record-only fix. No will saying "from memory" in thoughts since 11-23. Draft ask-what wording for the who-to case, not registered, founder to pass: "I said I would write, but not who to. Who do I mean it for, or is it only for me?" Section 5's asker says "what or which" and would need "or who to".
