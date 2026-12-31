# Evidence reads 2026-12-26, batch J

Read-only pass over 13 evidence-gated jobs. No code, plan, launcher, switch or `data/` file was edited; no model call was made.
Counts were re-run before recording (scripts in the session scratchpad: `J_scan*.py`, `J_log.py`, `J2_replay.py`, `J2_purs.py`,
`J2_tide.py`). Hand labels are Claude's. Clock for live hours: `job_gate.live_hours_between`.

| job | state | finding | decision | spawned |
|---|---|---|---|---|
| J-2559 | closed | F-7931 | | J-6652 |
| J-6241 | closed | F-7932 | D-1708 | |
| J-3754 | closed | F-7933 | | J-6653 |
| J-6324 | closed | F-7934 | (J-6614 holds the flip) | |
| J-5703 | closed | F-7935 | | |
| J-5832 | closed | F-7936 | D-1709 | |
| J-6262 | closed | F-7937 | D-1710 | |
| J-6243 | closed | F-7938 | D-1711 | |
| J-3367 | closed | F-7939 | | |
| J-3605 | closed | F-7940 | D-1712 | |
| J-4025 | open | F-7941 | D-1713 | |
| J-5991 | closed | F-7943 | | J-6654 |
| J-2793 | open | | | |

## J-2559 self-other delta: which types recur (peer_correspondence_plan)

Part A. `core.self_other_delta.replay` into the scratchpad: 373 rows (untyped 242, norm 97, role 29, value 4, memory 1); 372 of
373 peer Travis; 0 peer-reflection signals. Sample: all 29 role, all 4 value, 40 random norm (seed 2559), numbered #0 to #72 in
the scratchpad file `J2_sod_snips.txt`. Label question: is the cue marking a real norm / role / value divergence from something
Du said or holds.

- Norm (#33 to #72): strict yes (the cue itself carries a should or need-to) #35, #40, #46 = 3 of 40. Lenient yes (the whole
  message pushes a norm) adds #50, #55, #64, #66 = 7 of 40. Misses are "do not", "stop", "don't" in plain statements
  ("I do not know", "the river cannot choose to stop flowing").
