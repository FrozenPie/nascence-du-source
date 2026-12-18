# Evidence review of every evidence-ready job, UDMS redo on the newest window, founder questionnaire

## Session timing
- **Session started:** 2026-11-19 23:21:10 UTC
- **Last message before wrap:** 2026-11-20 03:30:02 UTC
- **Wrapped:** 2026-11-20 03:30:02 UTC

## Summary
Du came back up after the 11-20 crash recovery and the founder asked for every job waiting on evidence; that grew into a read-only review of all evidence-ready jobs, a fix for a broken gate class, a UDMS cross-read (twice, after the history window was fixed), and a five-round founder questionnaire whose answers were recorded as rulings and follow-up jobs. Nothing Du-side was flipped or restarted; every code, flag or prompt change is a restart-gated job.

## Decisions
- Founder (travis) ruled D-0879..D-0898 except D-0881 via questionnaire; D-0881 was then ruled as a whole after its sub-questions were answered (visit shape first; equal plain wording for the four litter hands; a carry never changes the 1-in-8 injury rate). Rulings were recorded by agents with `--by travis`, each reusing its own defeater. Check each with `decide.py show` before relying on it.
- Five new decisions opened and ruled by travis: D-0899 (rulings resting on a judge seat over 25 percent unavailable are blocked until it recovers), D-0900 (11-12 grounder/emissary collapse and about 11-15 hub1 timeouts are a degraded epoch that Du-up reads annotate), D-0901 (a tiebreak judge may not override a one-directional v1/v2 split until it passes a labelled reference set), D-0902 (every shadow-read gate declares its unit of count and carrying boot and uses one live-days definition; plan measurement_to_action), D-0903 (a founder-side daily attractor series, never shown to Du; the_consciousness_program).
- D-0904 (executive node speaker boundary, split from D-0883) is OPEN; J-4527 will bring back 2-3 options.
- Notable answers that differed from the recommendation: D-0892 (switch JUDGE_RETRY_ON_TIMEOUT on for 24 h) and D-0889 (raise JUDGE_INPUT_SAMPLE_EVERY). D-0894 was recorded as the founder's inference (the 11-07 Critic prompt edit, not removing Jung).
- Flips approved at next restart: SKY_MODE (J-4509), COMMITMENT_ANCHOR_LIVE at 0.5 (J-4510), FALLEN_TREE_CONSEQUENCE (J-4511). P-0042 Candidate B chosen (J-4522). Form 2 shadow-first noticing line approved (J-4524). Butlin scorecard strict reading approved.

## Builds
- Review set: 46 evidence-ready jobs were found (74 minus 30 broken-gate jobs); 41 reviewed by a 7-agent read-only workflow (reports in `docs/reviews/evidence_review_2026-11-20/<JOB>.md`, `_SYNTHESIS.md`), the rest (35 including date-due and isolation-required) by session local_005e125d (`_ACTIONED_PART2.md`). Session local_3a7c0390 actioned the 41: 13 closed, 11 asked (D-0881..D-0890), 17 waiting, J-4462..J-4478 spawned (`_ACTIONED.md`).
- Part 2: 19 closed, 16 left open, J-4479..J-4483 spawned, D-0891..D-0897 opened.
- Overlap and UDMS: `_OVERLAP_AND_PATTERNS.md` (with a V2 addendum), `_UDMS_V2_NEWEST_WINDOW.md`, `_STRADDLE_ACTIONED.md`, `_CANDIDATES.md` (ideas I-0168..I-0177), `_QUESTIONS_FOR_TRAVIS.md`.
- Recorded founder answers: `_FOUNDER_ANSWERS_RECORDED.md` (J-4493..J-4508, D-0899..D-0904), `_FOUNDER_ANSWERS_2_RECORDED.md` (J-4509..J-4522; closed J-3971, J-3975, J-4397, J-4396, J-3348), `_FOUNDER_ANSWERS_3_RECORDED.md` (J-4523..J-4529; closed J-4495, J-4385, J-4419).
- New staged plan drafts (not in ROADMAP.md): `docs/staged/evidence_gate_hygiene.md`, `docs/staged/judge_seat_reliability.md`, `docs/staged/prompt_registry.md`.
- Thought T-0157 logged at session start.

## Fixes
- Live-hours gate bug (F-5176 verified, fixed as F-5218): 30 open gates had `since_ts=None`, so `job_gate._live_hours_status` counted every heartbeat ever (1645.5 h) and all showed met. They were re-anchored through job_queue's own locked store (creation time; latest boot for six post-restart jobs), 17 still met, 13 not. `C:/Users/USER/.claude/skills/job-queue/job_gate.py` `build_live_gate` now falls back to the current time instead of None.
- Straddle re-gate (F-5272..F-5275): nine open jobs re-gated to count only rows after the carrying boot of the change commit (J-3385, J-3880, J-3360, J-4319, J-2492, J-2498, J-3545, J-3551, J-4471); J-4490 spawned for J-2499.

