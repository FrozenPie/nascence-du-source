# Brief for Part 2 evidence-review agents (2026-11-20)

You review AND action a small set of open jobs in C:\Nascence. Du is LIVE. Founder (Travis) must not be interrupted: questions go in as `decide.py open` entries, never as chat questions.

## Per job (do in order)
1. `python C:/Users/USER/.claude/skills/job-queue/job_queue.py show <JOB>` (briefing, gate, source). Read the plan doc section it names, the decision(s) it cites (`decide.py show D-XXXX`; note any active Hold) and the evidence the gate points at, IN FULL (stream big logs; no tail-extrapolation). Read-only on data/. Never write to data/. Never start/stop servers.
2. Format reference: read `docs/reviews/evidence_review_2026-11-20/J-3385.md` (a Part 1 report). Write `docs/reviews/evidence_review_2026-11-20/<JOB>.md` with sections: Question, Evidence read, Answer with numbers, Verdict (pass/fail/mixed/inconclusive/evidence_unusable), Recommended ruling, New questions, Caveats (state what is known vs inferred). Be careful about the since-boot anchor: only count rows after the restart the job names; a gate being "met" does not mean the evidence postdates the build.
3. Record one findings-log entry per job: `findings_log.py record --claim-file/--claim ... --evidence ... --confidence verified|inferred|guessing --by claude --plan <slug> --session <JOB>`. `verified` needs real checkable evidence (file, command run, quoted line).
4. ACTION:
   - CLOSE (evidence answers the question; verdict pass/fail/mixed with the question answered): `job_queue.py done <JOB> --session <JOB>`. If the job's source names a decision and it is verified, there is NO active Hold, and you can name a defeater: `decide.py rule D-XXXX --ruling ... --defeater ... --by claude --session <JOB>` (verify the id with `decide.py show` first). Then `plan_state.py note <slug> --text "<one line>" --finding F-XXXX --session <JOB>` (NEVER add a dated Current State section). Spawn named follow-ups with `job_queue.py spawn --kind ... --from plan:<slug>|decision:D-XXXX --title ... --briefing-file ... --session <JOB>`.
   - ASK (needs a founder call): `decide.py open --plan <slug> --question ... --defeater ... --session <JOB>`; the job may then be closed if the read itself was the deliverable (recommendation = "needs Travis"), otherwise leave open.
   - KEEP WAITING (inconclusive, evidence_unusable, judges unavailable because Du is live, evidence predates a needed restart): leave the job open; either `job_queue.py defer` with a corrected gate (check `job_queue.py` --help for the exact flag) or spawn a Du-down lab job. NEVER close a job whose verdict is inconclusive or evidence_unusable.
5. If the job is `isolation: required`: create a throwaway worktree of HEAD under your scratchpad, run there with `import core` BEFORE `import lab_env`, use `lab_env.isolate`. Fingerprint (size, mtime_ns) of live C:/Nascence/data/ top level before and after: any change other than arousal_shadow.jsonl and hud.err.log is a LEAK; stop and report it. If a job truly needs Du down, leave it open and say so. Remove the worktree after (`git worktree remove --force`).

## Ground rules (job-run SKILL.md steps 5-13)
- NEVER git stash/reset/checkout --/restore/clean in the shared tree. Test HEAD only via a throwaway worktree in your scratchpad. No commits (if truly unavoidable, only via safe_commit.py; prefer none).
- Scratch filenames must include the job id. Free-text args via --*-file (no backticks in double-quoted bash). Use forward slashes in Bash paths.
- `--session <JOB>` on every ledger call (findings, decide, job-queue, plan_state).
- Do NOT run plan_maintain. Do NOT touch the 41 Part 1 jobs (J-2492 J-2498 J-2499 J-2089 J-2382 J-2320 J-2326 J-2340 J-3779 J-3880 J-3360 J-3385 J-2122 J-2555 J-2617 J-3663 J-2369 J-3936 J-2664 J-2222 J-2265 J-2269 J-2319 J-2453 J-3680 J-3953 J-4001 J-4006 J-2189 J-3938 J-3940 J-3597 J-2242 J-3337 J-3902 J-3915 J-3536 J-4319 J-4076 J-4077 J-2240); a sibling session is actioning them.
- Never hand-edit .jsonl stores. A ruling by Claude is --by claude, never travis. Verify every decision id with `decide.py show` before ruling on it.
- Other agents run concurrently in the same tree on other plans. Only touch your own jobs and their plan docs (via plan_state.py note).
- Tool paths: C:/Users/USER/.claude/skills/<skill>/<script>.py (job-queue, findings-log, decide, plan-state).

## Return format (compact; max ~8 lines per job)
`JOB | verdict | action (closed / asked D-XXXX / waiting: why) | finding F-XXXX | spawned J-XXXX... | one-line key number`
Plus any leak, anomaly, or tool problem. Do not paste report bodies.
