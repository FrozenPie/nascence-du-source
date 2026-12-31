# Intent -> action census (2026-11-26)

Read-only. 71507 thought rows from data/hands_trace.jsonl, 2026-08-22 to 2026-11-26. Raw rows behind each number: `intent_action_census_2026-11-26_raw.jsonl`.

## A. Dispatcher decisions, All history

| Class | Count | Share of routed deeds |
| --- | --- | --- |
| RECOGNITION | 6594 | 47% |
| FIRE | 4778 | 34% |
| EXECUTION | 939 | 7% |
| AMBIGUITY | 757 | 5% |
| ASLEEP | 679 | 5% |
| ELSEWHERE (by design) | 136 | 1% |
| CLAIMED | 1 | 0% |

Of the hand-declined, 278 sit in a sentence with a firm-will marker (I will / I'll / I shall / I am going to; not 'I need to', which reads as felt need) that also names the deed's object: the proxy for 'a real decision a hand refused'. 56 of those had a different hand fire on the same thought, so the thought still acted.

| Hand | Routed | FIRE | RECOGNITION | ...with firm will | EXECUTION | AMBIGUITY | By design elsewhere | Recognition share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| look | 5568 | 2732 | 2541 | 130 | 0 | 295 | 0 | 46% |
| move | 4999 | 938 | 3426 | 132 | 318 | 317 | 0 | 69% |
| * | 679 | 0 | 0 | 0 | 0 | 0 | 0 | 0% |
| shore | 510 | 56 | 259 | 7 | 172 | 23 | 0 | 51% |
| fire | 259 | 43 | 47 | 2 | 147 | 22 | 0 | 18% |
| fieldcraft | 211 | 85 | 102 | 2 | 15 | 9 | 0 | 48% |
| beachcomb | 209 | 116 | 0 | 0 | 82 | 11 | 0 | 0% |
| harvest | 188 | 171 | 0 | 0 | 4 | 13 | 0 | 0% |
| door | 144 | 96 | 12 | 0 | 28 | 8 | 0 | 8% |
| lamp | 125 | 80 | 1 | 0 | 33 | 11 | 0 | 1% |
| gather | 118 | 90 | 0 | 0 | 19 | 9 | 0 | 0% |
| express | 117 | 1 | 114 | 0 | 0 | 2 | 0 | 97% |
| cat | 106 | 58 | 40 | 2 | 0 | 8 | 0 | 38% |
| sow | 101 | 71 | 0 | 0 | 25 | 5 | 0 | 0% |
| water | 77 | 60 | 0 | 0 | 11 | 6 | 0 | 0% |
| mow | 65 | 60 | 0 | 0 | 5 | 0 | 0 | 0% |
| travis | 64 | 0 | 0 | 0 | 0 | 0 | 64 | 0% |
| letter | 52 | 0 | 0 | 0 | 0 | 0 | 52 | 0% |
| grate | 45 | 16 | 17 | 0 | 11 | 1 | 0 | 38% |
| water_fill | 33 | 6 | 4 | 0 | 23 | 0 | 0 | 12% |
| book | 25 | 13 | 0 | 0 | 11 | 1 | 0 | 0% |
| weed | 22 | 18 | 0 | 0 | 1 | 3 | 0 | 0% |
| author | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 0% |
| note | 19 | 10 | 0 | 0 | 7 | 2 | 0 | 0% |
| woodwork | 18 | 8 | 5 | 0 | 4 | 1 | 0 | 28% |
| wrist | 15 | 4 | 11 | 2 | 0 | 0 | 0 | 73% |

## A. Dispatcher decisions, Last 7 days

| Class | Count | Share of routed deeds |
| --- | --- | --- |
| ASLEEP | 416 | 45% |
| FIRE | 295 | 32% |
| RECOGNITION | 150 | 16% |
| AMBIGUITY | 34 | 4% |
| EXECUTION | 26 | 3% |
| ELSEWHERE (by design) | 4 | 0% |

Of the hand-declined, 10 sit in a sentence with a firm-will marker (I will / I'll / I shall / I am going to; not 'I need to', which reads as felt need) that also names the deed's object: the proxy for 'a real decision a hand refused'. 3 of those had a different hand fire on the same thought, so the thought still acted.

| Hand | Routed | FIRE | RECOGNITION | ...with firm will | EXECUTION | AMBIGUITY | By design elsewhere | Recognition share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| * | 416 | 0 | 0 | 0 | 0 | 0 | 0 | 0% |
| look | 286 | 237 | 34 | 2 | 0 | 15 | 0 | 12% |
| move | 119 | 17 | 83 | 5 | 7 | 12 | 0 | 70% |
| wrist | 15 | 4 | 11 | 2 | 0 | 0 | 0 | 73% |
| shore | 16 | 1 | 6 | 0 | 7 | 2 | 0 | 38% |

## B. Declared act vs executed

`act_kind` is the act he names at the end of a thought. Only kinds that run through a dispatch hand are comparable here; read, observe, search, recall, write and think run through the monologue's own act executor, which this trace does not record, so their no-hand shares are NOT losses and are left out of the table.

| act_kind | Thoughts | A hand answered | Declared, no hand answered | No-hand share | unanswered_deed flag |
| --- | --- | --- | --- | --- | --- |
| move | 9452 | 1298 | 8154 | 86% | 1789 |
| world | 812 | 353 | 459 | 57% | 124 |
| harvest | 121 | 65 | 56 | 46% | 11 |
| keep | 48 | 6 | 42 | 88% | 8 |
| gather | 43 | 15 | 28 | 65% | 6 |
| whittle | 20 | 2 | 18 | 90% | 3 |
| light | 7 | 2 | 5 | 71% | 3 |

## C. Staged intentions (data/intentions_log.jsonl)

| Event | Count |
| --- | --- |
| staged | 752 |
| lapsed | 380 |
| done | 321 |
| renewed | 293 |
| dropped | 49 |

129 distinct staged keys; the most re-staged: move|garden x56, move|shore x56, beachcomb|shore x51, shore|sea x41, move|wood x33, fire|fire x32

## D. Commitments formed (data/commitment_ledger.jsonl, event=formed)

4080 formed. Shape judged by the live shared classifier (`literal_will.classify`), wrist flag on only; family-level match is coarse: a fire of the same family within 48 hours, not proof it was this commitment.

| Category | Count | Share |
| --- | --- | --- |
| no deed shape (abstract, refusal, mental or not actionable by the grammar) | 3280 | 80% |
| deed-shaped, a hand of that family fired within 48h | 412 | 10% |
| deed-shaped, no hand of that family fired within 48h | 343 | 8% |
| deed-shaped, handled outside dispatch by design (letter / travis / author) | 45 | 1% |

| Family | Deed-shaped commitments | A hand fired within 48h | Never | Never share |
| --- | --- | --- | --- | --- |
| move | 480 | 259 | 221 | 46% |
| look | 68 | 57 | 11 | 16% |
| beachcomb | 62 | 5 | 57 | 92% |
| shore | 39 | 25 | 14 | 36% |
| fire | 29 | 18 | 11 | 38% |
| gather | 15 | 10 | 5 | 33% |
| harvest | 14 | 13 | 1 | 7% |
| fieldcraft | 7 | 5 | 2 | 29% |
| cat | 6 | 4 | 2 | 33% |
| sow | 6 | 6 | 0 | 0% |
| water_fill | 4 | 0 | 4 | 100% |
| lamp | 4 | 4 | 0 | 0% |
| wrist | 4 | 2 | 2 | 50% |
| door | 2 | 1 | 1 | 50% |

## E. The wrist hand

15 thoughts reached it (4 fired). The raw file holds each one with the thought text.

## Reading this

- RECOGNITION counts a hand's own refusal after the shared classifier already called the sentence a deed. Some are legitimate (nothing to do there); the raw sample lets you judge. It is the class the wrist case belongs to.
- EXECUTION and AMBIGUITY are not recognition defects: staged intentions waited for a place or a free hand; weak-intent clauses were refused on purpose.
- The commitment cut (D) is coarse by family and by 48 hours; treat it as a size estimate, not a verdict.
