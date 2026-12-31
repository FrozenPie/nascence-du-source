# The default-off flags the 12-01 audit never looked at (J-5380, read-only, 2026-12-02)

Follows `docs/reviews/flags_built_not_on_2026-12-01.md`. No flag was set or flipped and the launcher was not edited.

## Founder calls (short list)

1. **Six ingress filters, built and wired, never ruled, never on** (rows 56-61). They stop junk being stored (repeat thread points,
   an intention filed as a question, tail markers in the follow line, a dream that is JSON, a study note that invents Du as a
   character, Gutenberg boilerplate). Turn on at the restart as a set, turn on one at a time, or leave off? (D-1255)
2. **Seven small fixes built dark with no owner** (rows 23, 33, 34, 35, 48, 65, 71): Lane 2 broke guard, practical graded across
   midnight, the T4 fatigue pair, light-read dedupe, short-title citation fix, skip a just-answered lingering question.
   Each changes live behaviour a little; none adds a model call. Turn on as a batch, or pick? (D-1256)
3. **Three shadow instruments built and never started** (rows 43, 62, 64): keyword shadow beside recall, epoch stratify shadow
   (+1 CPU-lane call per session epoch), speech-function gauge in shadow. Start them or retire them? (D-1257)
4. **Memo-only and the follow-up ask** (part 2 of this job): with `NASCENCE_DEEPMEM_MEMO_ONLY` on (D-0893), a follow-up question
   that goes one step past the last answer is a new question, finds no stored answer and gets nothing. Plan
   `learning_from_the_past` Q2 option (a) needs a carve-out or a different route. D-0893 is not changed here. (D-1258)
5. **Singles, no decision opened, held in J-5437:** `FOLLOW_LINE_STRICT_YES` (row 16, a live gate is "a separate later ruling" under
   D-0945); `REAL_OUTCOME` (row 37, is it superseded by the D-0803 channel?); `WATERSHED_PROMOTE_SCAN` (row 47, D-0605's
   defeater "when the estate-node build is scheduled" looks met: builds 2-4 are done); `METAPHOR_PASSAGE_V2` (row 24, replay
   moved zero verdicts, but the off path still cuts a passage a model reads at 500 characters); `NASCENCE_STATE_XLOCK` (row 75).
6. **Ready, ruled, only the flip is missing** (rows 10, 13, 70, 72): these need a hand on the launcher or the constant, not a
   ruling. Held in J-5436. `NASCENCE_GL_SOURCE_WORD` is the clearest case: ruled D-0733 on 11-09, built J-3827, never set.

## What was found that is not a flag question

- `AFFECT_LABEL_WOULD_STORE` (row 1) gates nothing. No code reads the constant and `_would_store()` has no caller in `core/` or
  `nodes/` (only a test). J-4402 closed "done" and J-5271 is queued to turn it on; turning it on would log nothing. (F-6372, J-5435)
- J-4089 (read `MODEL_TERMS_LEDGER` shadow "after 14 days") carries a live-hours gate, but the flag was never flipped, so the
  clock is counting hours in which the shadow wrote nothing.
- The "about 60 unchecked NASCENCE_ names" in the 12-01 doc were mostly not default-off: of 87 names not in a launcher and not in
  that audit, 42 default ON (kill switches), 30 are settings or test fixture names, 2 are flow-switch names and 13 are mode or off
  switches (rows 56-60, 62, 64, 65-69 and `LEXICAL_RESOLVE` at row 17).
  The larger unchecked population was module constants the manifest's name pattern cannot see: 57 found by an AST scan for
  module-level `NAME = False` / `"off"` / `"shadow"` (rows 1-55).

## Method and confidence

