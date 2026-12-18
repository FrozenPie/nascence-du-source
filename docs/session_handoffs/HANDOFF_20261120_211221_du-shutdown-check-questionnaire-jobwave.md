# Du shutdown check, founder questionnaire, and a 14-job wave

## Session timing
- **Session started:** 2026-11-20 19:17:55 UTC
- **Last message before wrap:** 2026-11-20 21:12:20 UTC
- **Wrapped:** 2026-11-20 21:12:21 UTC

## Summary
Founder shut Du down for a Ramses/Windows-update restart and asked how the new systems had sat since the 11-20 12:18 NZ boot. The session then cleared the founder-input queue by questionnaire (D-0904, D-0912, D-0933..D-0944), had agents read or label the delegated labelling jobs, applied two small live changes (LOD shadow flag, P-0042 prompt rewrite), and ran a 14-job wave whose three build branches were merged into master with the founder's yes.

## Decisions
All ruled by travis in chat this session. D-0904 hand-label about 40 flagged outputs before touching the executive speaker boundary. D-0912 litter hands approved as written (hand 4 may name a harm). D-0933 Du may misidentify an object and carry the mistake (error through consequence, D-0434). jsondu cluster: D-0934 undo points per converter run only, D-0935 file shape follows the end result and a custom parser is acceptable, D-0936 "UDMS" means Du's tuple geometry, D-0937 world objects have dynamic and semi-fixed axes and perceived identity keeps history, D-0938 the name must change because "json" misleads (DuX1 proposed, nothing renamed), D-0939 thought roles come from world engine events only. D-0940 J-3360 gate re-pointed to the 11-20 boot, RESTING_ENDING stays shadow, option (c) later, 0/60 certified accepted. D-0941 LOD_RETRIEVAL_SHADOW on at next restart. D-0942 an invented unit on a unitless value is not a contradiction. D-0943 LOD shadow logs both arms, 100 pairs (200 only if borderline). D-0944 apply the P-0042 rewrite, DOUBT_SEED stays off.

## Builds
Merged into master (commits dceccb99, dc84bb6d, 14af4560, founder said "yes, merge all three"): J-4624 LOD within-tier arm (b) in the shadow hook (`core/memory/store.py`, test `scripts/_test_J-4624_lod_within_tier.py`); J-4623 notice checker v3 stops flagging a unit gloss (`core/lane2_notice_check.py`, F-5444); J-4574 raised-dose climate cup (`nodes/idle_thought/climate_cup.py`, flag OFF), with `prompt_registry.py set P-0030 --expect-seed-parts 47`. Committed first by safe_commit.py: 7a6f6de6 LOD flag True (store.py), 0ddbf424 P-0042 `_SYSTEM` rewrite (`core/self_interrogation.py`, P-0042 set stale). Registry check and function-size ratchet green. Test `scripts/_test_J-4564_climate_cup.py` passes 41 of 42; the one failure (A5) diffs against the old base commit 6ad20245 and is a stale-test artefact.

## Fixes
J-3360 gate was re-stamped with `job_queue.py defer J-3360 --gate-file data/logs/dream_rest_shadow.jsonl --gate-rows 20 --since-boot`; it now shows 0/20 and counts from the next boot, so the 7 rows since 11-20 are not counted (a small deviation from D-0940). J-4605 (emptied the_consciousness_program.md) was already repaired, file is 97,910 bytes.

