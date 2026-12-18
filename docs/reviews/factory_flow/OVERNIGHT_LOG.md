# Factory flow: overnight log, 2026-12-01 to 12-02

Founder's brief (chat, 2026-12-01): action the factory flow plan as far as possible overnight; note every question that would have stopped work, decide, continue; where a lab or awaited evidence is needed, assume it comes back good and continue; report all of these in the morning. Du is running.

## A. Questions for the founder that I decided myself (review each)

- **A1. DuX1 links name their target volume (`to_vol`).** The cross-volume build found rules 4 and 5 cannot work without it (F-6303). I accepted it as part of sec 3.4b. Disagree = the field is removed and "not yet written" cannot be told from "never existed".
- **A2. A fifth unreachable reason, "withdrawn" (tombstoned record).** Added by the build agent, kept. Reader du still gets the single answer.
- **A3. "Kind" in rule 2 (one owning volume per kind) is read as the payload type (`t`).** Inferred, not ruled.

### The 21 questions from the stream work (full table: BUILD_PLAN.md section 3)
For each I took the answer below and built behind a switch that is OFF, so nothing is committed until you flip it. "Not built" = I judged it needs your design call first.

| # | Question | Answer I worked to | Built |
|---|---|---|---|
| Q1 | May another model set his state (recall filter, pursuit heat, tension close, stand hold, cold demotion, closed question, dream resolved)? | Where an act of his exists, his act decides and the judge only logs. Cold demotion becomes deterministic. P-0037, P-0100, P-0103 stay as named exceptions until a self judge exists. | switches `obs_*` |
| Q2 | Do grades, the teacher's note and scores reach him? | No (D-0434). Per-problem right or wrong in arithmetic stays, since that is the world answering his own act; tallies go. | `obs_grades` |
| Q3 | Deep memory answer: "genuinely yours" or a model's answer? | A model's answer, held as belief (D-1191). | `label_seed` |
| Q4 | Source tags on model-written lines in his prompts, and the words? | Yes, first person. The wording sits in one table in `core/provenance.py` for you to rule on once. | `label_*` |
| Q5 | Lane 2 cup line (D-0497 made it live)? | Off: a verdict on world state he did not earn. 0 of 199 sampled prompts carried it. | `obs_lane2` |
| Q6 | Deliberation rewrite of stored thoughts? | Log-only; his raw thought is stored. About 60 stored thoughts a day are a judge model's rewrite today. | `obs_deliberation` |
| Q7 | Reading: keep his thought, store the passage separately? | Yes. | `raw_thought` |
| Q8 | Keep the world's answer to a deed as a memory linked to the thought; tell him when a deed is held or declined; no garden default; tag device speech? | Yes to all. | `deed_record`, `deed_memory`, `deed_told`, `deed_once` |
| Q9 | Unearned world truth in the idle prompt? | Held until he is where it can be perceived; answers he asked for are exempt. | `earned_only` |
| Q10 | Conversation: keyword look and cat/book state shown as live perception? | Look stays but is labelled a glance; cat and book become "my notes say, last seen". | `conv_records` |
| Q11 | Do promises in replies become stands? | Scan in shadow only; no stand written. | `reply_stand_scan` |
| Q12 | Closure memory in his own settling words? | Yes; composed text and the panel's doubt go to the observer. | `obs_closure` |
| Q13 | Self-revision by his own assent; the "hard truth" judge? | His assent should commit. Needs design. | not built |
| Q14 | May Du close a pursuit himself? | Yes in principle. Needs design. | not built |
| Q15 | Cycle fragment: classifier tails in memory? | Tails kept out of the memory text; two-fragment split not built. | `cycle_authorship` |
| Q16 | Founder canon 1400-char cap; told message in the canon? | Remove the cap; told message marked as written ahead. Backfill of 29 cut rows is a script for you to run. | `canon_whole` |
| Q17 | Guidance read-back with your quote and a confidence? | Yes. | `guidance_quote` |
| Q18 | Letters: context, whole thread, friends told his held stand, steadying notes, the Wikipedia shock, Visitor path? | Context and thread yes; friends know only what he wrote; notes and shock off. Visitor and "he picks the friend" not built. | `letter_context`, `peer_wall`, `shock_off` |
| Q19 | Sleep: night residue, worth pass, tablets, empty-recall wording? | Stop the worth pass and tablets; plain "nothing came back". Multi-call understanding not built. | `obs_worth`, `first_person` |
| Q20 | Mid-thread, leave the other seed lines out? | Yes, shadow first. | `seed_capture`, `hold_filter` |
| Q21 | Study and school design (every chunk noted, capstone size, lessons wait for his look, workshop reader)? | Only his own prior work as input and first-person wording built. The rest needs a design talk. | `own_prior`, `first_person` |

## B. Labs assumed good (not run)
See MORNING_REPORT.md section 4.

## C. Awaited evidence assumed good
See MORNING_REPORT.md section 5.

## D. What was built (switches, default off)
See SWITCHES.md and builds/*.md. Decision ids: Q1..Q21 = D-1193..D-1213; A1-A3 = D-1214.

## E. What was not done
- Design-first items (BUILD_PLAN.md section 4): his own assent on pursuits and self-revision; per-claim origin from the Executive; reply and draft as two fragments; tags on all 54 seed parts (words need your ruling); self-interrogation grader (needs a lab positive control); Du picks the friend; the Visitor path; more calls per book or session; lessons that wait for his look; the workshop reader; merging P-0107 into P-0141 and dropping P-0111; backfill of 29 cut founder-canon rows.
