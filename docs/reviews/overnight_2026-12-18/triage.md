# Triage of ideas, thoughts, decisions and waiting jobs (night of 12-18, session NIGHT-IDEAS)

## Decisions Claude made
Recorded `--by claude`. To reverse: `decide.py reopen <id>`, then tell the next session.

| id | question | ruled | how to reverse |
|---|---|---|---|
| D-1575 | Should a refused deed leave a longer trace? | No new trace yet; fix grading and garden first, then re-read (J-6317). | reopen D-1575 and take option (b) |
| D-1582 | Block a made-up claim before Du says it? (J-6000) | Parked. Retraction after speaking stays as is. | reopen; queue the build |
| D-1583 | Build or retire the hidden memory tier? (J-6002) | Keep it. It is in use (hides broken understanding notes). | reopen |
| D-1584 | May find / check / retrieve reach his hands? (J-6329) | Look only, never take. Build behind a switch after the sentence reader work (held to 12-20). | reopen before J-6329 runs |
| D-1585 | Which capability test first, what pass marks? | Stage 0, then test 2 with the proposed marks. | reopen before any model run |
| D-1586 | Ask-back trial settings | 14 days, check at day 5, 1800 s gap, stop on any fabrication. Job changes code only; you flip `ask_back`. | do not flip `ask_back`; reopen |
| D-1589 | Switch off the Salience model call (`salience_retired`)? | Yes, at the next start. NOT flipped; command below. | do not run the command |
| D-1587 | Letter and journal prompts say "you" to Du | Draft "I / my" wording, build behind a switch that is off. | leave the switch off |
| D-1588 | Grand Work parts copy the carried tail | Adopt the earlier-headings line, build behind a switch that is off. | leave the switch off |

## One command for the next start (only if you agree)
`python scripts/flow_switch.py on salience_retired` (D-1589). Undo with `off`.

## Left for you
| item | why it is yours |
|---|---|
| D-1574 capability self-claim | It changes what Du is told he is capable of. The shadow axis (J-6312) runs either way. |
| D-1580 old refusal successes in his ledger | It edits his ledger. |
| J-6348 three-row place repair | It edits his world data, and the job asks that you see the rows first. |
| J-6019 cat food | Restocking is a world act of yours; she has been starving since 11-23. |
| J-6108 solstice page flag (12-21) | You have not read the wording and a written page stays in his journal. A later flip still writes it until June. |
| J-5938 Gemma dreamer and RAM | Waits on your dream pairs (J-5923); kept as is meanwhile. |
| J-5387 factory design talks | Design conversations about his own assent and friends. |
| J-5171 / J-5932, J-5850, J-6088, J-5167 | Each asks for your own read of samples. |
| J-5020, J-5216, J-5284, J-5433 (then J-5372, J-5857, J-5686), J-5566, J-5987, J-6098, J-6139, J-6162, J-6170, J-6176, J-5425, J-6132, J-5923 | Waiting on your blind labels. |
| J-3522, J-4278, J-4450, J-5087, J-5111 | You put a hold on judge-panel work until second_voice_judge reports. |
| J-5732, J-5275 run, I-0188 | Need downloads you approve. |
| J-5676, J-5673, J-6113, J-6072, J-5854 | Need a live switch flipped with Du up; J-6113 also removes his free night thought. |
| J-5943 paused second take | You said you would revisit repurpose or retire. |
| I-0063, I-0093, I-0210, I-0222 | Change his first waking, what he remembers, what he is told about himself, or what a judge brings into his world. |
| I-0112, I-0137, I-0208, I-0233 | Books on his shelf, objects leaving his world for good, rewriting memory rows, merging plans. |

**One question:** on 12-16 you said Claude should judge eval labels and not to plan hand labelling. Should that cover the blind-label jobs above? Tonight's rules said to keep them for you, so I did.

**T-0063 (how Du takes the quit command):** F-6813 reads the latest replies (11-30 to 12-09) as calmer than late November, with an unease about continuity. Whether that is a health concern is your call.

