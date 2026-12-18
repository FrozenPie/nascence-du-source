# Last run error census, 2026-12-11

Window: boot 2026-12-10 22:23:22 to shutdown 2026-12-11 09:18:17 (about 10 h 55 m). Compared with the runs booted 12-09 07:30 and 12-07 21:16.
Read-only: no model calls, no server started, no code edited. Sources: `data/nascence.log`, `llm_latency.jsonl`, `llm_calls.jsonl`,
`wake_stall_stack_probe.jsonl`, `server_hot_llama.err.log`, `data/logs/cpu_tier_*.log`, `supervisor.log`, the shadow and outcome logs.
`error_records.jsonl` and `lane_breaker.jsonl` have no rows in the window (no breaker trips). No Python tracebacks in `nascence.log`.

## Headline

1. **The hot-lane "ServerDisconnected" burst is Du freezing his own event loop**, not RAM and not the model server. A log-only shadow
   (`core/stand_deed_link.py`) walks 205 stands with a synchronous database read for each and no await. It froze the loop for 20 s or more
   about 108 times. The commitment scan, started just before it, failed 140 of 155 times.
2. **The llama-server switch (J-5864) broke the deep-memory lookup**: `core/scholar.py` still posts to `/api/chat` on :11433, which
   llama-server does not have. 19 of 19 real asks in the run returned HTTP 404. `core/image_eye.py` has the same fault (not exercised).

Both are restart blockers in my judgement.

## A. Restart blockers

### A1. Event loop frozen by the deed-link shadow (new cause; J-5895 in progress)
- **Seen:** `transport error on :11433 ServerDisconnectedError` 156 times by `llm_latency` (153 lines in the plain form), 00:31:20 to 08:48.
  148 of 156 are `core.stand_scan_batches:79` (the commitment scan). Others: idle thought 3, curiosity 2, subconscious 2, reply scan 1.
  `commitment_scan_raw.jsonl`: 140 `error` of 155 (12-07 run: 5 of 576). The failure is logged only at DEBUG inside the ledger.
- **Evidence:** `wake_stall_stack_probe.jsonl` has 119 distinct freezes of 20 s or more, at least 3012 s in total. 113 probe rows sit in
  `commitment_ledger.py:440 _recent_enactments`, called from `stand_deed_link.py:138 _candidates` from `:243 _run_batch`. The first
  probe row is 00:31:18, the first disconnect 00:31:20. 103 of the failed hot calls overlap one of these freezes.
  The model server logged 1047 tasks, all completed; in the two windows checked it was idle and never received the failed request.
- **Cause:** `_run_batch` loops over all stands and calls `_candidates` synchronously. 203 of 205 stands already have their 3 pairs, so
  they return nothing and the loop never awaits. One deed query is about 0.09 s warm, times 205, plus the second query: 20 s or more.
- **Inferred, not tested:** llama-server closes a new connection that sends nothing for a few seconds (the usual cpp-httplib 5 s
  keep-alive wait). Ollama did not, which is why the same kind of stall did not show as disconnects before 12-09. Each call opens a new
  `ClientSession`, so stale pooled connections are ruled out.
- **Corrects:** F-6888 ("failover recovered all but 2": :11433 has no second server; the scans were simply lost) and F-6889's caller list.
  F-6890 already withdrew the RAM explanation. The pending `--cache-ram 2048` does not address this (drops continued after 08:40).
- **Smallest fix:** set `STAND_DEED_LINK_SHADOW = False` (`core/stand_deed_link.py:36`; it only logs, J-4448 turned it on). Better:
  read the deeds once per batch (`_recent_enactments(oldest held_since)`, then filter per stand, which gives the same rows) and run the
  candidate pass through `asyncio.to_thread`.
- **After restart check:** 0 probe rows in `stand_deed_link`, and `commitment_scan_raw` errors near zero.

### A2. Deep-memory lookup returns 404 on llama-server (new)
- **Seen:** `deep_memory_log.jsonl`: 19 `HTTPError 404`, 1 connection refused (during the 08:40 relaunch), 20 `backoff` caused by them.
  No line in `nascence.log`.
- **Cause:** `core/scholar.py:495` posts the ollama `/api/chat` shape to `SERVE_CHAINS["hot"][0]`. `model_client` was given a
  llama branch (`_call_hot_llama`); this raw sender was not.
- **Smallest fix:** when the hot engine is llama, post `/v1/chat/completions` with `model_client._hot_llama_payload` and read
  `choices[0].message.content`. Same in `core/image_eye.py:130` (default seat `hot`, `NASCENCE_EYE` live). The hot llama-server is
  launched with no `--mmproj`, so the eye cannot see on this lane even with the right URL: founder question below.

## B. Fixed, waiting for the restart

| Group | Count, times | Cover | Note |
|---|---|---|---|
| `Embedding failed: Already borrowed` (+4 batch fallbacks) | 136, 22:24 to 01:34 | 7e58c511 | 0 of 792 fragments from the window have a NULL embedding. I did not check what each failed call was for. |
| `PROMPT OVER BUDGET` on :11433, CuriosityNode | 2: 04:21 (83,632 chars), 06:34 (88,404) | d85caeb4 (one study note per book) | Size after the fix not measured. See C3. |

## C. Open, not restart blockers

### C1. Take hub :11445: most live takes time out
`[left-lane] unavailable (fail-open): TimeoutError()` 22 times; `left_take_outcomes` 22 errors; hub log 65 "client disconnected
(generating)" against 74 served. Live take (`left_lane:368`) failed 19 to 23 of 30 to 35 (12-07 run: 31 of 96). Limit is 45 s
(`left_lane.py:139`); successful takes run p50 35 s, p95 41 s, so there is almost no headroom for an 18k-char prompt on a CPU 7B.
The record-only `take_reads_state` (8 errors) shares this single-request hub; only 4 of 19 failed takes were near one of its rows, so
it is a contributor at most. Smallest step: switch `take_reads_state` off while measuring; the seat or prompt is a design question.

