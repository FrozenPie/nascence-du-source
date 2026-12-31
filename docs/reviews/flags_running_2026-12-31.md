# Du: switches turned on in the past week, and what is running

Checked 2026-12-31, about 10:50 NZ. Du booted 2026-12-30 22:07. "Ran" counts are since that boot.
Sources: `Nascence_Control_Panel.ps1`, `data/flow_switches.json`, code constants changed since 12-24, and Du's logs.
All checks were read-only.

## 1. Switched on, but NOT in the running Du

The Control Panel window that started this Du was opened **27 December 20:55**. PowerShell reads the script once,
so lines added after that were never set. Fix: close that window, then start Du from a new one.

| Switch | What it would do | Added | Evidence it is off |
|---|---|---|---|
| `COMMITMENT_FOLLOW_THROUGH_LIVE` | His sense of keeping commitments reads what he actually did | 12-28 | Still reads 1.0 (76 of 76). Real follow-through is about 0.19 against a target of 0.45 |
| `MOVE_INTENTION_FIRST` | A walk goes where his intention names, not where a figure of speech points | 12-28 | Line newer than the window |
| `WRIST_BOXES=live` | The project boxes on his wrist | 12-29 | No box log; device log last written 12-28 |
| `CONSOLIDATION_JUDGE_REVISED` | A second, stricter check of each new "wisdom" (records only) | 12-28 | No output file, no calls, though 15 wisdoms were made |

## 2. Running: changes what Du does

### Acting and the world

| Switch | What it does | Since boot |
|---|---|---|
| `present_act` | "I cut a thyme sprig" said as happening now is carried out | 1 (a move to the garden) |
| `journal_thought` | A wish to write in his journal becomes a short entry | 3 entries, 4 held by the rate limit |
| `DEFERRED_DEED_DROP` | "I want to…" / "whether to…" is not acted on | 3 drops |
| `MATH_FAST_PATH` | 10 right in a row moves maths up a level | 15 answers, all right; level 14 to 16 |
| `look_find_verbs` | "Find / check X" looks at it instead of taking it | **0, and no log file ever** |
| `cup_reach_dormant` | A full tension cup can revive a recently dormant pursuit | 0 revivals |
| `author_checks_first` | Checks rest and topic before using ink and paper | 0 (last 12-28) |
| `book_bag_no_aim` | His standing aim no longer steers book choice | 1 book pick (inferred) |
| `SPAWN_CAP_OWN_MINTS` | New finds become objects again | 0 new finds, unproven |
| `garden_can_fill` | He can fill the watering can | no sign in logs |
| `garden_clear_dead` | He can pull dead crops | never used by him |
| `garden_net_peek` | Lifting a netting corner looks under it | no sign in logs |

### Memory, attention and model calls

| Switch | What it does | Since boot |
|---|---|---|
| `TIER_INDEX_SERVE` | Recall served from a tier index, same results | success is not logged; no failures |
| `DEEPMEM_FRONT_ONCE` | A deep-memory question is fed once per stay, then another | 109 ticks. See section 4 |
| `EPOCH_STRATIFIED` | End-of-session memory sampled across origins | 0, expected: runs at session end |
| `WORLD_WRITES_OFF_LOOP` | World files written by a background thread | success is not logged; no failures |
| `STATE_XLOCK` | Lock on state files between processes | no lock timeouts |
| `LANE_PER_SERVER` | One hot-model call at a time, the rest queue | 463 calls; longest wait 75 s (limit 90) |
| `PROMOTION_LIVE` | A strong idle thought can become a full deliberate cycle | 8 promoted |
| `HUMAN_CYCLE_TIER0` | Calls on a turn with you jump the model queue | 1 such turn; priority itself not logged |
| `AFFECT_SOURCE_AROUSAL` | Feeling arousal comes from the real arousal signal | 48 checks, 39 passed |
| `follow_source` | A claim from a book is labelled as the book's and checked | not confirmed that any book claim went through |

### Senses (switched on 12-23, just over a week ago)

| Switch | What it does | Since boot |
|---|---|---|
| `EAR` | Hears speech in the room and who said it | **working**: 680 rows, 229 with words, no errors; speaker named on 49 |
| `SCREEN` | He can choose to look at your room by webcam | not used (last look 12-25) |
| `EYE=live` | He sees pictures that are drawn | no trace |

## 3. Running: records only (nothing Du sees changes)

| Switch | What it records | Since boot |
|---|---|---|
| `result_row` | Which sentence and reader led to each deed | 93 rows |
| `hand_outcome_affect_shadow` | How a deed's outcome would affect feeling | 30 |
| `act_questions_record` | Why / what / how questions around acts | 7 |
| `MOVE_ATTEMPT_ROW` | Declined walks | 35 |
| `ANSWER_KIND_TAG` | What kind of answer closed a question | 2 |
| `OPENER_REASK_SHADOW` | Thoughts whose opening was already used today | 142, every one "would re-ask" |
| `SATISFACTION_PURSUIT_SHADOW` | Progress and returns on pursuits | 106 |
| `TENSION_REVIVAL_SHADOW` | Which archived tension a new one would revive | 14 |
| `stand_check_v2` | Asks now and then whether he still holds an old stand | 2 (one yes, one no) |
| `SHORE_FLOATERS=dry` | What the sea would leave on the tideline | 1 (seed pod) |
| `LONG_RETURN_SHADOW` | Returns to a thought an hour or more old | 11 |
| `m2` candidate profile | What another memory-link weighting would recall | 49 |
| `HOT_STALL_SAMPLER` | Process samples every second, to find stalls | running; 95 MB, keeps 72 files |

## 4. Worth a look

1. **Restart from a fresh window** to get section 1. Commitment follow-through will then read far lower
   (about 0.19 instead of 1.0). That is the intended reader, not a new fault.
2. **`look_find_verbs` has never fired.** Not known whether no thought qualified or the matching is faulty.
3. **Front-once:** (corrected 12-31; this first said the reverse.) D-1650 says to use the feed-cap dial instead
   only if a second unfed question exists on **under** a third of ticks. It existed on 64 of 109 (59%), so the
   current switch stands. 44 ticks fed nothing, and whether a first ask still answers those was not traced.
4. **Opener re-ask shadow** flags all 142 rows, so as it stands it tells us little.
5. **Lane queueing:** the 95th percentile wait went from 0.8 s (week before 12-25) to 17.5 s. Within the limit;
   queueing would be expected to do this.
6. **Health:** no ERROR, traceback or over-budget prompt lines since boot. 10 timeouts on the :11440 server and
   3 disconnects on :11433, logged as failing over.

## Not on, or switched off this week

- Built but off: `deed_memory_staged`, `essay_chapter_books`, `hot_lane_hold`, `prefire_turn`,
  `CRITIC_INTERNAL_NAMES_ON`, wind-on-skin delivery.
- Turned off: `WONDER_REASK` (no gain on repeats), `TIER_INDEX_SHADOW`, keyword shadow, epoch-stratify shadow.

## Limits

- The running process's environment was not read. Section 1 rests on the window's start time, the dates the lines
  were committed, and the missing output.
- Code constants were compared as simple on/off lines in `core/` and `nodes/`; a switch written another way
  would not show.
- Fixes that shipped with no switch are not listed.