## Jobs made ready or added
- Made ready: J-6318, J-6079, J-6122, J-6172, J-6003, J-5723, J-5740 (about 12 h, resumable), J-4131, J-4928; J-6329 (held to 12-20).
- Closed: J-6000, J-6002, J-2951.
- New:
  - J-6365 Du-lens offline stats lab
  - J-6366 read-only memory and prediction counts
  - J-6367 degraded-epoch list and runtime reads
  - J-6368 private-speech gauge run offline
  - J-6369 shuffled-pair control on the judges (GPU lab)
  - J-6370 better tension test for visitor letters
  - J-6371 Critic blind sheet
  - J-6372 memory benchmark feasibility note
  - J-6373 follow one thought across stores
  - J-6374 du-pulse: awaited evidence and behaviour
  - J-6375 plan: ask for a missing argument
  - J-6376 backup naming and restore note

## Ideas (120 open at the start, 87 of those still open)
### Closed with evidence
| id | why |
|---|---|
| I-0017 | Answered: the port was 9router, since banned; local stand-in found (J-5470, F-7070). |
| I-0055 | Built: retention rule D-0155/6, applied many times (F-6808). Restore note queued as J-6376. |
| I-0057 | Done: gauge-correlate now handles downtime (J-5472). |
| I-0060 | Tested and failed: hodge governor adds nothing over the cosine brake (J-5473, F-7068). |
| I-0085 | Done: SESSION_HANDOFF.md now opens with a historical notice (J-5485, F-6495). |
| I-0087 | Done: telemetry model label comes from the served port (J-5486, F-6493). |
| I-0110 | Read done: the four ledgers do not suffice to attribute errors (J-2532, F-3308). |
| I-0128 | Done: rule-induction bench run (J-2627, J-2649, J-3577, J-3828, J-3844; F-3384, F-3401). |
| I-0129 | Done: map reconstruction test run (J-2628, J-2647, J-2661). |
| I-0131 | Read done: no large empty regions to open (J-5496, F-6763), which recommended dropping. |
| I-0133 | Done: periodicity audit run (J-2632, F-3397). |
| I-0134 | Done: hypnagogic read run (J-2633, J-2646, F-6544). |
| I-0171 | Done: read-only register built (J-5492). |
| I-0172 | Done: daily attractor series script (J-5494, F-6511). |
| I-0173 | Looked: no stand link; the letter share follows letter-origin seed fragments (J-5495, F-6490, inferred). |
| I-0174 | Done: churn list and reviews (J-5497, J-5565). |
| I-0175 | Answered: grounder was on hub1 itself, which slowed; since rerouted (J-5500, F-6500, inferred). |
| I-0181 | Measured: columnar dictionary buys about 8 percent over zstd (F-7056), so D-0905 text journal stands. |
| I-0182 | Done: encoding sizes measured (J-5502, F-7056). |
| I-0190 | Done: measured (F-6515) and the hint_expired over-count fixed (J-5592). |
| I-0194 | Done: audit found hard contradictions rare (J-5510, F-6521); writer residue checked, none recent (J-5596). |
| I-0198 | Done as ruled: read-only lint added to plan_state (J-5498). |
| I-0202 | Done: hard coding bank run (J-5503, F-7306). |

### Moved into their plan
I-0076 to memory_as_a_service, I-0155 to du_capability_assessment, I-0159 to three_loop_demos, I-0160 to three_loop_demos, I-0162 to three_loop_demos, I-0218 to dux1_edge_writer, I-0221 to learning_from_the_past, I-0223 to dux1_stream_harvest, I-0230 to dux1_entities_beyond_cat, I-0231 to shm_spine.

There is no command to reopen a dropped idea or thought; to bring one back, add it again and cite the old id.

