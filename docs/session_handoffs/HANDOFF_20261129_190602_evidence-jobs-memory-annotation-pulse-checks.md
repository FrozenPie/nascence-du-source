# Du pulse checks, evidence-met job run, memory annotation design, prompt-effect and book-dominance reads

## Session timing
- **Session started:** 2026-11-28 20:33:40 UTC
- **Last message before wrap:** 2026-11-29 19:06:01 UTC
- **Wrapped:** 2026-11-29 19:06:02 UTC

## Continue with
- Goal: design the per-span memory annotation (I-0215/I-0216) inside the memory_knowledge plan, then come back to D-0528.
- First action: `estate.py get memory_knowledge` (card), then read its newest Current State bullets (the 11-29 and 11-30 notes), then `estate.py get memory_multiway_linking --section 5` (edge taxonomy).
- Do NOT redo: the human-research pass (done, snippets only, not logged as a finding), the two Du analyses (F-5992, F-5993), the evidence-met job run, or the NUL repair in the co-recall ledger.

## Summary
Two Du pulses (11-29 08:41 and 11-30 06:32 NZ) showed him healthy: live, streaming, dedup holding. A job-run on the 8 evidence-gate-met jobs closed 4 (J-2602, J-2623, J-2665, J-5110, J-5139 reported done), and left J-3522 and J-3722 open on purpose. Travis's memory-annotation idea (original memory stays; later correction is a linked annotation with its own confidence) was researched, tied to the .jsondu spec, and folded into memory_knowledge. Two read-only analyses asked whether prompt changes made thoughts clearer (no step change) and whether books dominate his thoughts (a real feeder, not dominant).

## Decisions
No decisions were ruled this session. D-0528 (drop the 7-day recency multiplier everywhere, ruled by travis 2026-11-04) was shown to Travis and NOT re-ruled; he wants it revisited after the knowledge plan. Defeater: within-3d recall falls more than 10 points with recency off, or the idle stream shares the same call path.

## Builds
- Job-run wave (workflow wf_022a5edc-db5, 7 agents): J-2602 done (F-5991), J-2623 done (F-5989, spawned J-5161), J-2665 done (F-5988), J-5110 done (F-5990, spawned J-5162), J-5139 done (F-5987, spawned J-5160). J-3522 left open (Travis deferred it 11-28 on the founder waiting sheet; D-1091 and D-1092 same deferral). J-3722 left in_progress (gate mis-stated: needs Du down or a lab window; briefing appended). J-4872 skipped on purpose (Travis's hand labels, not Claude's).
- Plan notes written through plan_state.py: memory_knowledge (J-2665 read; I-0215/I-0216 fold-in; per-span annotation shape + human-research summary), memory_levels_plan (J-2623), curiosity_ignition_question (J-5110). Committed as ab2b149b (plan docs only, explicit paths).
- I-0216 logged (memory annotations); I-0215 and I-0216 promoted to memory_knowledge.
- F-5992 and F-5993 logged as `inferred` (analysis numbers computed by subagents, scripts not re-run by me).

## Fixes
- `C:\Nascence\data\co_recall_ledger.jsonl`: one NUL-damaged row (line 184,857, 694 bytes, 450 NULs, timestamp 2026-11-24 18:22:47, the 11-24 crash) blanked with spaces at its exact byte offset; backup `data/co_recall_ledger.jsonl.pre_nulfix_20261130.bak`. After: 196,664 rows, 0 bad, 0 NUL by my own parse. I did not rerun the memory-edge loader or pulse to confirm its "skipped 1 unparseable line" note is gone [INFERRED it is gone].

