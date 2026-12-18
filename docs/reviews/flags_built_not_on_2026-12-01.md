# Flags built but not switched on (read-only audit, 2026-12-01)

Method: `scripts/pending_restart_manifest.py` (ORPHANED = module-level `NAME = False` gating flag, found by AST, that no OPEN job or
decision names; flags set by the Control Panel env, hot keys in `data/life_flags.json`, rollback switches and flags whose comment says
off-on-purpose are set aside). Its run printed 28 flags, 18 ORPHANED. It also overwrote `docs/reviews/pending_restart.md` (its normal output).
Then: all `NASCENCE_*` names in core/nodes/scripts vs names in Control Panel / `scripts/*.ps1` (101 not in any launcher; kept only default-OFF ones
with a ledger row), plus a regex scan of module `*_LIVE/_ENABLED/_ON/_SHADOW = False`. Rulings read from `docs/decisions.jsonl`, jobs from `docs/job_queue.jsonl`.

Confidence: rulings and file:line are verified (read). "Default off / not in launcher" verified by grep. Recommendations are inferred. The ledger name-match
is by flag string, so a decision that ruled a flag without naming it is missed (see "Not covered").

Already ON (not orphaned, do not touch): `NASCENCE_DEEPMEM_BACKOFF` and `NASCENCE_DEEPMEM_FEED_CAP` (Control Panel :350-351, read at core/scholar.py:113,171; the manifest's
module-default view still lists `DEEPMEM_BACKOFF_ON`/`DEEPMEM_FEED_CAP_ON` as OFF/ORPHANED, a false positive). `FRONTIER_ARCHIVE_MODE="on"` (frontier.py:271),
`CLOSURE_GATE_MODE="enforce"` (closure_gate.py:50), `NASCENCE_CENSUS_PROJECT`/`FRAGCTX_TAIL_SEEK` default "1", `LOOKUP_NUDGE` default live, DEONTIC gates default ON.

## FLIP (ruled or asked for, built, safe or shadow-only)
| flag | file:line | does | decision / ruling | job (status) |
|---|---|---|---|---|
| env `NASCENCE_DEEPMEM_MEMO_ONLY` | core/scholar.py:373-375 | idle deep-memory feed serves stored answers, no fresh generation | D-0893 travis 11-20 "memoise only"; D-1075 cap assumes memo keeps serving | J-4504 merged, J-5062 done; flag unset in launcher (verified) |
| env `NASCENCE_T5_DEEDTAIL_SHADOW` | core/procedures.py:266-267 | T5 deed-bound grade shadow log, no read-side change | J-4333 "founder: proceed" (no D id) | J-4333 done; env default off, not in launcher |
| `WIND_SKIN_SHADOW` | core/thermal.py:47 | logs wind-on-skin percepts, never delivered | none (shadow); defeater in comment | J-5149 in_progress ("set True now, flip was missed"), J-4931 open |
| `COMMON_GROUND_LLM` | core/common_ground_shadow.py:61 | LLM claim-status extractor into a second shadow ledger | none (shadow) | J-5240 open "Flip True (restart-gated)" |
| env `NASCENCE_SOMATIC_NOTE=live` | core/somatic_note.py:42 | delivers somatic note line via wandering.perceive | D-1160 travis "Go: build live flag (default off, then ~2 days on)" | J-5351 done (built); flip step not recorded |
| env `NASCENCE_STATE_VALIDATE=shadow` | core/state_validate.py:19,69 | load-time schema check, log only | D-1072 "log only for now" (needs the env set to run at all) | J-4718 built, J-5147 done |
| `EMOTION_CURIOSITY_SHADOW` | core/schema.py:1329 | 7th curiosity emotion channel, logs beside, one extra hot-lane call per cycle | D-0555 travis "add channel, shadow first" | J-3824 done (wired); flag still off. Cost: +1 hot call/cycle |

