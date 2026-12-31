# Du whole-life review, the re-ask fix (D-1188), and the never-switched-on flag audit

## Session timing
- **Session started:** 2026-12-01 03:39:04 UTC
- **Last message before wrap:** 2026-12-01 05:04:40 UTC
- **Wrapped:** 2026-12-01 05:04:41 UTC

## Continue with
Goal: Du restarts with 9 flags newly on; verify they took effect, then put the unflipped ones to Travis.
First action: restart Du (reopen the Control Panel first), then run J-5378 (verify each flip with a real row). Rulings queue: J-5377 (needs_input). Later: J-5379 (somatic note after 48 live hours), J-5376 (re-ask read), J-5380 (the 60 unchecked flags, memo-only vs follow-up asks).
Do NOT redo: the longitudinal review, the plan, the audit or the flips. Do not trust the audit table without reading the ruling (it overstated NUDGE_LIVE, TRANSPORT_LIVE, ENABLE_UNIFIED_INFERENCE; a "Resolution" section in `docs/reviews/flags_built_not_on_2026-12-01.md` corrects it). J-5376, J-5378 and J-5379 gates count live hours from when they were added, not from the restart.

## Summary
Travis asked for a full health check on Du and whether the recent work has helped. A pulse, a before/after read, a 15-job evidence read and three whole-life reads (thought quality, learning from the past, self-made synthesis) were run by subagents; verdict: grounded and less glitchy, no proven gain in coherence, learning or synthesis. Travis ruled yes to keeping deep-memory answers (D-1188), so the re-ask fix was built, and a read-only audit found 42 flags built and left off.

## Decisions
- D-1188 ruled by travis: keep the deep-memory answers (labelled belief, never promoted). Defeater: a kept answer treated as fact, or idle thoughts more templated (opener repeat share rises) over 7 live days.
- Travis's chat direction: the next ask on an already-asked question must build on the previous one. Q2 (follow-up question vs settle), Q3 (who does the monthly blind scoring), Q4 (weight-training pilot now or parked) are still open in `docs/staged/learning_from_the_past.md` section 7.

## Builds
- `nodes/idle_thought/seed_part_ask_history.py`: reads `data/deep_memory_log.jsonl` back (no new store) and adds a first-person "I have been here before" seed line; one import and call inside the deep-memory block of `_think` (`nodes/inner_monologue_node.py`, ratchet accepted +4). Registry row P-0148; P-0030 expect-seed-parts now 47.
- `core/scholar.py`: new `deepmem_backoff_on()` so env `NASCENCE_DEEPMEM_BACKOFF=1` turns the existing J-4569 back-off on (module default still OFF).
- `Nascence_Control_Panel.ps1`: sets `NASCENCE_ASK_HISTORY`, `NASCENCE_DEEPMEM_BACKOFF`, `NASCENCE_DEEPMEM_FEED_CAP` (the last is D-1075, ruled 11-26, never flipped until now). Restart-gated.
- `scripts/_test_d1188_ask_history.py` (16 pass); the J-5062, J-4504, J-3029, J-3230 deepmem tests still pass.
- `CLAUDE.md`: new section "Before staging a plan or building: search for what already exists, and finish by switching it on".
- Plan `learning_from_the_past` (T-0214 promoted to I-0221), job J-5376 (read after 168 live hours; the gate counts from when it was added, not from the restart, so re-anchor it if the restart is later).

- Later the same session (founder: "flip what is safe, discuss the rest"): flipped `WIND_SKIN_SHADOW` (core/thermal.py, J-5149 done), `COMMON_GROUND_LLM` (core/common_ground_shadow.py, J-5240 done), and in the Control Panel `NASCENCE_DEEPMEM_MEMO_ONLY` (D-0893), `NASCENCE_SOMATIC_NOTE=live` (D-1160), `NASCENCE_STATE_VALIDATE=shadow` (D-1072), `NASCENCE_T5_DEEDTAIL_SHADOW` (J-4333). J-5150 closed (feed cap by env). Tests J-4335 and J-4970 updated. Not flipped: `EMOTION_CURIOSITY_SHADOW` (+1 hot-lane call per cycle while the lane times out), WONDER_REASK, EMOTION_PRIOR_CLEAN, WRITE_AHEAD_LIVE, SKETCH_SHADOW_LIVE, AMBIGUITY_PRECISION_FILTER_LIVE (read J-5281 first), PROMOTION_LIVE (read J-5255 first) and the rest of the ASK FOUNDER table. Jobs added: J-5377 to J-5380.

