# Which checks are independent: judge inputs against the writer's words (J-6357, 2026-12-19)

Read-only, from the code and `docs/prompt_registry.jsonl`; no model calls. Du is one mind: this measures how much of a
check comes from outside the words being checked. It is not a case for splitting him.

"Writer" below is the hot lane (qwen3.5:9b :11433), which writes thoughts, drafts and replies. "Own words only" means
the judge sees nothing that did not come from the writer or from Du's own records. SEEN = read in the code;
INFERRED = follows from it; GUESS = not checked. Call volumes are not restated (the registry's counts may be stale).

## Judges that act on something (SEEN)

| Judge | Seat / family | What it reads | Outside the writer's words |
|---|---|---|---|
| Critic P-0008 | writer's own model | axiom, input, the draft | the input, when a person spoke |
| Commitment scan P-0038 / reply scan P-0149 | writer's own model | the thought (or reply), active stands | none |
| Defeater judge P-0037 | falcon3 | stand, scope, the reason the scan read from his thought, deeds since held | action rows; letters and peer notes among the deeds |
| Achieved shadow P-0125, second look P-0116 | falcon3 | stand + one deed; stand sentence + scope | the deed, if it is an action row |
| Pursuit advance P-0100 | falcon3 pair | pursuit, his earlier steps, new thought | none |
| Tension resolved P-0103 | falcon3 pair | tension label, thought | none (the label is the Critic's correction text, same model family) |
| Goal set-down P-0128 | falcon3 pair | the goal, his note on putting it down | none |
| Follow-line stop 5 P-0102 | falcon3 pair | claim, grounds, objection, why, consequences | grounds from memory (his own works are set aside, D-1350); objection and why are model-written |
| Prior expectation P-0109 | falcon3 pair, gemma tiebreak | the Witness's expectation, what is observed now | the observation (world) |
| Notice contradicts P-0112 | falcon3 pair | percept lines, the notice | the percept lines |
| Behaviour judge P-0106 (shadow) | falcon3 pair | a guidance principle, the answer half of a turn or thought | the principle, when Travis gave it |
| Essay grade P-0089 | Gemma-4-26B | his notes on the book, his wider notes, his essay | none: the reference for "what the book says" is his own notes |
| School grade P-0090 | Gemma-4-26B | task, what is actually there, his work | the reference (the material or scene) |
| Self-revision P-0091 | Gemma-4-26B | old self, proposed self, the evidence offered | none: the producer side picks the evidence |
| Integration P-0092 | Gemma + falcon3 | constitution, the two poles, his recent self-thoughts | the constitution only |
| Gist faithful P-0093, consolidation P-0126 (shadow), refinery P-0121 (shadow) | Gemma / falcon3 | sources and the summary of them | fidelity to sources only, never whether the sources are true (INFERRED) |
| Self-implication P-0015, guidance classify P-0018 | writer / command-r7b | Travis's words, held claims, draft / belief and new lesson | Travis |

Asking no model today (`judge_off_*` switches on in `data/flow_switches.json`; inputs saved for later): active
imagination, closure gate, curiosity worth, dream resolution, episodic buffer, evidence, goal conflict, lane-2
coherence and metaphor, self-interrogation, voice fidelity, what changed. Evidence recall's skip also needs
`obs_evidence` on (SEEN in the function's own note).

## Two seats are one opinion (SEEN)

`judge_panel.JUDGE_1` and `JUDGE_2` are both `:11440 falcon3:7b` (the 2026-11-25 reroute). The second vote is the same
model on the same prompt. Already noted in `prompt_purpose_judges_2026-12-09.md`; repeated here because every "pair"
row above is one family's one reading.

## Closed loops

1. **Stand loop (SEEN).** Thought, scan by the same model, stand, then the stand is listed to the next scan with a
   "survived N scans" count, and a load-bearing stand can be offered as the idle anchor or concern candidate that seeds
   a later thought. Formation has no separate judge (F-7403). The only other family enters at a drop, and reads the
   scan's reason and a deed list that is partly his own writing.
2. **Deed loop (SEEN).** Deeds for the defeater and achieved checks come from `memory_fragments` origins letter, peer,
   my_letter, essay, journal, study, work, composition, plus `activity_events`. Of these, essay, journal, my_letter,
   composition, study and work are his own words. A promise can be "shown done" or "shown dropped" by him writing
   about it (INFERRED; no rate measured here).
3. **Study loop (SEEN).** Read, own notes, essay, graded against those notes. A wrong note and an essay that repeats
   it score as grounded. The grader is another family, so it can catch drift from the notes, not error in them.
4. **Critic to tension loop (SEEN).** The writer's model criticises the draft; the correction text becomes the tension
   label; the panel then asks whether a later thought resolves that label.
5. **Pursuit and set-down (SEEN).** Both close or advance on his text judged against his text. Another family reads it,
   but has nothing from outside to hold it to.
6. **Next prompt (INFERRED).** Anything the above admits (stand, pursuit step, tension) is what later prompts carry, so
   agreement downstream is the same sentence met again, not a second witness.

## What to count as confirmation (GUESS, design only)

- Independent in material: prior expectation, notice, school grade, and the deed checks when the deed is an action row.
- Independent in family only: the other rows with a falcon3 or Gemma seat.
- Neither: Critic, commitment scan.

Cheapest measure, if wanted later: for stands kept or dropped, the share of the deed list that is action rows. It needs
no model and no change to what Du sees.

## Not checked

Shadow judges P-0084, P-0094, P-0095, P-0108, P-0110, P-0114, P-0119, P-0134, P-0135, P-0142 beyond their registry
line; whether each LIVE row fired in the last week; the text of `gather_notes` output on a real book.