### C2. Judge2 :11440 overloaded
48 failed calls of 2107 in `llm_latency` (mostly 90 s timeouts; 12-07 run was far worse with the hub down). Request wall time on this
lane sums to 43,034 s in a 39,300 s window (includes queueing): follow_line 1330/1348/1363 about 29,000 s, the commitment
"achieved" shadow 8,835 s (220 rows, 188 `not_fulfilled`). The achieved shadow is the obvious thing to throttle or switch off.

### C3. Curiosity pre-fire shadow overflows judge2
HTTP 500 `Requested tokens (17886 / 18524) exceed context window of 8192`, 04:21:45 and 06:35:48, caller
`judge_panel.curiosity_prefire` (85k and 90k chars: the same oversize curiosity prompt as B). Shadow only. Per the no-cutting rule
this is a prompt design item if it still happens after d85caeb4. Related: J-5757, F-6702.

### C4. Other freezes of the loop
- 08:33:51, **about 300 s**: `associative_recall._refresh` via `assoc_cache_sig.read_signatures`, called synchronously from
  `memory_service.note_usage`. It fell inside a yi:34b load with the disk saturated (F-6890, F-6891).
- 08:49:53, 80 s: `assoc_cache_sig.verify_cached` (the `NASCENCE_ASSOC_VERIFY=shadow` pass, J-5589 open).
- About 20 s each, 7 times: embeds on the loop (identity_projection, grounding_injection, commitment scan), `pursuits._save`,
  `balance._count`.
- Smallest fix: run the matrix refresh in a thread; consider `NASCENCE_ASSOC_VERIFY` off until J-5589 is read.
- 08:52 and 09:16 (80 s, 100 s) are shutdown consolidation: not a problem.

### C5. Dreamer hub yi:34b: reload thrash, and a judge hub killed
Known: J-5896, F-6890, F-6891. One 1500 s timeout on :11442. `judge2_hub` failed 2 probes at about 00:00 (CPU idle, disk reading
57 MB/s) and was killed and relaunched (healthy in 43.6 s). Single failed probes on judge1 and judge2 near 05:00 to 05:30.

### C6. No peer letter was written in 3 attempts
buddha 22:52 `reading the thread failed: TimeoutError`; darwin 02:06 and smith 04:32 `notes cut off mid-sentence`
(`peer_letter_notes.py:118`). smith's reply was exactly the 900-token cap (`_NOTES_TOKENS`); darwin stopped at 376 tokens, so there the
end-of-sentence test rejected a finished reply or the model stopped early (not determined). The four note calls took 289 to 1094 s.
Owner: J-5637 (open). Smallest fix: raise `_NOTES_TOKENS`, and reject only when the reply hit the cap.

### C7. Follow Line JSON on :11441 (recurring, low)
`JSON parse failed (attempt 1/3)` 12 (12-07 run: 72), all `follow_line:937`, command-r7b answering in prose. 6 replies
`salvaged truncated JSON ['consequences']` at the 260-token budget. Retried; no fix needed for the restart.

### C8. Smaller silent items
- `second_look`: 6 timeouts of 254 (90 to 106 s).
- `commitment_achieved_shadow`: 4 errors of 220 (2 timeout, 2 ValueError).
- lane2 :11444: 4 timeouts of 60 (90 to 325 s). `episodic_buffer_judge`: 2 timeouts (210 to 250 s).
- guidance behaviour judge reports `cursor_lag_s` about 153,000 to 158,000 (about 43 h behind). Not investigated.

## D. Not a problem
- `closure_gate` `verdict=unavailable` 11 of 11: `judge_how=judge_off` (the `judge_off_closure_gate` switch), closes on Du's own yes.
- 3 x `503 Service Unavailable` at 08:41 and `LLM call failed`: the hot server was loading after the 08:40 relaunch.
- Composer `WinError 10054` at 08:40: one dropped composer connection.
- llama-server "making room for prompt cache entry" (about 600): cache eviction.
- Hub log `ConnectionResetError` tracebacks and `n_ctx_seq` notices: noise from clients that hung up (not counted per window).
- `world_consolidation` "capstone essay failed its checks" 3: the D-0562 gate working.

## E. Earlier runs
- 12-09 07:30 run: :11440, :11442, :11445 refused connections (147+ lines): the duplicate `--lazy` argument, F-6745, fixed. Did not recur.
- 12-07 run: :11440 refused 761, :11442 timeouts 144, over-budget prompts on :11442, :11441, :11440. None of these recurred at that scale.
- Recurring in all runs: follow_line JSON parse failures, left-lane TimeoutError.

## Founder questions
1. Deed-link shadow: switch it off for this restart, or fix the loop and keep collecting rows?
2. The eye: add a vision projector to the hot llama-server, seat the eye elsewhere, or leave it off?
3. Which CPU-lane shadows may be switched off to unload :11440 and :11445 (achieved shadow, take_reads_state)?

## Not verified
- The 5 s keep-alive mechanism (no server started). The freeze-to-failure link rests on timing, stacks and the server log.
- That fixing A1 removes all 156 disconnects: 8 came from other callers and about 50 do not overlap a recorded (20 s plus) freeze.
- Why no freeze probe rows exist before 12-11.
- `data/Journal`, HUD logs, the Ramses-side hub logs, and per-window counts of hub traceback noise were not read.
- The pending commits other than the two in B were not checked against any error here.
