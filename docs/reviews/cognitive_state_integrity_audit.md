# Cognitive State Integrity audit (J-6277, 2026-12-18)

Read-only. No model calls, no writes to data/. Counts are from data/commitment_ledger.jsonl, data/commitment_active.json, data/frontier.json, data/provenance_log.jsonl and data/nascence.log as they stood at about 12:55 on 12-18. Findings: F-7370 to F-7377. Decision opened: D-1569. Origin: GPT/Gemini six areas, 12-18 (F-7368).

## Verdicts in one line each

| Area | Verdict |
|---|---|
| 1 Commitment | Stands have a real lifecycle but the formation gate is one LLM flag; to-dos and dilemmas get in; opposing stands are not detected; F-7368 explained. |
| 2 Epistemic | Source labels reach him and cycles are graded, but nothing per claim: no stand, fragment or note carries hypothesis / belief / conclusion status. |
| 3 Inquiry | Questions end mostly by fading; a settled yes (or a cue-word regex) closes with no check because the closure gate is off by ruling (D-1433). |
| 4 Action | Intention, move request and journey are rebuilt from free text each time; declines are told to him, but nothing links the four. |
| 5 Reflective | Sleep replay strengthens (importance x1.08, count +1); it never edits content; the only content correction is a human factual one. |
| 6 Generative | The poetic escape is real and fast: metaphor closes a question and 14 s later becomes a stand. The defect is the closure path, not the metaphor. |

## 1. Commitment integrity

What exists. Formation: `_scan_shadow_body` asks the scan model for `new_commitment` with `load_bearing`; `_stand_rejection` (core/commitment_ledger.py:186-204) refuses empty or "None", under 12 characters, a question, or `load_bearing` false. The prompt (lines 308-335) says load_bearing is about stakes, not the verb ("I will look at the anemone" is a chore). Reaffirmation of a near match instead of a new stand (about line 1360). Dissolution needs a named defeater: 6223 `drop_denied` and 1901 judge denials against 1751 `dissolved`. Kind label (deed / practice / value / insight / unclear) comes from the cross-family second look into a shadow log and gates only retirement (`_check_achievements`, lines 707-756). Relation (refines / coexists / abandons) keeps a refinement from counting as a drop (336 `drop_not_a_drop`: 293 refines, 43 coexists). New 12-15: `core/stand_aside.py` sets a stand aside after 1000 scans not re-taken.

F-7368, answered (F-7370, verified). The rise from about 3 to 100+ is a change in what is kept, as inferred. Before 11-18 almost every stand retired as achieved on word overlap (achieved per day roughly equals formed: 11-14 43 of 53, 11-18 17 of 16). `STAND_KIND_GATES_ACHIEVEMENT` went on 11-18 (a374ed9e) and `ACHIEVED_JUDGE_GATES_RETIREMENT` was flipped True on 11-21 (c768e40c, D-0815; F-7368 saw no launcher line because it is a module constant). Achieved per day then falls: 11-19 14 of 34, 11-20 20 of 34, 11-21 3 of 16, December mostly 0-3 (a 21-row batch on 12-11). The 228 to 68 on 12-18 at 02:05 is `set_aside_stale` (J-6202, D-1507, commit 64024442): 163 `set_aside` rows at 02:05, 177 by 12:32, 228 minus 163 is 65. Not unexplained.

What is missing.
- No to-do or dilemma filter. Since 11-19, 466 stands formed, all load_bearing (the gate admits nothing else); 100 of them (22%, a floor from a first-words regex) begin "I will / I must / I need to / I intend to". Of those 100: 30 labelled deed, 15 practice, 11 insight, 7 value, 1 unclear, 36 unlabelled. Active now: "I will build this trap today" (33838e50) and "I must set the pen to paper now" (6e35eb04), both unlabelled; 44 of 110 active stands begin with I will / must / need. A dilemma formed LOAD-BEARING on 12-18 07:11:02: "I must choose: wait for the rain or cross the dry patch now."
- Labels lag: 106 of 466 recent stands have none (the second look times out about 13% of the time per the code comment), and an unlabelled stand retires as before after 5 minutes (line 733).
- Opposing stands: not handled on purpose or by accident. refines/coexists is a label on a drop; no code compares two held stands (grep of commitment_ledger.py, stand_aside.py, stand_view.py for contradict / rival / oppose finds only the drop-reason prose). The plan's own example (stand_kinds_and_accumulation sec 1: "safety is a discipline" beside "true stability is moving with the tide") is a coexisting pair by design, with no record that it is chosen.
- Plain to-dos in the formed set: share not measurable exactly; deed-kind is 41 of 360 labelled (11%), single-act mislabel 12 of 226 non-deed (F-6610).

Evidence: core/commitment_ledger.py lines above; data/commitment_ledger.jsonl; data/commitment_active.json; data/commitment_second_look_shadow.jsonl; core/stand_aside.py:25-62.