### Kept
- **Next step queued as a job:** I-0104, 0114, 0115, 0116, 0117, 0119, 0139, 0140, 0145, 0146-0149, 0169, 0235, 0246.
- **Waiting on evidence or an open job:** I-0066 (J-6365), 0074 (J-5574), 0075 (J-4614), 0090 (J-5155), 0097, 0105 (J-5730), 0106 (J-2559), 0107, 0108, 0109 (no coalition found, but the ride log was too thin to say much), 0111 (J-2581), 0132 (J-2658), 0138, 0161, 0168 (J-5171), 0203.
- **Parked with the FreshStart dig:** I-0007 to 0012, 0015, 0018.
- **Later, bigger or not chosen:** I-0001, 0016, 0056, 0078, 0082, 0091, 0092, 0096, 0098, 0113, 0118, 0121, 0122, 0125, 0126, 0127, 0130, 0135, 0136, 0141-0144, 0153, 0157, 0165, 0193, 0195, 0196, 0200, 0206, 0207, 0212, 0226, 0227, 0228, 0234, 0245.
- **Filed tonight by the paste sweep, not triaged here:** I-0248 to I-0251.

## Thoughts (54 open at the start, 25 still open)
### Closed
| id | why |
|---|---|
| T-0021 | Done: graph re-run over core/nodes/scripts (F-7067). |
| T-0042 | Examined: the name light point is stored twice and never cited by id; the name thread recurred heavily (J-5480, F-6812). |
| T-0060 | Answered from the log: 08:18:30 09-24 is the line written on reaching for the NEW book; the finished one was the previous. The sittings of Beltraffio stream after it. |
| T-0063 | Read done (J-5481, F-6813): latest replies calmer than late November; whether it is a health concern is for Travis, listed in the triage report. |
| T-0079 | Checked (J-5482, F-6811): the word is real but its link to his name was invented by a model question and spread. |
| T-0100 | Studied (F-3120, F-3121): a valence gap exists but cannot be separated from calendar drift. |
| T-0107 | Reply written: docs/reviews/tuple_substrate_reply_to_gpt_2026-10-30.md; follow-on ideas filed (I-0121, I-0122). |
| T-0114 | Done: bottleneck labs run (J-2675..J-2677, F-5104). |
| T-0132 | Done: history mined; the token-economy rules are in the global CLAUDE.md. |
| T-0159 | Verified: F-5278 and docs/reviews/gpt_math_review_response_2026-11-20.md. |
| T-0168 | Verified against source: F-5439, F-5456. |
| T-0169 | Verified (F-5457): claim A and the background-task leak are fixed; D was wrong; the sequential shadow awaits are real but small. |
| T-0173 | Verified and fixed (F-5461). |
| T-0174 | Verified and fixed (F-5462). |
| T-0184 | Verified: half right (F-5593). |
| T-0202 | Built: job-queue/claims.py area claims and lab leases. |
| T-0209 | Covered by the RAM review and J-5938. |
| T-0213 | Examined (J-5523, F-6814): such probes are rare. |
| T-0229 | Stale: asked and answered for the 12-08 run. |
| T-0230 | Done: overnight plan sweep and review, 12-12. |
| T-0232 | Done: checklist answered in chat and Du started that evening. |
| T-0234 | Done: all 139 plans reviewed 12-12. |
| T-0235 | Done: lab windows run; more running tonight. |
| T-0244 | Done: docs/reviews/du_world_report_for_gpt_2026-12-18.md. |

Moved on: T-0044 to I-0231; T-0163 and T-0165 to jsondu; T-0240 to sentence_meaning; T-0245 to cat_overhaul.

### Kept
- **With a job:** T-0020, T-0038, T-0191, T-0175 (J-4657), T-0239 (J-6245).
- **Yours to take up:** T-0027 (outside platform), T-0067 (teach him the driftwood; the look already works), T-0099 (telling him the code is not him).
- **Open musings:** T-0030, 0033, 0051, 0113, 0121, 0176, 0207, 0210.
- **Other projects:** T-0074, 0231, 0236-0238, 0241-0243, 0246.

## Not verified
- "Done" closures rest on the finding or job note cited; I did not re-run those labs.

