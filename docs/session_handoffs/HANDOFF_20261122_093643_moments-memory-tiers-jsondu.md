# moments.jsonl, thoughts as memories, and memory tiers folded into the jsondu plan

## Session timing
- **Session started:** 2026-11-22 08:42:13 UTC
- **Last message before wrap:** 2026-11-22 09:36:43 UTC
- **Wrapped:** 2026-11-22 09:36:43 UTC

## Summary
The founder noticed `data/moments.jsonl` was very large and asked what it is, whether to keep it, and how memory should work. The session measured it read-only, traced it to an old consciousness-program experiment, and ended with the idea "a thought is a memory; cold should be a physical tier; memories carry many embeddings" folded into the jsondu plan as sec 10, plus a verified compressed backup of the file. No code or live data was changed.

## Decisions
No `/decide` rulings this session. Six open questions for the founder are listed at the end of `docs/reviews/jsondu_memory_tiers_2026-11-22.md` (fold moments into memory, cold archive as the first authoritative volume, visibility of derived-later embeddings, fate of `light_events`/`shadow_events`, quantisation, whether cold is forever). The founder said the existing backups and `_lab` folders can stay as they are for now.

## Builds
- Backup: `data/backups/moments_20261122.jsonl.gz`, 288 MB, a snapshot of the first 720,011,120 bytes. Decompressed and SHA-256 compared to the source: match (sha256 starts 5bce8e6bec49b881). Rows appended after the cut-off are not in it. The live file was only read.
- Review doc `docs/reviews/jsondu_memory_tiers_2026-11-22.md` (how the DB works and what each part costs, embedding inventory, design proposal, tension with D-0905, Phase 0c, founder questions) and a short sec 10 appended to `docs/staged/jsondu.md`.
- Ledgers: T-0183 (the opening thought, promoted to I-0205), I-0205 (promoted to plan `jsondu`), F-5584 and F-5588 (verified measurements), plan-state note on jsondu, and lab job J-4905 (Phase 0c, spawned from F-5588).

## Findings
- `data/moments.jsonl` was 686.7 MB at first look (79,334 rows, about 8.7 KB each); it was 720 MB at backup time. About 90% of each row is the 384-float `emb` written as decimal text. Code comments in `core/moment.py` still say 128 MB / 14,210 rows. F-5584.
- What it is: the "bound moment" log from the consciousness program (item #6, built 2026-07-04, SHADOW/observe-only). It tested a Howard-Kahana drifting temporal-context `key` for a contiguity effect. The original metric could not fail (F-0036); the replacement shuffle-null test on `emb` passes but does not test the key; the key itself shows no contiguity signal once distance is controlled (F-4511, AUC about 0.504); memory-store contiguity is weak and symmetric (F-4653).
- It is now the only complete record of about 79k thoughts and had no copy anywhere (F-5394), which is why it was backed up first.
- Only reader that loads the whole file is `moment.recall()` (`core/moment.py:248`): 13.4 s and about 1 GB for a full parse, but it fires about once a day, so not harmful yet. Other readers use tail reads or the row counter. `texture()` / readback is hooked at `nodes/inner_monologue_node.py` ~4160 and `MOMENT_READBACK` has been on since D-0495.
- My first overlap check (moments vs fragments) was too narrow and wrongly suggested they were not duplicates. F-3374 matched 91% of moments to an `inner_thought` fragment within 300 s. Whether the two embeddings are the same vector is [OPEN]: 74 of 473 identical in a weak sample; J-4905 settles it.
- `nascence.db` is 1.43 GB: `memory_fragments` 742 MB payload (text 168, embedding about 270, emotion_embedding about 230), `light_events` 188, `shadow_events` 106, tuples 79; about 300 MB is index and page overhead [INFERRED, `dbstat` is not available]. 88,248 of 194,076 fragments are `cold = 1` but still in the hot file (79 MB text, 225 MB embeddings), so cold frees nothing and every backup copies it. F-5588.
- `light_events` and `shadow_events` were first called telemetry from their names; their columns show cycle records with their own embedding. Whether anything reads them is [OPEN] (J-4905 item 5).
- jsondu tension: sec 1 and D-0905 make `.jsondu` derived, so it cannot shrink anything. Shrinking needs one volume (the cold archive is the safest) to become authoritative, which is a Phase 4-style exception needing the founder's ruling.

## Open
1. Six founder questions in `docs/reviews/jsondu_memory_tiers_2026-11-22.md` sec 7. Next action: `/decide open` for the ones the founder wants ruled (Q1 and Q2 first).
2. J-4905, jsondu Phase 0c (lab, read-only, copy of the DB, never the live file): embedding identity, cold-volume cost, vector latency vs the 250 ms budget (D-0453), float16/int8 recall, readers of `light_events`/`shadow_events`. Next action: `job_queue.py next` or `/job-run`.
3. `docs/staged/jsondu.md` is 43.9 KB against the 40 KB plan-state cap (lint SIZE_CAP); `plan_compact` has nothing to fold. Next action: founder chooses to trim the design body or add jsondu to the cap exceptions.
4. The `moments.jsonl` backup is a one-off; nothing refreshes it. If the founder wants it kept current or moved into the normal backup routine, that is new work.
5. Stale code comments in `core/moment.py` (128 MB / 14,210 rows) will mislead; fix when that file is next touched, under the function-size ratchet rules.

## Warnings
- The working tree is shared and was already dirty at session start (ledgers, `nodes/inner_monologue_node.py`, `public_repo`, many `*.md.lock` files, `docs/lab/moe_bench/`). Only this session's files were committed, by explicit path.
- J-4905 was spawned without `--session`, so it is missing from the session rollup (gap, not a loss).
- Do not touch `data/moments.jsonl` live: `core/moment.py` appends to it and the `moment_count` in `data/moment_state.json` assumes the file is unedited.

## Pointers
- `docs/reviews/jsondu_memory_tiers_2026-11-22.md`, `docs/staged/jsondu.md` sec 10, `core/moment.py`, `docs/plans/the_consciousness_program.md`.
- `data/backups/moments_20261122.jsonl.gz`.
- Ledgers: T-0183, I-0205, F-5584, F-5588, J-4905.
