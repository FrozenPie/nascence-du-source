# Cuts everywhere: shared clip helper, 10-bucket sweep, blind review packs, rulings, Control Panel stop fixed

## Session timing
- **Session started:** 2026-11-23 05:26:53 UTC
- **Last message before wrap:** 2026-11-23 09:17:27 UTC
- **Wrapped:** 2026-11-23 09:17:27 UTC

## Summary
Travis asked for the two carry-over jobs (the item-d shadow env var, D-1020/D-1021), then we cleared his founder questions and built blind review packs; reading the curiosity pack he saw half-sentences in the prompt, which became a sweep that replaced hard slices of prompt text with one shared helper across about 65 files. Du is down and not yet restarted; Travis is starting him from Control Panel option 1. Everything is committed (d30cb44b, 5636dd55, 034dc5e0); nothing is pushed.

## Decisions
- D-1020 (Ignition Promotion): option A, write a shadow-first build plan. Ruled by travis in chat. Job J-4941 writes the plan. Nothing flipped.
- D-1021 (Arousal into carried affect): option A, write a shadow-first build plan that starts with the missing stratified regime-shadow read and a ceiling on held-arousal cycles. Ruled by travis. Job J-4942 does the read and the plan.
- D-1028 (stale-patch cue, from J-4922): keep gathering, the 5% line stays until J-3698 reports. Opened and ruled by travis in the same pass.
- D-1022 to D-1027 opened (not ruled): the six jsondu memory-tier questions from `docs/reviews/jsondu_memory_tiers_2026-11-22.md` section 7 (fold moments, cold archive authoritative, derived-embedding visibility, light/shadow events, quantisation, is cold forever). Waiting on travis.
- J-4673: travis said yes to restating the Butlin table to the stricter reading. I added a "Standing reading" note under the section 4 table of `docs/plans/the_consciousness_program.md`; the AST-1 row was deliberately not restated (see Open).
- Stale-patch cue spec stays as is ("..." at 120); expression.py cut handled by me, see Fixes. Both were travis's "fine".
- Travis said commit it all and see what happens; I committed everything except the `public_repo` submodule pointer and two `.bak_closeout` files.

## Builds
- `core/text_clip.py`: `clip_sentence(text, limit)`, moved unchanged from `core/letters.clip_at_sentence` (letters still has its own copy; J-4955 folds it). Test `scripts/_test_text_clip_curiosity.py` (10 checks).
- Curiosity node: themes 70 to 200 chars, study snippets 220 to 320, both cut at a sentence end with an ellipsis. Cause was `_THEME_LINE_CHARS = 70` plus word-boundary trim (J-2846), so Du saw "I am asking how internal conflicts within a bee colony affect their". Three older tests updated deliberately (`_test_J-2846_curiosity_hygiene`, `_test_theme_dose_j2186`, `_test_J2995_dwell_release_rows`, `_test_J3188_own_answer_label`).
- Ten bucket jobs J-4945 to J-4954 (about 190 prompt-bound slices in 60+ files), findings F-5607 to F-5616. Limits kept except journal impulse 160 to 400 and curiosity_worth agenda 80 to 200 (both from real length data, J-4951). A new census `scripts/cut_census.py` with ratchet baseline `docs/cut_census_baseline.json` (346 down to 137; `--check` before ending any session) and a new CLAUDE.md section "Never hard-slice text that a model will read". Report `docs/reviews/cut_census_2026-11-23.md`; plan `docs/staged/cut_everywhere.md`.
- Blind review packs: `docs/lab/J-4875_blind_pack/` (20 curiosity items) and `docs/lab/J-4584_blind_pack/` (3 tiebreak-overruled wisdoms plus 6 controls), scorer `docs/lab/J-4875_J-4584_score_blind.py`, findings F-5604, F-5605, F-5606.
- `NASCENCE_SATISFACTION_NORM_SHADOW = "1"` added to `Nascence_Control_Panel.ps1` (item-d shadow now logs at next boot).
- `scripts/jsonl_drop_rows.py` (dry run by default, backup, atomic rewrite, refuses while Du runs).

## Fixes
- `Nascence_Control_Panel.ps1` Stop-Servers (option 4), found by a live start/stop test: it never stopped the HUD or the Composer, would pull servers from under a running Du, and ollama came straight back after a kill because the Ollama tray app (`ollama app.exe`) respawns it. It now stops the tray app first, stops the HUD and Composer, asks before stopping under a live Du, and ends by checking that nothing is listening. Verified: nothing listening and no ollama process after Stop.
- `scripts/test_commitment_ledger_race.py` leaked 5 fixture rows (cycle_id race-a, race-b, race3-*) into the live `data/logs/done_when_second_call_shadow.jsonl` and made a real mixtral call. Test now redirects `done_when.SHADOW_LOG` and stubs `core.model_client.call_node_json`; rows removed (177 to 172, backup `.bak_20261123_220923`), J-4957 done. Three call-record rows remain in `llm_calls.jsonl` and `thought_station_log.jsonl` (harmless).
- `core/expression.py` (hum, whistle, sing): the 40-char phrase spliced into Du's deed line now ends on a whole word, no ellipsis.