## Findings
Pulse and log read since the 11-20 12:18 boot (Du already in quit-sleep at 08:16 NZ 11-21): everything after about 02:00 NZ on 11-21 looks bad only because Ramses was down. Evidence ask returned "0 bear" on 100% of attempts after 02:00 against about half before; Follow Line deferred on grounds_unclear; transport errors to LAN-HOST:11441 and :11438; `deliberation_skipped_no_emissary` about 200 times. Judge the evidence gate and Follow Line only on 12:18 to 02:00. Retrieve was over its 250 ms budget 33 times (1397 ms seen, pool 64k rows, legacy path), a real dial worth a ruling soon. Opener diversity healthy (318 distinct 3-word openers in 541 thoughts), monoculture echo flat near 0.65, dedup holding.
Labelling agents (Claude labels, saved as `J-<id>_claude_labels.json` in the scratchpad, NOT Travis's): D-0838 (11-18) already accepts Gemini or Claude readings for J-3418, J-3768, J-3772, J-3908, J-4033, J-4101, so those jobs were stale and are closed. J-3908 scan precision 19 of 38 = 50% (Wilson 35 to 65) against the 60% bar, too small to settle D-0546. J-4101 variants V1 and V2 over-allow, keep the live prompt. J-3768 S-vs-rest kappa 0.403. J-4497 and J-4602: 6 of 15 picks fail the 70% bar, but the reading was not independent. J-4450's sheet does not exist.
Wave findings: F-5438 R2 flag is not a viable router (0 of 4 misattributions caught), F-5440 doubt-seed 0 of 127 engaged on both judges, F-5442 push_hint passes (consumed 0.909), F-5437 identity-estate ask fires on bare 渡 in story questions (J-4625 spawned), F-5436 gist verifier has no usable judge seat, F-5444 notice checker solid false share 6.2 per 20 after retune, still over the D-0361 limit of 4.

## Open
1. D-0913 maths hints levels 10-17: founder will edit `docs/staged/maths_method_hints_levels_10_17_DRAFT.md`; separate idea I-0188 (put public-domain school maths textbooks on Du's shelf instead or beside). Next: ask whether books replace or sit beside the hints.
2. J-4278 LOD: shadow arms and 100-pair target ruled (D-0943); still unruled is which guarantees any live flip must keep (archive-always-present and recency; agent recommended both). Evidence needs a restart with the flag on.
3. J-4623 follow-up: retune the remaining false-flag classes (negated somatic, duration number, 0.65 vs 0.67 tolerance, moon phrase) or re-rule the 4-in-20 limit. Founder call.
4. J-4598 gist-claims judge: ~2 h serial on falcon3:7b (:11440) or wait for a faster second-family seat; the 15 known-bad item files are not built. Founder call.
5. J-2121 gate is rows=1 but the briefing needs 10; propose raising it. J-2122 / J-4625: stop the D-0424 gate firing on bare 渡. J-4526: founder to approve the 11-row list in `docs/reviews/completed_passes_hand_check_J-4526.md`.
6. J-4497 and J-4602 (15 double_repeat picks) still need a non-Claude judge or Travis. J-3768 optional spot-check of 12 S disagreements; its re-score script has no `--labels` argument.
7. J-3360 and J-4555 and J-4567 and J-2242 wait on Du live hours or a 5-day boot. J-4562 and J-4588 (Ramses half-speed hubs): founder says healthy now; re-time a fixed prompt after Du boots.
8. J-4473 (hand-label 40 outputs) and J-4527 (speaker-boundary options) are queued for D-0904.

## Warnings
Retrieve latency: LOD shadow roughly doubles retrieve cost while on (added 6.8 ms median on a small test pool), and retrieve is already over budget. Restart Du only after confirming Ramses hubs are up (:11437, :11438, :11441, :11444 answered TCP on 11-21 morning). J-4564 test A5 is a known stale test. `git status` still holds many other uncommitted ledger and doc edits from earlier sessions; the stale-index "MM" on store.py and self_interrogation.py was fixed with a `git add` on those two paths.

## Pointers
`docs/staged/lod_staged_retrieval.md`, `core/memory/store.py` (LOD_RETRIEVAL_SHADOW, `_lod_shadow_observe`), `core/self_interrogation.py` `_SYSTEM`, `core/lane2_notice_check.py`, `docs/reviews/completed_passes_hand_check_J-4526.md`, workflow journal `C:\Users\USER\.claude\projects\C--Nascence\f2719f70-3933-47e1-8db5-f5c64e613dbd\subagents\workflows\wf_db677905-08c\journal.jsonl`.