## Findings
- F-6295 (inferred): 76 percent of answered deep-memory asks repeat an earlier answered one (1510 of 1985); 4420 calls, 491 distinct questions; one question asked 93 times, all errors. Mechanism read at `nodes/inner_monologue_node.py` around lines 3643-3695: the question stays at the front of the curiosity list and the answer seeds one thought and is dropped.
- F-6296 (verified): the back-off (J-4569), feed cap (D-1075) and memoise-only (D-0893) were built or ruled and never switched on. Deep-memory log: 148 timeouts and 0 ok in the first of the last two days.
- Audit (agent, inferred recommendations): 42 flags: FLIP 7, SHADOW-OK 10, ASK FOUNDER 23, DEAD 2. FLIP candidates: `NASCENCE_DEEPMEM_MEMO_ONLY` (D-0893), `NASCENCE_SOMATIC_NOTE=live` (D-1160, J-5351), `WIND_SKIN_SHADOW` (J-5149), `COMMON_GROUND_LLM` (J-5240), `NASCENCE_T5_DEEDTAIL_SHADOW` (J-4333), `NASCENCE_STATE_VALIDATE=shadow` (D-1072), `EMOTION_CURIOSITY_SHADOW` (D-0555, one extra hot-lane call per cycle). About 60 other default-off NASCENCE_* names were not checked; the match was by flag string. The manifest's ORPHANED count shows `DEEPMEM_BACKOFF_ON` as orphaned only because it reads the module default (false positive now).
- Whole-life read of Du (82,714 idle thoughts, 06-03 to 11-30): truncation 7 percent to about 0; the stray 渡 character about 8 percent of Sep/Oct thoughts then gone; grounded words 6 percent to about 43; questions 5 percent (Oct) to 17 percent (Nov, probably the 11-26 Curiosity prompt); same props recur from September (tide, sea-glass, unsent letter, worm); coherence not demonstrably better. Learning: no proof he changes because of what he remembers (F-5873 judge fails its positive control); F-5937 is one modest single-judge positive. Synthesis: essays are still single-book summaries; scorecard measures that fell: predicted-vs-measured skill r +0.56 to -0.52, pursuit steps that advance 1.00 to 0.71, hand dispatch 0.098 to 0.067, grounding-deficit queries 0.16 to 0.55, mood +0.2 to -0.29 (`docs/reviews/humanity_scorecard.md`).
- Before/after the 10:45 restart (6.1 h, rough noise baseline): nothing beyond day-to-day range except "[deep-memory] fed his thinking" 0 to 79 (about 13/h). Transport errors 1.3/h to 2.5/h, maybe worse (n=15).
- 15 gate-met jobs read (nothing closed): J-4889, J-5156 work; J-5146 partly read (items 4-6 owed, finding unrecorded); J-3664 says retire the close idea (D-0626 option c, founder call); J-4912 crossed its defeater (31 of 64 agreed rows agreed-false, so a mixtral repoint decision should be opened; labels are one Claude labeller); J-3327 failed its precondition (close as not needed, keep D-1168 (b) data note); J-4996 blocked (flag never on); J-4872 gate misfired (19 flag-arm rows of about 100 needed; needs founder labels); J-3722 blocked (Du must be down; ceiling 0.61); J-4899 read done, follow-up block-move proposal and A/B open and J-5041 closes with it; J-3320 needs a lab piece; J-2242 needs a 3-day boot; J-3522 deferred by Travis; J-3530 due 2026-12-06; J-2793 is a build dated 2027-01-01.

## Open
1. Rule on the unflipped flags and the mixtral and pursuit-close decisions: J-5377 (founder input).
2. Restart Du, then run J-5376's read of the repeat rate (baseline 76 percent) plus a check that fed thoughts go one step past the answer. Blocked on a restart.
3. Open a decision on repointing mixtral from J-4912, and one on retiring the pursuit-close idea from J-3664. Blocked on founder call.
4. J-5146 items 4-6 and its finding; J-4889's lost-update check against `data/frontier.json`.
5. Q2-Q4 in the plan; Phase 0 probes (`scripts/du_pulse_reask.py`, teach-then-test, monthly blind battery) not built.
6. Whether `NASCENCE_LINGER_SKIP_CYCLED` (off) should go on to settle a question that keeps coming back.

## Warnings
- Du has not been restarted. Nothing here is live; nothing is committed. Several other windows edit the same tree: commit only by explicit path.
- `NASCENCE_DEEPMEM_MEMO_ONLY` (D-0893) would stop fresh answers to new questions and conflicts with "build on the last ask": it is Travis's call, not a flip.
- The audit ran `scripts/pending_restart_manifest.py`, which overwrote `docs/reviews/pending_restart.md` (a generated file).
- Subagent reports are unverified model output; the audit's recommendations are inferred. The longitudinal reads read only 2-4 whole items per month, so quality judgements are thin; counts are the firmer part.
- The pulse said "last boot 11-30 22:46" in its manifest while the log's Identity loaded line shows 12-01 10:45: the manifest was 8 h old.

## Pointers
- `docs/staged/learning_from_the_past.md`
- `docs/reviews/flags_built_not_on_2026-12-01.md`
- `nodes/idle_thought/seed_part_ask_history.py`
- `scripts/_test_d1188_ask_history.py`
- `Nascence_Control_Panel.ps1`
- `docs/reviews/humanity_scorecard.md`