## Findings
- F-5606: Travis's own blind labels on the J-4875 pack agree with the first labeller on 10/20 (kappa 0.24). He rates more generously (13 good, 4 borderline, 3 bad); the first labeller was stricter. All three model reviewers also disagree with the first labeller on 7 to 9 of 20 (Claude 13/20 agree, reviewers A 11/20, B 12/20). So the J-3465 control60 labels, and the 0.951 overlap AUC in F-5548 that rests on them, are not reproduced by any second labeller. AUC has not been rescored against Travis's labels.
- F-5605: on J-4584 all three model reviewers and Travis read W04 (a contested wisdom) as unsupported; the two new reviewers rated 0 of 3 contested wisdoms supported, my agent 1 of 3, and the controls matched 6/6 and 6/6 (4/6 for my agent). The tiebreak looks lenient on abstract wisdoms; n=3, not a calibration.
- The curiosity "Recent themes" are Du's own earlier questions (perception summaries) fed back, cut to stubs. Travis suspects they prime the question (Q01 bees, Q02 the name 渡). Untested; J-4943.
- The census missed some slices (a variable slice in lane2.py, one in inner_monologue `_search_works`, one in grounding_injection) so the CLAUDE.md rule binds even where the tool is silent.
- F-5617 records the worktree battery: 47 tests in a pre-session worktree (767034a0) vs d30cb44b, zero regressions, 8 fail identically in both (J3283, J3183, J3104, J-3086, J3156, signature_overmatch, J-3052, J-3077), 11 new cut tests pass. Corrections to earlier counts: F-5609 should say 20 sites, F-5610 about 22.
- J3156 pins `seed_parts.append` at 45 but the file has 46; predates this work [INFERRED from the agent's note].

## Open
1. Restart Du from Control Panel option 1 and watch the first hours. Verified before handoff: option 1 starts ollama, hubs :11439 :11440 :11442 :11445, supervisor and HUD; Stop is clean. Everything is currently stopped. First boot carries many changes at once (cut sweep, soundscape MIX_SHADOW, three hands, item-d shadow); `python scripts/pending_restart_manifest.py` lists them (11 commits, 37 flags, 28 "orphaned" not yet read).
2. J-4941 and J-4942: write the Ignition Promotion and Arousal build plans (D-1020, D-1021).
3. D-1022 to D-1027 (jsondu questions) and D-1005 (CPU budget) are open for travis. J-4924 still has the 43.9 KB plan-state cap choice and the moments backup refresh.
4. J-4943 (do the theme stubs prime curiosity), J-4944 (scene prompts assert things Du may not have, e.g. a whittled stick), J-4955 (fold the clip helpers), J-4956 (study titles stored already cut at about 50 chars): all ready, none started.
5. J-4875 and J-4584 stay open; the packs are ready for GPT/Gemini. Rescore AUC against Travis's labels. J-4576 (Gemini replies for the J-4362 packs) unchanged.
6. The AST-1 row of the Butlin table still says Present; the attention-schema shadow equals the persistence baseline (78.4%) and ROADMAP calls it DEAD. Needs its own founder call.
7. Left for a follow-up: `essay_lesson._reduce_notes` still has an unflagged `b[:6000]`; `core/self_efficacy.py:81` caps the logged claim at 120 at write time; 3 stored-record slices in `nodes/dream_node.py` left as is.
8. `test_wake_on_human` had a NonLiveWriteError on position.json in the live tree but passes in a worktree [OPEN, cause unexplained]. `data/_lab` is 19 GB (older runs, not cleaned); two sandboxes from tonight were still held open.

## Warnings
- Du must be down before `jsonl_drop_rows.py --apply` (it refuses otherwise).
- Do not read `data/logs/done_when_second_call_shadow.jsonl` as clean history before 2026-11-23 22:09 local without knowing the 5 race rows were removed.
- Stopped Ollama tray app: it will not be running until relaunched from the Start menu. Options 1 and 2 start ollama themselves with `launch_servers.ps1`'s env (MAX_LOADED_MODELS=1, keep-alive 2h); previously the tray-started copy did not adopt those, so first boot holds the hot model slightly differently.
- Several tests refuse or misbehave in the shared tree (hermetic guard, lab collisions, a blocked embedding download). Run them in a throwaway worktree as in the project CLAUDE.md.
- The `public_repo` submodule pointer was already modified before this session and is not committed. A stray `python -m pytest tests` run from another window started 22:08 local; not mine.
- Prompt-registry rows for every changed prompt are marked stale ("cut fix J-49xx"); the prompt registry check is green.

## Pointers
- `docs/staged/cut_everywhere.md`, `docs/reviews/cut_census_2026-11-23.md`, `core/text_clip.py`, `scripts/cut_census.py`
- `docs/lab/J-4875_blind_pack/`, `docs/lab/J-4584_blind_pack/`, `docs/lab/J-4875_J-4584_score_blind.py`
- `docs/reviews/regulatory_loop_candidates.md` (D-1020, D-1021), `docs/reviews/jsondu_memory_tiers_2026-11-22.md` (D-1022 to D-1027), `docs/reviews/pending_restart.md`
- `Nascence_Control_Panel.ps1` (Stop-Servers, Full-Start), `scripts/launch_servers.ps1`, `scripts/supervisor.py`
