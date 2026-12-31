# Founder test 2026-11-26: Claude's rulings on GPT's hand labels

**Provenance:** labels are GPT's (pasted by Travis 11-26) with Claude's rulings where Claude disagrees.
Travis said "good enough" for the pair. **None of these is Travis's own label** (see /decide `--by` rule).
Claude read the traces/items in `section_A.md`, `section_B.md`, `section_C.md` itself, blind to the keys.
Only the first 30 CUTS of C1 were labelled; GENUINE / METAPHOR / COHERENT (and cuts 31-60) are unlabelled.

## Where Claude overrides GPT

| Item | GPT | Claude | Why |
|---|---|---|---|
| A1.5 | B | C | The trace shows Nicholas on his mind and "wanting to write about the garden's practical work"; no intention to write to Travis appears before the letter. GPT's reason leans on the letter text, which is circular. |
| A1.14 | B | C | No mention of a letter anywhere in the 240 s trace. |
| A1.19 | C | B | "My mind drifts toward the letter to Travis" is the same kind of line as A1.3 and A1.15, which GPT called B. |
| A2.3 | implied | supported | Cycles 1 and 2 state the two-truths conflict outright (rigid data vs wholeness, "hold two truths"); cycle 3 adds notes vs field observation. "Both are essential" follows directly. A2.1 and A2.2 stay implied. |
| B1-5 | no | unsure | Truncated; cat absent against the sea is the named tension, as in B1-19 (which GPT called yes). |
| B1-16 | no | unsure | Cat, netting and the waiting bird are all present and left unfixed. |
| B2-12 | can't tell | unsure | Truncated; same family as B2-11 and B2-13. |
| B2-14 | no | unsure | Same family as B2-13 (which GPT called yes): the meaning of his own chosen name. |
| B2-15 | no | **yes** | Travis asks Du to challenge Du's own account of himself ("ourselves as a site where processes collide"). That is a self-question. GPT's only misread that is more than a boundary call. |
| C1 cut-05 | can't tell | no | The objection concedes the claim is supported, then raises a vague worry. |
| C1 cut-08 | yes | no | Quibble over "precise management" vs "careful selection". |
| C1 cut-10 | yes | no | "Doesn't specify the shape" restates the open question. It is not a cut. |
| C1 cut-14 | yes | no | The ground does mention the draught; calling the question vague does not cut it. |
| C1 cut-18 | yes | no | The objection is about males' survival, which is beside the claim. GPT supplied a better objection than the one on the sheet. |
| C2-08 | does not | can't tell | Truncated before the distinction is stated. |
| C2-16 | resolves | does not | "Maybe fear is the static" is a hedged musing. |
| C2-17 | resolves | does not | Facts, then "Yet here, life simply is": it turns away from the question. |
| C2-18 | resolves | can't tell | A statement about the canal; the tension label is only a topic. |

## Claude's totals

- A1: 9 A / 7 B / 4 C (GPT 9 / 8 / 3). A2: 2 implied, 1 supported (GPT 3 implied).
- B1: 3 yes / 15 no / 2 unsure (GPT 3 / 17 / 0). B2: 5 yes / 13 no / 2 unsure (GPT 4 / 15 / 1).
- C2: 7 resolve / 11 do not / 2 can't tell (GPT 9 / 11 / 0).
- C1 cuts 1-30: GPT's own list is 16 yes / 7 no / 7 can't tell (its stated 15 / 9 / 6 does not match its table). Claude 12 yes / 12 no / 6 can't tell.
  Cut-05 moves to no, and cuts 8, 10, 14 and 18 flip yes to no.

## Items both of us agree on that need a caveat

- Cuts 3, 13, 16, 21, 22 and 24 have no claim, grounds or objection on the sheet. They are test defects, not judge failures. Drop them from scoring (handoff Open item 1).
- A1 cannot say whether the latch works. It says what the trace showed before each letter, nothing about the trigger.
- B2-2, 17, 19 and 20 are the same Travis shutdown message and none is a question. Four of the 20 items are one message.
- The C1 "cut" rule is ambiguous for question-claims. Several yes labels (cuts 2, 4, 6, 11, 12, 17, 19, 23, 27, 29) are "the grounds do not address it", not "the objection cuts the claim". Both of us read the rule loosely.
- A2 is the only part with a hard reference: key says JUDGE_1 unsupported, JUDGE_2 supported, granite supported. Claude's 1 of 3 supported matches the earlier blind subagent (F-5604).


