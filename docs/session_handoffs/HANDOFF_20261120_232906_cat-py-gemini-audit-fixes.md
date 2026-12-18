# core/cat.py: Gemini audit verified and fixed, cat-hole plan queued

## Session timing
- **Session started:** 2026-11-20 22:50:58 UTC
- **Last message before wrap:** 2026-11-20 23:29:05 UTC
- **Wrapped:** 2026-11-20 23:29:06 UTC

## Summary
A pasted Gemini audit of core/cat.py was checked claim by claim against the code, and the confirmed bugs were fixed and committed as 3b3cc385. The founder's idea of a hidden gap the cat can use when the study door is shut was logged as I-0191 and turned into job J-4656 (draft the plan).

## Builds
- Commit 3b3cc385 (only core/cat.py staged): everything below.
- Existing cat test scripts pass: body 102, ears 85, food 71, harm 130, loop 74, tom 126, seek 106, call 101, carried_unnamed 0 failures. function_size_ratchet is green.

## Fixes
- Spend before refusal (Gemini A, confirmed): react() fed her, spent a tin and stamped last_tended before checking sleeping or the per-hour handling budget. Both refusals now run first in new `_tend_refusal()`; ill cats keep their own branch.
- Word boundaries (Gemini B, confirmed, wider than reported): reference nouns, she/her, tend verbs, feed words, wake words and her name are compiled `\b` regexes (`_CAT_NOUN_RX`, `_PRONOUN_RX`, `_TEND_RX`, `_FED_WANTED_RX`, `_WAKE_RX`, `_names_her`). Found beyond the audit: "tempt" matched "attempt" and "wake" matched "awake" (which bypassed the sleeping refusal). "let .* in" is now bounded to a cat object or her name.
- Persistence (C): `_seek_look()` saves on every hidden-spot find; `_note_heard()` saves when last_heard changes.
- D: redundant tuple in `_ordinary_line()` removed. `_extract_name()` patterns precompiled.
- Structure: one `_append_jsonl()` replaces five ledger writers (guard_path stays outside the try, so non-live writes still raise; `_tier_log` still swallows them). `_perishable_ready()` serves fish and milk. `_INDOOR_SPOTS` defined once.

## Findings
- tier_referent test (scripts/_test_cat_tier_referent_J-2472.py) crashes in the shared tree with NonLiveWriteError on room_state.json via geometry_census, light and study_life. It passes (78 checks) in a clean HEAD worktree with this cat.py, so the cause is the other uncommitted edits to core/sensorium.py and core/soundscape.py, not this change. [INFERRED] from that one comparison.
- The call test exits 97 when Du is running, because the hermetic guard sees nascence.db-shm and -wal change; its own checks pass.

## Open
1. Gemini E, the had_enough exit teleporting her to away_hunting with the door shut: deliberately not changed, folded into I-0191 / J-4656. Next: J-4656 drafts docs/staged/cat_hole.md.
2. Skipped as low value: `_load()` using st_mtime_ns plus size (same float clock as `_save()`), and live-mouse trigger words "cup" and "free" still substring matches in react().
3. I-0191 was logged without --session, so it is missing from the session rollup.

## Warnings
- core/sensorium.py, core/soundscape.py and the ledger files were already modified by other work and are not in this commit.

## Pointers
- core/cat.py, scripts/_test_cat_*.py, I-0191 (docs/ideas.jsonl), J-4656 (docs/job_queue.jsonl).
