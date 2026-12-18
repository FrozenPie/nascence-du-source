# Brief for agents actioning the 2026-11-20 evidence review

You action a group of already-evidence-reviewed jobs in C:\Nascence. Reports: `docs/reviews/evidence_review_2026-11-20/<JOB-ID>.md` (read each fully) and `_SYNTHESIS.md` sections 2-4 for your jobs.

## Per job, choose exactly one
- (a) CLOSE: the evidence answered the question. `job_queue.py done`; rule the source decision via `decide.py rule` ONLY if the report is verified AND `decide.py show <D-id>` shows no active Hold (verify the id by `show` first — mixed-up ids are a known failure); a ruling needs a named defeater; `--by claude`, never the founder. Note the plan with `plan_state.py note` (never write a dated Current State section). `job_queue.py spawn` any concrete follow-up the report names.
- (b) ASK: report needs a founder call -> `decide.py open --plan <slug> --question-file ... --defeater ...` (check each tool's `--help` for exact flags) and leave the job open (or set needs_input if the CLI supports it).
- (c) KEEP WAITING: inconclusive / evidence_unusable / wrong unit / needs Du-down window -> leave open; if the gate counts the wrong unit or needs a Du-down window, `job_queue.py defer` with a corrected evidence gate, or file a hygiene/lab job. NEVER close a job whose verdict was inconclusive or evidence_unusable.
Guidance from the founder's session: J-3385 -> ASK (D-0570 defeater tripped). J-4319 -> ASK/tell founder before flipping (shadow predicts D-0815 defeater trips, 6% vs 20% line); do NOT flip anything. J-2320/J-2340 -> keep context gate ON; ASK to amend D-0466 defeater (a) and open (b) executive SPEAKER BOUNDARY. J-2453 -> reopen F-2844 localised to stage:downscale (findings_log reopen/record as the tool allows) and spawn a job. J-3337 -> do not spawn Stage 1 question; ASK founder to re-judge 15 picks.

## Hard rules
- Du is LIVE. Never write to data/, never start/stop servers, never run Du code with side effects. Do NOT edit git-tracked source code. Plan docs only via plan_state.py note.
- No git stash/reset/checkout --/restore/clean. Do not commit.
- Tools: `python C:/Users/USER/.claude/skills/{job-queue/job_queue.py,decide/decide.py,plan-state/plan_state.py,findings-log/findings_log.py}`; read each SKILL.md for flags. Use forward slashes in Bash.
- Pass `--session <JOB-ID>` on every ledger call. Pass free text via `--*-file` args (write files with the Write tool into your scratchpad; filenames carry the job id). Never use backticks in double-quoted bash.
- Do not run plan_maintain. Do not touch prompt sites.
- Other agents run concurrently on other jobs; only touch your own jobs/decisions.
- Findings: `--confidence verified` needs real evidence; prefer inferred.
- Run `job_queue.py show <id>` and `decide.py show <D-id>` before acting; after acting, re-`show` to confirm state.

## Output
Write `docs/reviews/evidence_review_2026-11-20/_ACTIONED_<GROUP>.md` with per job: disposition (CLOSED / ASKED D-xxxx / WAITING why), decisions ruled/opened, new job ids, plan note made, one line of reasoning. Final message: a compact table of the same (<=300 words).
