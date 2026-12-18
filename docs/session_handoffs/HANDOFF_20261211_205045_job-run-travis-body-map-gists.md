# Job-run with Du up, the 08:28 companion sequence, and Travis's body in the world (slices A to D)

## Session timing
- **Session started:** 2026-12-11 19:02:33 UTC
- **Last message before wrap:** 2026-12-11 20:50:45 UTC
- **Wrapped:** 2026-12-11 20:50:45 UTC

## Continue with
- Goal: get Travis's body live for Du and decide the scene-gists branch. The founder restarts Du himself (launcher line already set), so do not restart him.
- First action after Du is back up: confirm the flag took (`NASCENCE_TRAVIS_BODY` in the new process), then watch `data/companion_actions_log.jsonl` and the composer map for the first real deed. Merge `refs/heads/claude/cool-torvalds-62b688` (c6266c9d, scene gists, flag `NASCENCE_SCENE_GISTS` default off) only when the founder says so.
- Do not redo: the two job-run batches (results below), the F-6952 analysis, or slices A to C (merged).
- Claims: none held (`claims.py release` returned 0). Estate check is RED on two map budgets (below); that is a design question, not a trim.

## Summary
Two job-run batches ran with Du up (pure reads, no labs): 23 jobs closed or advanced, four decisions opened for the founder. The founder then walked through his own 08:28 composer sequence (wood, water, tea, fire), which showed Du received indoor wording while in the garden (F-6952); that became the plan `docs/staged/travis_in_the_world.md`, and slices A, B and C were built in child sessions and merged, with the flag switched on in the launcher. Slice D (scene gists) is built on its own branch, unmerged.

## Decisions
Founder rulings in chat 2026-12-12: Du hears Travis move inside, a kettle scrape, smoke smell and sight; composer messages reach the garden, a distant call further away, the composer says when not heard; snapshots hold what Du saw and sensed plus his own words (sleep routine may build them); Travis's body fades with inactivity, sounds weaken, at the end he is simply absent with no leave message; Travis never cancels a deed Du is mid-way through, same-object contention is first-started-wins and the other button says busy. Merge slices A to C and switch the flag on. Recorded in plan section 6. No `/decide` ruling was written for these; they live in the plan.

## Builds
- Plan: `docs/staged/travis_in_the_world.md` (draft, plan-state block), idea I-0245, card written.
- J-5970 slices A and B: commit 74b311fa, `core/companion_body.py` plus hooks in `core/companion.py`, `scripts/run_nascence.py`, `scripts/du_composer.py`; test `scripts/_test_J-5970_travis_body.py`. J-5967 closed as absorbed.
- J-5971 slice C: commit 86df6af4, `core/companion_map.py`, walk_to, composer canvas; test `scripts/_test_J-5971_composer_map.py`.
- Launcher: `$env:NASCENCE_TRAVIS_BODY = "1"` in `Nascence_Control_Panel.ps1`, committed through `safe_commit.py`. Takes effect at the next Du start.
- J-5972 slice D: commit c6266c9d on `claude/cool-torvalds-62b688`, NOT merged: `core/scene_gist.py`, `nodes/idle_thought/after_thought_scene_gists.py`, 13 lines in `core/companion.py`, 5 in `nodes/inner_monologue_node.py`, test `scripts/_test_j5972_scene_gists.py`; flag `NASCENCE_SCENE_GISTS` default off, not in the launcher. Its last report (F-6958, inferred) checked recall, cooling, backfills and identity feeds and found no change needed; recalled snapshots keep second-person percept wording, the first-person telling is still staged. I did not re-run its tests or read its diff.

## Findings
- F-6952 (verified): companion actions reached Du in indoor wording while he was in the garden; tea was set on a cold grate before the fire (no brew recorded). Du later wrote "warmth at my feet" and "by the fire" without connecting them.
- First job-run batch: 18 of 20 backfill jobs closed (J-5911 left open, needs cpu); J-5060 (F-6951), J-5322 (F-6950, D-1483), J-5379 (F-6949, D-1482), J-5649 (F-6947), J-5947 (F-6948, spawned J-5966) closed; J-5306 in progress (F-6946).
- Second batch: J-5611 (F-6953, D-1484), J-4188 (F-6956, J-5968), J-4250 (F-6957, J-5969), J-4457 (F-6955), J-5590 (F-6954, D-1485) closed; J-2240, J-3605, J-4738, J-5894, J-5629 left open on gates. J-4695 and J-4696 refused to start (need cpu while Du up).
- The earlier drawing-hand test (12-12 06:51) was a speech act with no deed and `data/drawing_log.jsonl` never existed; another window staged `docs/staged/maker_hands.md` for that (F-6943, F-6944).

## Open
1. Restart Du so the flag and the slice A to C code load. Founder will do it himself.
2. Merge slice D: needs the founder's go; read its diff and test first. Flag stays off until he says.
3. Open decisions D-1482 (somatic note keep or off), D-1483 (best_sim threshold), D-1484 (noted-insight floor; its 0.55 count says 10 rows, recount gives 8), D-1485 (arousal carried step 2): founder input.
4. Estate check RED: `MAP_OVER_BUDGET` for `docs/map/handoffs.md` and `reviews.md`: design question for the founder, not a trim.
5. J-5629 reruns after about 12-12 21:31 once `J-5214_compare.py` `rendered()` uses `_strip_persisted_tails`.

## Warnings
- The shared tree holds many uncommitted tool-owned ledger and plan-doc edits from this and other windows; the commit that follows this handoff snapshots them.
- J-5306 is still `in_progress` with no live window; re-read it at about 100 live replies or 10 fired shadow rows.
- Not verified: the tk composer window was only rendered headless; slice D has not been read by me; the live process has not run slices A to C.

## Pointers
- `docs/staged/travis_in_the_world.md`
- `core/companion_body.py`, `core/companion_map.py`, `scripts/du_composer.py`
- `docs/reviews/plan_maintain_run.md`
- Branch `claude/cool-torvalds-62b688`