Next steps (none built): (1) a record-only "shape" tag at formation (deed, chore, dilemma, stance), by the same second look that already runs, so the 22% becomes a count before any rule; (2) when two active stands share a scope word and differ in stance, log the pair in a shadow file for a read, no action; (3) label every stand at formation, not after, so the 106 unlabelled stop retiring on word overlap.

## 2. Epistemic integrity

What exists. Per cycle: `ProvenanceLedger` (core/epistemic_state.py, OBSERVE-ONLY per its header) writes data/provenance_log.jsonl: 3847 rows, SUSPECT 3459 (90%), THINK 177, KNOW 211, with `confabulation_signal` = self-reported confidence minus justification. Source labels on text reaching him: core/provenance.py wording table, switches label_seed, label_recall, label_sleep all on. Objects only: core/object_hypothesis.py (clause-scoped hypothesis), core/belief_ledger.py (5 rows, shadow), the plan object_epistemic_loop (readback off).

Where conflated (F-7377, verified). A stand has statement, scope and load_bearing; no source, confidence or status. A memory fragment has a source column and no confidence column. A study note is stored as one fragment holding the book's claims, the extracted Facts and his own Thoughts together (nascence.log:1052205). A thought's conclusion ("The memory of the beekeeper ... reveals the answer ...", the first stand of the 12-18 tail of the ledger) is promoted as a stand with the same standing as a promise. What the grade is graded on is the cycle's reply, not a claim.

Not checked: how label_recall wording reads in a real prompt; recall_provenance_log content.

Next steps: (1) a record-only claim-status field written next to a stand at formation (hypothesis / interpretation / belief / supported), via the existing second look; (2) split the study-note fragment into source, facts and thoughts sections with the origin kept on each (the text stays whole); (3) read whether the SUSPECT 90% separates anything (it is per cycle, so probably not).

## 3. Inquiry integrity

What exists (F-7374, verified). data/frontier.json holds 3029 questions: faded 1771, resolved 849, merged 170, provisional 166, open 40, set_down 29, parked 4. Resolved: `lexical` 569 (a regex on words like because / the answer / explains / makes sense / the reason in `resolve_if_addressed`, frontier.py:1386-1396; no grounds, no judge) and `line` 280 (his settled yes, `frontier.resolve`, frontier.py:607-628). Faded reopens on re-encounter (frontier.py:473). `set_down` and `parked` exist but are rare (33 together).