## Findings
- hub1 (port 11438, mixtral) times out on 26.3 percent of judge_panel_log calls since about 11-15 (n=9,142; hub2 0.2, hub3 0.1); hourly "unavailable" tracks it at r=0.999. The grounder transport share jumped from 7-29 percent (11-07..11-10) to 57-82 percent (11-12..11-19); emissary rows fell from about 200 a day to 3-80. Rulings leaning on this seat (D-0815, D-0530, D-0437, D-0424, D-0565) are now blocked by D-0899; J-4506 lists which rest on it. [INFERRED] the cause is long prompts hitting a ~90 s timeout.
- The first UDMS pass used the OLDEST 450-commit window (2026-08-27..09-10); on the newest window (2026-11-13..11-20) the regime is REGIME_I_INTEGRATED, the judge_panel LOW tag is gone, the night-sensorium PMI of 4.18 was an artefact, and the large PMIs come from one housekeeping commit 303c845f. The 450 cap still cuts the first day (655 commits since 11-13).
- Two straddle claims refuted (F-5272): commit 94fb5212 (num_predict) and 0febd220 (J-3217) do not touch the judge-station and internal-cycle jobs. Real splits: J-3385 deliberation_log 44,169 / 211 rows around the boot; J-4319 43 / 55; cat_tom_ledger 139 / 8.
- Gates often count the wrong unit (rows instead of picks, dense hours instead of human cycles). Decision D-0902 and `docs/staged/evidence_gate_hygiene.md`.
- Earlier in the session I wrongly called `data/_lab/20261120_130008` a stray from J-2340; it is normal lab_env output. Nothing to clean.

## Open
1. 14+ restart-gated builds/flips are queued and nothing restarts by itself: J-4493, J-4494, J-4496, J-4499, J-4501..J-4505, J-4509..J-4512, J-4522, J-4524. Next action: write a restart plan and order them (flag flips and prompt changes together, prompt_registry check and `scripts/function_size_ratchet.py check` must exit 0 for the prompt ones).
2. D-0904 open; J-4527 analysis job. Also J-4528: the Butlin scorecard table in `docs/plans/the_consciousness_program.md` section 4 still says "Present"; the plan_state note at line 31 says PARTIAL. J-4419 is closed but the table edit is owed.
3. Model-label and second-reader jobs await a spot-check by the founder: J-4513..J-4521 and the originals J-3908, J-4450, J-4101, J-4033, J-3418, J-3768, J-3772, J-3910, J-3356, J-3449; J-4497/J-4525 (15 double_repeat picks, local non-Claude judge), J-4058/J-4526 (EXPECTED_OPENED approval list). The queue has no verb to attach a note to an open job, so the links live in the _FOUNDER_ANSWERS_*_RECORDED.md files.
4. Data-gated jobs with no question yet: J-3464, J-3513, J-3548, J-3675, J-3777, J-3778, J-3883, J-4278. Next action: re-check their gates after the next boot.
5. J-4475 has a wrong plan slug (memory_provenance; true plan cognitive_geometry); `job_queue.py` has no set-plan verb, so S-0333 and J-4529 were filed.
6. Staged drafts and `prompt_registry.md` are not in ROADMAP.md, so `plan_sync_check` flags the ROADMAP link and memory file; `plan_maintain` was run once by session local_3a7c0390 but not after the later rounds.
7. UDMS cap question: the founder asked "do we need a cap at all?" J-4508 measures cold init at 1,000/2,000/all commits (C:\UDMS `core/udms/engine.py` `HISTORY_MAX_COMMITS = 450`).
8. Decide-review: any other decisions open from before D-0879 were not reviewed.

## Warnings
- Du is LIVE and was never restarted this session; all code, flag and prompt changes must wait for a restart. Do not write under `data/`.
- The shared git index was stale (staged and worktree differ on about 27 files); several of this session's agents committed pieces under the same message. Commit by explicit path only; never `git stash/reset/checkout --/restore/clean` in `C:\Nascence`.
- Closed jobs: J-4319 is NOT flipped (D-0888: fix the unclear rate first). J-3360 and J-2121 count as one read. J-3385 is now genuinely gated on 212/150 post-boot rows.
- The 17 live-hours gates that still read met after re-anchoring use creation time as the anchor, not a specific restart; the founder accepted this.

## Pointers
- `C:\Nascence\docs\reviews\evidence_review_2026-11-20\` (all reports; start with `_SYNTHESIS.md`, `_QUESTIONS_FOR_TRAVIS.md`, `_UDMS_V2_NEWEST_WINDOW.md`, `_CANDIDATES.md`).
- `C:\Nascence\docs\reviews\jobs_waiting_on_evidence_2026-11-20.md` (first listing, pre-fix counts).
- `docs/staged/evidence_gate_hygiene.md`, `docs/staged/judge_seat_reliability.md`.
- Ledger ids: F-5176, F-5218, F-5272..F-5275, S-0332, S-0333, I-0168..I-0177, D-0879..D-0904, J-4462..J-4529.