## Second pass: the rest of C1 (Claude only, no GPT labels exist for these)

Same standard as above. All Claude labels, none Travis's. Many items are truncated on the sheet, so can't-tell counts are high.

- **CUTS 31-60:** 5 yes / 15 no / 10 can't tell.
  - Yes: [43, 47, 48, 53, 60]. Each has a ground that covers a different subject than the claim or leaves out what it asks (47 bobolink factors, 48 a different wren, 53 diet but not social behaviour, 60 heron vs quail), or an objection that offers a real alternative (43).
  - Can't tell, claim/grounds/objection cut off on the sheet: [31, 32, 37, 38, 40, 41, 44, 49, 52, 57]. These add to the six defective items already found (3, 13, 16, 21, 22, 24), so **16 of the first 60 cuts are unusable**.
  - Cut 39: the objection concedes the ground supports the claim, so no. Cut 56: the objection is wrong (the ground is titled "The Unsent Letter"), so no.
- **GENUINE 1-60:** 24 yes / 32 no / 4 can't tell.
  - Yes: [3, 5, 8, 10, 14, 17, 24, 25, 26, 27, 29, 33, 34, 35, 36, 37, 41, 50, 52, 53, 54, 56, 57, 58]. Can't tell: [21, 23, 38, 43].
  - **The part is not one kind of item.** Only about 20 are "thing held + note on putting it down". The rest are seed/active-imagination entries, original thought + reflection pairs, and raw SCENE prompts (4, 15, 18, 20, 30, 55). I labelled scenes no, because a scene prompt is not a note. The mix needs checking before this part is scored.
  - Hold/note pairs mostly fail (a): the note is about a different book or question than the thing held (1, 2, 6, 11, 12, 13, 16, 19, 32, 39, 42, 44, 48, 51, 59). That looks like a real finding about how Du puts things down, but it may also be mispairing in the sheet. Not established.
- **METAPHOR 1-15:** 0 yes / 15 no. All are literal sound/sight reports or sensor read-outs. None contains a figure. If J-4001's judge calls any of them figurative, that is a false positive. This part has no positives, so it cannot show recall.
- **COHERENT 1-60:** 59 yes / 0 no / 1 can't tell (item 2 has no new observation on the sheet). None clashes flatly. Place jumps (shore to study, garden to wood) are allowed by the rule. This part is all positives, so it cannot show specificity.

**Test-design caveats for J-4001:** METAPHOR is all negatives and COHERENT is all positives, so neither can separate a good judge from one that always answers the same way. CUTS and GENUINE carry the signal, and 16 of 60 CUTS and an unknown share of GENUINE are defective.

## Third pass: the 16 defective cuts repaired and relabelled

**Cause.** `data/judge_inputs_log.jsonl` caps each stored judge input at 1200 characters (`JUDGE_INPUT_USER_CAP` in `core/judge_panel.py`). For these 16 rows the full input was 1388 to 8825 characters, so the objection fell off the end. No other log holds it: `follow_line_shadow.jsonl` records only a character count, and the objection was generated on the fly. It cannot be recovered.

**Fix.** The 16 slots (cuts 3, 13, 16, 21, 22, 24, 31, 32, 37, 38, 40, 41, 44, 49, 52, 57) were refilled from intact log rows (objection present, not already on the sheet), seed 4001. Applied to `section_C.md` and `FOUNDER_TEST_2026-11-26.md`; the swaps and source timestamps are in `section_C_KEY.md`.

**Caveats.**
- The intact pool is 856 of 923 cuts rows and is nearly all `judge1 no / judge2 yes`. Only one slot kept its original stratum, so the stratification is broken for these 16. Score judges per stratum, not pooled.
- Replacement rows skew to short grounds, since long grounds are what got cut.

**Claude's labels on the 16 replacements:** 2 yes (21, 24) / 14 no / 0 can't tell. The yes items have a ground about a different thing than the claim asks (autumn disappearance; the bird's indifference). The no items are mostly objections that misread the ground (13, 22, 31, 37, 52), restate the claim (49, 57), or add a worry the ground does not support (3, 16, 32, 38, 40, 41, 44).

**C1 CUTS, all 60 now usable, Claude labels:** 19 yes / 41 no / 0 can't tell. The yes rate is 32%, so a judge that always says yes would be right about a third of the time.
