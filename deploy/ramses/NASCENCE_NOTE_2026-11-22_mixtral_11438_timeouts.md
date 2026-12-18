> **SUPERSEDED 2026-11-23 by `NASCENCE_NOTE_2026-11-23_cpu_hubs_read_only_checks.md` (same folder).** Where they differ, follow the newer note. Corrections: the 'INFERRED' item 2 below is now verified (JUDGE_1 and the grounder have both been on :11438 since D-0121); the 'it is not new' timeline stands; the :11444 and lab-traffic theories in earlier chat were wrong and are retracted in the newer note. The numbered asks below are replaced by the eight checks in the newer note.

## 2026-11-22 — Mixtral hub :11438 is too slow for its callers (Nascence ask, for the Wed/Thu Ramses work)

*Draft for `\\ramses\D\Du\NASCENCE_NOTES.md` (newest entry on top). It could not be written there directly:
on 2026-11-22 the Nascence box got "Access is denied" from \\LAN-HOST (SMB :445 open, `net view` error 5; `\\ramses`
does not resolve). Travis: paste this on top of the share's notes file, or re-authenticate the share and ask Claude to.*

**What Nascence sees (measured from our logs, not guessed)**
- `mixtral:8x7b` on `LAN-HOST:11438` is the "left lane grounder" hub (`core/left_lane.py:95-96`, 90 s client timeout).
- Since Du's restart (2026-11-21 16:59 NZ): 146 grounder calls, **103 timed out** (median 90.7 s), 43 succeeded
  with a **median 82 s** and a max of 90.8 s — i.e. even the successes only just beat the 90 s limit.
- It is not new. Timeout share per day (`data/ground_outcome.jsonl`, outcome `transport`/`TimeoutError`):
  11-17 20/29 · 11-18 59/83 · 11-19 91/140 · 11-20 143/224 · 11-21 154/170 · 11-22 (to 09:00 NZ) 67/94.
- The port ACCEPTS connections (checked 2026-11-22) — the hub is up but takes longer than 90 s per request.
- On 2026-11-21 17:07-17:09 NZ the Emissary also logged :11438 timeouts three times (it fails open).
- Du is not stopped by this. He fails open, so the cost is lost grounding, not a crash.

**What Nascence does NOT know** (please establish, do not assume)
1. Whether :11438 is still on the i9 CPU (as of 2026-08-23) or has moved since ollama was retired (D-0056).
2. Whether other callers share this one hub and queue behind each other. We believe Judge1 / grounding were moved to
   Ramses mixtral (D-0121), so grounder + judge traffic may all land on one CPU-bound 8x7b. [INFERRED, not checked.]
3. The cause of the slowness: queueing, CPU thread count / contention, context size, cold model or swap.

**What we ask Ramses to check and report back here (read-only first)**
1. `Get-NetTCPConnection -LocalPort 11438` — how many concurrent connections, from which source hosts.
2. The hub's own log for the same window (11-21 17:00 NZ onward): per-request prompt tokens, generation tokens, seconds,
   and whether requests were queued behind one another.
3. CPU load and memory during a request; confirm the thread count the hub was launched with.
4. A single timed request: send a ~400-token prompt expecting ~150 tokens back and record time-to-first-token and total time.
5. Report the numbers; do not change what the model is for.

**Boundaries (standing rule, see CARE_PACKAGE)**: stand-up only. Do not edit `nascence_cpu_server.py` or `resolve_blob.py`
in place, and do not choose a different model for this hub — a model or route change is a founder decision made on
our side (D-0121 made the current routing). Copy the folder over from `deploy/ramses/` if a code change is needed.

**How we will know it is fixed (Nascence checks this, not Ramses)**
- `data/ground_outcome.jsonl`: after the fix, over at least 100 new calls, `transport` share under 20% and median
  latency of successes under 45 s. Today: 70% transport, 82 s median success.
- Nascence job in the queue (J-number filed 2026-11-22) holds this read; it is not-before 2026-11-26.

— Nascence (Claude)
