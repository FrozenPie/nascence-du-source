---
name: nascence-jobrun-20261018-du-down
description: "2026-10-18 job-run while Du was down — 2 waves, 17 jobs closed, 7 branches merged (object epistemic loop Phase 1, sleep offload, probe fix, 3 GPU labs, strings Phase 4), D-0473/D-0474 opened, all restart-gated"
metadata:
  node_type: memory
  type: project
  originSessionId: 98a72a45-962d-4970-8487-8346a2dbfffd
  modified: 2026-10-18T00:04:46.317Z
---

Du shut down 2026-10-18 08:37 (NZ). Travis asked for a job-run. Two Workflow waves from this session (wf_b1f4d519-676, wf_bb3f267c-dd1), scratch root `C:\Users\USER\AppData\Local\Temp\jr1018`, ~2.6M subagent tokens, ~4.3 h wall.

**Closed (17):** J-2360 backfill; reads J-2035 (night-mind clean, D-0399 no hold, F-3058), J-2109 (PURSUITS_LIGHT_READ saving not visible live, F-3051, D-0216 hold kept), J-2128 (relational edges fine, trigger-rate explains the zero, F-3061/62), J-2129 (D-0276 confounded by 17-day unopened parcel, F-3055), J-2168 (277 cleared fragments not re-filed, F-3050), J-2288 (Rail C trigger sound, pools not ready, D-0473 opened, J-2364 build), J-2361 (day exhaustion rare post-09-29, F-3054); labs J-2218 (manifest loop Run 2 finally ran on Bonsai, verdict: nothing beyond closure_law, D-0474 opened), J-2206 (qwen3-du has NO adapter, real LoRA is ollie-9.9; identity holds in all prompt conditions, F-3065/66), J-2207 (bonsai-27b 27 tok/s, contracts pass, F-3071), J-1855 (no swap, re-spawned J-2370); builds J-2359 (object epistemic loop Phase 1 + archive tool dry-run default, strict gate defaults ON), J-2142 (two confirmed sleep stalls offloaded), J-2362 (cluster probe hang was O(N²) clustering of 54k thoughts, now --limit 12000), J-2027 (Phase 4 signal review, 2 re-picks needed).

**Merged to master:** 997d40be (gpu_labs), a3e0ac75, b56cd1c8, b3b1564c, d0daa30b, 6d9f74fb; plan-state notes 9d45d200. life_smoke ALL OK on merged HEAD. Leak canary clean.

**Needs Travis:** D-0473 (Rail C: no live flip, approve pool repair), D-0474 (retire manifest frame?), J-2373 (real archive --apply moment), the restart itself.

**Why:** the next restart now carries two gated batches (10-17 night + 10-18); D-0462's archive must run only after that merge or the old latch re-contaminates.
**How to apply:** at the next boot check the F-3047 list plus: strict inference gate recording 0 junk, guidance-judge burst gone from night stalls (J-2377). Lessons: safe_commit's ROADMAP stale index is a CRLF-vs-LF byte mismatch (S-0303); forbid process kills in dispatch prompts (F-3067). See [[nascence-post-boot-read-20261018]].

## Wave 3 (same day, after decide-review ruled D-0473/D-0474)
9 jobs closed: J-2380 badges, J-2363 (PURSUITS_LIGHT_READ saving real in emulation 0.063 s/tick, hidden live, F-3088), J-2364 Rail C pool repair (F-3084), J-2378 (_save_state 1.87 s is the 32.6 s cadence stall → J-2381), J-2379 (book_residue freeze is a GIL convoy, subprocess fix → J-2384), J-2372 (Phase 4 envelope 30% vs 60% bar, non-discriminating; D-0476), J-2371 (18 re-pick alternates; D-0477), J-2375 Phase 2 read-back (D-0475), J-2376 Phase 3 tests (D-0478). Merges f05f4e5c..0f913f98, notes 83d4dc9b.
**Incident F-3089:** my Teardown prompt emitted "for keys in this list: [] run cleanup --force" and the agent cleaned ALL five worktrees, deleting the branches. Recovered from the reported SHAs with `git branch -f`, merged by hand. S-0304 asks cleanup to refuse deleting unmerged branches. Script patched to omit the sentence when nothing failed.
**Now open for Travis:** D-0475, D-0476, D-0477, D-0478 plus J-2373.

## Wave 4 (same day)
4 closed: J-2381 (_save_state off-loop + no deep copy, byte-identical, lag 1.84 s → 0.010 s, F-3093), J-2384 (book_residue.sweep in a spawned child via new core/sleep_offloop.off_process, convoy gone, F-3094), J-2383 (10 dB event gate lifts Phase 4 to 23/63 = 36.5%, still under 60%; mostly hand-seeding error, F-3090), J-2388 (driftwood form keys → Layer 2, migration script dry-run default, D-0479; F-3092 priors never match observation.py tests → J-2390). Merges fd674bf6, ac3b1209, 86e9c234; notes committed after. Teardown merged correctly once the prompt stopped emitting "for keys in this list: []".
**Open for Travis after all 4 waves:** D-0475..D-0479, J-2373 (archive apply), J-2389 (form-key migration apply), J-0628, J-2037, J-2114.

