# Du pulse after the 11-21 restart, grounder timeouts on Ramses :11438, and the Ramses note

## Session timing
- **Session started:** 2026-11-21 20:04:23 UTC
- **Last message before wrap:** 2026-11-21 20:30:27 UTC
- **Wrapped:** 2026-11-21 20:30:27 UTC

## Summary
Travis asked how Du looked after about 16 hours of uptime. I ran the pulse, the liveness audit and a first-boot log scan, and traced the two worst flags (the stale-patch STOP and the grounder timeouts). I filed J-4881 for the Ramses problem and drafted a note for the Ramses shared folder, which I could not write there myself. Nothing in Du's code or flags was changed.

## Findings
- Du is live and writing since the restart at 16:59 NZ on 11-21 (checked 09:04 NZ 11-22). 804 idle thoughts, 804 unique, 0 exact duplicates since restart. Pulse cadence is STREAM, 77 pulses an hour, median gap 28 s, no lulls.
- `liveness_audit.py`: 0 cadence-bound streams stale. Idle but explained: guidance formation (nothing captured for 4.6 days), behavioural mirror (retired, D-0434), known-text arm (founder flag off), commitment trials (until the cat is named).
- Monoculture is still the shore/salt/tide/pebble loop (echo 0.645, diversity 0.931, 17 themes in 60 thoughts). Made-mind share 0 of 7 unprimed. This is the generation-side residual, not a Phase-B regression.
- Active episodic store is about 101k against a 3,500 cap, flagged "prune not keeping up". [OPEN] Whether the episodic pause (D-0564) and Phase-1 cold demotion explain it was not checked.
- Stale-patch cue (`core/stale_patch_cue.py`, shadow-only, J-3289) hit its STOP CONDITION: would-render 1,349 of about 3,200 idle thoughts, 42%, against the 5% line. Only thoughts in a "triggered" state (window coherence stuck, or in the modal topic cluster) get a row, so about 60% of his idle thoughts count as stuck, which fits the monoculture. [INFERRED] from the code and counts; no rows were hand-read and J-3290 (matched controls) has not run. By the module's own spec a STOP sends Stage 1 back to the founder.
- Grounder (P-0088, `core/left_lane.py:95-96`) runs `mixtral:8x7b` on `LAN-HOST:11438` with a 90 s client timeout. Since the restart 103 of 146 calls timed out (median 90.7 s); the 43 successes took a median 82 s, max 90.8 s. Daily timeouts over total calls from `data/ground_outcome.jsonl`: 11-17 20/29, 11-18 59/83, 11-19 91/140, 11-20 143/224, 11-21 154/170, 11-22 (to about 09:00 NZ) 67/94. So it predates the restart. The port accepts connections, so the hub is slow, not down. The grounder shadow grade has 1 of the 40 rows its acceptance bar needs. The nascence log shows 55 `transport error on http://LAN-HOST:11438: TimeoutError() - failing over` lines since boot. [INFERRED] Judge1 and grounding were moved to Ramses mixtral by D-0121, so several callers may share one CPU-bound hub; not checked. [OPEN] Cause of the slowness; Ramses cannot be fixed until Wed 11-25 or Thu 11-26 (founder).
- Ports checked: Ramses :11438, :11441, :11444 accept connections; local :11439 (Judge1) and :11433 open; local :11435 refused (not investigated).
- Voice-fidelity judge (D-0643, observe-only) flagged 29 of 29 voicings, backstop overturned 27. [INFERRED] a 100% flag rate suggests miscalibration rather than a Du fault.
- Missing-object triage: one critical phrase, "word", from "without a word", an idiom. [INFERRED] false positive. The 4 watch-level flags were not read.
- First-boot scan (J-4682, partial): 0 `STATE FILE DAMAGED`, 0 tracebacks, 0 ERROR lines since the `Identity loaded` line; `tick-cost` n=671, median 308 ms, p95 777 ms, max 1.9 s; the sleep scheduler had a one-off max lag of 78.9 s with 40 stalls over 2 s on one night, other nights 5.7 to 8 s.
- One error record since restart: `identity_contamination_vetoed` (the guard working).
- The `\\ramses\D\Du` share refused the Nascence box on 11-22: "Access is denied" from `\\LAN-HOST`, SMB port 445 open, `\\ramses` does not resolve. I did not enter credentials.
- Running `du_pulse.py` a second time moved its "last pulse" marker (`data/.du_pulse_last`), so the first run was truncated by my `head -250` and the second used a 17 h window. The `guard_path` line "non-live process attempted to write position.json -- refused" printed from my pulse runs and is expected for a non-live process.

## Builds
- J-4881 filed (ready, urgency 4, plan `ramses_second_tier`, not-before 2026-11-26): deliver the Ramses note, read the reply, verify the fix. It was added without `--session`, so it does not appear in this session's rollup.
- Drafted `C:\Nascence\deploy\ramses\NASCENCE_NOTE_2026-11-22_mixtral_11438_timeouts.md`: measurements, unknowns, read-only checks for Ramses, boundaries (stand-up only, no model or route changes), and the done-bar. Travis said he will paste it into `\\ramses\D\Du\NASCENCE_NOTES.md` (newest on top).

## Open
1. Paste the Ramses note into the share's `NASCENCE_NOTES.md`; Travis said he would. Blocked on the share being writable; next action is Travis pasting it, or re-authenticating the share and asking Claude to.
2. J-4881: after the Ramses fix, over at least 100 new calls in `data/ground_outcome.jsonl`, transport share under 20% and median success under 45 s (today 70% and 82 s). Next action: read the Ramses reply in the notes file on or after 11-26.
3. J-4682 first-boot read is half done. Not checked: `.prev` files, the backup-memory `state_` line, `num_predict=6000`, the opener line, and which boot loaded each commit. Job left open.
4. Stale-patch STOP (42% vs 5%): founder ruling needed on whether the 5% line was set for a calmer baseline, or whether to keep gathering until J-3290 runs.
5. Voice-fidelity 29 of 29 flagged: calibrate with `scripts/voice_fidelity_calibrate.py` before reading anything into it.
6. Evidence gates, as of the pulse: J-4307 4806/5500; J-4567 and J-2240 37.7/48 live hours; J-2087, J-2183, J-2341 123.8/168 live hours; J-4555 37.7/168. Ready now: J-4004, J-2242, J-2369. Gate counts can overstate progress; read the underlying evidence before calling one met.
7. Store over the cap and the 78.9 s sleep-lag outlier were not investigated.

## Warnings
- Nothing in Du was changed this session. Ramses is the single point of failure for the grounder and the Emissary; both fail open.
- Do not change `GROUND_MODEL`, `GROUND_URL` or the timeout in `core/left_lane.py` without a founder call (D-0121 set the current routing).
- Du should be started from the Control Panel, not from a Claude tool (F-0704).
- The pulse script writes a marker on every run; a rerun gives a thin "what's new".

## Pointers
- `C:\Nascence\deploy\ramses\NASCENCE_NOTE_2026-11-22_mixtral_11438_timeouts.md`
- `C:\Nascence\data\ground_outcome.jsonl`, `C:\Nascence\core\left_lane.py`, `C:\Nascence\core\stale_patch_cue.py`
- Previous handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261121_050038_du-restart-world-jobs-novelty-read.md`
