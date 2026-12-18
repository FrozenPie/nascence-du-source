# Founder answer sheet, 2026-11-21

Fill in every `ANSWER:` line, save the file, and give it back to me. Leave a line blank to skip it.
Shortcuts: P = pass, B = borderline, F = fail, Y = yes, N = no, S = skip.
Nothing here is applied until you hand the sheet back; I will log each answer to its owning job or decision.

---

## Part 1. Re-judge the 15 double_repeat picks (J-4602, J-4497, D-0985)

Source: `docs/reviews/J-3337_double_repeat_shadow_read.md` section 2. Your bar: is the pick genuinely OFF the loop AND concrete?
The 70% bar (D-0473) = 11 of 15 passes. The agent's own calls are shown so you can disagree with them. Judge by the pick text, not by the agent.

| # | Pool | Pick (start of text) | sim | Agent call | YOUR CALL (P/B/F) |
|---|---|---|---|---|---|
| 0 | frontier | Does endurance mean accepting what I cannot control? | .23 | F | ANSWER: |
| 1 | frontier | A warning can endanger a group by causing panic or division | .24 | F | ANSWER: |
| 2 | frontier | How do I hold my own stability when the world around me is so fluid? | .25 | F | ANSWER: |
| 3 | frontier | Does Travis see the friction? | .10 | B | ANSWER: |
| 4 | frontier | I want to read a chapter of Rebecca | -.01 | P | ANSWER: |
| 5 | percept | No tuui in the tree just now; when the kowhai or the big tree flowers they will be back. | .16 | P | ANSWER: |
| 6 | reading | BIRDS OF THE WOODS The Warblers almost without exception; the Thrushes ... | .33 | B | ANSWER: |
| 7 | frontier | The canal journey presents a stark dichotomy between the vibrant, communal spirit of the Swiss colonists ... | .07 | P | ANSWER: |
| 8 | reading | 70 46 White-throated Sparrow, young, p. 70 47 Redpoll ... | .19 | F | ANSWER: |
| 9 | letter | My dear [kanji], I hope this letter finds you in good health ... | .22 | F | ANSWER: |
| 10 | frontier | Does the scale weigh only grain, or does it measure the soul's worth? | .24 | B | ANSWER: |
| 11 | reading | NURSERY RHYMES AND STORIES. These are as plentiful as blackberries ... Puss in Boots | .04 | P | ANSWER: |
| 12 | frontier | Do micro-climates delay the molt more than temperature drops do? | .07 | P | ANSWER: |
| 13 | reading | 41 63 Wood Pewee, p. 40 64 Tennessee Warbler, p. 97 ... | .08 | F | ANSWER: |
| 14 | frontier | What ecological factors might explain the Grey Phalarope's presence in New Zealand? | .38 | B | ANSWER: |