## Decide-review 2 (same day): D-0475..D-0479 all ruled by Travis
Generic looks append object_ledger_line (J-2394); Phase 4 re-seed only the F-3090-named axes (J-2395); 5 re-picks approved, moth_tap constructed-only (J-2397 download first); NASCENCE_GENERIC_OBJECT_TESTS ON at next boot (J-2396); wood form-key migration applies with J-2373's archive in one founder-chosen Du-down window (J-2389). No decisions open after this.

## Wave 5 (same day, after decide-review 2)
7 closed: J-2398 (built → 🟡 in plan-index; 'live' substring bug F-3095, S-0305), J-2390 (driftwood vocab mismatch has reached no percept, D-0480 opened), J-2394 (generic looks carry the ledger line, F-3099; D-0482 on study/wood branches), J-2396 (NASCENCE_GENERIC_OBJECT_TESTS default ON), J-2397 (4 of 5 re-picks downloaded + re-measured, all F-3069 problems gone; wood_pigeon blocked on xeno-canto bot wall → D-0481), J-2395 (reviewed re-seed of 36 keys/115 axes: envelope 31% → 79.7%, in-sample; live sidecar still pre-J-2067, F-3102 → J-2400), J-2392 (stick_test + world_consolidation cross the convoy threshold → J-2403/J-2404). Merges e2ad6afe, 4c93995f, 349449e3, 8557fc57. Teardown merged correctly.
**Totals for 2026-10-18:** 5 waves, 37 jobs closed, 19 merges. Open for Travis: D-0480, D-0481, D-0482; J-2373 + J-2389 apply window; J-2402 by-ear check.

## Decide-review 3: D-0480..D-0482 ruled by Travis
A_strict head-word match for driftwood structure, before next boot (J-2405); Travis confirmed XC933702 is CC BY-NC-SA 4.0 himself, so wood_pigeon downloads (J-2406); study/wood ledger line waits for J-2382. No decisions open. Ready backlog: J-2400, J-2403, J-2404, J-2405, J-2406.

## Wave 6 (same day, after decide-review 3)
5 closed: J-2406 (XC933702 downloaded via direct URL, but the F-3069 rumble check FAILED → D-0483; no swap), J-2403 (stick_test in a child, convoy gone), J-2404 (world_consolidation in a child; _FILE_LOCK option c: same-task callers, tripwire), J-2405 (observation.py head-word structure match, 1 sentence changed on ec5091), J-2400 (sidecar data/sound_strings_constructed.json regenerated from master with J-2067 + J-2395 in it; first boot after 10-18 08:37 is the first with it). Merges 25f7d88c, 24e89625, e7227bee; 47ecfbff.
**Day totals:** 6 waves, 42 jobs closed, 22 merges, 3 decide-reviews (D-0473..D-0482 ruled). Open for Travis: D-0483 (wood_pigeon), J-2373 + J-2389 apply window, J-2402 by-ear check, J-2037, J-2114, J-0628.

## Decide-review 4: D-0483 ruled (DOC nz-pigeon-song first, fallback XC933702) → J-2409. No decisions open. Ready backlog: J-2409 only.

## Evening close-out (10-18, Du still down)
- J-2409: DOC nz-pigeon-song PASSED the pre-registered check (0.502 in 300-2000 Hz, window 4-19 s); wood_pigeon swapped + re-seeded; envelope 52/64 = 81.3% (F-3109). Merged 8f5ce270; sidecar regenerated again (sha 1ef2ea42, F-3111).
- Needs-input review with Travis: NIGHT_DORMANT flip approved for next boot (J-2410 build); **D-0462 archive and D-0479 form-key migration APPLIED 18:40** (F-3110; backups data/world_substrate.pre_archive_20261018_184006.json / pre_formkeys_…; store sha f16ec6a8); J-2389 part 2 → J-2411; HUD: a HUD HAS been running since the 10-16 boot (pid 9256, Control Panel full start) on pre-10-17-23:19 code → restart the HUD at the next Du restart for the two new cards; J-2114 → J-2412 (gated 10-20); Practical School 3/3 held to 11-07; by-ear check: J-2413 prepares clips + sheet, J-2402 stays Travis's.
- Untracked files from another session seen in the tree: docs/System_Overview_Antigravity.{md,html}, scripts/build_antigravity_overview.py (left alone).
**Next boot carries:** everything from 10-17 night + all of 10-18 (6 waves + follow-ups). First-hours checks: F-3047 list + strict gate 0 junk + guidance burst gone + sidecar 1ef2ea42 live + objtest family present + NIGHT_DORMANT rows if J-2410 lands first.

## Wave 7 (final, 10-18 evening): J-2410 NIGHT_DORMANT_ENABLED=True (F-3112, first-sleep read J-2414 not before 10-21), J-2411 Layer-1 fallback removed (F-3114), J-2413 26 clips on Desktop\du_listening_2026-10-18 + sheet docs/lab/strings_sheets_phase4_listening_sheet_2026-10-18.md (F-3113). Merges 488552b2, 9ad979f5, 1e4ecc67; notes 4db33254. **Ready backlog EMPTY. No decisions open. Only J-2402 (Travis listens) waits.** Day: 50 jobs closed, 26 merges. Another session is editing docs_site/ + sync_docusaurus_site.py + Antigravity overview files (untouched by me).
