# Pending-restart manifest: one list of everything built but not live until Du's next boot (staged 2026-11-21, I-0197)

**Status:** 🟡 BUILT 2026-11-23 (Phase 0: `scripts/pending_restart_manifest.py` + hermetic test, report `docs/reviews/pending_restart.md`; Phase 1 re-run after the next boot is J-4939, gated). Origin: a 2026-11-21 session that refreshed 13 plan docs and found
the same thing every time: the code is on master, the doc says "not live", and nobody can say what is waiting on a
boot. Companion idea: I-0198 (derive plan State sections instead of hand-writing them). This plan is the cheaper first
half and does not depend on it.

```plan-state
stage: shipped
phase: Generator, test and report built and run at each plan-maintain; env-switched and ruled-off flags no longer counted ORPHANED
verified: 2026-12-08
evidence_read: 2026-11-21
next: Closed 2026-12-08 (founder). Nothing owed.
cluster: 6
```

## Current State — verified 2026-12-08
- **2026-12-08** (F-6597): J-5159: manifest re-run and committed (F-6597). 29 listed, 4 ORPHANED, all held off on record (TRANSPORT_LIVE: J-4255 closing note says no go-live or retire). Satisfaction-norm shadow reader is J-5283. Known false line: NASCENCE_SOMATIC_NOTE shows 'no reader found' (read via DELIVER_ENV). Plan is maintenance-only.

- **2026-11-30** (F-6177): 2026-11-30: Phase 1 re-run happened (J-4939 done 11-26); manifest regenerated 22:52 after the 22:46 boot, report uncommitted; J-5159 holds the commit and the satisfaction-norm reader is J-5283. S-0337 applied (plan-maintain step 5).
- **2026-11-29** (F-5985): J-5051 built the D-0998 filter (commit 5511728a, merged with the job-run wave). Section 2 now finds flags by AST, reads data/life_flags.json and the Control Panel env lines, and prints three new tables: 2a set aside with the reason (pause switches, run-time switches, declared-only names, flags whose comment says off on purpose), 2b hot keys, 2c Control Panel env flags. Live run on 11-29: 28 listed, 21 ORPHANED, 8 set aside, 7 hot keys, 9 env variables. False ORPHANED items fell from 8 of 29 (28 percent) to 1 of 21 (5 percent; NUDGE_LIVE, read only into a log row), and the hands' env flags are now visible, so D-0998's defeater is not met. The two known limits listed under What we need (env and Control Panel flags invisible; rollback and generic names false positives) are closed. docs/reviews/pending_restart.md still holds the 11-26 output until the script is re-run after the merge (J-5159 follow-up).

- **2026-11-29** (F-5978): J-5050 read the flags that went live without a reader. Code hand, drawing hand, image engine and eye: zero fires in 1,974 thoughts over five days (11-23 22:19 to 11-28 23:06); no log file exists for any of them and no clause was ever routed to either family (F-5975, F-5976). Wrist device: 171 rows, no tick_error, 76 setup prompts, and one wrong answer stored as its name ("or watch light", from a question he asked himself) (F-5977); the parser fix and the founder question about the stored name were spawned on plan hands_friction. SELF_RELATE_PAUSED and GROUNDS_EXCLUDE_OWN_WORKS both went live at the 11-26 22:50 boot, not 15:51; the pause holds (no row since 21:15) and the grounds-found rate did not drop (42 percent before, 69 percent in the 191 runs since); neither needs another reader. COMMON_GROUND_LLM and TIDELINE_FIELD_TERM were committed off and have never been on, so listing them as flipped off without a job is a false item for the D-0998 rate (F-5978).
- **2026-11-26**: 11-26 re-run: sections 1 and 3 correct, section 2 had 8/29 false ORPHANED (28 percent), D-0998 reopened; env and life_flags hot flags invisible

### What we have
- Plan and D-0998 ruling (run on every `/plan-maintain` pass; ORPHANED prints only). ROADMAP link (cluster 8) and a dedicated memory file added by J-4747.
- Built 2026-11-23: `scripts/pending_restart_manifest.py` (read-only, stdlib + git, `--root`, `--out`, `--boot` what-if) and `scripts/_test_pending_restart_manifest.py` (hermetic temp git repo; 18 checks pass: J-id grouping, flag flips, ORPHANED, READY / WAITING ON BOOT / ACCRUING / WAITING ON DATE). Live run writes `docs/reviews/pending_restart.md` in about 30-50 s.
- Live run 2026-11-23 (boot = the 11-22 11:30 `Identity loaded` line, Du down): 10 commits in 9 groups (code hand, drawing hand, wrist device, innate-knowledge fix), 36 gating flags listed, 29 marked ORPHANED, 24 READY, 55 WAITING ON BOOT, 121 ACCRUING.
- D-0998 acceptance cases: the three 11-21 cases have all resolved since (Du booted 11-22), so they cannot show as pending today. Replayed with `--boot "2026-11-20 12:18:17"` (139 commits, 100 groups): `REPLY_DISCHARGE_SHADOW` and `FALLEN_TREE_CONSEQUENCE` both show as FLIPPED ON, awaiting boot, owned by J-2577 / J-4934. J-3352 and J-4511 are done jobs now, so they cannot appear as READY / WAITING ON BOOT; the READY and WAITING ON BOOT classes themselves are covered by the hermetic test and 24 / 55 real items.

