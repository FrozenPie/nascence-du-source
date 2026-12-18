# Founder test labels, judge log fix, job-run wave, and the dream collision redesign

## Session timing
- **Session started:** 2026-11-25 23:43:27 UTC
- **Last message before wrap:** 2026-11-26 02:12:46 UTC
- **Wrapped:** 2026-11-26 02:12:47 UTC

## Continue with
Goal: take the dream collision redesign through its first live night and confirm it works. First action: restart Du (the flags below are restart-gated), then run J-4981 (offline comparison, blind labels, first live read of `data/dream_log.jsonl` rows after the boot). Do NOT redo: the founder-test labelling (done, Claude labels only), the judge-log cap fix, the 10-job wave, or the D-0232/D-1043/D-1045 rulings (all on the ledger).

## Summary
Travis deferred the hand-label test to Claude and GPT; I ruled on GPT's labels, labelled the rest of C1, found and repaired 16 broken cuts items, and removed the 1200-character cap in the judge input log. A 10-job wave ran, J-4974 set the ignition threshold to 0.8, and Travis asked for a whole dream redesign after finding dreams flowery and scene-less. That redesign was designed, built, smoke-tested on the real dreamer hub, committed and turned on for the next restart.

## Decisions
- D-0232 re-ruled by Travis in chat (2026-11-26): the collision dream replaces the dream's inputs and scene shape; the judge panel stays the verdict instrument; computed measures not promoted; vault engine, nap rules and D-0884 unchanged. Defeater: J-4981 blind labels or 14 live nights show it is not more concrete and continuous, more than 1 in 5 scenes repeat or drop, latency stops dreams finishing, or the arcs resolve less. Rollback: `DREAM_COLLISION_ON = False`.
- D-1045 closed as superseded by the D-0232 re-ruling (prompts now 1.3k to 2.3k characters; `:11442` window stays 8192).
- D-1043 (earlier) executed as J-4974: `LIVE_THRESHOLD = 0.8`; `PROMOTION_LIVE` stays off.
- Travis's design choices for the dream (chat): 2 tensions plus a possible third later; loose thoughts from a hybrid of sources; four fixed scenes; multi-scene on purpose (no single-long-scene test).
- No label from the founder test is Travis's. All are Claude or GPT labels.

## Builds
- Dream collision (flag `DREAM_COLLISION_ON = True` in `nodes/dream_node.py:205`): package `nodes/dream_episode/` (tension poles, hybrid loose-thought pool, scene prompt, scene attempt with copy guard, after-dream extractor), a 3-line delegate at the top of `DreamNode._gen_episode` and one changed loop line that stops the stall check ending the arc early. Test: `scripts/_test_J-4980_dream_collision.py` (35 checks, all pass). Commits 9a70150c (build), 7038ec30 (fixes), 4bea04a7 (flag on). Plan: `docs/staged/dream_redesign_collision.md`.
- Fixes after the real smoke runs: copy guard (scene 3 had been byte-identical to scene 2), book-summary filter (`is_summary`), "write only what happens NEXT" instruction, scaffolding-prefix strip.
- Prompt registry gained P-0139 (scene), P-0140 (extraction), P-0141 (met judge), all DORMANT; P-0061 marked stale.
- Judge input log (`core/judge_panel.py`, `_capture_inputs`) now stores the user text whole (F-5675). Restart-gated. Test updated (`scripts/_test_J-3695_judge_input_capture.py`).
- Two founder-approved flag flips committed in 2d24f2e6: `CRITIC_INTERNAL_FRAMING_ON` (`core/schema.py:1137`, J-4975) and `JUDGE_RETRY_ON_TIMEOUT` (`core/lane2.py:1196`, J-4976, D-0892). The J2831 critic test was fixed in d8078514 (J-4978).
- J-4974 (7038ec30): `core/ignition_promotion.py` `LIVE_THRESHOLD` 0.7 to 0.8 with a test check.
- Job-run wave of 10 (workflow wf_6cda9635-746): closed J-4925, J-4930, J-4906, J-4914, J-4941, J-4977, J-4975, J-4976 (plus spawned J-4978, J-4979); J-4736 and J-4881 stayed open.
- Ledger snapshot committed: bae1fa30.

## Fixes
- `docs/reviews/founder_test/section_C.md`, `FOUNDER_TEST_2026-11-26.md`, `section_C_KEY.md`: the 16 cuts items whose objection was cut off were refilled from intact log rows (seed 4001). Swaps and source timestamps are in the KEY.
- `scripts/_test_J2831_critic_internal.py`: default check now expects ON; `run_best_of` check looks at `_run_best_of_inner` (J-4489 refactor).
- `docs/reviews/pending_restart.md` regenerated (boot 11-26 09:32).
- `MEMORY.md` compacted 21.7 KB to 15.7 KB by J-4930 (older spine entries moved to `reference_nascence_spine_archive_index.md`, backup in the temp folder).

