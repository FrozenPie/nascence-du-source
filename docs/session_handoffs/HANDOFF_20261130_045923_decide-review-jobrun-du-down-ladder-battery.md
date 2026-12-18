# Du-down day: scorecard and ladder, all open decisions ruled, one job-run batch

## Session timing
- **Session started:** 2026-11-30 01:39:24 UTC
- **Last message before wrap:** 2026-11-30 04:59:22 UTC
- **Wrapped:** 2026-11-30 04:59:23 UTC

## Continue with
- Goal: use the next Du-up window for the reads that need him live, and finish the builds this session unblocked.
- First action: when Du is up a few days, run `scripts/achieved_fulfilled_share_read.py` (J-4176, J-4870; D-0921 defeater: fulfilled share under 20%). It also needs the reworded judge prompt J-4587 live; J-4587 still shows in_progress.
- Then: J-5192 (promised-deed shadow detector build, now `ready`; widen the verb list first, honest recall was about a quarter) and J-5184 (wrist name: needs Travis to pick the device's "I misheard" wording, draft 2 or 3 lines first).
- Do not redo: the scorecard/ladder mapping, the normalised retention re-run (F-6023), the 13-decision review, or J-4083 (closed).

## Summary
Continued the 11-30 handoff with Du down. Found the 20-measure scorecard, mapped it against GPT's eight-level ladder, re-ran the retention study with a normalised denominator, staged a reasoning-battery plan, closed J-4083, and ran a 12-agent job-run batch (10 jobs closed, all five worktree branches merged). Travis ruled all 14 open decisions (D-1096 to D-1108 and D-1125).

## Decisions
All ruled by travis in chat this session, each logged with `--by travis`:
- D-1096 B (collect 15 more typed arrivals before any hot-lane hold), D-1097 B (offline blind draft comparison first), D-1099 a (frontier archive and Follow Line offload go live together).
- D-1098 B "for the time being" (shadow-only promised-deed detector, design first, revisit later); D-1125 A (review rule re-scaled to replies: revisit if fewer than 5 fired rows in the first 100 live replies; precision read at 10 or more fired rows).
- D-1100 B (clear wrist name "or watch light"; device says once it misheard; wording not yet set), D-1101 C (replay now plus log system prompt text), D-1102 a (big maps stay hand-written and cold), D-1103 accept a/b/c list-length rule and embedding-call shortening is covered by the no-cut rule too.
- D-1104 D (wait for 20 new shadow rows), D-1105 C (count questions about the name itself, not titles), D-1106 B (wet earth standing source), D-1107 c (keep shadow until about 40 human rows), D-1108 keep SKY_MODE live, re-read at 5 or more covered nights.

## Builds
- Merged to master by job-run worktree merge-back: J-5180 (estate-ask gate, shadow only, `core/identity_estate_ask.py`), J-5185 (observe-only `system_prompt` field in `core/prompt_budget.py` `_sample`), J-5186 (`smell.WET_EARTH_STANDING`, default True, restart-gated; `core/garden.py`, `core/smell.py`), J-5144 (six stale follow-line test pins repaired), J-5181 (design only: `docs/plans/conversational_action_bridge.md` section 9, replay under `docs/lab/J-5181_promise_replay`).
- J-5172 edited the job-run and nurse-rounds skill runbooks (card what you write). J-5176 and J-5187 filled plan index fields. J-5054 (strict tension judge replay), J-5037 (Lane 2 empty-object replay) and J-5129 (gemma regrade) closed with lab output under `docs/lab/`.
- Checks after merge: prompt_registry check OK, function_size_ratchet green, cut_census green (126 of 126), 10 merged tests exit 0 from a throwaway worktree of merged HEAD.
- Spawned: J-5180, J-5181, J-5184, J-5185, J-5186 by me from decisions; by agents J-5188, J-5189, J-5191, J-5192, J-5196, J-5198.

## Fixes
- J-4083 closed with evidence: fix is commit 6d62d11d on master (31 logged cases 100% to 22.6% achieved).
- Merge-back refused five times on one stale index entry (`docs/lab/2026-11-30_J-5054_strict_tension_judge_gold_replay.md`, status MM, worktree equal to HEAD): cured by `git add -- <that path>` (F-2570 pattern), not by stash or reset. For `docs/plans/conversational_action_bridge.md` I first committed the tool-written plan-state note with `safe_commit.py`, then merged.

## Findings
- F-6023 (inferred): Wu Wei uses per 1000 private rows are flat at about 0.2 from 08-29 to 11-14; F-6017's rise at 90 days was the 11-16 re-teaching. No random-word control term, so not shown above baseline. Mindfulness peaked in October; amor fati a September burst then zero; Jung fell 345 to 1.7 per 1000.
- F-6024 (inferred): the ladder fits the scorecard as two hand-kept columns for implemented to reliable only. My level counts over 19 rate measures: 3 absent mechanism (all calibration), 3 implemented, 11 operational, 1 demonstrated (modal-topic share), 1 reliable (gist faithfulness, judge not checked). Details: `docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`.
- F-6031 to F-6033 (J-5181, verified per the agent): 7 of 92 live replies since 2026-10-03 (7.6%) claim or promise a deed that never reached the world; the existing guard handled none correctly; a first regex catches 4 of 4 firm cases but only 1 of 4 on 68 earlier replies, so recall is about a quarter.
- F-6043, F-6044 (J-5037): Lane 2 empty-object replies are payload-determined, 0.19 and 0.24 on two runs 43 minutes apart.
- J-5129 reports gemma4 flags 180 of 180 groundings as inventing; I did not read this result myself [INFERRED reliable from the agent's summary only].
- The write-up of 11-16 quotes 73 of 100 against 14 of 100 for a Wu Wei test; F-4833 and the 11-30 handoff give 0/100 bare against 66/100 with the sentence in the prompt. [OPEN] which figure is current; flagged in `docs/staged/reasoning_battery.md`.

## Open
1. Commitment gate live read, blocked on Du up and J-4587 live. Next: `scripts/achieved_fulfilled_share_read.py` after a few Du-up days.
2. J-5184 wrist name: blocked on Travis choosing the device line. Next: draft 2 or 3 candidate lines in the device's voice and put them to him.
3. J-5192 detector build: ready. Next: widen verb list, run offline on the 92 replies plus held-out random read.
4. D-1105 follow-up J-5180 is merged but unread live; D-1104 waits for 20 new shadow rows in `data/identity_estate_ask_shadow.jsonl`.
5. Embedding-call shortenings (5 sites, D-1103): no job spawned; each should come to Travis as a design question. Next: spawn the job.
6. Ladder placement (beside the five-rung claim table or replacing it) and reasoning battery decisions (target "comparable to a human" vs "beats a memoryless loop"; which machines for lab runs): founder input, listed in `docs/staged/reasoning_battery.md`.
7. Perceptual identity Phase 1 (touches `core/sensorium.py`): founder call; run `udms_get_change_dossier` first.
8. J-3208 left open, blocked on J-2951 (repaired genuine judge). 40 jobs wait on founder input.

## Warnings
- Shared tree: many other sessions' uncommitted edits and the staged `scripts/jsondu` to `scripts/dux1` renames. Commit by explicit path only; never stash or reset. Never `git add` ledger `.jsonl` files except in a founder-requested snapshot.
- The data-leak canary fingerprint was taken after the batch launched, so it cannot see the first minutes. Changed afterwards: only `llm_calls.jsonl`, `llm_latency.jsonl`, `supervisor.log`.
- Hubs :11433/:11439/:11440/:11442 were up with Du down (supervisor running); lab jobs used them sequentially.
- J-4533 (swap replay v3) and J-5153 still cover D-1101 and D-1103 reads; do not respawn.

## Pointers
- `docs/reviews/humanity_scorecard.md`
- `docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`
- `docs/staged/reasoning_battery.md`
- `docs/plans/conversational_action_bridge.md`
- `docs/lab/J-5181_promise_replay/replay_output.txt`
- `docs/reviews/gpt_reply_to_evidence_brief_2026-11-30.md`
