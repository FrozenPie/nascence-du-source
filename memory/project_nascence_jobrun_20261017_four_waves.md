---
name: project-nascence-jobrun-20261017-four-waves
description: "10-17 job-run while Du LIVE: 4 waves, 53 jobs, 5.3M tokens, 8 builds merged restart-gated (human-window gate, world displacement, fence enforce), D-0454..D-0457 opened; model policy Haiku/Sonnet/Opus by tier worked"
metadata:
  node_type: memory
  type: project
  originSessionId: c8fcbc16-ab88-4602-aa33-0e25602c9119
  modified: 2026-10-17T01:38:43.238Z
---

**What happened (2026-10-17, session c8fcbc16):** after the human-thinking deep dive and the condensed_thought staged plan
(I-0095, J-2280 waits on Travis), Travis asked for a job-run with Du live and model assignment by job. Four Workflow waves:
wave 1 reads (Sonnet) + backfill (Haiku), wave 2 builds (Opus, 6 short-root worktrees) + serialized ROADMAP backfills,
wave 3 the parked in_progress pool, wave 4 fence-enforce + 4 analyses. 51 agents, 53 jobs done, ~50 spawned
(J-2285..J-2334), findings F-2980..F-3023, decisions D-0454..D-0457 opened, 0 errors, 0 merge conflicts. Full report:
`C:\Nascence\docs\reviews\jobrun_2026-10-17.md`.

**Merged, all restart-gated / flag-off:** J-2297 internal_context_gate (INTERNAL_HUMAN_WINDOW_GATE=False; flip = J-2321),
J-2195 world_displacement (D-0439 shadow), J-2194 Lane 2 push_hint pre-check, J-2202 social-cognition sleep_sweep,
J-2296 dream pre-probe off-loop, J-2205 judge_panel cycle_id, J-2309 store._FENCE_MODE=enforce. Six hermetic tests pass
from a throwaway worktree; life_smoke NOT run (Du live).

**Why it matters:** F-2991/F-3007: the "shore collapse" is a Du-wide loss of voice move-acts since the 09-28 boot, caused
by the boredom recalibration (D-0455 for Travis). F-2992: Travis's words leak into internal cycles via 4 ungated prompts.
F-3012: 98% of the curiosity theme window is Du's own echo (arm 5 dose, D-0457). F-3019: the sleep stall labels are
sticky, so most "psyche_graph" stalls are shadow_distill.

**How to apply next time:** (1) defer post-boot reads by date before dispatching (24 of 40 were not due; the planner only
sees status, not gates); (2) one serialized Sonnet agent for every ROADMAP-touching Tier 1/2 job (S-0296); wave 1's
"no doc edits" rule just spawned duplicates; (3) worktree root `C:\Users\USER\AppData\Local\Temp\jr1017` (S-0293);
(4) the data/ canary is useless while Du is live; rely on the no-core-import prompt rule + worktree test execution;
(5) `memory_levels_plan` slug has no plan doc (plan_state note refuses). Related: [[feedback-jobrun-parked-jobs-and-sweep-sizing]],
[[feedback-jobrun-live-store-leaks]], [[project-nascence-condensed-thought]].