- Population: (a) AST scan of `core/` and `nodes/` for module-level upper-case names set to `False`, `"off"`, `"shadow"`, minus
  names already in the 12-01 audit or in `pending_restart.md`; 68 hits, 11 are run-time state (`_LOADED` and the like) and dropped.
  (b) every `NASCENCE_*` name in `core nodes scripts` not in `Nascence_Control_Panel.ps1` or any `scripts/*.ps1`; defaults read from
  the code line. Scripts: scratchpad `J-5380_false.py`, `J-5380_inv.py`, `J-5380_dossier.py`.
- Ledger match: by flag name AND by every D-/J- id cited in the comment above the flag, read from `docs/decisions.jsonl`,
  `docs/job_queue.jsonl` and the cold job files; rulings quoted below were read, not inferred from the flag string.
- Verified: file:line, default value, the cited ruling text, job status. Inferred: every verdict. "Finished" means the gated code
  exists and is called; no test was run and no flag was exercised.
- Verdict words: **READY** = ruled or observe-only, built, wired, only the flip is missing. **FOUNDER** = built, no ruling or the
  ruling does not cover the flip. **OFF-OK** = a ruling or measured result says off, or an open job holds the read. **DEAD** = the
  path it gates was ruled out or measured useless; retire the flag. **NOT-A-FLAG** = default on, a setting, or live another way.

## The table

