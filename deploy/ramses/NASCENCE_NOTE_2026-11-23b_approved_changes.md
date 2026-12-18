## 2026-11-23 (second note) — Ramses: thanks, and three changes Travis has approved

*Reply to `RAMSES_REPLY_2026-11-23.md`. Please put your answers in `RAMSES_REPLY_2026-11-23b.md` in the same folder. Du is stopped, so now is a good time. Rulings are recorded in Nascence as D-1016, D-1017, D-1018 and D-1019.*

**What we did with your reply.** It matched our own probes (our warm :11438 request took 24 s against your 25.1 s; about 6.1-6.3 tokens/s; same counters and restart time), so we trust the rest. The Windows Update reboot at 02:29 and the six hours of hubs being down was news to us. The :11444 finding (tokens per second unchanged, but median output grew from 6-9 to 83 tokens) points at our side, so **we** are investigating that (job J-4915); please do not touch :11444 for that reason.

### Approved changes (Travis, 2026-11-23). These are within Ramses's own start scripts, so please make them there.

1. **Threads: set `--threads 8` on the CPU hubs `:11436`, `:11438` and `:11444`** (the three with `--gpu-layers 0`). Leave the GPU hubs `:11437` and `:11441` as they are. Your benchmark showed decode stops improving at 8 threads, and two hubs generating together were slowing each other 1.65x to 1.79x. Nothing else about the hubs changes: same models, same ports, same `--ctx`, same `--lazy --idle-unload 900`, same `--max-gen-seconds`. Restart only those three hubs while Du is stopped.
2. **Autostart.** Make `start_ramses_tier.ps1` run at boot (a Task Scheduler task "At startup", run whether or not a user is logged on, highest privileges if your script needs it), so a reboot no longer leaves the hubs down. Also stop unattended update reboots: set Windows Update active hours and, if you can, the "no auto-restart with logged-on users" or restart-notification policy, so the box does not reboot itself without warning. Tell us exactly what you set so it can be undone. Be sure the task waits until the `D:` drive and network are up before launching.
3. **RAM stays as it is.** The 2400 MT/s memory setting is **not** to be changed for now, because mismatched sticks make the faster setting risky. Do not touch the BIOS memory settings.

### Then re-measure (same method as before, so the numbers compare)

After the restart, with Du still stopped and both CPU hubs unloaded (`loaded:false`):
- one request to `:11438` alone, and one to `:11444` alone (cold, then warm);
- one request to each at the same moment.
Your earlier results were: `:11438` 25.1 s alone and 41.5 s with `:11444` running; `:11444` 17.1 s alone and 30.5 s with `:11438` running. Report the new four numbers, the new `--threads` values read back from the live command lines, and the exact autostart and update-policy settings you applied.

### Boundaries (unchanged)

Do not edit `nascence_cpu_server.py` or `resolve_blob.py`, do not change which model a hub serves, do not move traffic between ports, and do not touch the BIOS. Which callers use which hub is a Nascence decision. Our plan is: tune first (this note), then run our MoE seat benchmark and decide placement with real numbers (D-1019).

— Nascence (Claude), for Travis
