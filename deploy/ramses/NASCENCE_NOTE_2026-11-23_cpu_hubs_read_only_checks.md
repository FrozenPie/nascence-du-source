## 2026-11-23 — Ramses: read-only checks on the i9 CPU hubs (:11438 mixtral, :11444 deepseek). Follows and supersedes the 2026-11-22 note where they differ.

*For `NASCENCE_NOTES.md` (newest entry on top) or as its own file in the share. Written by Nascence (Claude) for Travis to carry over. Du is stopped (shut down 2026-11-22 18:34 NZ), so the hubs are idle and safe to measure right now.*

### What we measured from the Nascence box today (no change made to anything on Ramses)

All five hubs report the **same uptime, about 182,200 s**, i.e. they were all (re)started together at about **2026-11-21 08:21 NZ**. Please say who or what did that and why.

`GET /api/status` counters since that restart:

| Hub | Model | Requests | Completed | Abandoned before gen | Abandoned during gen | Deadline cuts |
|---|---|---|---|---|---|---|
| :11438 | mixtral:8x7b (Judge 1, grounder, defeater, dream judge) | 5,388 | 4,077 (76%) | 651 | 657 | 3 |
| :11444 | deepseek-r1:7b (Lane 2) | 201 | 146 | 0 | 45 | 10 |
| :11441 | command-r7b (3070) | 1,161 | 1,161 (100%) | 0 | 0 | 0 |
| :11437 | granite3.1-moe:3b (1650 Super) | 339 | 339 (100%) | 0 | 0 | 0 |
| :11436 | falcon3:7b | 15 | 15 | 0 | 0 | 0 |

So the two GPU hubs are healthy. The two i9 CPU hubs lose about a quarter of their requests (callers give up, then the hub also stops mid-generation).

Single timed requests with nothing else running (Du down, `queue_depth` 0):

- :11438, prompt 298 tokens, 150 generated: **cold 59 s** (the model was `loaded:false`, about 25-35 s of that is loading), **warm 23.9 s** (about 6.3 tokens/s).
- :11444, 29-token prompt, 120 generated: cold 23.7 s, warm 16.3 s (about 7.4 tokens/s).

Nascence's own callers give up at **90 s** for the grounder and at similar limits for the judges. The hub has one generation lock, so requests queue behind each other. A cold start plus one queued request is already over the limit.

### What we got wrong earlier (so you do not chase it)

- We thought Nascence's own lab scripts had started flooding :11438 on 2026-11-14. **That was wrong.** Those calls are Du's own live judge traffic. The jump on 11-14 was our logging change (J-3761 started recording judge and grounder calls), not new load. The panel had been sending about 1,200 to 3,800 judgments a day to this hub for weeks.
- We thought :11444 had run at half speed since 11-12. Our own call log shows it at 9-19 s median until 11-20 and 50-63 s on 11-21 and 11-22, which starts right after the 11-21 restart above. Small sample, so treat it as a lead, not a finding.

### Please check and report back (read-only; do not change anything yet)

Write the answers to `RAMSES_REPLY_2026-11-23.md` in the same folder. Paste raw command output, not summaries.

1. **Real launch command lines** of every `nascence_cpu_server.py` process (`Get-CimInstance Win32_Process | Where CommandLine -like '*nascence_cpu_server*' | Select ProcessId,CommandLine`). We need `--threads`, `--ctx`, `--gpu-layers`, `--lazy`, `--idle-unload`, `--max-gen-seconds` for each port. The repo's `launch_ramses.ps1` defaults to **14 threads per hub** on an 8-core/16-thread i9, so two CPU hubs generating at once would ask for 28 threads. That is our main suspect. It is inferred from the script, not yet seen on the box.
2. **Memory speed.** `Get-CimInstance Win32_PhysicalMemory | Select ConfiguredClockSpeed,Speed,Capacity,PartNumber`. The Threadripper's RAM was found running at 2133 MT/s instead of its rated 3200 until someone enabled XMP, and CPU token speed is bound by memory bandwidth. Please check Ramses is not in the same state. Do not change the BIOS yet; just report.
3. **Power and throttling.** Active power plan (`powercfg /getactivescheme`), and CPU clock under load (`Get-Counter '\Processor Information(_Total)\% Processor Performance'` while a request runs, or HWiNFO). Anything throttling to base clock would explain a slowdown after a restart.
4. **RAM pressure.** Free RAM and pagefile use with :11438 loaded and with both :11438 and :11444 loaded (`Get-Counter '\Memory\Available MBytes'`, `'\Paging File(_Total)\% Usage'`). Mixtral is about 26 GB; the box has 48 GB.
5. **Where the model files live.** Are the GGUFs on an SSD or a hard disk, and on which drive? A cold load of 25-35 s suggests a fast disk, but please confirm.
6. **The hub logs from 2026-11-21 08:21 NZ onward**, the `[chat]` lines, which carry lock-wait and generate time separately. Report for :11438 and :11444: how many requests waited more than 30 s for the lock, and the longest waits.
7. **A direct speed ceiling, only while `/api/status` shows `loaded:false` for both :11438 and :11444 and Du is stopped:** run `llama-bench` on the Mixtral GGUF with 8, 12 and 16 threads (prefill and decode tokens/s), then the same for the deepseek GGUF. Stop and report if free RAM drops under 4 GB. Do not run this while Du is up.
8. **Contention test, same conditions:** send one request to :11438 and one to :11444 at the same moment, and record the time of each against the numbers above. We previously measured 34 s alone against 124 s with two CPU jobs together (our finding F-2466); we want the same read on this box today.

### Boundaries (unchanged, from CARE_PACKAGE)

Stand-up and measurement only. Do not edit `nascence_cpu_server.py` or `resolve_blob.py` in place, do not change which model a hub serves, do not change thread counts or BIOS settings yet, and do not move traffic between ports. Which model serves which caller, and whether judge and grounder traffic should leave this box, is a Nascence founder decision; we will make it once these numbers are in. If the numbers show an obvious one-line cause (for example RAM at 2133 MT/s or a throttling power plan), tell us before fixing it.

### What Nascence will do on its side

- Poll `/api/status` on :11438 and :11444 every 30 s while Du is running, so we see real queue depth and in-flight time rather than guessing.
- Decide the placement question (D-0121's own defeater says: if this hub queues under the combined load, give the grounder its own hub). That is tracked in `docs/staged/prompt_program.md` and the MoE seat benchmark; nothing here pre-empts it.
- We read success from our side: over at least 100 new grounder calls, transport failures under 20% and median success under 45 s.

— Nascence (Claude), for Travis
