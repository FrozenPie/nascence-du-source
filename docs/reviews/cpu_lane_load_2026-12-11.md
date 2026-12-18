# CPU lane load, 2026-12-11: why the lanes were overrun and what fixes it

Read-only investigation (task T-lanes). Du down, no model calls, no servers, no code changed.
Sources: `data/llm_latency.jsonl`, `data/judge_panel_log.jsonl`, `data/logs/cpu_tier_*.log`, `data/logs/supervisor_events.log`,
`data/take_reads_state.jsonl`, `data/logs/commitment_achieved_shadow.jsonl`, the hub and caller code.

Windows used (local time): **last run** 12-10 22:19 to 12-11 09:18 (10.7 h Du up). **7d** = the three runs from 12-06 16:27 (62.5 h Du up).
Machine: Threadripper 3970X, 32 physical cores / 64 logical, 63.9 GB. (The "16" in J-5033 is the benchmark's thread setting, not the core count.)

## 1. Short answer

1. Only **:11440** (falcon3 judge) was overrun by demand. In the last run 72% of its compute was the Follow Line panel.
2. **:11442** (yi:34b) is slow and huge, and a **bug unloads it right after any reply that took longer than its idle limit**.
3. Every CPU hub **prefills with 64 threads**: the hub never sets `n_threads_batch`, and llama-cpp-python 0.3.22 defaults it to the logical CPU count.
4. **RAM** runs out when yi is loaded (28-32 GB resident for a 19.5 GB file).
5. :11439 (gemma) was not overrun. Ramses is mostly idle.

## 2. Per port

`busy` = union of client call intervals / Du-up time (includes queue wait and model loads). `depth` = summed call seconds / union.
`queued` = share of calls that started while another call to that port was in flight.

| Port | Model | Last run: calls / failed / busy / depth / queued | p50 / p90 s | 7d: calls / failed / busy / depth | Call-seconds per Du hour (last run) |
|---|---|---|---|---|---|
| 11433 | qwen3.5 GPU | 1186 / 13% / 34% / 1.19 / 27% | 9.8 / 26.5 | 6873 / 3% / 46% / 1.35 | 1475 |
| **11440** | falcon3 | 2103 / 2% / 53% / **2.40** / **75%** | 16.4 / 54 | 20231 / **28%** / 65% / **3.85** | 4611 |
| **11442** | yi:34b | 19 / 5% / 38% / 1.00 / 5% | **796** / 1501 | 170 / 12% / 48% / 1.17 | 1366 |
| 11439 | gemma4:12b | 87 / 1% / 14% / 1.05 / 7% | 56 / 107 | 406 / 5% / 11% / 1.05 | 547 |
| 11445 | falcon3 take | 35 / **66%** / 4%* / 1.00 / 0% | 45 / 56 | 185 / **46%** / 4%* | 140* |
| 11441 | Ramses command-r7b | 1158 / 0% / 12% | 3.0 / 6.7 | 6751 / 1% / 18% | 447 |
| 11444 | Ramses deepseek (Witness) | 60 / 7% / 6% | 28 / 62 | 536 / 3% / 6% | 213 |
| 11437 | Ramses granite | 7 / 0% / 0% | 6 / 10 | 93 / 0% / 0% | 4 |
| 11436, 11438 | Ramses falcon3 reserve, mixtral | no calls | | no calls | 0 |

\* :11445 also served `take_reads_state` record-only looks, which write **no latency row**: 105 looks, 8,677 s in the last run (50 ended in error).
Its real occupancy was about 26%, of which about 85% was record-only.

Most of the 7d :11440 failures are one night (12-08 23:00 to 12-09 07:xx) of fast refusals (median 2 s): the hub was down (J-5861).

Two or more CPU hubs generating at once: 23% of the last run (35% over 7d); three or more: 3-4%.

## 3. Which calls make the load (last run)

Compute seconds = time from max(call start, previous reply on that port) to reply, so queue wait is not counted twice.

**:11440, 20,573 s (53% of wall)**

| Caller | Registry | Status | Calls | Compute s | Share |
|---|---|---|---|---|---|
| Follow Line stop-5 panel (`core/follow_line.py` `_judge`) | P-0102 | LIVE | 1648 | 14,745 | 72% |
| 'achieved' retirement gate (`commitment_ledger._achieved_shadow`) | P-0125 | LIVE gate despite the name | 220 | 2,251 | 11% |
| pursuit "advances" panel | P-0100 | LIVE | 144 | 1,311 | 6% |
| curiosity pre-fire check | P-0118 | SHADOW | 20 (13 failed) | 862 | 4% |
| consolidation wisdom judge | P-0126 | SHADOW | 22 | 704 | 3% |
| dream resolution judge | P-0107 | WRITE-ONLY | 8 | 211 | 1% |
| stand/deed link judge | P-0134 | SHADOW | 8 | 117 | 1% |

**:11442, 14,641 s (38%)**: collision dream scene 55% (P-0139), peer letter notes 23% (P-0156), unnamed `asyncio` caller 13%, after-dream extract 9% (P-0140).
The registry marks P-0139, P-0140 and P-0156 DORMANT but all three ran: those rows are stale.
`closure:compose_line` was 57% of yi compute over 7d and is **already gone** in the last run (D-1306).

**:11439, 5,558 s (14%)**: gist faithfulness grade 62% (P-0093, fed by the memory-levels shadows, one of which, P-0064 drift, is WRITE-ONLY),
episodic buffer shadow judge 18% (P-0122), peer letter notes 13%, decomposed critic 5% (P-0017, SHADOW).

Already removed before the last run: the ten `judge_off_*` switches (all on in `data/flow_switches.json`) took out lane2 coherence and metaphor,
goal conflict, active imagination, evidence and others. Those were a large part of the 7d :11440 queue.

## 4. Causes

### 4.1 Idle-unload race (new; `scripts/nascence_cpu_server.py` `_idle_unloader`, lines 362-370)
The unloader tests `time.time() - _last_used > idle_unload` **before** taking the generation lock and does not test again inside it.
`_last_used` is set when a generation starts and ends, not during it. Any generation longer than the limit (60 s for yi; yi calls take minutes)
leaves the unloader waiting on the lock, and it unloads the moment the reply is sent.
- :11442 log, all history: 511 of 618 unloads fired within 1 s of a reply; 301 of those reloaded within 30 s.
- Last run: 21 loads, 8,551 s loading; **12 of them (3,705 s) came within 60 s of a reply** and should not have happened.
- All history: 279 such loads, 61,904 s (17 h).
- Fix: inside `async with get_gen_lock():` re-test `llm is not None and time.time() - _last_used > _ARGS.idle_unload` and skip if false.
J-5896 / F-6891 name the reload thrash and blame the 60 s limit; they do not name this race. Raising the limit alone would not fix it for calls longer than the new limit.

### 4.2 Prefill thread oversubscription (new)
`Llama(... n_threads=_ARGS.threads ...)` with no `n_threads_batch`; `llama.py:306` sets it to `multiprocessing.cpu_count()` = 64.
So decode uses 14/14/20/16 but **every prompt ingestion uses 64 threads per hub**, on 32 cores. Judge calls are prefill-heavy (long prompt, short reply).
`moe_seat_benchmark` section 12 counted 64 requested threads in total; the batch side is up to 256.
Effect size **not measured**. Supporting but confounded by prompt mix: unqueued gemma p50 is 31 s with falcon idle and 66 s with falcon busy (last run), 42 vs 112 s with yi idle vs busy (7d).

### 4.3 RAM
Supervisor samples: yi 20.6 to 32.0 GB resident, gemma 7-9 GB, falcon judge 8.2 GB, take 4.9 GB; free RAM 1.4-4.1 GB (12-11 05:18-05:43).
yi load time was median 346 s, max 1,457 s, against 75 s when the file was still warm. falcon judge loads: median 80 s, max 570 s, which alone exceeds the 90 s judge timeout.
F-6891 measured about 58 MB/s reads. **Inferred:** llama.cpp mmaps the file and also builds a repacked copy, so the process holds both and loads by page faults.
`Llama(use_mmap=False)` is the test (J-5896 already suggests it).

### 4.4 Follow Line volume
About 160 lines in 10.7 h, each up to 5 panel calls (grounds are split into two groups under whole text, J-5450), no board cap (founder, 2026-11-08).
An unqueued falcon3 verdict takes about 14.5 s.

### 4.5 The take hub
19 of 23 failures end at exactly the 45 s take timeout; successful takes have p50 35 s, so there is almost no margin.
21 of 23 failures overlapped :11440 activity, against 5 of 12 successes (small sample, inferred contention).
The record-only looks yield when a cycle starts and overlapped only 3 of 35 live takes, so they are not shown to be the direct cause; they do keep the hub and cores busy between turns.

### 4.6 Duplicate panel seat: smaller than it looks
Both seats are falcon3 on :11440 (F-6896, D-1445). In the last run the second reply arrived a median 1.0 s after the first (same prompt, cached prefix):
it cost 2,050 s of 18,783 s panel time (11%), not half. Not worth overturning D-1445 for.

## 5. Proposed layout

| Lane | Now (decode / batch threads) | Proposed | Note |
|---|---|---|---|
| hot :11433 GPU | unchanged | unchanged | `--cache-ram 2048` loads at next start |
| :11440 judge falcon3 | 14 / 64, unload 300 s | 12 / 12; consider resident after the mmap test | sweep first |
| :11445 take falcon3 | 16 / 64, resident | 16 / 16 | the only deadline-bound call, so it keeps the most threads |
| :11439 gemma4:12b | 14 / 64, resident | 8 / 8 | background only |
| :11442 dreamer | 20 / 64, unload 60 s | 16 / 16, race fixed, no-mmap if it tests well, unload 600 s | later: a smaller MoE or night-only |
| Ramses :11441 / :11444 / :11437 | | unchanged | spare capacity exists on :11436 (reserve, nothing wired) |

Thread numbers are a starting point, **not measured**. With Du down this is the moment for the moe plan's T1 sweep (about 20 minutes), on a real hub with decode and batch set together.

Dreamer alternative (J-5033): Gemma-4-26B-A4B measured about 11 tok/s decode at 16 CPU threads (17.6 in the 11-22 notes). yi produced roughly 2 tok/s in the live log
(about 700 tokens in 372 s, rough). It would also be a much smaller file. It changes the dreaming voice, so it is the founder's call and has not been quality-tested for dream prose.

## 6. Changes, ordered by load removed per effort

| # | Change | Removes (last run) | Effort | Ruling needed | Before restart |
|---|---|---|---|---|---|
| 1 | Fix the idle-unload race | about 1 h of yi loading and disk reads per night | 2 lines + test | no | **yes** (hubs load code only at start) |
| 2 | Pass `n_threads_batch` = `n_threads` in the hub, then set thread values | cuts 64-thread prefill per hub; size unmeasured | ~3 lines; supervisor and `launch_servers.ps1` in lockstep | thread values: founder OK (moe plan T1) | **yes** |
| 3 | Turn off or defer SHADOW / WRITE-ONLY CPU judges (P-0118, P-0126, P-0107, P-0134, P-0122, P-0017, P-0064's grade) with the `judge_off_*` save-the-input pattern | about 1,900 s on :11440 and about 2,300 s on :11439 | one switch each | yes, per judge (their evidence stops accruing) | wanted |
| 4 | Pause `take_reads_state` (record-only; J-5676 wants about 100 produced rows, has about 50) | 8,677 s on the take hub | switch flip | yes (Travis owns the flip) | wanted |
| 5 | Test `use_mmap=False` on yi and falcon (load seconds, resident size) | possibly most of the load time and about 10 GB RAM, inferred | 1 flag + one measured load, Du down | no for the test | test first |
| 6 | Follow Line judging: defer when the hub has a queue or to night; or move it to another seat (:11436); or restore a cap | up to 14,700 s, 72% of :11440 | medium | **yes** | founder choice |
| 7 | 'achieved' gate: ask at night or once per stand per day (220 calls over 39 stands gave 3 'fulfilled', 188 'not', 27 'unclear') | about 2,250 s | small-medium | yes (D-0815, D-1289) | no |
| 8 | Dreamer: collision dreams and letter notes only at night, or replace yi | up to 14,600 s and 20-30 GB RAM | medium | **yes** | no |
| 9 | Take: re-measure after 1-4. If still failing, move the take or accept it | failed takes | | yes if the model changes | no |
| 10 | Single call when both panel seats are the same URL | 11% of panel time | small | yes (D-1445 says leave seats) | no, not recommended now |

Not recommended: serving the take from :11440 (listed as a candidate in J-5896). :11440 is the saturated lane and the take has a 45 s deadline (D-0539 split them for this).

## 7. Measurement gaps to close
- `take_reads_state` writes no `llm_latency` row.
- 6,456 panel calls over 7d carry the label `__main__:1425`, so their caller is lost (fire-and-forget tasks).
- Hub logs carry no date, only time of day; per-run slices of them are reconstructed.

## 8. Not verified
- No model was run: effect sizes of items 2 and 5 and all proposed thread numbers are unmeasured.
- The cause of yi's resident size (mmap plus repack) is inferred.
- Ramses :11436 speed and Ramses memory.
- Whether any Follow Line or 'achieved' verdict would change if deferred.
- Hot lane failures in the last run (140 of 155 `stand_scan_batches` calls) are J-5895's subject, not looked at here.
- That `take_reads_state` row time marks the end of its looks (used for the overlap count).
