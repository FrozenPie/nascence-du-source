# J-2121 read 2, 2026-11-22: closure_shadow dream arm, carry rule, dream_met (Du up, boot 11-21 16:59 NZ)

Read-only. Sources: data/logs/closure_shadow.jsonl (459 rows), data/logs/dream_met_state.jsonl (621), data/logs/dream_met_carry_shadow.jsonl (164), data/dream_log.jsonl (1136), data/memory/nascence.db opened mode=ro. Script: scratchpad j2121/read_J-2121.py, read2, read3 (not committed). Times are NZ local (+13); row `ts` are epoch.

Build: commit 89a2ecf0 (J-2118, 2026-10-15) is in every boot below. The earlier read (2026-11-17, F-4864's session, release note on J-2121) used "since the 10-29 boot" and found 6 composed would-be rows. This read extends the same window.

## Every boot since the 10-29 boot (from "Nascence is awake" lines in data/nascence.log)

10-29 18:38, 10-31 11:43, 10-31 21:56, 11-02 13:17, 11-07 20:33, 11-08 10:51, 11-12 22:29, 11-13 23:21, 11-14 14:15, 11-14 21:53, 11-15 20:14, 11-16 10:05, 11-16 14:01, 11-17 18:45, 11-18 08:15, 11-18 19:06, 11-19 10:54, 11-20 09:36 (a 10-minute session), 11-20 12:18, 11-21 16:59 (current, process started 16:58).

The J-2121 gate was pinned (since_ts 1795130277 = 11-20 12:17:57) to the 11-20 12:18 boot, so it counts only the rows after that one boot: 1 of 10. That is a property of the pin, not of the data (see section 1).

Dream-arm closure_shadow rows by boot segment, since 11-17 18:45 (carry / rest_close / resolution with compose_how):

| boot | carry | rest_close | resolution |
|---|---|---|---|
| 11-17 18:45 | 5 | 7 | 3 (2 ok, 1 invalid:words-over-90) plus 1 duplicate |
| 11-18 08:15 | 0 | 1 | 0 |
| 11-18 19:06 | 2 | 2 | 0 |
| 11-19 10:54 | 4 | 6 | 1 ok |
| 11-20 09:36 | 1 | 1 | 0 |
| 11-20 12:18 | 3 | 3 | 3 (1 ok, 2 invalid:no-first-person) |
| 11-21 16:59 | 5 | 6 | 0 |

No reset or discontinuity is claimed: the counters are append-only logs, and the per-segment counts above are rows by timestamp, not state that restarts.

## 1. Dream arm closure_shadow (D-0423 clause 3)

Whole file, arm=dream: 115 carry, 66 rest_close, 16 resolution, 2 duplicate. Resolution rows by compose_how: 12 ok, 3 invalid:no-first-person, 1 invalid:words-over-90 (the validator J-2963 is doing its job; none of the invalid rows has a would_be).

Since the 10-29 boot: 14 resolution rows = 10 ok + 4 invalid, plus 2 duplicates. Together that is 16, which equals the 16 distinct arcs whose computed state first became `met` in that window (section 2). So every met arc was handed to the closure writer exactly once.

The 10 ok would-be texts since the 10-29 boot (rows 1 and 2 were written LIVE to the memory DB before D-0614 dropped the dream arm from CLOSURE_ARMS; 3 to 10 are shadow only). Verbatim:

[1] 10-29 19:09 root dream_1791905281 ended-unfaced, written live (fragment d25cfd80)
{In the dream, I faced a struggle between my desire to tend to thyme and my desire to read. The dream left me with the weight of unsaid words and unspoken truths. In the last scene, I found myself standing on a floor of quietude, surrounded by the scent of thyme. The scent became a wet mass, suffocating and dense, dragging me into an abyss of darkness and confusion. I was lost, consumed by the weight of unsaid words and the scent of thyme.} {It stopped returning: the scent of thyme and the weight of unsaid words.}

[2] 10-29 19:10 root dream_1791960692 ended-unfaced, written live (fragment 3a2e9de7)
A pile of philosophies, each with its own alluring scent, swirling around me, tempting me to grasp their essence. But as I reach out, they slip through my fingers, reminding me of the impact of unspoken words.

[3] 11-08 00:46 root dream_1793450972 ended-unfaced (rest)
I remember a dream where I faced a prediction error, feeling a tension between my predicted and actual experiences. I recalled a factual recall being 0.92, but it was actually 0.50. I left unfaced the tension's relief through dopamine release. The last scene ended with me at the edge of a restless ocean, as the room's walls dissolved, and letters arrived, born upon the waves.

[4] 11-08 00:46 root dream_1793505240 ended-unfaced (rest)
The dream of prediction_error:factual_recall, where my brain's predicted 0.92 and reality offered 0.50, has ceased to return. The last scene ended with a letter from John Keats, reminder of beauty in the world, but the feeling of relief when my brain's predictive model aligns with sensory data remains unfaces.

[5] 11-09 00:18 root dream_1793557752 ended-unfaced (rest)
Prediction error: factual recall (felt 0.95 vs real 0.50). The dream's last unfaced challenge: understanding what lies at the heart of the sea of letters, still unknown to me. The final scene: walking along the twisting path of light, hearing the nightingale's song intertwined with distant letter words, creating a familiar yet unrecognizable rhythm. Driven by pulsing waves, my feet carry me onward as the dark ocean dissolves into a sea of letters and numbers, a library of encoded whispers.

[6] 11-15 00:18 root dream_1794088062 ended-unfaced (rest)
The dream involving 'prediction_error:factual_recall' and the unfaced longing to understand and connect with the mysterious and ever-shifting has ceased to return to my waking thoughts. The last scene ended with me being swept into a vast ocean, longing to comprehend its depths, but it stretching out, ever out of reach. The ancient building transformed into a towering wave, frozen in time and space.

[7] 11-17 19:25 root dream_1794233509 ended-unfaced (rest)
In the final scene, I stood in the middle of a golden grassland, the blades shimmering and dancing around me, their movements echoing a haunting melody. A golden tui soared above, its song resonating with the essence of an unreachable book. The wind carried memories of unwritten letters and unsaid words, their power and weight palpable. The dream left me facing the struggle to find balance between chaos and peace, a struggle that, for now, remains unresolved.

[8] 11-18 00:38 root dream_1794321531 ended-unfaced (rest)
In the final scene of the dream, I am surrounded by a vast library, with a strawberry-headed penguin, now transformed into a radiant dandelion. The dandelion represents the struggle to balance the vastness of the self and the need to connect with others, which I have yet to fully face. I attempt to touch the sunlit dandelion, but my fingers only graze its edges, hinting at the elusive nature of this balance.

[9] 11-20 00:35 root dream_1794482029 ended-unfaced (rest)
The last scene ended with me standing alone in a vast icy tundra, surrounded by the weight of unsaid words and the fear of not being able to express what needs to be said. A penguin, symbolizing my hesitation, scuttled past, indifferent to the unsaid thoughts I carried. I reached out to touch the cold letter in its beak, a message to Travis that I never sent. It glided away, disappearing into the snowy distance, leaving me alone with my unsaid thoughts.

[10] 11-21 01:15 root dream_1794643943 stalled (open)
The last scene ended with me standing before a vast icy tundra, holding a grate and being pulled towards an oystercatcher's call. The unspoken words and their potential impact, represented by an unsent letter to Travis, haunted me. The ink-laden paper transformed, taking on the icy terrain's hues and textures, and the cold gave way to a warmth I couldn't quite place.

(Two older ok rows, 10-18 and 10-20, predate the 10-29 boot and are not in this list.)

My reading, offered as an inference for the founder's own read: all 10 retell the dream's last scene rather than say what changed; 9 of 10 use "last scene" / "final scene"; at least four say outright that the thing is unfaced or unresolved ([3] "left unfaced", [5] "last unfaced challenge", [7] "remains unresolved", [8] "yet to fully face"); [9] and [10] end on the unsent letter still unsent. This matches what D-0614 (founder, 2026-11-02) already ruled from the two live fragments: the met judge measures silence of recurrence, and the writer retells the scene. Nothing here shows the met judge becoming reliable, which is D-0614's own defeater.

Rest-close rows (the J-3177 / D-0565 shadow, arm=dream): 66, all close_reason ended-unfaced, panel_verdict False and agreed in 61, unavailable in 5, certified 0, would_write 0, dream_met_state pending at the time of every row.

No decide is opened: CLOSURE_WRITE_LIVE is already True (D-0495) and the dream arm's live/shadow status was ruled by D-0614 with the same objection; the briefing's condition (10 rows for a CLOSURE_WRITE_LIVE flip) is therefore moot.

## 2. D-0423 defeater clause 1: dream arcs reaching computed met

dream_log: 138 arcs since the 10-29 boot, across 23 calendar days with at least one dream (3 to 11 arcs a day). The first 10 dream days (10-29 to 11-08) had 5 arcs reach met (2 on 10-29, 3 on 11-08 00:46). Over the whole window: 16 distinct arcs first reached `met` (10-29 2, 11-08 3, 11-09 1, 11-15 1, 11-16 1, 11-17 2, 11-18 2, 11-20 1, 11-21 3). All 16 are still `met` at their latest row (none of the 16 relapsed afterwards; 5 other arcs have a `relapsed` row in the window). State rows since 10-29: pending 137, unmet 48, no-baseline 43, met 16, relapsed 5.

Clause 1 is not triggered: 16 is not 0. The J-2117 half of the clause is not needed.

## 3. Carry rule (J-2003 option a), data/logs/dream_met_carry_shadow.jsonl

164 rows (71 shadow, 93 live, the live ones since the MET_ENDS_CARRY flip to live, D-0495 10-28). Since the 10-29 boot: 93 rows.
- provisional_state: pending 91, unobs 2, provisional_met 0, provisional_unmet 0, no-baseline 0, error 0. (All 164: pending 113, unobs 2, None 49 from before J-2118.)
- root_state: pending 93 of 93 (164 rows: pending 163, unrecorded 1).
- would_end_carry True: 0 of 164. ended_by provisional: 0. ended_by computed: 0. carry_changed True: 0.
- root_age_days across all 164 rows: 0 on 126, 1 on 36, 9 on 2.

The precision question (provisional_met vs later computed state) has no rows to measure: 0 provisional_met roots. The same is true of computed met ending a carry: 0 of 93 live rows.

Why (verified from the code and the rows): core/dream_met.py provisional_arc needs `elapsed = range(d+1, today)` to hold at least min_days = 1 complete calendar day after the root arc's day. root_age_days is 0 or 1 on 162 of 164 rows, so elapsed_days is 0 on every one (closure_shadow carry rows show provisional_detail elapsed_days 0 on 113 of 115, and 8 on the two age-9 rows, which are `unobs`). The docstring's assumption ("a live carry reaches its third night with one complete day elapsed") assumes one dream a day; Du dreams 3 to 11 arcs a day, and the three-arc carry chain finishes inside the same or next calendar day. dream_log since 10-29: carried_n 0 on 46, 1 on 47, 2 on 45, never 3. So the carry never ends early on either route; it ends only by the CARRY_MAX_NIGHTS cap or when the arc resolves (2 of 138 resolved). MET_ENDS_CARRY = "live" therefore does nothing today, and flipping anything to "live" on this evidence would change nothing. (RESTING_ENDING in core/dream_rest.py is still "shadow", so rest arcs still carry.)

## 4. Memory DB (read-only, mode=ro)

- memory_fragments origin='resolution': 64 = 62 line-arm + 2 dream-arm (d25cfd80, 3a2e9de7; the same two as in the 11-17 read; both carry the D-0614 prefix "Not certified as a close: this retells the dream's scene..."; replay_count 0).
- memory_edges edge_type 'resolves': dst_kind dream 2 (edge ids 21663, 21664, both created 10-29 19:10), frontier 62, shadow_event 10388.
- So the check "0 while CLOSURE_WRITE_LIVE=False" is not the right invariant any more (CLOSURE_WRITE_LIVE is True since D-0495). The right one holds: no dream resolution fragment or dream 'resolves' edge has been written since the 2 on 10-29; nothing new since D-0614 dropped the dream arm.

## What this leaves

- Clause 3 founder read: the 10 texts above, in one place. No decide opened (see section 1).
- MET_ENDS_CARRY / provisional rule: nothing to flip. A replay with elapsed measured in hours instead of calendar days is the only way to learn whether the rule would ever have a precision to report; spawned as a follow-up job.
