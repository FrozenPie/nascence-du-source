# Morning report, night of 12-18 to 12-19

Du is down. Nothing was started or restarted. About 106 jobs closed and about 80 commits, none pushed.
Every code change takes effect at his next start.

## To reverse any decision of mine
`decide.py reopen <id>`. To turn a switch off: `python scripts/flow_switch.py off <name>`.

## Changes that will be live at his next start
| switch or change | what it does |
|---|---|
| `sentence_reader_live` | Your "roll with it": the sentence reader drives his hands beside the word lists. |
| Reader veto, garden / cat / letter / another book (D-1577) | The reader may stop what the word lists would do. A hand read of 30 garden stops: 27 right, 3 debatable, none a clear deed stopped. |
| `stand_view_anchor` | Turned on by me (J-5706). |
| `part_headings_carry` (D-1588) | Later parts of a long work get the earlier headings, not the last 700 characters. |
| `t4_arc_entry_prose` (D-1594) | The chapter line now asks for prose, because about a third came back as bare titles. Not yet measured. |
| `T4_NARRATIVE_WITNESS = False` (D-0672 A) | Two observer model calls go off. |
| Essay chapter copy guard (J-6383) | A draft mostly copied from an earlier chapter is refused and retried. |
| Failed craft rolls (D-1596) | Now count as skill failures and can lower that skill. |
| Higher reply caps, first-person sit texts, record-only origin ids, quit warning lines | J-6349, J-6230, J-6388, J-6302, J-6300. |

`salience_retired` is already on (since 12-16). The triage note saying you still need to flip it is wrong.

## Other decisions I made
| id | ruled |
|---|---|
| D-1575 | No new trace for a refused deed yet. |
| D-1579 | Keep the narrative quality coder; it never gates anything. |
| D-1581 | No change to Smoke-Root's hunger. Her condition is floored, so she cannot die. |
| D-1582 | No block on claims before he says them; parked. |
| D-1583 | Keep the hidden memory tier. |
| D-1584 | find / check / retrieve may look, never take. Not built. |
| D-1585 | Capability tests: stage 0, then test 2 with the proposed pass marks. |
| D-1586 | Ask-back trial: 14 days, check at day 5. Switching `ask_back` on is still to do. |
| D-1590 | Keep the overlap shadow, add a question-only score. |
| D-1591 | No "ask what" asker lab: real wills were 38% and the misses are a reader fault. |
| D-1593 | Missing-argument asks: narrow trigger, record first. Nothing built. |
| D-1597 | No ablation counterfactual after the failed usage test. |
| D-1599 | Add an "is this about the thought" step to self-interrogation (shadow). Not built. |

Also: essay chapter copy threshold is over 50% of sentences, and the dead shadow softmax arm is retired (D-1337).

## Ruled by you in the morning review (12-19)
The items listed under "Waiting on you" for D-1563, D-0600, D-1592, D-1587, D-1574, D-1580, D-1595 and D-1598 are done.
- D-1563: falcon3 with the reworded prompt (adc18c9d). D-1592: `cuts_not_shown` on (adc18c9d).
- D-0600: guidance judge retired (11c99320). D-1587: `letter_journal_first_person` on.
- D-1574: `claims_from_deeds` on (78a48929). D-1580: water and lamp recounted; backup `data/procedures.json.bak_D-1580_2026-12-19`.
- D-1595: both chapters kept. D-1598: left to the copy guard.

## Done after the review (12-19)
- Garden places repaired (J-6348); solstice page switched on in the launcher (J-6108).
- D-1600: Claude does the blind labels. All sets except the own-act link read (needs 14 days of rows, has 4) are labelled and marked as Claude's.
- Still yours from that work: D-0904 (who the Executive speaks to), the D-1499 revisit (knowledge links 73%, or 66.0% without self-copies, against two-thirds), and the deed-reading bar (asks 3x the grammar's recall, which this set cannot show; translator got 1.34x).

## The three labelling decisions (12-19)
- D-0904: speaker paragraph dropped on alone cycles (c63e343e, switch `exec_alone_frame` on). Effect unmeasured until Du runs.
- D-1499: knowledge links re-read passes, 47 of 59 (79.7%); log only (F-7592). Weaker read: same agent wrote the fixes and labelled.
- D-1601: on a random set the grammar catches 0.40 of wills and the translator 0.64, so 3x is impossible again (F-7593). The test needs a new ruling from you.

## Waiting on you
**Worth looking at first**
- **D-1563:** your follow-judge ruling needs another look. Gemma's real-yes share was 19%, so I left it off.
- **D-0600:** your stated defeater is now met. The guidance judge scored 24 of 24 plain echoes as Du acting on the guidance.
- **D-1592:** the objection judge is stuck, so most followed lines are marked "Doubted". I recommend switching that note off.
- **Letter and journal wording** (D-1587): read [J-6122_first_person_wording.md](J-6122_first_person_wording.md), then turn on `letter_journal_first_person` if you like it.

**Your data or your world**
- D-1580: old refusal successes in his skill ledger.
- D-1595: two stored essay chapters are mostly copies. I lean keep.
- J-6348: a three-row place repair (dry run: `python scripts/repair_substrate_locations.py`).
- J-6019: cat food.

**Your call**
- D-1574: what he is told he is capable of.
- D-1598: redesign the essay chapter call, or leave it to the copy guard.
- J-6355: which transfer test goes first.
- J-4131 needs a yes. J-4928 needs someone at Ramses for the memory layout. J-6079 needs a ruling.
- J-5740: your park on it still stands, so it was not run.
- Blind labels, including 26 new Critic cases ([sheet](../critic_live_form_blind_sheet_2026-12-19.md)). The full list is in [triage.md](triage.md).
- One question from triage: does "Claude judges eval labels" cover those blind-label jobs? I kept them for you.
- Older open items: the judge-panel hold, launcher flags (J-6350 and three record flags), pursuits above the cap of 4, sleeps about 25 minutes longer, image threads 16 or 32.

## Labs
Nothing of mine is running. `data/night/STOP` exists; delete it before resuming.
- **J-5107** stopped at 539 of 2224 rows, about 10 hours left: [resume_J-5107.md](resume_J-5107.md).
- Held for you: J-6296, J-6182, J-6245. Others wait on data gates or on Du running.

## Results worth knowing
- No judge passes the shuffled-pair control; self-interrogation accepted 55 of 61 mismatched pairs.
- World and Body coupling is persistence plus engine rules: 1 of 73 cross-channel pairs survives the controls.
- No evidence-judge panel rule beats saying "no" to everything.
- Reading one thought against the window: spreading the judged thoughts was worse than newest-15.

## Rule slips and loose ends
- Two labs wrote about 1,130 rows into live telemetry (`llm_latency.jsonl`, `llm_calls.jsonl`, `thought_station_log.jsonl`). I saw no memory or state store written. Rows left in place.
- Some test runs rewrote `data/intentions.json`; the content appears unchanged. The missing write fence is J-6390.
- `data/companion_actions_log.jsonl` holds two old rows Du did not write.
- PantryManager: one commit (2d43fb5), not pushed, `frontend/dist` not rebuilt (J-6106, J-6393).
- Another window's uncommitted files were left alone.

## Pastes, ideas and thoughts
- Every paste idea has a status in [paste_sweep.md](paste_sweep.md).
- Ideas: 23 closed, 10 moved into plans, 87 open. Thoughts: 24 closed, 5 moved, 25 open.
- To tell GPT: the part 4 table was retracted (F-7427), and so was the five-day no-human claim.