### What we need
- Wire it as a `/plan-maintain` step: suggestion S-0337 filed (the skill itself was not edited).
- Known limits: flags switched through the Control Panel or env vars (the 11-23 hands go-live) are not module-level constants and are invisible to section 2; ORPHANED means "no open job or decision names the flag", so rollback flags (`LANE2_PAUSED`) and generic names (`RENDER`, `LIVE`) are probable false positives. D-0998's 20 percent false-item defeater is checked in J-4939.

### What we're doing next
- J-4939: after the first boot onto e0ce97bc, re-run it (Phase 1) and check the defeater (see `next:` in the plan-state block above).

## The problem, measured

- **94 commits touched `core/` or `nodes/` on master since the last boot** (`Identity loaded` at 2026-11-20 12:18 in
  `data/nascence.log`). Du is running none of them until the next restart.
- **589 findings** say "restart-gated" and **173 open jobs** mention a restart in their title or briefing. No single
  place says which are still waiting and which have since gone live.
- Concrete cases found in one session: `REPLY_DISCHARGE_SHADOW` (flag False, nobody owned the flip, the read job could
  never accrue rows, F-5524); night prompt V4 (built 11-18, off); `FALLEN_TREE_CONSEQUENCE` (founder yes 11-20, J-4511,
  still False); the shore and wood dig hands (merged, no read job for wood). Shore and wood docs also said "OFF" for
  weeks after their flags were already on.

## What the manifest is

A generated, read-only report, `docs/reviews/pending_restart.md`, rebuilt on demand and by `/plan-maintain`. Nothing is
written by hand. Three sections, each derived from a real source:

1. **Merged since the last boot.** `git log --since=<last Identity loaded> -- core nodes`, grouped by the job id in the
   commit subject (`J-NNNN`), each line with its plan, files touched, and whether the commit's diff changes a module-level
   flag or constant. This is the "will change on the next boot" list.
2. **Built but switched off.** Module constants that gate a shadow or a feature and currently read False/off, matched to
   the job that reads their output (for example `REPLY_DISCHARGE_SHADOW` in `core/reply_discharge_shadow.py` and J-2577).
   A flag-off instrument with a reader job and no job or decision that owns flipping it is printed as **ORPHANED**.
3. **Gated jobs and what releases them.** Open jobs with a `gate` (rows since boot, live hours, after-commit) with the
   live count against the threshold, so "gate met, job still open" prints as **READY** (J-3352 sat in that state for
   weeks) and "gate needs a boot" prints as **WAITING ON BOOT**.

## Design rules

- **Read-only.** Reads git, `docs/*.jsonl`, `data/nascence.log` and a fixed list of constants. Writes only its own report.
  It never edits a flag, never restarts Du, never touches `data/` state files.
- **No guessing.** A flag is listed only if it is found by name in code and in a job or finding; the report says which
  evidence matched. An unmatched flag shows as "no owner found", not as a conclusion.
- **Boot time comes from the log**, not from a clock: the last `Identity loaded` line. If the log cannot be read, the
  report says so and prints nothing in section 1.
- **Fail-open, small.** One script under `scripts/`, no new store, no import of `core` (so it cannot trigger the live
  path or the lab_env sys.path trap in the shared tree).

## Phases

- **Phase 0 (build):** `scripts/pending_restart_manifest.py` producing the three sections; a hermetic test using a temp
  git repo and a fake log; wire it as a `/plan-maintain` step. Done when it reproduces today's known cases: reply-discharge
  flag ORPHANED-before-fix, J-3352 READY, J-4511 WAITING ON BOOT, and the 94-commit list.
- **Phase 1 (use):** after the next boot, run it again; items that were in section 1 and are now below the boot line move
  out, and each should have a read job with a gate. Anything that went live with no reader gets a job.
- **Phase 2 (lint link, optional, I-0198):** let `plan_state.py lint` flag a plan whose `next:` names a job the manifest
  shows done, or whose Status line says "not live" for something past the boot line.

## Non-goals

- Not a restart tool. It does not decide when Du restarts; that stays the founder's call.
- Not a replacement for the ledgers (jobs, findings, decisions stay the source of truth).
- Not an attempt to read all 589 findings. It matches by job id, not by prose.

## Open questions for the founder

1. Should `/plan-maintain` run it every pass, or only when asked? (Recommendation: every pass; it is read-only and cheap.)
2. Should an **ORPHANED** flag open a job automatically (owned by whoever built the flag) or only print? (Recommendation:
   print only for now; auto-filing is how backfill jobs piled up.)
3. Is "since the last `Identity loaded`" the right boot line, or should a clean-quit followed by a boot be required?
   (Recommendation: the log line; it matches what the founder means by "restart".)
