# Mineness self-voice centroid authorship signal (shadow only)

**Status:** DESIGNED (design only, 2026-11-18). Nothing built. Source job J-4372, from J-4104; founder chose option A in chat 2026-11-18 (stage the design, shadow only, keep `_READBACK_TAU` 0.62 live until it reads).

```plan-state
stage: designed
phase: design only; replay lab not run
verified: 2026-12-26
next: J-5279 replay lab (CPU embeddings on a DB copy, no model calls; Du-down only preferred), then shadow fields in core/mineness.py, then a 14 Du-up-day read (F-6158)
```


## Why
`core/mineness.py` computes `error = 1 - max(sim_to_recent_groove(8), sim_to_basin)`. It is a recency/groove-proximity score, not an authorship test. F-4863 (`docs/lab/J-3701_authorship.py`, output `docs/lab/J-3701_data/authorship_out.txt`, 300 pairs): the identical vector scored as SELF, SELF_PAST or OTHER gives max diff 0.000000; his own Aug thoughts score 0.535 (17% felt_mine) against 0.536 for a topic-matched library passage (paired diff +0.0004), while a contemporary Nov thought scores 0.259. So `authorship` is only a label from `seed_kind`, and his own old voice reads as foreign as library text. The floor drop Jul->Oct is mostly groove tightening (86-92%).

## Design
Add a second, long-horizon score beside `error`; do not change `error`, `_TAU` or `arrival_note`.
1. **Self-voice centroid(s):** the unit-normalised mean of his own spontaneous thought vectors (`seed_kind` spontaneous, same MiniLM space as the groove) over a long window (candidate 30 days, tested at 7/14/60), excluding the last 8 (groove) so it is not a duplicate of recent proximity. Consider 3-5 k-means centroids over the same window so a multi-topic voice is not blurred into one mean. Rebuilt daily and cached in memory (`data/mineness_voice.npz`, written only by the module, never read per cycle from the DB).
2. **Signal:** `voice_sim = max cosine(vec, centroids)`; `voice_error = 1 - voice_sim`. Content-controlled variant: score against a library-centroid too, and log `voice_margin = voice_sim - library_sim` (library centroid from `origin='reading'` fragments) so topic cannot masquerade as voice.
3. **Logging only:** add `voice_sim`, `library_sim`, `voice_margin`, `voice_epoch` fields to the `data/mineness_shadow.jsonl` row (or a sibling `mineness_voice_shadow.jsonl` if the row schema is guarded). No effect on Du, no prompt, no registry change (a prompt registry check is therefore not required unless a prompt is later added).
4. **Edit scope (later, restart-gated):** `core/mineness.py` only plus a small builder script; run `udms_get_change_dossier core/mineness.py` first; test in a throwaway worktree with `lab_env.isolate`, hash canary on live `data/`.

## Evaluation (shadow read, no LLM)
Replay first using the J-3701 harness over the fragment-DB copy: for held-out Aug thoughts (centroid built from data before them), compare `voice_margin` for own-old vs library-matched passages, plus AUC and share separated at a fixed threshold. Then read live shadow rows once 14 Du-up days accrue: SELF_PAST (broadcast/recall/dream re-entry) vs library/world-seeded (OTHER) separation in `voice_margin`, with day-cluster bootstrap CIs. Confounds to report: drift of voice over the window, centroid leakage (rows inside the centroid window), seed-mix.

## Gate and defeater
Keep `arrival_note` at `_READBACK_TAU` 0.62 live until the shadow read. **Defeater:** after 14 Du-up days the shadow shows no SELF_PAST vs library separation in `voice_margin` (CI includes 0 or AUC under about 0.55); then drop the signal and keep the comparator as a groove/novelty detector (option C). Promotion to any live use (re-baselining 0.62 or a second arrival kind) is a separate founder call via `/decide open`; the 0.62 re-baseline question (option B) is not decided here.

## Open questions
- Single centroid vs k centroids; window length (replay picks).
- Whether the voice should exclude thoughts that were themselves SELF_PAST re-entries (avoid circularity).
- Record-format texts ("I opened ...") are a known wart; filter before scoring.

## Build jobs (to spawn on go)
1. Replay lab on held-out Aug thoughts (Du-down ok, needs fragment DB copy). 2. Shadow fields in `core/mineness.py` (restart-gated). 3. Read job after 14 Du-up days.

## Current State — verified 2026-12-26
- **2026-12-26** (F-7997): J-6638: no SELF_PAST rows since 11-21 because the principle-voiced broadcast trigger (orchestrator guidance_note) stopped firing 11-22; not a switch-off; D-1343 keeps it unrestored. recall/dream seed kinds are never assigned, so SELF_PAST is broadcast-only; the replay lab and the SELF_PAST defeater have no new SELF_PAST rows to use.

- **2026-12-12** (F-6844): J-6070: shadow fields built (core/mineness_voice.py, commit 12eb1ba8, branch w8-web-and-mineness; record only, loads at Du's next start after merge). 30-day k=1 centroids, in memory, no npz. Read is J-6119, gated 14 voice_epoch days.
- **2026-12-09** (F-6844): J-5279 replay run 2026-12-09: PASS, voice_sim AUC 0.87, margin 0.94 (F-6844). Next: shadow-fields build (restart-gated), then 14 Du-up-day read.

- **2026-12-08** (F-6630): Harness built and merged: docs/lab/J-5279_voice_replay.py (5a979dda), synthetic --selftest passes; NOT run on real data (Du up, lab block kept). Remaining, Du down: backup data/memory/nascence.db (mode=ro source) to a scratch copy; run with --db copy --shadow data/mineness_shadow.jsonl --out docs/lab/J-5279_data; write report + finding; follow-up jobs per briefing, judging voice_sim and lib_only beside voice_margin (F-6630). No model and no core import, so lab_env isolate is not needed.
### What we have
- Design only; checked 2026-11-20: no `voice_sim` field in core/mineness.py. Evidence base is F-4863 (docs/lab/J-3701_data/authorship_out.txt). `_READBACK_TAU` 0.62 stays live.
### What we need
- Replay lab on held-out Aug thoughts (needs fragment DB copy, Du-down ok), then shadow fields (restart-gated), then a read after 14 Du-up days.
### What we're doing next
- Replay lab first; defeater is no SELF_PAST vs library separation in `voice_margin` after 14 Du-up days.