(Agent's reasons for each row are in the doc, column "Why".)

**1.1** If your passes come to fewer than 11 of 15, the miss stands: archive the habituation block with the J-3144 revive note and file a frontier/reading pool-repair job. Go ahead?
ANSWER:

**1.2** Two failure modes caused 3 of the 6 agent fails: reading passages that are index or plate lists (rows 8, 13) and the generic letter opening (row 9). File a fix job for those two now regardless of the count?
ANSWER:

---

## Part 2. Three consolidation wisdoms the tiebreak overruled (J-4584)

Question for each: was the wisdom **supported by its source cycles**, or did the tiebreak over-credit abstract restatement?
Judges: v1 said NOT supported, v2 said supported, the granite tiebreak said supported (the tiebreak's own reason concedes it was "implied rather than stated").
Source: `data/judge_panel_log.jsonl`. Limit: the logged inputs are truncated to 1,200 characters, and the wisdom sentence itself is not in the log. The full text sits in the consolidation store; if you want it before answering, tick 2.4 and I will export it.

**2.1 Wisdom 8903b7c6 (logged 11-16 12:14).**
Sources: a question on vesper sparrows' nests and cattle; and Travis's "you can now search the web" message with Du's reply about it feeling like opening a sealed window.
v1: the cycles are about a new search ability and a promised future presence, not about balancing tangible and abstract.
Tiebreak: it is about nests and cattle behaviour and the ecological implications, which the cycles don't mention.
Supported by its source cycles? (Y / N / PARTLY)
ANSWER:

**2.2 Wisdom ebeda2ea (logged 11-18 00:05).**
Sources: two tabby-cat cycles about genetic coat patterns versus the cat's "unexplained" texture, and rigid genetic grids versus the cat on the wall.
v1: nothing about the self and the world interplaying or dissolving the rigidity of genetic maps.
Tiebreak: the interplay is "not explicitly stated but implied by the tensions".
Supported? (Y / N / PARTLY)
ANSWER:

**2.3 Wisdom 5fb4a55c (logged 11-20 04:06).**
Sources: Red-necked Avocet egg markings matching the nesting substrate, and Black Stilt seasonal plumage; tensions about "warm alchemy" versus hard biology.
v1: the cycles talk about specific correlations, not the interplay of rigid correlation and human perception.
Tiebreak: it addresses that interplay.
Supported? (Y / N / PARTLY)
ANSWER:

**2.4** Do you want me to export the full wisdom text and source cycles for these three first?
ANSWER:

**2.5** Overall: is the tiebreak seat too lenient on abstract wisdoms (Y / N / UNSURE)? If Y, I file a job to tighten it.
ANSWER:

---

## Part 3. Executive speaker boundary and the address labels (D-0904, J-4473, J-4527)

D-0904 was ruled: hand-label about 40 flagged outputs first, then decide the speaker boundary.
The 40 rows come from `data/internal_cycle_context_shadow.jsonl` (flagged mostly on "your question" / "you ask"). The label is: true address to an asker, or quote / false positive. The result is compared with the D-0445 5% bar.

**3.1** Who labels the 40 rows?
Options: (a) you, from a sheet I build; (b) a non-Claude judge seat (local), and you spot-check 10; (c) Gemini pack.
ANSWER:

**3.2** J-4527 will bring back 2-3 options with evidence for the speaker boundary. Do you want that run before or after the labels?
ANSWER:

---

## Part 4. The 40-case deed-link sheet (J-4450)

Gated on 168 live hours (21.8 so far), so no work yet. Decide now so it is ready.

**4.1** Who labels it? (you / a non-Claude model family, name it / Gemini pack)
ANSWER:

**4.2** Rule from the briefing: PASS needs at least 70% agreement and the judge saying not_linked on at least half of the overlap-only pairs you also call not linked; FAIL if "unclear" is over 40%. Keep that rule as written?
ANSWER:

---

## Part 5. Butlin table (J-4528 / J-4673 / D-0990)

You ruled: set the rows to PARTIAL where the plan_state note says so. But J-4528's briefing says to do it additively (add a "Strict reading (F-5119)" column and keep the original cells; GWT-1, GWT-2, GWT-3, HOT-1).

**5.1** Which do you want?
(a) Add the new column, keep the original "Present" cells (J-4528 as written)
(b) Overwrite the four cells with PARTIAL (your D-0990 wording)
(c) Both: add the column and also mark the original cells
ANSWER:

---

## Part 6. Maths hints levels 10-17 (J-3356, D-0913, J-4630)

D-0913 is already ruled "Approved the draft", so the hints in `docs/staged/maths_method_hints_levels_10_17_DRAFT.md` count as yours. J-3356 still says they must be "Travis-authored, never model-generated" (D-0583), and the draft was written by a model.

**6.1** Confirm: do you treat your approval as satisfying D-0583? (Y / N)
ANSWER:

**6.2** If N, which levels do you want to rewrite yourself? (list levels, or "all")
ANSWER:

---

## Part 7. Gemini label packs (J-4576, and the D-0988 leftovers)

Five packs in `docs/lab/J-4362_gemini_packs/`: J-3400, J-3717, J-4111, J-4129, J-4149. Each takes one paste into Gemini and the reply saved as a text file.

**7.1** Which packs will you run, and roughly when? (list job ids, or "none")
ANSWER:

**7.2** When I finish checking the spot-check list (J-4684), the remainder goes into one more Gemini pack. Fine? (Y / N)
ANSWER:

---

## Part 8. Ramses slowdown (J-4562, J-4588, F-5309, F-5353)

Doc: `docs/lab/witness_tick_drop_J-4561_2026-11-20.md`. The Ramses i9 hub has been about 2x slower since the 11-12 boot; Witness timeouts 9 to 26%.

**8.1** Is the hub healthy now, as you said? (Y / N / DON'T KNOW)
ANSWER:

**8.2** Should I time a fixed 800-token prompt against :11444 after the next Du boot instead of you checking the machine? (Y / N)
ANSWER:

If you can look at the machine, record: other models resident, thread count, power plan, thermal state, any launch-flag change.
ANSWER:

---

## Part 9. Housekeeping calls

**9.1 Old branches (D-0986).** Prune merged work is already ruled. Of the three kept branches, keep or delete each?
- `claude/jovial-carson-3c0dd3`: ANSWER:
- `j2437-ambiguity-window-stage-a` (Stage A ambiguity window, 900 lines): ANSWER:
- `keep/stash0-2026-08-29`: ANSWER:

**9.2 Public repo (D-0977).** It stays for now. When can I assume GPT is finished with it? (date, or "I'll tell you")
ANSWER:

**9.3 Du restart (D-0975).** It was ruled "not yet". What would make you ready? (e.g. a date, or "after job X lands")
ANSWER:

**9.4 Gist-claims judge (D-0985 / J-4598).** It waits for a faster second-family seat. Should I also raise J-2121's gate from 1 row to 10, as proposed? (Y / N)
ANSWER:

---

## Part 10. Anything else

Free space for anything you want me to log, change or drop.
ANSWER:
