# Ramses hubs on the 15-task coding bank

## Session timing
- **Session started:** 2026-11-22 09:34:40 UTC
- **Last message before wrap:** 2026-11-22 20:46:08 UTC
- **Wrapped:** 2026-11-22 20:46:08 UTC

## Summary
A side session of the MoE seat benchmark ran `scripts/code_bench.py`'s 15 executable coding tasks against every model served on the Ramses machine (LAN-HOST), one hub and one request at a time, with Du down. All five hubs answered with no transport failures; the best was command-r7b at 6/15, and deepseek-r1 scored 0/15 because of an effective token cap on the hub, not because of ability.

## Builds
- `scripts/code_bench_hub.py`: a wrapper that imports `code_bench` (`T`, `extract_code`, `run_task`) and talks to the Du hub API (`/api/chat`, no `/v1`), sending the same request shape as `core/model_client.py` (think false, stream false, options temperature / num_predict / num_ctx, keep_alive). It strips `<think>` blocks before code extraction and reports `reasoning_chars`. A transport error or timeout is kept as a row with `transport: true`, counted apart from wrong answers. `scripts/code_bench.py` was not edited.
- Results in `docs/lab/moe_bench/ramses/`: one JSON per hub, `*.log`, `run_all.sh`, `SUMMARY_2026-11-22.md`. All of it is already in HEAD, committed by another session in `9688d907` ("MoE seat benchmark and hot-lane shakeup ..."), so this session made no commit of its own.
- Evidence ledger: F-5590 (confidence inferred; screening only).

## Findings
Each hub's model was confirmed with `/api/tags` before the run. One run each, temp 0, 900 s timeout, 2048 max tokens (4096 for deepseek).

| model | hub | passed | median s | max s | tokens total / max per call | tok/s |
|---|---|---|---|---|---|---|
| command-r7b | :11441 (3070) | 6/15 | 2.97 | 5.4 | 2828 / 336 | 65 |
| mixtral:8x7b | :11438 (i9 CPU) | 4/15 | 37.6 | 75.2 | 3477 / 447 | 5.4 |
| falcon3:7b | :11436 (i9 CPU) | 3/15 | 33.4 | 74.4 | 3553 / 534 | 7.0 |
| granite3.1-moe:3b | :11437 (1650 Super) | 1/15 | 1.49 | 2.6 | 2288 / 292 | 103 |
| deepseek-r1:7b | :11444 (i9 CPU) | 0/15 | 150 | 156.7 | 15134 / 1076 | 7.1 |

Local reference from the sibling run: Qwen3.6-35B 15/15, Gemma-4-26B 14/15, Ministral-8B 9/15 (median 7-8 s). No Ramses model comes close. The failures on granite, falcon and mixtral are wrong answers (invalid CommonJS in the JS tasks, functions that mutate their input), not transport problems.

The deepseek-r1 result is a hub artefact. Every call stopped at 664-1076 completion tokens although num_predict was 4096, and the hub reported no length stop (eval_count differed from num_predict). Eight of 15 replies were reasoning only with no answer, and the seven that finished thinking gave prose with no fenced code block. [INFERRED] The cap may be the hub's fixed context size; [OPEN] the real cause is not established. Resolving it needs the launch arguments of the :11444 server, which this session was not allowed to read or change.

## Open
1. deepseek-r1 on the Witness hub needs a fair retest if its code ability matters. Blocked on knowing why the hub stops near 1075 tokens (founder or whoever manages Ramses). Next action: look at the :11444 launch `--ctx` value, or ask for a run with a larger context.
2. The bank is saturated at the top and weak at the bottom. Next action: harder tasks are already noted in `docs/lab/moe_bench/NOTES_2026-11-22.md`.

## Warnings
- `docs/findings.jsonl` and the other ledgers carry other sessions' uncommitted edits. F-5590 itself is already in HEAD, but do not commit the whole file on this session's behalf.
- Ramses is a machine this session did not control. Only ordinary chat requests and read-only `/api/tags` / `/api/ps` GETs were sent; nothing there was started, stopped, loaded or edited.

## Pointers
- `scripts/code_bench_hub.py`
- `docs/lab/moe_bench/ramses/SUMMARY_2026-11-22.md`
- `docs/lab/moe_bench/NOTES_2026-11-22.md`
- `docs/staged/moe_seat_benchmark.md`