## SHADOW-OK (intentionally off; no flip)
| flag | file:line | ruling |
|---|---|---|
| `FELT_RECALL_LIVE` | core/felt_recall.py:96 | D-0908 A: stays shadow only; D-0496 C; D-0408 A |
| `DOUBT_SEED` | core/doubt_seed.py:36 | D-0613 back to shadow; D-0944 stays False until judge bar passes |
| `DONE_WHEN_SECOND_CALL_LIVE` | core/done_when.py:32 | D-0915 B keep shadow, judge-quality read first (J-4701 done) |
| env `NASCENCE_LEDGER_HYPOTHESIS_READBACK` | core/buses.py:155 | D-0886 keep OFF, widen eligibility first; D-0923 not yet |
| `TAG_CAPTURE_SHADOW` | core/tag_capture_shadow.py:57 | D-0525 (c) leave off and unread |
| `TRANSPORT_LIVE` | core/transport_manager.py:110 | D-0294 edge-trigger/shadow-first |
| `NUDGE_LIVE` | core/transport_nudge_shadow.py:36 | shadow-first, promotion founder-gated (D-0998 mentions) |
| `ESTATE_ASK_LIVE` | core/identity_estate_ask.py:48 | D-1104 D: decide nothing until 20 new shadow rows (J-5155 open) |
| `CONV_SCAN_ARMS_THINK_LICENSE` | core/orchestrator.py:251 | D-0531 disarmed on purpose |
| `WIND_SKIN_DELIVER` | core/thermal.py:48 | no delivery path exists |

## ASK FOUNDER (built, ruling unclear, conflicts, or flip is explicitly a separate founder step)
| flag | file:line | does | ruling | job |
|---|---|---|---|---|
| `WONDER_REASK` | core/lane2_wonder_reask.py:30 | re-ask on repeated wonders, ~16 Ramses calls/day | D-1066 B approved; "turn on only with founder go" | J-5292 open |
| `AMBIGUITY_PRECISION_FILTER_LIVE` | core/ambiguity_window.py:55 | drops unconfirmed pronoun substitutions | J-4336 founder 11-18; flip after read | J-5281 open |
| env `NASCENCE_EMOTION_PRIOR_CLEAN` | core/emotion_prior_clean.py:18 | stop inventing a feeling word when emotion_primary null | none | J-5307 open (founder go) |
| `WRITE_AHEAD_LIVE` | core/curiosity_writeahead.py:38 | pre-prepare Curiosity on hot lane | none | J-5128 open "founder flips it" |
| `SKETCH_SHADOW_LIVE` | core/spatial_sketch.py:50 | spatial sketch store record() | none | J-5308 open (flip or drop), J-2668 open |
| `PROMOTION_LIVE` | core/ignition_promotion.py:53 | ignition promotion live path | D-1020 A yes (shadow-first), D-1043 threshold 0.8, "PROMOTION_LIVE separate flip" | J-5255 open (72 h read) |
| env `NASCENCE_KNOWN_TEXT_ARM` | core/procedures.py:492 | randomized known_text shown/withheld arm | D-0693 yes build, default OFF, "flip is a separate step" | J-3796 done |
| env `NASCENCE_HOT_LLAMA` | core/model_client.py:359 | serve hot lane from llama-server | D-0932 not yet; D-1087 "lean go, look further" | J-4616 done |
| `WEATHER_CLIMATOLOGY_ENABLED` | core/weather_climatology.py:21 | NIWA monthly normals in weather | none named; J-3949 note "founder 11-18, ready copy spawned" | J-3949, J-4378 done |
| `JUDGE_ORDER_SHADOW_ON` | core/judge_panel.py:139 | order-swap shadow, +1 JUDGE_2 call/ruling | none | J-3694/J-3696 (not re-read) |
| `JUDGE1_ADAPTIVE_TIMEOUT_ON` | core/judge_panel.py:250 | short probe timeout after 5 JUDGE_1 failures | none | J-4225 done (F-4629) |
| `STAGE_B_ENABLED` | core/epistemic_state.py:75 | factual-overclaim Stage B | D-0004 "tighten trigger" (not flip as-is); unclear if tightened | none |
| `PERCEPTION_INTERNAL_EVENT_TYPE_ON` | nodes/perception_node.py:16 | internal cycles get event_type "internal" (changes Emotion prompt line) | none | J-3601 done: "decide with Travis" |
| `WAGER_CURIOSITY` | core/wager_curiosity.py:52 | wager-to-curiosity routing | comment: flip is a founder call | J-2554, J-3887, J-3938 done |
| `RECALL_ARM_E_PROMPT` | core/recall_arm_e.py:41 | Recall arm E prompt | D-0800 (shadow first) | J-4156, J-4445 done |
| env `NASCENCE_WORLD_STATE_GATE` | core/world_state_gate.py:15 | cat "arriving" vs "bound toward" | none | J-4901 -> J-5000 done |
| env `NASCENCE_STATE_XLOCK` | core/xlock.py:31 | cross-process state lock | none | J-4719 |
| `KING_TIDE_GATE_ENABLED` | core/world_objects.py:289 | king tide ~8 days/yr | none (no number from Travis) | none |
| `TIDELINE_FIELD_TERM` | core/shore_tideline_term.py:15 | tideline term in field_at | none | none direct (J-5050 mention only) |
| env `NASCENCE_ROLE_PHRASE_CAPTURE` | core/role_phrase_capture.py:20 | capture role-phrase sites for J-3349 replay | none | none found |
| env `NASCENCE_LINGER_SKIP_CYCLED` | nodes/idle_thought/seed_part_lingering_question.py:26 | skip already-cycled lingering question | none | none found |
| env `NASCENCE_GL_SOURCE_WORD` | core/grounded_learning.py:239 | grounded-learning source word | none | none found |
| env `NASCENCE_INGRESS_READING_BOILERPLATE` | core/ingress_boilerplate.py:20 | reject reading boilerplate at ingress | none | none found |