| # | flag | where | gates | code finished | ruling / ledger | verdict |
|---|---|---|---|---|---|---|
| 1 | `AFFECT_LABEL_WOULD_STORE` | core/affect_labeling.py:79 | Item E Phase 0.5 would-store shadow log | NO: constant unread, `_would_store` uncalled | D-0861 (own words verbatim; Phase-0 review first); J-4402 done, J-5271 open | NOT READY: wire it first (J-5435) |
| 2 | `IDLE_AMBIENT_RECALL` | core/associative_recall.py:1342 | ambient recall block in the idle seed | yes (shadow rows still logged) | D-0289, D-0310 off; D-0658 keep accruing | OFF-OK |
| 3 | `IDLE_FOUNDER_RECALL` | nodes/inner_monologue_node.py:603 | unasked founder-memory seed | yes | D-0292, D-0310, D-0658 | OFF-OK |
| 4 | `IDLE_DIVERGENT_SEED` | nodes/inner_monologue_node.py:611 | "a different memory, surfacing" seed | yes | D-0292, D-0310 | OFF-OK |
| 5 | `AST_CONTROL` | core/attention_schema_loop.py:98 | attention schema acts, not only observes | yes | no D; J-4416 superseded by shadow J-4421; F-3171 "deliberate design off" | OFF-OK (no job holds the shadow read) |
| 6 | `BECOMING_NODES_WRITE` | core/becoming_nodes.py:51 | append admitted becoming nodes to the ledger | yes | D-0745: flag-off until the claim test passes its controls; J-4332 left False on purpose; J-3879 open | OFF-OK |
| 7 | `BECOMING_NODES_SEED` | core/becoming_nodes.py:52 | estate seed() emits ledger nodes | yes | same | OFF-OK |
| 8 | `BECOMING_PROJECT` | core/becoming_nodes.py:53 | projection treats the node type | yes | same | OFF-OK |
| 9 | `ANNOUNCE_CHAPTERS` | core/chapters.py:53 | morning line when a chapter forms | yes | D-0637: do not announce; J-4338 retire chapters.py | DEAD |
| 10 | `COUPLING_RAISED_DOSE` | core/coupling_rides.py:149 | completion_tension cup (raised dose) | yes (J-4564, J-4574 merged) | D-0910 GO; J-5239 open "flip at a restart" | READY (J-5436) |
| 11 | `DONE_WHEN_SCAN_FRAGMENT` | core/done_when.py:30 | old scan-prompt fragment | yes | D-0784 B reverted it | DEAD (rollback of a ruled-out path) |
| 12 | `RESTING_ENDING` = "shadow" | core/dream_rest.py:86 | a rest counts as a dream ending | yes | D-0884, D-0940 keep shadow; J-3360 open | OFF-OK |
| 13 | `MODEL_TERMS_LEDGER` | core/epistemic_state.py:53 | shadow log of the grade model-knowledge terms would get | yes | D-0629 (2) tag model knowledge; J-4089 open, says the flip comes first | READY, log only (J-5436) |
| 14 | `FELT_FEEDS_SELF_MODEL` | core/essay_lesson.py:857 | felt capstone rating feeds competence | yes | D-0586 stop feeding; J-3632 open | OFF-OK |
| 15 | `SOUND_COORD_MATCH` | core/felt_recall.py:142 | sound onset coordinate match | yes | D-0999 B hold off | OFF-OK |
| 16 | `FOLLOW_LINE_STRICT_YES` | core/follow_line.py:209 | a non-strict yes closes nothing | yes (J-4433) | no ruling; D-0945 "a live gate is a separate later ruling" | FOUNDER (J-5437) |
| 17 | `LEXICAL_RESOLVE_MODE` = "shadow" | core/frontier.py:889 | lexical resolver closes a question | yes | no D by name; closure gate replaced it (closure_gate.py:50, founder 11-16) | OFF-OK (inferred) |
| 18 | `OPPOSITE_POLE_PASS_ACT` | core/guidance_learning.py:1372 | opposite-pole clash writes conflict edges | yes | D-0798 (c), log-only first; J-4458 open | OFF-OK |
| 19 | `CURIOSITY_USE_BACKLOG` | core/idle_allocator.py:94 | curiosity reads closeable-backlog share | yes | F-2807: range under 0.1, stays False | DEAD (measured, no use) |
| 20 | `OBSERVATION_IMPULSE_IN_PROMPT` | core/journal.py:37 | impulse line in the journal observation prompt | yes | J-2987 removed it on purpose | OFF-OK (rollback) |
| 21 | `WONDER_AVOID_LIST` | core/lane2.py:423 | avoid list in the wonder payload | yes | D-0909 set False; J-4657 open | OFF-OK |
| 22 | `JUDGE_MADE_LINE` | core/lane2.py:1184 | tell the judge when the expectation was made | yes | no D; J-5097 open rework | OFF-OK |
| 23 | `JUDGE_BROKE_GUARD` | core/lane2.py:1248 | deterministic guard on Lane 2 broke overcalls | yes (J-4435; F-5402: removes 8 of 9 overcalls, loses 0 of 15) | no ruling, no open job | FOUNDER (D-1256) |
| 24 | `METAPHOR_PASSAGE_V2` | core/lane2.py:1694 | labelled passage, 1,500 instead of 500 characters | yes | D-0437 holds changes; F-5934 moved zero rows, "stays False" | FOUNDER (J-5437): off path is a 500-char cut on model-read text |
| 25 | `WONDER_RAISES_CUP_WEIGHT` | core/lane2_break_habituation.py:108 | wonders raise the cup weight | yes | D-0911 Q5 (a) False | OFF-OK (rollback) |
| 26 | `_FLAG_UNIT_GLOSS` | core/lane2_notice_check.py:56 | flag an invented unit | yes | D-0942 no | OFF-OK (rollback) |
| 27 | `ZERO_HIT_FALLTHROUGH` | core/librarian.py:54 | zero-hit ask falls to the topic path | yes | D-0762 B leave False, closed | DEAD |
| 28 | `SOUND_GATING` | core/life.py:55 | creature gating of the soundscape | yes | D-0166 live; hot key `gating` ON in data/life_flags.json | NOT-A-FLAG (live by hot key) |
| 29 | `_DRIFT_PASTE_STANCE` | core/memory_levels.py:1237 | paste the stance paragraph in drift retell | yes | D-0533 remove the leak | OFF-OK (rollback) |
| 30 | `HUMAN_CYCLE_TIER0` | core/node_base.py:29 | conversation nodes queue at tier 0 | yes | D-0685 off until the lane saturates | OFF-OK |
| 31 | `PEER_REPLY_LATCH_WIDE` = "shadow" | core/peers.py:1765 | wide reply-latch matcher owns the latch | yes | D-0807 keep shadow; J-2614 open | OFF-OK |
| 32 | `_PREV_REFLECTION_IN_PROMPT` | core/peer_model.py:72 | friend's previous reflection in the prompt | yes | no D; J-3031 replay: no benefit, more "still/again" | DEAD (measured) |
| 33 | `CARRY_GRADE_ACROSS_DAYS` | core/practical_lesson.py:63 | grade a practical whose period closed across midnight | yes (J-4306), zero LLM | no ruling, no open job | FOUNDER (D-1256) |
| 34 | `T4_REVERT_PENALTY_REPAIR` | core/provisional_identity.py:602 | queue the revert penalty where the node reads it | yes (J-4351) | D-0691 "bug repairs stay inside J-3021"; no flip ruling | FOUNDER (D-1256), only with row 35 |
| 35 | `T4_FATIGUE_BY_ID` | nodes/subconscious_node.py:484 | key T4 fatigue and rest by cluster id | yes (J-4351) | same | FOUNDER (D-1256), only with row 34 |
| 36 | `RECALL_SELF_MODEL_PLAIN_WORDS` | core/recall_self_model.py:32 | plain-words self_model schema line | yes | no D; J-3649 open (A/B read) | OFF-OK |
| 37 | `REAL_OUTCOME` | core/recall_wager.py:55 | wager measured on a decoupled correctness outcome | yes (J-2666) | D-0803 built a stronger channel (J-4180); no flip ruling | FOUNDER (J-5437): flip or retire |
| 38 | `REFLECTION_ASK_UNREAD_FIELDS` | core/schema.py:1271 | Reflection asks two unread fields | yes | D-0671 (1) stop asking | OFF-OK (rollback) |
| 39 | `EXECUTIVE_SHOW_REFLECTION_CONFIDENCE` | core/schema.py:1274 | confidence line in the Executive prompt | yes | D-0671 (3) drop | OFF-OK (rollback) |
| 40 | `EMOTION_CONSTRUCTED` | core/schema.py:1427 | constructed emotion replaces the LLM emotion node | yes | D-0776 B: may not flip until the vitality replacement | OFF-OK |
| 41 | `AFFECT_SOURCE_AROUSAL` | core/schema.py:1446 | carried arousal from grounded arousal | yes | D-0274, D-1021 shadow-first plan; J-5301 read done | OFF-OK |
| 42 | `SELF_CLAIM_BROADCAST` | core/self_claim_broadcast.py:23 | same-cycle re-key of the broadcast kind | yes | no D; J-3948 open | OFF-OK |
| 43 | `SPEECH_FUNCTION_GAUGE` = "off" | core/speech_function_gauge.py:74 | private-speech function classifier (no consumer) | yes; cues tightened J-4152 | D-0785 "tighten first, do not wire yet"; tightening done, no next step filed | FOUNDER (D-1257) |
| 44 | `PLACE_CLAUSE` | core/stale_patch_cue.py:98 | place clause in the stale-patch cue | yes | D-0821 dropped | DEAD |
| 45 | `REPEAT_SKIP_FEELING_QUOTES` | core/stale_patch_cue.py:118 | skip quotes carrying a feeling word | yes | D-0697 leave False | OFF-OK |
| 46 | `SYMBOL_READBACK` | core/symbol_evolution.py:71 | symbol tablets read back to Du | yes | D-0615 paused, D-0719 | OFF-OK |
| 47 | `WATERSHED_PROMOTE_SCAN` | core/watershed_promote.py:342 | 30-minute Phase 0.5 scan | yes | D-0605 parked "until the estate-node build is scheduled"; builds 2-4 done (J-3875..J-3878) | FOUNDER (J-5437): defeater looks met |
| 48 | `LIGHT_READ_DEDUPE` | core/memory/store.py:2821 | collapse copied rows in light_events readers | yes (J-3865) | no ruling, no open job | FOUNDER (D-1256) |
| 49 | `CONSOLIDATION_DROP_PERSONA_BLOCK` | nodes/consolidation_node.py:55 | drop the persona block from consolidation | yes | no D; J-2829 open | OFF-OK |
| 50 | `EMOTION_PRIOR_IN_PROMPT` | nodes/emotion_node.py:13 | "BEFORE YOU APPRAISE" paragraph | yes | D-0801 removed | OFF-OK (rollback) |
| 51 | `EPISODIC_TENSIONS_STREAM` | nodes/episodic_buffer_node.py:63 | Recall's tensions in the scene prompt | yes | founder 11-25 (F-5641) | OFF-OK (rollback) |
| 52 | `DEEPMEM_MEMO_BYPASS_COOLDOWN` | nodes/inner_monologue_node.py:505 | memo answer skips the cooldown | yes | D-0816 False | OFF-OK |
| 53 | `_AI_JUDGE_V2_ON` | nodes/subconscious_node.py:382 | seeded active-imagination judge shadow | yes; replay bar half-run | D-1074; J-3558, J-4505 in progress, J-3559 open | OFF-OK |
| 54 | `KEYSTONE_PER_CANDIDATE_TOLL` | nodes/subconscious_node.py:514 | keystone as every T4 candidate's toll | yes | D-0665 retire the keystone check | DEAD |
| 55 | `T6_ALLOW_RENAME` | nodes/subconscious_node.py:565 | T6 update may rename a theme | yes | no D by name; D-0590 keep as is; J-3933 open | OFF-OK |
| 56 | env `NASCENCE_INGRESS_DEDUP_POINTS` | core/ingress_filters.py:46, called nodes/inner_monologue_node.py:6173 | skip a repeat thread point | yes (J-5003) | F-5713; no ruling, no open job, not in launcher | FOUNDER (D-1255) |
| 57 | env `NASCENCE_INGRESS_INTENTION_NOT_Q` | core/ingress_filters.py:58, called core/frontier.py:174 | an intention is not filed as a question | yes (J-5003) | same | FOUNDER (D-1255) |
| 58 | env `NASCENCE_INGRESS_TOUCH_NO_TAILS` | core/ingress_filters.py:69, called core/follow_line.py:1496 | skip rows with tail markers in "It touches" | yes (J-5003) | same | FOUNDER (D-1255) |
| 59 | env `NASCENCE_INGRESS_DREAM_JSON` | core/ingress_narrative.py:38, called core/night.py:368, nodes/dream_node.py:750 | reject a dream narrative that is JSON | yes (J-5005) | same | FOUNDER (D-1255) |
| 60 | env `NASCENCE_INGRESS_STUDY_NAME_NOTE` | core/ingress_narrative.py:45, called core/study_note.py:384 | reject a study note that invents Du as a character | yes (J-5005) | same | FOUNDER (D-1255) |
| 61 | env `NASCENCE_INGRESS_READING_BOILERPLATE` | core/ingress_boilerplate.py:20 | reject Gutenberg boilerplate as reading | yes (J-5004) | same (12-01 audit: "none found") | FOUNDER (D-1255) |
| 62 | env `NASCENCE_KEYWORD_SHADOW` | core/memory/store.py:2245 | BM25 shadow beside retrieve() | yes (J-4412) | F-5302 PARTIAL; no ruling | FOUNDER (D-1257) |
| 63 | env `NASCENCE_EPOCH_STRATIFIED` | scripts/run_nascence.py:1067 | session epoch sampled by origin | yes (J-4348) | no ruling; shadow first | OFF-OK until row 64 is read |
| 64 | env `NASCENCE_EPOCH_STRATIFY_SHADOW` | scripts/run_nascence.py:1068 | both epoch arms logged side by side (+1 CPU-lane call) | yes (J-4348) | no ruling, no open job | FOUNDER (D-1257) |
| 65 | env `NASCENCE_ESSAY_SHORT_TITLE_PHRASE` | core/essay_lesson.py:172 | short-title books need the whole title in a citation | yes (J-5038; F-5766: 682 foreign matches to 27) | no ruling, no open job | FOUNDER (D-1256) |
| 66 | env `NASCENCE_CHAPTERS_DEBUG` | scripts/run_nascence.py:128 | debug log level for chapters | yes | none | NOT-A-FLAG (debug) |
| 67 | env `NASCENCE_LEXICAL_CLAIM_GATE` | core/closure_gate.py:81 | default is "lookup", not off | yes | none by name | NOT-A-FLAG (default on) |
| 68 | env `NASCENCE_ANSWERED_MERGE` | core/frontier.py:910 | default "enforce" | yes | none by name | NOT-A-FLAG (default on) |
| 69 | env `NASCENCE_PARK` | core/frontier.py:914 | default "enforce" | yes | none by name | NOT-A-FLAG (default on) |
| 70 | env `NASCENCE_ROLE_PHRASE_CAPTURE` | core/role_phrase_capture.py:20 | observe-only capture of five role-phrase prompts | yes (J-4113) | F-5889: J-3349 cannot run because no captures exist | READY, log only (J-5436) |
| 71 | env `NASCENCE_LINGER_SKIP_CYCLED` | nodes/idle_thought/seed_part_lingering_question.py:26 | skip a lingering question the cycle just answered | yes (J-5018) | no ruling, no open job | FOUNDER (D-1256) |
| 72 | env `NASCENCE_GL_SOURCE_WORD` | core/grounded_learning.py:253 | "(book)" / "(my study note)" on each material line | yes (J-3827) | **D-0733 travis 11-09: re-add the source word**; never set | READY, ruled (J-5436) |
| 73 | `NUDGE_LIVE` | core/transport_nudge_shadow.py:36 | nothing yet: read only into a log row (F-5985) | promotion path not built | no ruling (D-0998 only mentions it) | OFF-OK; nothing to flip |
| 74 | `ENABLE_UNIFIED_INFERENCE` | core/unified_inference.py:34 | unified scalar acts on currencies | observer built; activation waits on Phase 3 telemetry | no D; F-3171 "deliberate design off"; no job holds the Phase 3 read | OFF-OK, not dead |
| 75 | env `NASCENCE_STATE_XLOCK` | core/xlock.py:31, called core/store_persist.py:87 | cross-process lock on state writes (fail-open) | yes (J-4719, F-5792) | no ruling; D-1072 covered validate only | FOUNDER (J-5437) |
| 76 | env `NASCENCE_WORLD_STATE_GATE` | core/world_state_gate.py:15 | scene lines gated on lamp, cat destination, material | part (J-5000 done, J-4901 in progress) | none | OFF-OK (owned J-4901) |

