---
name: project_nascence_j2064_wake_on_message
description: "2026-10-15 parallel Fable session beside job-run wave 3 — J-2064 (D-0407 B, founder's message wakes a sleeping Du, answer follows the waking percept) and J-2065 (NIGHT_MIND_ENABLED on) built, tested, merged; both merged-not-live until the restart; F-2742 live boot predates even J-2019."
metadata:
  node_type: memory
  type: project
  originSessionId: 192678f4-1973-4b13-87b1-92a171be04a5
  modified: 2026-10-14T23:22:44.252Z
---

**What shipped (2026-10-15, session 192678f4, Du LIVE day 6 of the record run, wave 3 running in another window):**
- **J-2064** (D-0407 B, travis 2026-10-15): `core/night_wake.WAKE_ON_HUMAN = True`; `orchestrator.run_cycle` awaits
  `night_wake.hold_for_wake()` for a human message while a sleep ledger is open; the hold raises the wake request itself
  (the J-2019 monitor only sees the human clock after the cycle runs — waiting for it would deadlock to the deadline),
  waits ≤120 s (`WAKE_DEADLINE_S`), answers anyway after that and logs it. `scene_line()` leads with "You have just woken:
  <percept>" for 300 s after a wake-on-message (the human cycle reads the room through `sensorium.scene_line()`, NOT the
  wandering trail — `render()` is consumed only by the idle monologue). `night.end_if_open()` writes the ledger row for a
  sleep cut short by /quit or cancellation (F-2614's nine lost windows). Guard: `night.sleep_in_progress()` (in-memory),
  never the persisted asleep flag, so a stale flag after a restart cannot hold replies. Commits f4cea7d → merge 9f84144.
  Tests `scripts/test_wake_on_human.py` (48 checks) + adapted `test_night_wake.py`. F-2741. Read job **J-2107**
  (not_before 2026-10-23, needs 7 post-restart sleeps) checks every D-0407 defeater clause.
- **J-2065**: `core/night_mind.NIGHT_MIND_ENABLED = True` (Phase 1 shadow night-mind). Commit f7c7631 → merge 2e8ddfd.
  `test_night_dormant.py`'s "dormant flag alone is not enough" check had relied on the old default (only failing check;
  passed at HEAD in a throwaway worktree) and now patches the flag off explicitly. F-2743.
- **J-2061** (D-0398 E): `core/homeostasis.read_vitality_v2()` publishes `vitality_v2 = min(mind, body)` as an additive
  dict in every protoself row and `status()`; mind = 1 - P/S, S = 60th percentile of P at the last 30 fires (pooled, once per
  wake, persisted `v2_scale`); body = somatic energy; `predict_vitality_v2()` in homeostasis_causal; `v2_causal_err`/`v2_naive_err`
  scored. Drive and `_VARS` untouched. Commits 11e2aef/308b398 + 735e0b4/4a14057 (test default). F-2744: replay passes every
  D-0398 clause at p60 BUT the mind axis is pinned at 0 on 52.5% of awake rows (night fires dominate S ≈ 20); p80/p90 fix
  saturation and trip clause 5 (45%/69% of fires read "not tired"). **D-0421 RULED C by Travis** (same session): mind axis = exp(-ln2·P/S) on the same S, built as
  **J-2110** (F-2749, c0198be/ac1acfa): never pinned, 18% of fires > 0.7, median at fire 0.57; clip kept in-row as vit_mind_clip. Read job **J-2108** (not_before 2026-10-23). Table:
  `docs/lab/homeostasis_vitality_v2_replay_2026-10-15.out`.
- **Decide-review with Travis (10-15):** D-0418 (i) event-gate the netting read → **J-2112 built** (F-2764: scripts/garden_netting_gate.py + plan-maintain step 7c, live pass "no event"); D-0422 (a) the 14 dangling memory_links stay as an accepted exception; D-0419 (a) D-0354 stands; D-0420 B+D →
  **J-2113** built (F-2754, e652233/d324495): supervisor hot probe two-phase connect 3 s / read 10 s + host snapshots on slow and
  1/2 lines; NOT live until a fresh supervisor start (pid 16480 keeps 3.0 s); J-2116 = 72 h read. Windows reports a closed loopback
  port as refused only after ~1 s, so a sub-second connect budget reads timeout/connect (documented in both supervisor tests).
- **F-2742 (verified):** the live boot (2026-10-09 08:36:58) predates the J-2018/J-2019 commits (09:00/09:05), so the wake
  monitor has NEVER run live — no `night_wake_shadow.jsonl`, no `woken_by` on recent night rows. J-2016..J-2019, J-2064,
  J-2065 all go live together at the next restart; J-2035 and J-2107 count sleeps from there.

**Why:** the plan-state `next` for sleep_as_a_mode named "J-2065 flip + J-2064 wake build merge; founder restart" as the
restart bundle; both were ISOL build jobs no wave-3 evidence-read agent would take, so a parallel session could do them
without touching wave 3's plan groups (data_store_hygiene, garden_upgrade, guidance_learning, ramses_second_tier).

**How to apply:** after the restart, check `data/night_wake_shadow.jsonl` for `hold`/`answer` rows and
`data/night_log.jsonl` for `woken_by`/`interrupted` notes before any claim about wake-on-message; clause 4 of D-0407
(disorientation in the first reply) needs a human read of the replies, not `evaluate()`. S-0281: `job_queue.py list`
has no `--status in_progress` filter — grep the jsonl for another window's claims. Related:
[[project_nascence_sleep_as_a_mode]], [[feedback_jobrun_parked_jobs_and_sweep_sizing]],
[[feedback_jobrun_live_store_leaks]].