- Role (#0 to #32 less the value rows): strict yes #3, #16, #17, #23, #24, #29, #31, #32 = 8 of 29. Lenient adds #4, #6, #15,
  #18, #26 = 13 of 29. #0 is a test row (cycle id "test"). Misses are "you are not" as reassurance or about an action, and
  "who you are" in passing.
- Value (#9, #21, #28, #30): 0 of 4.
- What recurs in the real rows is one theme from one peer: Travis telling Du what he is not (the house, the container, a
  draft, just an llm).

Part B. Live shadow since the 12-01 boot: 5 rows = 3 human turns in 196 live hours; capability 3, norm 1, role 1, value 0; all
peer_id Travis; rows 4 and 5 are [name]'s heard speech. No type recurs on a real divergence.

Wiring found: `core/orchestrator.py:2710` passes neither `peer_id` nor `is_guidance`, so heard speech is logged as Travis and
the guidance channel (346 of 365 replay signals) cannot fire live. Fix spawned as J-6652. Peer-reply starvation is J-6633.

## J-6241 arm E clash extraction (prompt_manager, D-1537)

152 rows with a `clash_tensions` key since 12-17: 147 internal, 5 human. Labels on the 5 human messages (UTC):

| row | message | states a clash | extraction |
|---|---|---|---|
| 12-21 02:52 | shutdown notice | no | 3 tensions, invented |
| 12-22 22:37 | shutdown, camera and microphone coming | no | 2, invented |
| 12-23 07:44 | the new screen, "not any less real, just different" | no (contrast, stated as no conflict) | 1, off the point |
| 12-24 19:23 | the voice feed, two realities | no (same) | 2; one names the two worlds (lenient pass) |
| 12-24 21:36 | [name]: four names | no | 3, invented |

Invented 5 of 5 strict, 3 of 5 lenient; limit one third. Clear-clash rows: 0. Empty list on internal rows 66 of 147, on human
rows 0 of 5. clash_err 0 of 5 (6 of 152 overall); clash_sec 1.7 to 3.0 s. D-1708 opened.

## J-3754 nature study copy rate (prompt_registry)

`scripts/nature_copy_rate.py --n 7`: mean word share 0.509, mean trigram share 0.054, 7 measured. Not the scene reworded.
Lessons per month: Aug 24, Sep 15, Oct 8, Nov 9, Dec 1. Cause of the fall is J-6653.

## J-6324 self-asking S1 (self_asking)

3 rows, one event: hand lamp, topic lamp_oil, known true, answer "how" from a lamp_fill deed 49 to 52 days old, nothing for
"where". Next lamp acts are the same refusal (12-21 01:07, 12-21 04:46, 12-24 03:39 NZ); "The lamp is dry" 59 times since 08-24.
The reader that would carry the answer to a later thought is built and off (J-6604); its flip is held for Travis as J-6614.

## J-5703 peer reply latch shadow (social_world_school)

7 rows in 631 live hours, none since 11-21, 6 distinct cycles. J-5325's scores: 2 of 7 strict, 5 of 7 lenient. 90% on 30 rows
is unreachable strict (5 misses, 3 allowed) and needs 22 of the next 23 lenient. 4 rows have target "" (no letter even live).
Latch stays shadow under the FQ-03 ruling. Starvation of replies is J-6633.

## J-5832 real-moon king tide (spatial_perception, D-1321)

Cutover 12-12 08:12 UTC. King hours since: 10, on 12-21 to 12-25; 4 with Du up (12-23, 12-24). king_tide_reclaim events since
cutover: 0 (the 6 on file are 08-17 to 10-10). Shore: 15 objects, 0 with density under 1.0; tideline band holds sea glass and a
shell, both 1.5. `core/world_objects.py:390`, `:403`. Not read: the first shore render after the start. D-1709 opened.

## J-6262 live-time drought shadow (transport_manager)

847 rows, 94 live hours. Real drought winner ticks 141, with a live baseline 0 (0 of 70 first half, 0 of 71 second), 134
distinct lines. Live-clock drought winner ticks 766, of which 706 have no wall-clock winner: cat:change 238,
cat:state:demanding_food@doorstep 37, sound:tui_song:garden 26, sound:letterbox_flag_clank:study 24. Share against D-0906's
dispatch band not computed. D-1710 opened.

## J-6243 web hand lookups (web_hand, D-1527)

`data/lookup_log.jsonl`: 3 rows ever, 0 since the 12-15 merge (94 live hours). `data/encyclopedia.json`: shown 44. No
"DISPATCH lookup" line after 11-30. D-1711 opened.

## J-3367 pursuits, D-0554 defeater (pursuits)

On a copy of `data/pursuits_active.json`: question 100, done_when 361, observation 4, legacy 854, active 5.
`pursuits_shadow.jsonl` since 11-04: born 492 (done_when 379, question 109, observation 4), returned 155.
`pursuit_close_shadow.fire_rate`: asked 10, would resolve 0.

Labels (seed 3367; sheet `J2_purs_sample.txt` in the scratchpad, #0 to #19 question, #20 to #39 done_when). Question: could
this be answered, or seen to be done, by reading, looking or acting.

- question, yes: #1, #3, #6, #7, #10, #11, #17, #18 = 8 of 20.
- done_when, yes: #21, #23, #24, #25, #26, #28, #29, #39 = 8 of 20.

16 of 40 real. Limb 1 not tripped, limb 2 not tripped, limb 3 untestable (0 resolved). No reopen.

## J-3605 Scholar non-answer filter (error_pathway, D-0538)

`data/nascence.log`: "[scholar] non-answer dropped" 0 lines; "[library] consulted (testimony, unverified)" 28 all-time, 1 since
the filter (11-16, a real answer), the one before on 08-10; 24 of 28 before 07-09. 1 firing in 49 days against 5 in 90.
D-1712 opened (D-0538 not reopened).

## J-4025 M1 pre-registered fit: window pre-check only (maths_of_mind_atlas)

Fit not run, no outcome data opened. `22436f67` (12-16 20:20 NZ, embedder reads whole texts; `core/memory/store.py:299`, `:315`,
no flag) and `e01a230f` (12-16 21:57 NZ, stored vectors re-embedded) are on master before the boot of 12-17 11:42 UTC. By
`docs/staged/maths_of_mind_atlas.md:365-371` the window ends at that boot: 2,065 events, floor 3,000. Not checked: earlier
triggers (12-11 model moves and NASCENCE_ASSOC_VERIFY, 12-23 senses builds). D-1713 opened; job left open.

## J-5991 maths way down (maths_method_hints_levels_18_up_DRAFT, D-1491)

Flag live since the 12-17 boot. 40 of 40 correct since 12-12, 0 rows with an event key in 2,225, last miss 09-06, streak 506.
Defeater not tripped, and not testable without a miss. Re-gated on the first 3 wrong answers as J-6654.

## J-2793 curator retirement: what remains (no plan)

No code edited. Gone already: INTEGRATION_ETHIC, shadow_curate (J-3740). Remaining: `core/curator.py` `_LOG` :27, comment :35,
`template_render` :88, `voice_preserved` :95, `shadow_voice` :111, `voice_contract_stats` :138, `stats()` :155;
`scripts/du_pulse.py` :606-616, :2161, :2329; `core/profile.py:318`; `scripts/brick1_voice_contract_invitro.py`;
`data/curator_log.jsonl`, `data/voice_contract_shadow.jsonl`. P-0020 RETIRED, P-0021 DEAD (retire), J-3322 done. D-0674
(travis) keeps the file untouched until 2027-01-01. Job left open.