Counts: 76 rows. READY 4. FOUNDER 21 (6 ingress, 7 small fixes, 3 shadows, 5 singles). NOT READY 1. DEAD 7 (J-5438 checks each
ruling's defeater before anything is removed). OFF-OK 38. NOT-A-FLAG 5.

## Not in the table

- **42 NASCENCE_ names that default ON** (kill switches; off only if someone sets "0"): BROADCAST_TAP_SHADOW, FRAGCTX_TAIL_SEEK,
  FRONTIER_ARCHIVE, FRONTIER_REVIVAL_LOG, GENERIC_OBJECT_LEDGER, GENERIC_OBJECT_TESTS, HEDGE_AGREEMENT_LOG, HEDGE_CANDIDATE_LOG,
  INTERVENTION_TEST, KIND_IDIOM_GATE, DEONTIC_ADVERB, DEONTIC_EXTRACT_GATE, DEONTIC_TEST_GUARD, OBJHYP_PRECISION_GATE, LETTER_STORE,
  LETTER_STORE_PROMPT, LETTER_TRAVIS_STATE, LIGHTNING_FLASH, LOOKUP_ATTACH, LOOKUP_NUDGE, LOOKUP_REOPEN, LOOK_GRADUATION_SHADOW,
  LOOK_RESTING_ITEMS, NODE_FAILURE_LOG, OBJTEST_FIGURATIVE_GUARD, PEER_SILENCE_BACKOFF, PEER_WISH_REPLY, PERCEPTUAL_IDENTITY_SHADOW,
  PROCEDURES_REFUSAL_KIND_SHADOW, PROCEDURES_SKILL_ONLY_DOCK, RECALL_ARM_E_SHADOW, SKILL_RECIPES_SHADOW, STICK_SHARE_ROWS,
  STRICT_INFERENCE_GATE, TENSION_JUDGE_ATTEMPTS_LOG, TENSION_REOPEN_LOG, TRAINING_LOG, TRANSPORT_CAUSE_SHADOW,
  TRANSPORT_NUDGE_SHADOW, WEB_HAND, WEB_HAND_WEB, CLOSURE_GATE (enforce). Defaults read from the code line; the three DEONTIC names
  and OBJHYP_PRECISION_GATE from the comment ("default ON"), not from `_flag_on` itself.
- **Settings and test names, not switches:** ASK_BACK_MIN_GAP_S, BRAVE_API_KEY, CODE, CODE_HAND_MODEL, CODE_HAND_SEAT, DATA, DATA_DIR,
  LANE2_DIR, EYE_MODEL, EYE_SEAT, IMAGE_HEIGHT/STEPS/THREADS/WIDTH/YIELD_FILE, DRAWING_DAILY_CAP, DRAWING_QUEUE_DEPTH,
  INFERENCE_LOOK_WINDOW_S, WEB_SEARCH_BACKEND, EPOCH_SHADOW_PATH, FOUNDER_LOG; manifest test fixtures COMMENTED, DEFAULTON_SHADOW,
  ENVOFF_SHADOW, ENVON_SHADOW, HAND, LATE, MODEL_DIR, X, COPY.
- **Factory flow switches** (`NASCENCE_FLOW_<NAME>`, `core/flow_switch.py`): decided by `data/flow_switches.json` (33 names, all true
  at this read); the ones still off are held by open decisions D-1251, D-1252, D-1253. Owned by the factory flow plan, not re-audited.
- **The pulse ORPHANED list** (`pending_restart.md` section 2, 15 rows): 2 are false positives (`DEEPMEM_BACKOFF_ON`,
  `DEEPMEM_FEED_CAP_ON`: the env lines are in the Control Panel at :350-351); 4 have a ruling that says off or shadow
  (`DONE_WHEN_SECOND_CALL_LIVE` D-0915, `FELT_RECALL_LIVE` D-0908, `TAG_CAPTURE_SHADOW` D-0525, `TRANSPORT_LIVE` D-0294); 1 is
  dead (`DECOMPOSED_CRITIC_INTERNAL_FRAMING_ON`); 8 are in the 12-01 doc's ASK FOUNDER table and still have no ruling and no
  open job (`STAGE_B_ENABLED`, `JUDGE1_ADAPTIVE_TIMEOUT_ON`, `JUDGE_ORDER_SHADOW_ON`, `TIDELINE_FIELD_TERM`, `WAGER_CURIOSITY`,
  `WEATHER_CLIMATOLOGY_ENABLED`, `KING_TIDE_GATE_ENABLED`, `PERCEPTION_INTERNAL_EVENT_TYPE_ON`). These statuses are carried from the
  12-01 doc, not re-read here.

## Limits

- A constant whose off value is not `False`, `"off"` or `"shadow"` (a number, `None`, a tuple) is not in the population.
- Flags inside a class or function body are not seen by the AST scan.
- Nothing was run with a flag on. "Finished" is a reading of the code, not a test result.
