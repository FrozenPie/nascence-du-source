# Evidence review part 2: actioned, 2026-11-20

35 jobs (22 gate-met, 13 date-due) outside the 41 of part 1. Per-job reports: `J-NNNN.md` in this folder. Du was live throughout; nothing written to data/, no servers touched, no commits. Part-1 jobs untouched.
Hub1 caution (_OVERLAP_AND_PATTERNS.md) honoured: no ruling or close on judge-seat evidence for D-0815/D-0530/D-0437/D-0424/D-0565. No decide was ruled by Claude in this pass; every ruling already existed.

## Closed (19)
| Job | Verdict | Finding | Note |
|---|---|---|---|
| J-2104 | mixed | F-5224 | template share 1/399 post vs 14/771 pre (p=0.026); the brief's 14/370 baseline does not reproduce |
| J-3912 | pass | F-5227 | D-0545 defeater not tripped |
| J-4021 | mixed | F-5228 | all 90 calls on :11441; "HUD moves" criterion not shown (n_world_items constant 8) |
| J-2068 | mixed | F-5231 | asked D-0891 |
| J-3436 | pass | F-5239 | notice route retired on 703/703 ticks |
| J-3457 | mixed | F-5240 | spawned J-4480 |
| J-3589 | pass | F-5222 | 14/14 essay rows sectioned |
| J-3624 | mixed | F-5232 | spawned J-4479 |
| J-4320 | pass | F-5234 | :11441 ceiling hits 1/1,922 |
| J-4360 | mixed | F-5237 | loop lag unmeasured |
| J-4441 | pass | F-5242 | 28 of 29 files backed up |
| J-3500 | pass | F-5244 | yi letters 7/7; spawned J-4481 (dreamer :11442 still fails 65%) |
| J-2629 | mixed | F-5246 | asked D-0894 |
| J-3504 | pass | F-5247 | night-wrong SCENE 10.8% -> 0/663 |
| J-3287 | mixed | F-5243 | asked D-0893 |
| J-3506 | fail (gate not useful) | F-5245 | 97.1% of grades in 0.8-0.9 |
| J-2191 | mixed | F-5250 | asked D-0895 |
| J-3353 | mixed | F-5251 | asked D-0896 |
| J-3781 | mixed | F-5252 | spawned J-4483 |

## Waiting (16, all left open)
| Job | Verdict | Finding | Why |
|---|---|---|---|
| J-2121 | inconclusive | F-5230 | 9 of 10 needed would_be rows; gate re-set |
| J-3545 | inconclusive | F-5225 | deferred, gate 300 rows (has 69) |
| J-3551 | inconclusive | F-5226 | deferred, gate 30 rows (has 1) |
| J-3722 | inconclusive | F-5229 | S.sweep needs Du down; 50 new turns unlabelled |
| J-3522 | inconclusive | F-5241 | treatment never ran (JUDGE_RETRY_ON_TIMEOUT False); asked D-0892; not_before 11-27 |
| J-3605 | inconclusive | F-5223 | Scholar fired once since boot |
| J-3669 | evidence_unusable | F-5233 (corrected by F-5235) | CRITIC_INTERNAL_FRAMING_ON still False |
| J-3670 | inconclusive | F-5236 | 0 Du letters, J-3025 never fired |
| J-3690 | inconclusive | F-5238 | 0 veto events |
| J-3677 | inconclusive | F-5248 | deferred to 336 live hours; KING_TIDE_GATE_ENABLED False |
| J-3458 | inconclusive | F-5249 | step 1 passes; judge (~600 mixtral calls on :11438) not run, needs quiet hub / Du down |
| J-3764 | inconclusive | F-5254 | deferred to 11-27; spawned J-4482 |
| J-2951 | inconclusive | F-5256 | mixtral 42-82 s per trivial call; needs Du-down or Ramses-free run |
| J-3208 | inconclusive (blocked) | none | depends on J-2951; nothing built |
| J-3558 | fail (falcon held-out); mixtral half not run | F-5255 | asked D-0897 (revise vs retire); job left open |
| J-4366 | inconclusive | F-5253 | bug confirmed at C:/UDMS/core/udms/engine.py:144-145 (oldest 450 of 3,676 commits); UDMS not edited, needs a session allowed to edit it |

## New jobs
J-4479 (scene text in composition_log), J-4480 (Lane 2 cup re-read at 20 breaks), J-4481 (dream_node per-hub timeout), J-4482 (guard j2916_shock_trace.py), J-4483 (re-score dossier follow-through at 30 main reads, not before 11-27).

## Decisions opened
D-0891 (strings_and_sheets Phase 2), D-0892 (flip JUDGE_RETRY_ON_TIMEOUT), D-0893 (idle deep-memory feed), D-0894 (Critic first-pass rejections), D-0895 (J-2191 conversation recall bar), D-0896 (study note cap), D-0897 (P-0104 judge held-out). Each verified present in docs/decisions.jsonl.

## Loose ends
- J-2951, J-3208, J-3558, J-3690, J-3605, J-3669, J-3670, J-3458, J-4366 still appear ready to the gate logic (date passed or live-hours met) although their real preconditions are unmet. Reword their gates; `defer` cannot express a flag flip or a log-line count. J-2951 and J-3558 need a Du-down lab job; none was spawned.
- plan_state notes missing: prompt_registry (no plan doc by that slug; J-3690 uses "prompt-registry") and study_upgrade (doc is in docs/completed/, tool searches only plans/staged/shelf).
- decide.py open raised a PermissionError on the memory-edge write for D-0891; the decision landed, but memory edges may need a resync (plan_maintain). Not run here.
- Isolation jobs (J-2068, J-2121, J-3436, J-3722, J-3912, J-4021, J-3558): only J-3558 used a throwaway worktree, and no agent imported core or lab_env against live data. The data/ fingerprints are not usable as leak checks because Du is live and writing (49-500 files change); nobody's scripts had a write path into data/.
- Scratch files `_b3764.txt`, `_d3287.txt`, `_q3287.txt` and `J-3781_data/` left in this folder; F-5255 evidence text says "spock" where it means "falcon".
- J-3781 scorer in C:/UDMS crashes on a +00:00 timestamp row; a patched copy was used (bar unchanged).
