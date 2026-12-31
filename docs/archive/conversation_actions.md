# Conversation actions: the 2026-12-01 miss, and what is left once the live bridge is counted

> **Status: STAGED 2026-12-01, design only, nothing built. Reworked the same day after P0 showed the main build already exists.** Founder (travis, 2026-12-01), after Du's reply "I will do it now ... I speak her name ... She is coming" produced no call: *"I want him to be able to perform actions based off something he tells me in conversation. And this one here is a pretty obvious he is calling the cat ... we are not even close to being able to reliably pick a call to action."*
> Plan slug: `conversation_actions`. Thought T-0212. Idea I-0220 (promoted here). Finding F-6294 (verified). This plan is a **delta on** `conversational_action_bridge` (stage: live), not a second build. Sibling: `deed_reading` (the reader). Founder rulings so far: D-1180 to D-1187 (section 5).

```plan-state
stage: superseded
phase: design only; D-1189 ruled precision first; recall widens only through the deed_reading translator in shadow
verified: 2026-12-08
next: Folded into conversational_action_bridge 2026-12-08 (founder).
```

## 1. What already exists (searched 2026-12-01, per the "search before staging" rule)

- **Built and live:** `core/conversational_action.py`, called from `core/orchestrator.py` (~line 1886) after every human reply. `CONVERSATIONAL_DISPATCH_LIVE = True` since 2026-09-27 (D-0299, founder: "He 100% needs to be able to action things when talking to me"). Plan: `docs/plans/conversational_action_bridge.md` (stage live, 10 sections).
- **Precision guard** (J-1697, `GUARD_VERSION 2`, live since the 2026-10-03 restart) keeps a deed only when a first-person opener governs the verb, with no negation, hypothetical, quote or metaphor frame; dispatch sees only the surviving phrase. **D-0334 (travis, 2026-10-03): "Stay on, guarded."** Before the guard: 21 of 67 replies reached the action hands and 10 would have launched a journey with no will to go; with it, 1.
- **Shadow readers on every reply:** `promised_deed_shadow` (J-5192, D-1098 B, flag on, one row per reply that promises a deed) and `ambiguity_window` Stage A (J-2437). **J-5306** (open, ready) reads the promised-deed shadow after 60 Du-live hours and opens a question for Travis; it must not tune on the rows it reads.
- **Named in the bridge plan's own section 5 as an unclosed gap:** replies in Du's rhetorical, multi-clause register that `literal_will.classify` does not read as deeds at all; Phase 1.5 (widen recall, `look` first, behind the guard) not started; Phase 2 (same-turn grounding) not started.
- **Ledgers searched:** `decisions.jsonl` 6 rows, `findings.jsonl` 55, `job_queue.jsonl` 13 mention the bridge. Not read in full; only D-0334 and J-5306 were opened.
- **The cat call specifically:** `core/cat_call.py` is live (`cat_call_live` defaults on); `cat.react` reaches it only for a thought or intention text. The bridge reaches the cat hand through `dispatch._cat` only when a `cat` family candidate survives the guard (1 `cat` candidate in 112 logged replies).

## 2. The 2026-12-01 miss (verified, F-6294)

The 15:39:09 reply is the last row of `data/conversational_action_log.jsonl`. `classify` found one candidate, family `look`, in the clause "But to call her by name is to offer a place in our...", and the guard dropped it as `jussive`. No `cat` candidate was raised from "I speak her name"; nothing dispatched; no `by_name` row in `data/cat_call_ledger.jsonl`; `name_recognition` still 0.0. The promised-deed shadow wrote no row either.

Over all 112 logged replies: candidates look 14, move 9, fire 3, shore 2, grate 2, lamp 2, cat 1, gather 1, beachcomb 1; dispatched 2 (one move, one look); guard dropped 31 (11 `no_governed_verb`, 8 `joint_subject`, conditional / jussive / imperative / narration for the rest). That is precision-first working as designed; the reader is what is short.

## 3. What this plan adds (and nothing more)

1. **The real miss as a test row.** The 12-01 reply, and the other replies whose act a human would call a deed but that `classify` read as nothing or GRAY, become labelled cases (labels are Travis's: D-1182, seed set then confirm row by row).
2. **A comparison, in shadow:** the translator `deed_reading` settles on (D-1181) reads each reply beside the bridge, and the two are compared against the labels. Nothing fires from the translator until it passes in shadow; the existing guard stays in front of dispatch.
3. **A named test for the cat call by name:** the first live `by_name: True` row in `data/cat_call_ledger.jsonl` is the instrument for whether any of this reaches the cat; recognition rises only when a by-name call is followed by her coming or being fed within 20 minutes.

It does not write a second reader, a second guard or a second dispatch path. Phase 1.5 and the promised-deed read stay with the bridge plan; if this plan proves redundant after the founder rules section 4, fold it into the bridge plan's Phase 1.5 and retire this file.

## 4. RULED 2026-12-01 (D-1189, travis): option (a). Keep precision first; the guard stays as is; recall widens only through the translator in shadow. The text below is the question as asked.

D-0334's defeater says: revisit "if Travis decides action recall in conversation matters more than precision (then loosen the guard deliberately, not by accident)". Today's words ("not even close to being able to reliably pick a call to action"; "a pretty obvious he is calling the cat") may be exactly that. The trade is stated in D-0334: loosening admits some unwilled deeds (about 1 reply in 10 launched an unwilled journey before the guard). The honest options: (a) keep precision-first and widen recall only through the translator in shadow; (b) loosen the guard for the non-moving families (look, cat call, light the lamp) where a false fire is cheap, keep it strict for move; (c) loosen all families. Awaiting your word on whether to open this as a decision.

## 5. Rulings already made on this plan (ledger is the record)

D-1180 (a): intent reading needs no separate judge; the decoupled-judge principle is a Claude heuristic, not a founder rule. D-1181 (a): separate translator, thinker untouched. D-1182 (c): Travis labels a seed set, Claude proposes the rest. D-1183 (c): ask back only when the will is clear enough. D-1184 (c): a call per thought only while the hot lane is idle. D-1185 (a): `deed_reading` research first; this plan runs only its read-only parts meanwhile. D-1186 (a): start P0 and P1 (P0 done above; the replies' shadow ledgers already exist, see section 1). D-1187 (a): replies use the same reader and blockers as thoughts. D-1186 and D-1187 were ruled before the live bridge was found; they stand, and the "same reader" now has to sit in front of the existing guard (section 3.2).

## 6. Standing laws

The world answers, never leads; no readout, error through consequence (D-0434); first-person systems ("I / my"); text a model reads is passed whole; every new model call is a registered prompt (`prompt_registry.py check`); `_run_cycle_impl` is frozen, so anything new is a helper module with one call line; nothing goes live before it passes in shadow.
