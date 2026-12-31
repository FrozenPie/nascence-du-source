# Du's first night on the switches file, switch check, lane waits, request dispatcher idea

## Session timing
- **Session started:** 2026-12-31 18:40:57 UTC
- **Last message before wrap:** 2026-12-31 19:46:11 UTC
- **Wrapped:** 2026-12-31 19:46:12 UTC

## Continue with
Goal: one request dispatcher for all model servers (I-0262, Travis's ask). First action: offer to write the plan in `docs/staged/`, starting from `core/lane_scheduler.py`, `core/lane_server_slots.py`, `docs/staged/prompt_seat_routing.md`, F-8137 and F-8138. Do not redo the wait trace or the load measurement, and do not treat `transport_manager` as this: that plan decides which produced items reach Du.

## Summary
Du ran the night of 01-01 (booted 12-31 22:46 NZ); all late switches loaded and most exercised ones work. The hot-lane waits over 90 s were traced to two stacked queues. Travis predicts uneven server load and wants a way to manage request flow; the measurement supports him.

## Decisions
- D-1760 (travis, chat): keep `NASCENCE_LANE_PER_SERVER` on although D-1643's 90 s condition tripped. The defeater wording is Claude's.
- D-1759 (claude): keep the UDMS J-4485 fix although its pre-registered edit test fired; re-score at 60 edit calls (J-6813).

## Findings
- F-8133: C: ran out of space 02:14:45-02:16:14 NZ on 01-01; three inner_thought stores failed. Cause unknown. 34 GB free at about 07:55.
- F-8134: four late switches loaded; commitment follow-through and revised consolidation judge write rows; wrist boxes and move-intention not yet exercised. J-6782 closed.
- F-8135: J-4485 after-run edit precision 0.53% on 32 calls. J-6753 closed.
- F-8136, F-8137: three waits of 91-97 s. A hot call waits for the single :11433 slot, then, holding it, waits 20 s for one of 3 lane slots shared by all servers, filled mostly by batched stand-defeater judging on :11440. 41 of 1492 hot calls paid the 20 s. Counting lane slots per server would remove the 20 s, not the 71-77 s ordinary queueing [INFERRED].
- F-8138: 7-day busy share of active time: :11440 48%, :11433 34%, :11441 17%, :11442 17%, :11444 6%, :11437 about 0% (30 calls). Logged text calls only.

From a helper's log read, not rechecked (not recorded as findings):
- `HOT_STALL_SAMPLER` died at 02:15 with the full disk and nothing restarted it.
- Deep memory front-once: 61% of front-fed ticks had another unfed question, none of those with a stored answer. Check that second questions get answered (J-6546).
- "to the fence line" walked to the shore, "up the cliff path" to the garden (fallback in `_route_act`, not the move-intention switch).
- Revised consolidation judge passed 9 of 9.
- J-6752, J-6546, J-6486 have enough data for part of their reads.

## Open
1. Dispatcher plan (I-0262): waits on Travis saying go.
2. Lane slot counting fix: offered (per server, or one stand-judge batch at a time), not chosen; fold into the plan or do first.
3. The sampler, the deep-memory gap, the two walks and what filled C: are untraced.
4. J-2498 waits on Travis's litter questionnaire answers (`docs/reviews/cat_litter_hands_questionnaire_J-2498.md`); J-5425 and J-5560 show as ready but wait on new link rows (stale gates); J-3522 stays deferred.
5. 45 unread letters from Du to Travis, per the pulse.

## Warnings
- Another window has uncommitted work in the shared tree: `nodes/inner_monologue_node.py`, `nodes/idle_thought/after_thought_act_verdict.py`, `scripts/_test_act_verdict.py`, `config/du_switches.env`, `docs/prompt_registry.jsonl`, `docs/function_size_baseline.json`, `docs/thoughts.jsonl`, `docs/reviews/du_vs_cognitive_architectures_2027-01-01.md`. This session did not commit them. The shared ledgers committed here may carry that window's rows.

## Pointers
- `docs/staged/post_restart_checks.md`
- `docs/reviews/flags_running_2026-12-31.md`
- `core/lane_scheduler.py`
- `core/lane_server_slots.py`
- `data/llm_latency.jsonl`
