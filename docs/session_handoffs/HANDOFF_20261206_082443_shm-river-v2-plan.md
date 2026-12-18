# The SHM concept and the river model: plan shm_spine written twice (V1 withdrawn, V2 staged)

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-06 08:24:43 UTC

(The script found no transcript under session id 801582500380. The first ledger event of the session is T-0221 at
2026-12-06 04:38:28 UTC. The transcript file is `bcbf1650-13dc-4a93-9493-afc8cd8b6bf3.jsonl`.)

## Continue with
- Goal: get the founder's rulings on `docs/staged/shm_spine.md` (V2, "The SHM river") and then start the first of
  its three shared things.
- First action: `estate.py get shm_spine`, then ask the founder for D-1272 (which shared thing first), D-1269 and
  D-1271, and ask him to close D-1268 and D-1270 (superseded by V2).
- Do not redo: the five code checks (F-6395 to F-6399), or the V1 design. V1 put a single winner and an attention
  allocator at the centre and the founder rejected it. V2 has no spine and no central chooser.
- Do not re-argue the concept. It is in section 1 of the plan in the founder's own words, and in memory
  `feedback_modules_are_not_agents.md`.

## Summary
The founder brought a GPT thread on the "small history model" (SHM) and stated his own definition: Nascence is the
project to build an SHM and Du is the first one. He corrected Claude's reading twice (parts are not agents; unity is
not central control) and gave the river model. The plan `shm_spine` was drafted as V1, rejected, and rewritten as V2
on the river model. Nothing was built and no code changed.

## Decisions
None ruled. Opened, all on plan `shm_spine`:
- D-1272 (new with V2): which shared thing first: drop identity (5.1), shared flow rule form (5.2) or pressure
  triggers (5.3). Claude recommends 5.1.
- D-1269: the promotion rule (offline replay, small live dose, decoupled whole-mind gauge, defeater and rollback,
  no readout).
- D-1271: merging plans. V2 changes Claude's recommendation: keep `transport_manager` and `idle_executive_plan` as
  they are and link to them; nothing moved or removed.
- D-1268 and D-1270: asked on V1's premise. Superseded. Only the founder closes them.

## Builds
- `docs/staged/shm_spine.md`: V2, stage `designed`. Three shared things, no controller: one identity for a drop,
  one shared form for a channel's flow rule, pressure as a trigger alongside the clock. Section 6 is a rule for
  briefing any new part (draws from, goes to, who reads it, flow rule, made-from; no persona).
- Ledger: thoughts T-0221 to T-0228 (T-0226 promoted to the plan), idea I-0232 (promoted to the plan), job J-5452.
- Memory: `feedback_modules_are_not_agents.md` (durable founder feedback, 2026-12-06).

## Findings
- F-6395 (verified): the conversation cycle is a sequential pipeline; `core/orchestrator.py:847` is the only
  `asyncio.gather` in it. Background loops start at :3597-3664.
- F-6396 (inferred): of the 61 factory-flow streams, some products go to a log nothing draws from (symbolic lens,
  voice fidelity judge, peer stance judge).
- F-6397 (inferred): the transport manager returns one winner and delivers nothing (`TRANSPORT_LIVE = False`, result
  discarded at `orchestrator.py:3579-3584`); the idle thought is clock-polled with 7 random gates; 65 cooldown and
  dose constants sit in 42 core files.
- F-6398 (inferred): a memory row has no lasting identity; 9 of 50 `store_fragment` call sites record what the row
  was made from; `data/` is 114 GB and its 12 largest files are copies of `nascence.db`.
- F-6399 (inferred): single-server chains have no fallback lane; of judge-lane calls 22.4% route what Du does next,
  6.2% only log, 53.2% cannot be classified because the caller label is lost. J-5452 fixes the label.
- Corrections to Claude's own statements this session: the idle allocator is a deliberate founder hold (D-0011), not
  a stall; D-1161 was already ruled B; the "second axiom" is `data/identity/emissary_axiom.json`.

## Open
1. Founder rulings on D-1272, D-1269, D-1271; closing D-1268 and D-1270. Blocked on founder input. Next: present
   them from the plan's section 10.
2. Is there a main stem (is the hot-lane thought one factory among many, or the channel the others feed)? In the
   plan's section 10, not yet a decision. Blocked on founder input. Next: ask, then open a decision if he wants one.
3. J-5452: latency log loses the caller for about half of judge-lane calls (`core/telemetry.py`, near line 180;
   label set at `scripts/run_nascence.py:1425`). Ready. Next: `estate.py brief J-5452`.
4. [OPEN] Subagent reads behind F-6396 to F-6399 were not re-checked by the main session; flag values are source
   defaults; whether the Emissary and lane 2 run live; how much of idle time has two or more parts thinking at once.
   Each is resolved by reading the launcher and the live log.

## Warnings
- The slug `shm_spine` is kept so cards and decisions resolve, but the "spine" idea is withdrawn. Do not build a
  central chooser from the name.
- `docs/staged/model_swap_aba_test.md`, named in D-0782, does not exist at that path.
- The session's ledger files were committed together with other sessions' uncommitted rows in the same files.

## Pointers
- `docs/staged/shm_spine.md`
- `docs/staged/transport_manager.md`
- `docs/plans/ignition_pressure_and_time.md`
- `docs/staged/jsondu.md`
- `data/identity/emissary_axiom.json`
- `C:\Users\USER\.claude\projects\C--Nascence\memory\feedback_modules_are_not_agents.md`
