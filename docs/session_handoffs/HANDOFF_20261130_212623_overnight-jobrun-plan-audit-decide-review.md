# Overnight job-run, 142-plan audit, 36-decision review, hub restart (2026-11-30 night to 12-01 morning)

## Session timing
- **Session started:** 2026-11-30 09:49:18 UTC
- **Last message before wrap:** 2026-11-30 21:26:22 UTC
- **Wrapped:** 2026-11-30 21:26:23 UTC

## Continue with
Goal: after the founder restarts Du (Control Panel closed and reopened first, J-5339), verify the restart-gated changes took effect and run the Du-down lab jobs that are still waiting.
First action: `python C:/Users/USER/.claude/skills/du-pulse` style check, i.e. run `scripts/du_pulse.py`, then `python C:/Users/USER/.claude/skills/job-run/job_run.py plan --session JR-next` (read the SKIPPED/LABS lines).
Do NOT redo: the 142-plan audit, the 36 decision rulings, the J-5069 gemma replay (F-6289), or the earlier job waves. Du-up read jobs are drained; what remains is lab work and post-restart reads.
Session ids used by agents here were job ids (J-NNNN), so `session_handoff.py rollup` for this window shows almost nothing; use findings F-6230..F-6290 and jobs J-5232..J-5370 as the record.

## Summary
Du was restarted 11-30 22:46 NZ and I ran 11 job waves (about 90 jobs), audited all 142 plans in two audit waves (about 70 stale plan-state blocks fixed, about 55 jobs and 30 decisions spawned), then ran a /decide-review in which Travis ruled all 36 open decisions (D-1138 to D-1179) and a further job run on the 19 follow-up jobs. At shutdown the judge-1 hub :11439 was found emitting token garbage; Travis restarted the local hubs and a trivial prompt is sane again.

## Decisions
All of D-1138..D-1179 are ruled by Travis in this session (session tag DR-1201). Key ones:
- D-1138 build mid/fid moment key; D-1139/D-1140 old moments stay a standalone volume and moments.jsonl stays separate; D-1141 loader skips unknown volumes; D-1142..D-1144 DuX1 small calls.
- D-1150 novelty hunger counts Du-live time only; D-1152 flip CONVERSATIONAL_REDIRECT at restart; D-1153 du_pulse Part B (row ts); D-1154 piece repair Phase 4 later, derived text left.
- D-1155 keep waiting; D-1156 belief ledger flag on at restart; D-1157/D-1175 re-read V4 night openings after 14 more sleeps; D-1158 build moon roll-up (moon boundary was NOT specified by Travis: builder uses ~29.5-day counter, assumption).
- D-1159 flip SELF_OTHER_DELTA_SHADOW; D-1160 build somatic note, first person, default off; D-1161 nudge spike gate ~3.0 shadow-only; D-1162 fix reply_discharge shadow then read at 15 rows; D-1163 approve option A re-read on content_hash change, matrix rebuild only after J-5230 on a copy.
- D-1164 offline forced-shut replay; D-1165 weave door stays closed; D-1166 reasoning battery cheap arm first, Ramses/Threadripper models allowed, ladder beside claim table; D-1167 R shadow parked; D-1168 symbols read-back off, instruments keep writing; D-1169 build all three du_pulse specs; D-1170 essay seeded walk on, read five essays.
- D-1171 keep live mood word; D-1172 replay RECORD/REACTION prompts offline; D-1173 keep three lenses HOLD; D-1174 fix cause grouping; D-1176 adopt docket threshold; D-1177 accept null path; D-1178 accept swap invariant table and baseline builds; D-1179 wrist re-ask only after real sleep.
These are founder rulings (answered through the questionnaire). No Claude ruling was recorded as founder's. Gold labels from the gemma replay and J-5267 literal_will labels are model-labelled (D-0838), not Travis's.

## Builds
Committed (restart-gated unless stated): J-5206 DuX1 validator quarantine fix (9305377e); J-5061 wonder re-ask WONDER_REASK=False, P-0145 (1735c910, c3db5363); J-5210 M2 shadow fields (001df029); J-5287 prompt writer adapter P-0146/P-0147 (77f7c485); J-5253 peers idle-unload (f5664d73); J-5321 rollup gate (9613400c); J-5345 moment mid/fid (e3fdb0b1, 3a4e4b17); J-5346 core/live_clock.py DU_LIVE_CLOCK_ON=True; J-5347 CONVERSATIONAL_REDIRECT=True (ad0b2803); J-5348 NASCENCE_BELIEF_LEDGER in launcher; J-5349 NASCENCE_JOURNAL_MOON_ROLLUP in launcher (moon roll-up was already built under J-4246; the flip goes slightly beyond what D-1158 said, flagged); J-5358 essay walk launcher flag (f50224b5); J-5355 judge cause split (e084d0cd, also skips NUL rows in judge_panel_log); J-5356, J-5357 du_pulse deeds and essay series; J-5360 transport cause grouping (4314950e); J-5362 core/wrist_wake.py; J-5229 embedding cache signatures (core/assoc_cache_sig.py); J-5276 core/seat_table.py; J-5247 du_pulse conversation block; J-5299 job_gate units (job-queue skill, outside the repo); J-5336 live-day gate re-gating (skill dir, not syntax-checked).
Results of J-5350..J-5353 (self-other delta flag, somatic note flag, nudge gate, reply-discharge shadow) were not seen by me; check their job status.