## Findings
- F-5673, F-5674: Claude's rulings on GPT's labels and the rest of C1 (`docs/reviews/founder_test/CLAUDE_RULINGS_ON_GPT_LABELS_2026-11-26.md`). Biggest GPT miss: B2-15 (a self-question). Test-design caveats: METAPHOR is 15/15 literal and COHERENT 59/60 plausible, so neither separates judges; GENUINE mixes four item formats.
- F-5675 (verified): `judge_inputs_log.jsonl` capped stored input at 1200 characters, so 16 of the first 60 cuts lost their objection. Unrecoverable; refilled. Stratification is broken for those 16 (nearly all judge1 no / judge2 yes), so score judges per stratum.
- F-5676 (verified): the grounder reroute to falcon3:7b on `:11440` has 17.6 percent transport failures over 74 calls, short of the 100-call bar; Ramses share unreachable from here.
- F-5677 (verified): none of the six Jung fields in `axiom.json` reach a Du prompt; D-0509 does not look like it needs reopening (founder's call; J-2617 stays open).
- F-5678 (verified): the 34,010-character dream prompt was 56 percent recalled fragments (19,199 characters), repeated every scene.
- F-5679 [INFERRED]: dreams regressed from concrete metamorphosing scenes (July) to material-narrating prose (phrase lock 59 percent June to 97 percent November, some Chinese from yi:34b). Cause not isolated; the redesign changes inputs, scene shape and output form together.
- Smoke runs on `:11442` (Du down): scene latency 76 to 164 s normally, 310 to 378 s for scenes 3 and 4 in the second run; a full dream can take ten minutes or more. Real output was a continuous concrete scene across four scenes, similarity between scenes 0.01 to 0.07.

## Open
1. J-4981: offline comparison (today's prompt vs collision, same seeds, `commit=False`), a blind hand-labelled sample, and the first live read after restart. Blocked on the restart. Next: restart Du, then read new `dream_log.jsonl` rows and `[dream-collision]` lines in `data/nascence.log`. (J-4980 was closed by mistake as the build; J-4981 replaces it.)
2. Restart-gated flips waiting for a boot: dream collision, `CRITIC_INTERNAL_FRAMING_ON`, `JUDGE_RETRY_ON_TIMEOUT`, `LIVE_THRESHOLD` 0.8, whole-text judge input log. J-3522 reads the 24 h retry effect after boot.
3. Weak inputs to the dream: tension labels on file are thin (one clears the charge floor; most dreams get one clean pole). [OPEN] Whether to improve the tension store before judging the dream.
4. J-4979 (Ignition Phase 0 build) and J-4978 closed; `PROMOTION_LIVE` stays off until a ruling. D-1043 defeater applies once it is flipped.
5. Flags I recommended keeping off: `ESTATE_ASK_LIVE` (B2 labels showed mostly false positives, J-2122 still open), `PROMOTION_LIVE`. `JUDGE1_ADAPTIVE_TIMEOUT_ON` has no owner and I did not check its evidence.
6. J-4736 (garden bindings: 1 of the 10 needed) and J-4881 (needs 100 post-reroute grounder calls or fold into J-4916) remain open.
7. Hand labels still owed by Travis personally, if he wants his own on record: A1, A2, B1, B2, C2, C1 (D-1042, J-4584, J-4447, J-2122, J-3773, J-4001). He said the Claude and GPT labels are good enough; nothing is logged as his.
8. Two existing dream tests fail before and after this work: `dream_gather_offload_test` and `dream_met_test` (not investigated).

## Warnings
- The shared tree still holds other sessions' uncommitted work: `nodes/curiosity_node.py`, `nodes/episodic_buffer_node.py`, `nodes/subconscious_node.py`, `scripts/state_guardian.py`, `public_repo`, plus three review-audit files. Commit by path only; never stash or reset.
- The collision dream has only been run by hand with Du down and `commit=False`. It has never written to Du's stores. Watch the first night for repeats, drops, and latency.
- The dreamer is yi:34b on a CPU hub with an 8192-token window fixed at launch; it sometimes writes Chinese. Prompts are far under the cap now.
- This session was ~410k tokens when wrapped; run J-4981 and the restart checks in a fresh window.
- A permission classifier blocked one ruling action (D-1045) until Travis said yes; later actions went through. Rulings are recorded as Travis's only where he stated them in chat.

## Pointers
`docs/staged/dream_redesign_collision.md`, `nodes/dream_episode/`, `nodes/dream_node.py`, `scripts/_test_J-4980_dream_collision.py`, `docs/reviews/founder_test/CLAUDE_RULINGS_ON_GPT_LABELS_2026-11-26.md`, `docs/reviews/pending_restart.md`, `docs/staged/dream_episode_prompt_budget.md`, `data/dream_log.jsonl`
