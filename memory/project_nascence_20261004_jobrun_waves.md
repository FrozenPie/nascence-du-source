---
name: nascence-20261004-jobrun-waves
description: 10-04 /job-run waves 1-3 while Du was down (21+ restart-gated builds merged, none live until the next boot); open founder decisions D-0242/D-0347/D-0348/D-0349/D-0350; token costs and usage; next-boot checklist
metadata:
  node_type: memory
  type: project
  originSessionId: 2315a7b3-9526-4ef6-b6e9-5b57b923a07f
  modified: 2026-10-04T04:30:50.603Z
---

**State:** Du has been DOWN since 10-04 06:56:02 (Travis's /quit farewell); supervisor and all hubs are down too (only hud\server.py + the UDMS mcp run). Everything below is
merged to master (HEAD after wave 2 = c9b3bca, checkpoints d168fe9/24d0a73/cc9b1b3) but NOT LIVE until Du's next boot. Cost: wave 1 = 9 jobs, 2.97M tokens, 56 min; wave 2 = 12 jobs,
3.74M, 47 min; wave 3 = 5 jobs (leak-class fixes). Usage reading after wave 2: 5-hour window 63%, weekly 51% (it was 46% before wave 1, so ~2.5% weekly per 3.3M-token wave).

**Merged (wave 1):** D-0340 idle-condition decay gate (J-1768; if Du stays down past 10-11 06:41 NZDT the whole pool halves once on the first scan back), D-0339(d) atomic heavy write +
move-aside for subconscious_state.json (J-1767), D-0336 fix (b) shadow ended (J-1765), chapters seed scan as a guarded blocked matrix product (J-1744: 10 s vs ~2,775 s, identical seed/cluster),
D-0332 climate label view SHADOW (J-1763; completion dropped from the cluster), D-0333 seed-tin words (J-1764), D-0344 untangle/secure (J-1772), D-0346 peers regenerate x2 then skip (J-1773, 6 h cooldown),
D-0326 Principle D doc rewrite (J-1759). **Wave 2:** adoption_state default UNSEEN (J-1777), Epistemic Independence readout script (J-1776), shore nest egg count (J-1750), D-0345 shore nest look + SHADOW gate
logging data/nest_gate_shadow.jsonl (J-1774), D-0335 N=30 min encounters read at graduation time only (J-1766; stored graduations never re-judged), D-0271 guarded bare "candles" (J-1755),
D-0325 hands_trace caps 1200/400 (J-1758), D-0286 six rotating /quit farewells (J-1756; five new wordings are Claude-drafted, listed in F-2410 — Travis may want to read them), satisfaction write fence (J-1783),
dosed_coupling.md folded under the cap (J-1778). **Not shipped:** D-0327's topological tie-break (J-1760, report-rather-than-ship): the full-corpus claim simulation showed 974 already-filed
fragments (948 of the finished Origin-of-Species book) would flip claimant on a re-file → D-0350. J-1731: the silent pre-affect prior is the 0.86 floor (J-1366), not a swallowed error → D-0349.

**Open founder decisions:** D-0242 (disk; C: 73.9 GiB free 10-04, about -5 GiB/day), D-0347 (extend the persistence hardening to frontier.json and pursuits_active.json?), D-0348 (should the tin cue
outrank earlier cues when the look verb reaches it? only ~1/3 of narrated tin looks reach it as built), D-0349 (where the pre-affect floor should sit), D-0350 (chapter-ID collision: hold / ship anyway /
identity-first build). D-0341 is Travis's own action (remove Startup\Ollama.lnk).

**Next-boot checklist:** nascence.log should show `[chapters] seed scan done` with seconds; the first /quit sends farewell variant 1; shore looks at eggs/nest answer with the nest line; data/nest_gate_shadow.jsonl
accrues; climate_reknee_shadow rows carry schema v2; no `guard_path ... satisfaction_state.json` refusal lines for the live process; check J-1768 shipped BEFORE booting (first pool-wide halving was due 10-05 11:29 NZDT);
the two J-1755 judgement calls (hedged "I could fetch a candle" shape counted as a deed that dispatch drops). Follow-up reads are queued with not-before dates (J-1782 10-05, J-1791 10-06, J-1794 10-12, J-1795 10-14,
J-1796 10-18...). Related: [[feedback_jobrun_live_store_leaks]], [[project_nascence_20261003_sweep_outcomes]], [[feedback_jobrun_parked_jobs_and_sweep_sizing]].