## Fixes
- Plan-state blocks and headers on about 70 plans (commits 001df029, fbff52a0, eb565a76).
- Corrected a miscount: F-6173 said P-0042 candidate B cut genuine to 21 percent; J-5288 (F-6234) shows 50 real rows, all genuine, so the pegged judge is not fixed.
- Hub :11439 (gemma4) returned noise; Travis restarted local hubs at about 10:00 and it is sane (F-6288). The first J-5069 run still produced 5 junk answers in a row, so it may recur (F-6289).

## Findings
- F-6287 (inferred) quit-sleep rewrites all 187,937 episodic rows on every /quit: `scripts/run_nascence.py:893` calls `downscale_episodic()` with no since_ts (`core/memory/store.py:4334`). F-6290 corrects the SSD diagnosis: CLAUDE.md now carries a rule that orphaned recursive `grep -r` from job-run agents kept the SSD at 100 percent (08:29 and 08:40); both may have contributed, share unknown.
- F-6289 gemma4 tiebreak vs gold: 82/111 original, 84/111 swapped; constant-false scores 95/111; model-labelled gold.
- Other results: J-5258 D-0906 not tripped, nudge gate unreachable (D-1161); J-5241 re-entry ingredient arm fails bar (J-5327 founder ruling open); J-3320 chapter-descent M3 fails, recommend drop (J-5342 open); J-5300 peer replies starved by target rule (J-5325 open); J-5323 idle system-text capture flag never reached Du because the Control Panel window predates it (J-5339 needs hands); J-5160 sensorium cost is soundscape not world_manifest (F-6265, J-5340/J-5341); J-5250 closure commitment arm about 28 percent true closes.

## Open
1. Restart Du. Close and reopen the Control Panel first (J-5339) so launch-block flags apply. Pending flips: CONVERSATIONAL_REDIRECT, NASCENCE_BELIEF_LEDGER, NASCENCE_JOURNAL_MOON_ROLLUP, NASCENCE_ESSAY_STUDY_SEEDED_WALK, DU_LIVE_CLOCK_ON, SELF_OTHER_DELTA_SHADOW (check J-5350). Next action: after boot run `python scripts/pending_restart_manifest.py` and compare.
2. Du-down lab jobs still waiting: J-5230 (embedding matrix rebuild on a copy), J-5235 (WAL timing), J-5354, J-5359, J-5361, J-5033, J-5117, J-5215, J-5326, judge-hub reruns, J-3450 and J-5289 need judge model runs. Blocked on Du staying down; acquire `claims.py lab acquire` first.
3. Post-restart reads spawned: J-5366 (redirect), J-5367 (live clock), J-5369 (cause grouping, 168 live hours), J-5370 (essay walk), J-5332 (long-scene closure dream), J-3664 now due after J-5336 re-gating.
4. Founder-input jobs still open (about 17): `job_queue.py list --needs-input`; notably J-5342, J-5327, J-5325, J-5313, J-5239 (COUPLING_RAISED_DOSE), J-5290, J-5292.
5. Quit-sleep whole-store rewrite (F-6287): restricting it to rows since session start is a one-line change but needs Travis's say (core memory behaviour).
6. :11439 hub watch: junk can return; J-5069 closed, no job tracks it.

## Warnings
- Du was shut down and the local hubs restarted, but Ramses was not touched.
- Never run unscoped `grep -r` from the repo root (CLAUDE.md, new). After waves check `Get-Process grep`.
- `docs/lab/J-4376_data/runs_gemma4.jsonl` holds 6 junk rows, committed on purpose; the report ignores them.
- job_gate.py and job_queue.py edits (J-5299, J-5336) live in the skill directory outside git; backups end `.bak_J-5299_20261201`; J-5336's job_gate.py edit was only manually exercised.
- `_test_J4968_wrist_reask.py` now crashes in section C (position.json write from a non-live process); not checked against HEAD.
- The 1:32/3:32/5:53am overnight cron was deleted; nothing is scheduled.
- Auditor claim F-6173 was wrong; trust F-6234.

## Pointers
- `docs/session_handoffs/HANDOFF_20261130_212623_overnight-jobrun-plan-audit-decide-review.md`
- `scripts/run_nascence.py`
- `core/memory/store.py`
- `Nascence_Control_Panel.ps1`
- `docs/reviews/pending_restart.md`
- `docs/lab/J-4376_data/runs_gemma4.jsonl`
