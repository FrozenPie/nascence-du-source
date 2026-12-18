# Handoff cross-check: every open item from 27 session wraps turned into a job or decision, all ruled

## Session timing
- **Session started:** 2026-11-20 23:37:15 UTC
- **Last message before wrap:** 2026-11-21 00:27:04 UTC
- **Wrapped:** 2026-11-21 00:27:04 UTC

## Summary
The founder asked for the unfinished business from the 11-19/11-20 session handoffs; the Open sections of all 27 were read, cross-checked against the live ledgers, and everything untracked was filed as a decision (D-0975..D-0989) or job (J-4658..J-4682). A full decide-review then ruled every open decision, an answer sheet was written for the founder's own tasks, and four jobs were run (J-4630, J-4596, J-4597 closed; J-4599 prep only).

## Decisions
All ruled by travis in chat via the questionnaire. Rulings D-0971, D-0975, D-0976 were logged without --session, so the session rollup misses them.
- D-0970 allow Lane 2's own unresolved "why" as a salience lean, shadow first. Founder clarified "world never leads" means no object answers from the simulated world; answers from Du, his LLMs or memories are fine (also appended to the memory file feedback_world_answers_never_leads).
- D-0971 World Ledger / object graph stays shadow-only until J-4629 and the first 20 rows are read. D-0975 Du restart: not yet. D-0976 audit Phase 1 (reliability) first, no publishing. D-0977 keep the public repo for now. D-0978 wait for the J-4457 read before promoting re-warming. D-0979 measure before cutting N_HOPS.
- D-0980 Witness cup is a tripwire. D-0981 new .jsondu record kinds stay lab-only. D-0982 T-0161 promoted to idea I-0193. D-0983 textbooks sit beside the maths hints. D-0984 any live LOD flip keeps archive-always-present and recency.
- D-0985 founder hand-judges the 15 double_repeat picks; J-4598 waits for a faster seat. D-0986 prune merged worktrees, keep three old branches. D-0987 no Lane 2 RNG change yet. D-0988 Claude checks the spot-check list, remainder goes to Gemini. D-0989 sweep for old and hidden questions.
- D-0990 opened and ruled: Butlin table rows to PARTIAL where plan_state says so. Later superseded in detail by the additive column (answer 5.1a, J-4691).
- D-0583 (maths hint authorship) reopened and withdrawn by the founder ("we can void D-0583"). Its own text already allowed Travis-approved text, so D-0913's approval stands. J-3356 closed.

## Builds
- J-4630 done: levels 10-17 hints added to method_hint() and HINT_AUTHORED_MAX_LEVEL raised 9 to 17 in core/math_drill.py (uncommitted before this wrap, restart-gated). P-0024 marked stale in the prompt registry. Two asserts in scripts/_test_math_drill_levels_j3195.py now fail because they are obsolete; J-4692 covers it.
- J-4596 done: Phase 1 shadow schema written as a plan-state note in docs/staged/perceptual_identity.md (F-5375). The shadow matcher itself is not built.
- J-4597 done: sheet docs/lab/J-4597_handlabel_sheet.md and key built by a subagent; Claude then labelled it with founder permission, 27 M / 18 P / 3 N / 2 R versus 24/21/5 earlier (F-5476, inferred, not independent of the first Claude labels). Labels in docs/lab/J-4597_claude_labels_2026-11-21.json.
- J-4599 prep (job stays open): 34 tideline arrivals counted (35 with a departure-aware tracker), under the 40 gate; tracker/shadow agreement is 67 percent. Write-up docs/reviews/J-4599_standpoint_tracker_prep.md. New jobs J-4693 (tideline scene clause) and J-4694 (log live standpoint in hands_trace).
- Answer sheet docs/FOUNDER_ANSWER_SHEET_2026-11-21.md, and consensus answers (Gemini, GPT, Perplexity, Claude) recorded in docs/FOUNDER_ANSWERS_2026-11-21_RECORDED.md, which also carries the D-0583 amendment.

## Findings
- [INFERRED] Part 2 wisdom verdicts (J-4584) are provisional N, N, N: the judge log truncates inputs to 1,200 characters and omits the wisdom sentence, so J-4687 must export the full text first.
- double_repeat picks: 5 of 15 passes against the 11 bar, so the miss stands (J-4686).
- [INFERRED] The tracker mismatch in J-4599 is from core/locomotion.py:386 setting the exit standpoint when a shore-to-wood leg begins, while docs/lab/J-4586_t2_uptake.py:18-31 keeps the tideline through the leg. The agent did not trace live goto callers.
- Earlier handoff text said D-0912/D-0913/D-0904 were open tasks; they were already ruled.

## Open
1. Du restart (D-0975 ruled not yet). Restart-gated: the Gemini audit fixes, 82652d4e, 5d63da2c, J-4630, J-4654 and J-4494, J-4499, J-4503..J-4505, J-4509..J-4512, J-4522. Next: when merged and smoke-tested with the commit recorded, restart, then run J-4682 (first-boot read).
2. Founder tasks: run the five Gemini packs in docs/lab/J-4362_gemini_packs (J-4576); the founder's own hand-judging of the 15 picks (D-0985, J-4602/J-4497) is answered only by the advisers' consensus on the answer sheet's Part 1, not by the founder's own calls; record the Ramses machine snapshot (J-4562/J-4588); say when GPT is done with the public repo.
3. J-4686..J-4691 (pool repair and filters, wisdom export, address-row labelling, deed-link pack, J-2121 gate and jovial-carson check, Butlin column). Next: /job-run or job_queue.py next.
4. J-4692 obsolete test asserts and stale D-0583 comment in core/math_drill.py; J-4693, J-4694 for J-4599; J-4683 worktree prune; J-4684 spot-check list; J-4685 hidden-question sweep.
5. J-4596, J-4597 and J-4599 were listed needs-input although their blocking rulings (D-0926, D-0927, D-0928) existed; the queue has no verb to flip that.
6. [OPEN] Items filed as jobs J-4658..J-4682 (stale in_progress triage J-4658, ratchet and static checks, plan hygiene, JSONDU follow-ups, Gemini follow-ups). Not started.

## Warnings
- The shared tree has many other sessions' uncommitted edits (core/memory/store.py, core/memory_dynamics.py, nodes/inner_monologue_node.py, scripts/du_pulse*.py and more); this session committed only its own files, by path.
- docs/staged/perceptual_identity.md.lock is a stray lock file, not committed.
- D-0970 was ruled on the basis that Lane 2's working-out is self-sourced; do not read that as permission for any world-sourced answer about objects.
- Never run git stash/reset/checkout in the shared tree.

## Pointers
- docs/FOUNDER_ANSWER_SHEET_2026-11-21.md, docs/FOUNDER_ANSWERS_2026-11-21_RECORDED.md
- docs/lab/J-4597_handlabel_sheet.md, docs/lab/J-4597_claude_labels_2026-11-21.json
- docs/reviews/J-4599_standpoint_tracker_prep.md, docs/staged/perceptual_identity.md
- core/math_drill.py, scripts/_test_math_drill_levels_j3195.py
- Source handoffs: docs/session_handoffs/HANDOFF_20261119_* and HANDOFF_20261120_*
