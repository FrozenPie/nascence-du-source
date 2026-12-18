# J-5249 Docket Phase 0 finish (2026-11-30, no LLM calls, read-only on data/)

## 1. Census refresh (scripts/docket_phase0_census.py, data/judge_panel_log.jsonl)
Weeks starting 11-05 / 11-12 / 11-19 / 11-26 (partial): 22,145 / 12,418 / 18,326 / 9,755 rulings. Top keys, per-week avg over four weeks: evidence|bears 10,810; follow_line cuts/supported/follows 886/886/854; pursuit|advances 498; active_imagination_novelty 358; lane2 (coherent+held+metaphor) ~490; goal_conflict 158; self_interrogation 146; tension|resolves 110; condensed_thought ~176.
D-0859 defeater (under 1,000 deferrable calls a week): NOT triggered. Read-confirmed deferrable families alone are about 14,000 a week.

## 2. Blocking vs deferrable (code read)
- evidence|bears: caller core/evidence_recall.py gather(). Two sources: Follow Line stop 1 (core/follow_line.py _stop_grounds, run as loop.create_task at line 703, one in flight, capped; delivered later via take_delivery) and Route 2 (inner_monologue_node._evidence_recall, an awaited act whose text is perceived into his stream). data/evidence_log.jsonl, last 7 days: follow_line 1,648 asks, route2 4. So about 99.8% is background. DEFERRABLE, with one caveat: later stops of the same line read the grounds, so docketing delays the line's return, not his thought. Route2 (4 asks a week, about 5 bears rulings each) is blocking-ish and stays inline.
- follow_line cuts/supported/follows: same background run(). DEFERRABLE.
- goal_conflict|conflict: shadow sweep (GOAL_CONFLICT_SHADOW), task-spawned. DEFERRABLE.
- active_imagination_novelty|genuine: shadow hook, applies nothing, fail-open. DEFERRABLE.
- lane2 keys: shadow-only per F-5115. DEFERRABLE.
- NOT classified (consumer not traced): pursuit|advances (verdict feeds live pursuit standing; awaited in the pursuits sweep loop), tension|resolves (live ledger), self_interrogation|genuine (graded after a hot-lane generation), condensed_thought (shadow by name, unread), P-0038 commitment scan consumer.
- Honest limit unchanged: these hubs (:11439/:11440 judge hubs, CPU) are already off the hot lane, so a docket saves hot-lane compute for nothing here; its value is batching and the sealed-ruling experiment, not relief of :11433. Whether judge hubs are the bottleneck is a separate question (F-5826 and the 11-28 hub notes).

## 3. 60-row sealed-ruling sample (design only)
scripts/docket_sample_ids.py (seed 5249, frame 2026-11-13..11-30, rows with a real ruling) writes docs/lab/docket_sample_ids_J-5249.json: 6 strata x 10 (evidence|bears, pursuit|advances, follow_line pooled, active_imagination_novelty, self_interrogation, goal_conflict). Id = "<ts>|<key>".
KEY CONSTRAINT: judge_panel_log rows store NO prompt text (context is 40 chars). The case text must be rebuilt per stratum: evidence = data/evidence_log.jsonl (question + fragment_id into memory store); pursuit = data/pursuits_judged.jsonl (thought, prior_standing); active_imagination = active_imagination_judge_shadow.jsonl; self_interrogation = self_interrogation_shadow.jsonl; follow_line and goal_conflict = not yet traced (a build step must confirm before any run, or swap the stratum). Nothing was rebuilt or ruled here.

## 4. Pre-registered threshold proposal (needs founder call)
Per row, categorical verdicts S (sealed), T (third blind judge, other family), P (post-talk). dBB = share of rows where S != T. dPB = mean of share(P != S) and share(P != T). Leak statistic L = dPB - dBB. Proposal: conversation counts as leaking in if L >= 0.15 AND a one-sided paired permutation test (10,000 shuffles of the post-talk label across S/T roles) gives p < 0.05; no leak if L < 0.05; between is inconclusive and reported as such. n = 60 can only resolve about 0.15 differences (binomial se ~0.06), so per-stratum claims are not allowed, only pooled. If dBB > 0.30 the blind judges disagree too much to read anything: report and stop. Counts verdicts only, never the why text. Du's explanation never reaches T.