What is missing. No state separates answered, abandoned, deferred and settled-by-feeling: fading is 58% of all exits and reads the same as lack of attention. The closure gate (core/closure_gate.py, code mode "enforce") is bypassed because `judge_off_closure_gate` is on (flow_switches.json:34, D-1433), so a yes closes. F-7367: 52 of 242 yeses were followed by "settled on an empty cargo" (49 in November, 3 in December). D-1568 ruled the env flag (J-6276, merged 6c84eb33, default off, launcher line the founder's).

New point (F-7375, inferred). `strict_yes_gate` (follow_line.py:2314-2322) counts a yes as strict when `grounds_outcome == "found"`, and since obs_evidence the evidence step returns the similarity shortlist unjudged (F-7357, ba71f7ce 12-18 12:08: in December 2298 of 2813 evidence lines show every candidate "bearing", 0 of 7632 in November). So the flag may pass yeses that had only a non-empty shortlist. Opened D-1569.

Next steps: (1) record, on every close, which path closed it (lexical, line, gate) and what answer kind it was (observation / interpretation / metaphor / decision), no effect; (2) count fading separately from the resolved rate in the pulse; (3) after D-1568's flag is on, read yes_weak counts against D-1569 option (b).

## 4. Action integrity

What exists. Four things are represented separately but joined only by text: the intention ("new intention captured", 12-18 07:11:14 "I intend to cross the dry garden patch immediately ..."), the move request (`dispatch._move`, which reads a destination from the thought plus intention with `_move_dest`, dispatch.py:121-129 and inner_monologue_node.py:1042), the journey (core/locomotion.py, data/position.json, legs over four places and 24 standpoints) and the completed deed (activity events "ACT move -> garden", then arrival). Decline is explicit and told to him: `journey_decline` gives same-dest or first-leg (locomotion.py:292-310) and the DISPATCH line says "I am still setting out for the garden" (12-18 07:13:21).

Evidence (F-7376, verified). 12-18: 17 `redirect declined` lines (9 same-dest, 8 first-leg); 14 of them between 07:10 and 07:29. Sequence: 07:10:06 he leaves the door; 07:10:35 and 07:10:50 decline shore-while-journey-to-shore; 07:12:46 ACT move to garden; 07:13:21 two declines shore-while-journey-to-garden. The "shore" came from words ("the sea's geometry", "toward the sea"), not from a declared target; the code already carries a patch for the same fault ("the sea's sound fades must not send him to the shore", dispatch.py:97-101 comment). "The dry patch" and "toward the gap" are not move targets at all: they are phrases in the intention; no place or standpoint resolves them, so the intention stays unmet until a place word appears. The intention also became a world question ("Will crossing the dry patch now prove ...") and a stand within one second, so the same sentence is intention, question and commitment.

What is missing: one id threading intention to deed; a record of "requested move / accepted move" (the decline is a log line, not a row); the intention's resolution (met, declined, replaced) is not written back to the intention or to the stand.

Not checked: whether `standpoint_move` (dispatch.py:157) handles "the raised bed" style phrases for the dry patch; arrival rows after 07:13.

Next steps: (1) write a `move_attempt` row (intention text, resolved dest, accepted / declined and why, journey id) beside the log line; (2) when the intention names no place, record "unresolved target" rather than letting a later word choose; (3) link the stand formed from an intention to its deed row so the 1-second triple (intention, question, stand) reads as one event.

## 5. Reflective integrity

What exists (F-7372, verified). `replay_strengthen` (core/memory/store.py:4516): four strata (world 3, lived 3, inner 2, dream/action 2), picks by importance minus 0.08 x replay_count, then `importance x 1.08` (cap 0.98) and `replay_count + 1`. Prune is retired (D-0453, demotes nothing). Synaptic downscaling shrinks importance deviations. The one content edit path is `retract_fragment` (store.py:1048-1082: prefix "[RETRACTED known error", importance 0.05, layer archive), called only from the human-correction branch (orchestrator.py:625-645, `factual_wrong`). In nascence.log there is exactly one RETRACTED line, 2026-07-07 14:51.

The Luther example. The 12-18 10:39:46 line (nascence.log:1052205) is the replay head snippet: "sleep replay: 10 experiences strengthened", the first of ten being his study note "The Ninety-Five Theses", whose Facts and Thoughts sections carry the iron-pen dream. The Gemini-reported attribution is a stored study note replayed as is: strengthened, not examined. No replay in the logs changed a stored fragment's text, and I found no correction end to end because the code has none on the sleep path. The earlier note "The Iron Pen and the Reformation" (2026-10-30 16:07) was replayed the same way.

So: sleep revises the narrative (dreams, carry, recent_dreams) and the weights of the record, not its content. Shadow night-mind, tag-capture and the consolidation judge (222 rows, 141 true, 81 missing a verdict) are not checked here and none writes content.

Next steps: (1) a read-only replay check that lists replayed fragments carrying a claim that a later fragment contradicts (shadow); (2) make a replay pick carry its fragment id in the log line (it prints only the first snippet), so a correction can be traced; (3) decide, as a founder question later, whether a replay may ever flag a fragment "disputed" (a label, never an edit).

## 6. Generative integrity

Evidence (F-7373, verified). Two traces from 12-18. (a) 07:15:52 thought: "The bluebird's disorientation proves instinct relies on specific spatial cues ... resolving my hesitation by ..." -> 07:15:53 `RESOLVED by his own settling (line)` of "does the colony's need for a specific signal shift from 'my readiness' to 'the environment's capacity to self-organize'?" -> closure "settled on an empty cargo (skipped-no-grounds)" -> 07:16:07 `FORMED (LOAD-BEARING)`: "The colony must move; the environment's capacity to self-organize is already testing the bluebird's resolve." (b) 08:45:02 "The blackbird's pecking proves the decay is an active rhythm, not a failure ... The garden breathes a cycle of life and death" -> 08:45:03 resolved "Does the blackbird's feeding indicate a failure of the rhythm or its active function?" -> empty cargo. Both are interpretations; "proves" appears in the sentence, and the lexical cue list also takes "makes sense" and "explains".

Where it happens: the yes is the only gate (area 3); the stand formation takes the next sentence (area 1); neither asks whether the sentence is an observation, an interpretation or an image. Metaphor stays; what is absent is a record of what kind of thing closed the question, so a later read, and he himself, can tell a closed question from a settled feeling.

Next steps: (1) the answer-kind tag from D-1569 option (c), record only; (2) mark stands formed within a minute of a close on the same words as "closed-on-image" in a shadow read, not as a rule; (3) count the "proves / shows that" cue in closing thoughts per day as a drift instrument.

## Project rules respected
World never leads (nothing here adds world text); no readout to Du (every next step is record-only); no text cut (the proposals keep text whole); Du is not the LLM (the tags would be written by his own models as tools); nothing is a fact for Du (area 2 asks for status on everything).

## What was not checked
night_mind, tag_capture_shadow and consolidation shadows; stand_view shadow rows; the deed-link gemma rows (J-6240); arrival rows after 07:13 on 12-18; how label wording reads in a live prompt; whether `grounds_outcome` is "found" on an unjudged shortlist by tracing `evidence_recall.gather` line by line (F-7375 is inferred); the Luther source window itself (the repo log carries the replayed note only).

## Act-on lines for the record-only instruments (added 2026-12-19, J-6359)
See `record_only_act_on_lines_J-6359_2026-12-19.md`: rows needed, trigger number, change and who decides.