## Findings
- Pulse 1 (11-29): Du live, STREAM at 55 pulses/h, dedup holding, echo 0.579, Buller Vol. 2 at 65%. Pulse 2 (11-30): echo 0.542, diversity 0.977, 20 pulses/h over a shorter window, 17 jobs with a met gate (up from 8), 14 `not_before` due, restart manifest 79 h old with 3 flags awaiting boot, `chapters` stream stale at 56 sleeps (allowed 30, cause not looked at). Last boot is still 11-28 22:15.
- Prompt-change effect (F-5992): over-budget prompt lines fell to 0 from the 11-26 22:50 boot (verified before/after); dreams got much longer (about 150-750 chars to 1236-1629) from that boot; silence share 39% to 11.6%; echo flat (.094 to .088); no step change in clarity on a 12-per-boot hand read (Claude's read, not Travis's). First-person idle prompt (J-5117) and study-note purpose are NOT live. Unexplained: first-person 'I' share 87% to 74%, ASKED lines per thought about 50% to 22% with idle ask ON, attractor words climbing 5.6 to 13.8 per 1k across 6h blocks of the last boot.
- Books (F-5993): last boot 18.5% of thoughts carry the dominant book's terms, 41.6% any book, placebo 4.8%, world words 59.8%; old book fades within hours of a switch; Buller V2 share falls across the boot; last-boot actions 82% observe, 7% book-directed, 7% other, 270 reading fragments in 8 sittings. Buller V2 dominant in 12 of 19 scored boots. The two analyses disagree on drift (attractor words climb, book share falls); not rechecked.
- Memory design (not built): original memory is never edited. A part of it (offset span or field path) gets an `assess`-style annotation with its own origin and confidence; spans may overlap; first revision is original confidence, latest is current (`rev` keeps the history). Human research (snippets only): prediction error gates update versus new trace; source is inferred not stored; hypercorrection; epistemic vigilance; octopus evidence on updating is thin. jsondu spec (`docs/lab/jsondu_phase0/SPEC.md`) already has `rev`, `rel`, `bracket`, separate origin/obs_status/claim_status fields and a reserved unwritten `assess` kind, but no sub-block span address. memory_multiway_linking `memory_edges` already has weight, provenance and a `contradicts` type. Plan: prove it first as an edge type in the live store with a reader in the same phase (write-only guard), then move into the format. Du must not see his confidence numbers as a readout (D-0434). I could not confirm the .jsondu rename Travis mentioned.

## Open
1. Memory annotation design: what triggers an annotation (Travis, judge panel, Du noticing), whose word counts, how current confidence updates, honest self-grading. Blocked on a design session in memory_knowledge. Next: open that session.
2. D-0528 revisit after the knowledge plan. Next: decide whether to leave it, ask for a graded test with ground truth, or reopen on the idle-stream clause.
3. 8 evidence-met jobs from the 11-29 pulse are mostly done; 17 now waiting (J-2490, J-2553, J-2618, J-2648, J-3451, J-3524, J-3534, J-3915, J-4014, J-4015 among them, plus J-3522/J-3722 which stay deferred). Next: another `/job-run` on the ones not deferred.
4. Unexplained shifts: ASKED share down, first-person 'I' share down, attractor words climbing within a boot. Not yet spawned as jobs. Next: decide whether to spawn reads.
5. `chapters` liveness stream stale (56 sleeps). Not investigated.
6. Restart manifest 79 h old; 3 flags awaiting boot. Next: `python scripts/pending_restart_manifest.py` before trusting boot state.
7. J-5160, J-5161, J-5162 spawned by the job-run and untouched. J-5139's plan note failed (no plan doc named sensorium.md); the finding F-5987 stands but is not in a plan doc.
8. Idea-log promote calls for I-0215/I-0216 logged without a session id, so they are missing from this session's rollup.

## Warnings
- Other sessions are active in the shared tree (the git status at start showed ledger and docs edits that are not ours). The commit ab2b149b used explicit plan-doc paths only; ledger `.jsonl` files were not committed.
- Older "What we need" / "What we are doing next" subsections in memory_knowledge may now contradict the new Current State notes (plan_state warned).
- The two analysis findings are `inferred`: scripts live in the 11-29/11-30 scratchpad (`thoughtq_*.py`, `bookdom_*.py`) and may be cleared by a reboot.
- Never label for Travis (J-4872 and any founder hand-label job). No Claude label is Travis's.
- The shared-tree git rule stands: no stash/reset/checkout--/restore/clean.

## Pointers
- `C:\Nascence\docs\plans\memory_knowledge.md`
- `C:\Nascence\docs\plans\memory_multiway_linking.md`
- `C:\Nascence\docs\lab\jsondu_phase0\SPEC.md`
- `C:\Nascence\docs\staged\jsondu.md`
- `C:\Nascence\docs\staged\tuples_in_a_new_light.md`
- `C:\Nascence\data\co_recall_ledger.jsonl.pre_nulfix_20261130.bak`