## DEAD (probably superseded; inferred)
| flag | file:line | why |
|---|---|---|
| `ENABLE_UNIFIED_INFERENCE` | core/unified_inference.py:34 | "flip only after Phase 3 telemetry"; no job or decision names it |
| `DECOMPOSED_CRITIC_INTERNAL_FRAMING_ON` | core/schema.py:1148 | comment: no live caller passes internal input; no ledger row |

## Not covered / caveats
- ~60 other default-off `NASCENCE_*` names (INGRESS_* family, LEXICAL_*, ANSWERED_MERGE, PARK, HEDGE/KEYWORD shadows, EPOCH_STRATIFY*, DEFAULTON/ENVON test names) were not individually checked for default or ledger rows; several default ON.
- A flag ruled without its name in the ledger text will not appear here.
- `NASCENCE_EPOCH_STRATIFIED`/`_SHADOW` (J-4348 done) default not read.

## Resolution, same day (founder: "flip what is safe, discuss the rest, double check the ones you assumed")
Re-checked against `docs/decisions.jsonl`, `docs/job_queue.jsonl` and the code lines. All restart-gated, uncommitted.
- **FLIPPED (6 + the 3 from the re-ask fix):** `WIND_SKIN_SHADOW` (core/thermal.py, J-5149 done; log only, nothing delivered), `COMMON_GROUND_LLM` (core/common_ground_shadow.py, J-5240 done; second shadow ledger, dreamer hub :11442, 6 calls/hour max), env in `Nascence_Control_Panel.ps1`: `NASCENCE_DEEPMEM_MEMO_ONLY` (D-0893), `NASCENCE_SOMATIC_NOTE=live` (D-1160 Go; reads after about 2 days), `NASCENCE_STATE_VALIDATE=shadow` (D-1072, warnings only), `NASCENCE_T5_DEEDTAIL_SHADOW` (J-4333, log only, no LLM). Tests updated: J-4335, J-4970 (their default-off pins).
- **NOT flipped, discuss:** `EMOTION_CURIOSITY_SHADOW` (+1 hot-lane call every cycle while the hot lane times out about 45 percent of deep-memory calls; D-0555 says shadow first but not "now"), `WONDER_REASK`, `EMOTION_PRIOR_CLEAN`, `WRITE_AHEAD_LIVE`, `SKETCH_SHADOW_LIVE` (jobs say "founder go"), `AMBIGUITY_PRECISION_FILTER_LIVE` (ruled 11-18 but "flip after read" and the read J-5281 is not done), `PROMOTION_LIVE` (D-1043: separate flip, read J-5255 first), `KNOWN_TEXT_ARM`, `HOT_LLAMA`, `STAGE_B_ENABLED`, and the rest of the ASK FOUNDER table.
- **Corrections to the table above (the first audit overstated):** `NUDGE_LIVE` has no clear ruling (the cited D-0998 only mentions it); `TRANSPORT_LIVE` gates nothing inside its own module (shadow-first, D-0294 is on the plan transport_manager); `ENABLE_UNIFIED_INFERENCE` is waiting on a later phase, not dead; `NASCENCE_STATE_SHA` (writes sidecars) was NOT flipped, only `STATE_VALIDATE`. Whole recommendation list was inferred by an agent; the flips above were each read against the ruling and the code.
