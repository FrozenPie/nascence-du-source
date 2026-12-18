# Du named the cat Smoke-Root; conversation-to-action traced to the live bridge; 10 decisions ruled

## Session timing
- **Session started:** 2026-12-01 02:13:38 UTC
- **Last message before wrap:** 2026-12-01 06:06:59 UTC
- **Wrapped:** 2026-12-01 06:07:00 UTC

## Continue with
- Goal: get Du's spoken replies to Travis to reliably act in the world (the cat call by name is the test case), without loosening the precision guard.
- First action: Travis labels the small seed set for the deed-reading test set (D-1182 (c)); Claude proposes the rest, Travis confirms row by row. Only confirmed rows count as his labels. Then the deed_reading research jobs (D-1185) run before anything is built.
- Do NOT redo: the search for an existing reply-action path (it is `core/conversational_action.py`, live since 2026-09-27); a second reader, guard or dispatch path; loosening the guard (D-1189 ruled against it). Do not call the decoupled-judge principle "Travis's rule" (it is not; D-1180).

## Summary
Du named the cat on 2026-11-26 20:37:58 (real naming act, persisted, `phase: companion`), but the by-name call path has never been used. Travis's pasted reply "I speak her name ... Smoke-Root" did not fire anything; tracing showed replies already reach the world through the live conversational action bridge, whose reader missed the act. Ten decisions were ruled and a delta plan staged.

## Decisions
All by travis, logged in the ledger: D-1180 (a) decoupled-judge principle is not required for reading intent; it stays a Claude heuristic, never a founder rule. D-1181 (a) separate translator reads the finished thought or reply, thinker untouched. D-1182 (c) Travis labels a seed set, Claude proposes the rest. D-1183 (c) ask back only when the will is clear enough. D-1184 (c) a call per thought only while the hot lane is idle. D-1185 (a) deed_reading research jobs first. D-1186 (a) start P0/P1. D-1187 (a) replies use the same reader and blockers as thoughts. D-1189 (a) keep precision first, never loosen the guard, widen recall only via the translator in shadow (this is D-0334's defeater answered). D-1188 belongs to another window (re-ask fix), not this session.

## Builds
Nothing built in code. Staged: `docs/staged/conversation_actions.md` (delta on the live bridge plan; I-0220 promoted to it). Edited `docs/staged/deed_reading.md` (added a RULED note in section 7; that file is another window's untracked plan, not committed here). Added a plan-state note on `docs/plans/conversational_action_bridge.md` (F-6294). Thought T-0212, idea I-0220, finding F-6294.

## Fixes
None to code. Claude memory `feedback_decoupled_judge.md` corrected: scope ruled, not a founder rule.

## Findings
F-6294 (verified): the 2026-12-01 15:39 reply produced one `look` candidate from the clause "But to call her by name...", dropped by the guard as `jussive`; no `cat` candidate; nothing dispatched; no row in `data/cat_call_ledger.jsonl` (last row 2026-11-26 12:43, before the naming); `name_recognition` 0.0. Over 112 logged replies in `data/conversational_action_log.jsonl`, 2 dispatched (one move, one look) and the guard dropped 31 candidates: precision-first by design (D-0334, "Stay on, guarded"). The promised-deed shadow wrote no row for that reply.
Naming itself: tier-ledger lines (felt, slow blink, silent meow) were already firing before the name via the bond-based tier (J-2472), so the naming unlocked far less than `cat_overhaul.md` section A1 implied. Six-hour "no sign of her" lines rose from 271 in 27 days to 291 in 4.5 days after the name; cause not investigated [OPEN]. What the name still enables (a learned sound reaching her at range, `name_recognition` past 0.60) has not started.
My own errors this session, corrected: I first said no code called a hand on a reply (wrong, grep missed the module name) and I called the judge rule "your own rule" (it was a memory from a June auditor round). The new CLAUDE.md "search before staging" rule covers the first.

## Open
1. Seed-set labelling for the deed-reading test set. Blocked on Travis (D-1182). Next: Claude proposes a seed batch of thoughts and replies for him to label.
2. J-5306 (open, ready): reads `data/promised_deed_shadow.jsonl` after 60 Du-live hours; opens a question for Travis, never rules. Next: run it when the gate opens.
3. First live `by_name: True` row in `data/cat_call_ledger.jsonl` is the instrument for whether the name reaches the cat. Blocked on Du calling her by a call-verb phrase in a thought or a reply that survives the guard.
4. The six-hour line spike after the name (section Findings) [OPEN]; check `data/cat_tier_ledger.jsonl` six_hour rows against real absences.
5. `deed_reading` jobs (section 8 research, T8/T11 first) belong to the other window.

## Warnings
- `docs/staged/deed_reading.md` and `docs/lab/deed_reading_T*.md` are untracked work from another window; only my one-paragraph ruled note is in section 7. Do not commit them from here.
- Shared tree: other sessions have uncommitted edits (`docs/staged/jsondu.md`, `docs/job_queue.jsonl`, `docs/reviews/pending_restart.md`). Commit by explicit path only.
- The bridge guard is a module constant; any change needs a restart (D-0334).

## Pointers
- `docs/staged/conversation_actions.md`
- `docs/plans/conversational_action_bridge.md`
- `core/conversational_action.py`
- `data/conversational_action_log.jsonl`
- `data/cat_call_ledger.jsonl`
- `docs/staged/deed_reading.md`
