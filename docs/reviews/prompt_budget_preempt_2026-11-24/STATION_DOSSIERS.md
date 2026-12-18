# :11441 station dossiers (2026-11-24), from two read-only research agents

Written by me from the agents' hand-backs; I have not re-checked their numbers against the code. "Whole" = what the code sends after commit 451dd687. Du has not restarted, so nothing here has been observed under the new code. Source report: REPORT.md in this folder.

## The window is unverified
`core/model_client.py` says 4096 tokens (12,288 chars) for :11441, but its own comment says the hub's context is fixed at launch and the option is "belt-and-braces". `deploy/ramses/CARE_PACKAGE_2026-08-23.md` lists command-r7b at ctx 8192 (hub default `--ctx 8192`, `nascence_cpu_server.py:531`). The live launch line is not in the repo and the Ramses share was unreachable. The only stated reason for 4096 is VRAM (phi3 5.41 to 3.94 GB so Lane 2's deepseek can co-reside). On over-window the hub probably raises an error (llama-cpp-python), which fails over; this is inferred, not tested.

## ConsolidationNode (LIVE, P-0012; shadow judge P-0126 SHADOW)
- Purpose: one "I have come to understand" sentence from 3+ cycle summaries into semantic memory. About 5 calls a day.
- Prompt: median 6.9k, max 9.1k since 11-05; a constant 2,231-char header with the Axiom persona block is a third of it. The 5 over-window calls were all 11-01 human cycles with pasted essays (single cycles of 5.7 to 6.5k). The cause is one cycle's size, not the batch count.
- Output is live and read (about 1,296 fragments, 2.0% of served recall slots); never returns null (F-4267); self-echo path (F-3472). Failure keeps the batch, retried every 60 s, chain [:11441, hot].
- Its shadow judge still cuts: 600 chars per cycle and 7,000 total.
- Options (founder's call): find the real hub ctx first; route only oversized batches to hot; trigger by total size, not count; drop the persona block (`CONSOLIDATION_DROP_PERSONA_BLOCK`, F-3490); stop the judge cutting.

## grounded_learning.consolidate (LIVE, P-0066)
- One "understanding" note per book per sleep. About 9 attempts a day; 54% rejected ("summary_opening"), each rejection costs a second call.
- Prompt about 4.4k: 3 study notes cut to 450 and 10 reading fragments cut to 300. Whole items would be about 26.5k (fragments median 2,025, study notes median 2,024, max 3,672): the model sees about 15% of each passage today.
- Output read by recall (34% of recall rows) and essay_lesson. A failed call sets `hub_down` and stops the sleep's other notes.
- Options (founder's call): hot lane with whole items (fits; model changes); one call per item plus a merge; smaller batches of whole items (a founder question whether that is "selecting to fit"); fix the rejection rate first.

## symbolic_reading (P-0047, WRITE-ONLY, registry verdict retire)
- Second, symbolic reading of a passage just read. About 10 calls a day. Nothing reads its log except du_pulse (F-3916: no uptake).
- Passage is every sitting of the stream, up to 20 sittings of up to 6,000 chars; 47.6% of streams have 5 or more; whole passages up to 120k chars exceed even the hot lane. `compose_note` (study_note.py:317) cuts the same passage at 5,000.
- Options (founder's call): retire until J-3325 and J-3327 show value (D-0675 keeps a conditional use); one call per sitting; hot lane.

## shadow_distill (LIVE, P-0063)
- Distils a cluster of raw fragments into one level-1 gist; raw goes cold if the grade is at least 0.75. 25 to 55 clusters a day.
- K = cluster size capped at 10 (`_MAX_SOURCES`). Whole sources: self clusters median 2.5k (fits); episodic max 9.2k (fits); semantic (reading/study, about 2,000 per fragment) median 20.2k, max 22.6k, 175 of 186 clusters over the window, about 15 clusters a day.
- Failure skips the cluster and `newest_ts` advances first, so a failed cluster is never retried: overflow would silently stop semantic distillation. The grader still cuts its input at `src[:6000]` and the first 12 sources (left_lane.py:1280) and runs on :11439 (8192), so it sees about 3 of 10 semantic sources. Semantic grades are already weak (101 of 174 meet 0.75, against self 225 of 240).
- Options (founder's call): route semantic clusters to hot at sleep (qwen would author the gists); groups of 2 to 3 whole fragments, one call each; map-reduce (header says it avoids gist-of-gists); raise :11441 to 8192. Either way the failed-cluster skip and the grader's 6000 cut need fixing.

## subconscious _t2_synthesise (LIVE, P-0053)
- First-person archive observation from a recurring self-contradiction; 5 to 34 a day; stored permanent (read by refinery, chapters, recall); 14 of 54 calls failed over to hot in 7 days.
- Prompt: 807 system + tension + 2 evidence quotes + `recent_world_material(6)`, six whole fragments of about 2,000 each. Sum median 12.1k, p90 12.6k, max 14.1k: about 111% of 12,288 at the median, about 3.2k tokens at 4.2 chars per token (borderline).
- Options: one whole passage per call (about 3.6k; less breadth); raise the window to 8192; hot lane is unsuitable (fires at any hour).

## subconscious _self_relate_check (SHADOW, P-0052, effectively write-only)
- Every 2,700 s; 8 fragments (`LIMIT 8`, last 6 h, 16 world origins; mostly action, reading, study). Whole sums median 3.8k, p90 16.0k, max 17.5k; about 30% of ticks over 12,288. Output is a log and a HUD count; no other reader; pinned to :11441 with no failover; the sentence generator is to be replaced (J-3141). Founder 2026-11-02: do not retire; review J-3342, not before 2026-12-05.
- Options: let it fail in shadow and log the failures (recommended by the agent), or pause it until J-3339/J-3340.

## follow_line _gen_json (LIVE, P-0044)
Grounds (0 to 4, whole about 2k median) sum median 2.0k, p90 4.4k, p99 8.4k, max 13.2k; only 0.2% of runs exceed the window. Agent recommends no change; watch PROMPT OVER BUDGET after restart.

## dream _gen_episode (LIVE, P-0061)
Runs on :11438 Mixtral with yi :11442 as fallback, both 8192 by default. Whole prompt median 8.9k, max 12.4k, about 50% of 24,576 (the earlier 70% projection overstated it). Agent recommends no change; the risk is CPU prefill time and the hub's real context.
