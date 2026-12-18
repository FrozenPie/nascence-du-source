# Gemini's six frameworks checked offline, Bonsai-4B control-vector benchmarks, and a shadow lane2 surprisal prior

## Session timing
- **Session started:** 2026-11-20 23:37:35 UTC
- **Last message before wrap:** 2026-11-21 01:29:11 UTC
- **Wrapped:** 2026-11-21 01:29:12 UTC

## Summary
The founder pasted six math frameworks from Gemini (control vectors, persistent homology, hyperbolic memory, DMD/Koopman, Ollivier-Ricci curvature, active-inference information gain). We checked each against real Nascence data in read-only offline labs, staged a plan to benchmark a tiny Bonsai with the surviving ideas (`docs/staged/tiny_bonsai_tricks_benchmark.md`), ran its Phases 0-3 on Bonsai-4B (CPU, spare port 11455), and built Phase 4 as a shadow-only lane2 surprisal prior. All work is committed as `5efb60ca`.

## Decisions
- Founder chose Bonsai **4B, CPU only** for the tiny-model track, and told me to find and download it (none was on disk). No ledger decision (`/decide`) was opened; this was a chat ruling.
- Founder said the hot lane could move to llama.cpp "if it is worth it" and that the ideas can be additions read by us and/or Du, not replacements. Not decided further.
- Founder approved each phase in turn (Phase 1, 1b repeat + judge, Phase 2, Phase 3, Phase 4) and the commit plus this wrap.

## Builds
- Thought **T-0176** and idea **I-0192** logged at the start; I-0192 promoted to the staged plan `tiny_bonsai_tricks_benchmark`.
- Offline labs (all read-only on Du's data): `scripts/_lab_gemini_geometry.py` (A homology, B DMD, C Ollivier-Ricci), `scripts/_lab_gemini_geometry_2.py` (D hyperbolicity, E lane2 prior). Reports in `docs/reviews/gemini_geometry_lab_2026-11-21.md` and `..._lab2_...`. Findings **F-5469**, **F-5472**.
- Bonsai-4B phases: `scripts/_lab_bonsai_cvec_phase0.py` (vectors + sweep), `_lab_bonsai_phase1.py`, `_lab_bonsai_phase1b.py` (3 seeds + blind Sonnet judge), `_lab_bonsai_phase2.py` (Du gold banks, `HINT=1` for the schema-hint run), `_lab_curvature_walks_phase3.py`. Findings **F-5474**, **F-5475**, **F-5477**, **F-5507**, **F-5510**.
- Phase 4 (shadow only): `core/lane2_surprisal_prior.py`, `scripts/build_lane2_surprisal_index.py`, `scripts/_test_lane2_surprisal_prior.py`, plus two small additive edits in `core/lane2.py` (`_surprisal_prior_shadow` helper and one `"surprisal_prior"` key on the tick row). Finding **F-5512**. Index cache `data/lane2_surprisal_index.npz` (5,318 outcomes; gitignored, rebuild with the script).
- Checks run: the four existing lane2 test scripts, `function_size_ratchet.py check` (green), `prompt_registry.py check` (OK). A UDMS change dossier on `core/lane2.py:3295-3400` was read before editing.

## Fixes
- Correction to F-5472 (recorded in F-5512): the lab compared the prior only with the `_HEARD_STEADY_SOUNDS` tick regex. lane2 also has `_trivial_prediction_flag`, which covers 236 of the 879 near-certain expectations (27%, not 17%). The prior still beats it (AUC 0.862 vs 0.572).
- Windows drive-letter paths break llama-server's `--control-vector-scaled FNAME:SCALE` parse; run from the vector's folder with a bare filename (`scripts/_lab_bonsai_cvec_phase0.py` does).

## Findings
- **Persistent homology (H1)** does not track rumination (Spearman -0.08 vs the 0.82 flag, -0.16 vs consecutive cosine), is order-blind, and scales with train length. DMD finds no persistent oscillatory modes in the real thought stream (radius p90 0.59 vs 0.41 shuffled). **Hyperbolic mapping** unsupported: delta/diam 0.13 vs 0.10 for a random sphere, 94% of fragments are level 0. All three dropped (F-5469, F-5472).
- **Ollivier-Ricci** is mostly degree (Spearman -0.64 vs min degree) but negative edges cross Louvain communities 7.4% vs 0.8% for positive. Curvature-weighted walks leave the seed community 50% vs 31% uniform and 40% for the best degree-only policy; relevance to seed drops slightly (cos 0.568 vs 0.605). Reach only, hub-edge kappa is a placeholder, no answer-quality test (F-5510).
- **Control vectors work on Bonsai-4B Q1_0 via llama.cpp** (calm axis Spearman +0.90 over scale -0.6..+0.6) but only in a narrow dose band; at +-1 the model collapses. Vector vs prompt-worded mood: equal tone for calm with half the overt mood words (27% vs 53%, blind judge), clearly more natural for agitated (3.60 vs 3.27, 0% vs 30% overt) but about half the strength. Calm text is stilted either way (F-5474, F-5475, F-5477).
- **Bonsai-4B on Du's gold banks:** as-is the Defeater fixture's "Return JSON" prompt makes it echo the input (0/14 unparseable); with a one-line schema hint Defeater is 13/14 against a constant guess of 11/14, Critic is 5/9 (constant), Pursuits 2/10 (below chance). 5-sample voting and the "careful" vector add nothing (F-5507).
- **lane2 prior:** a past-only nearest-neighbour held-rate predicts whether an expectation holds with out-of-sample AUC 0.862; 643 near-certain expectations not caught by `_trivial_prediction_flag` held 99% (F-5472, F-5512). [INFERRED] these near-certain ones are low-information, but "held" is an LLM-judge verdict and the percept may already state them; Phase 4's shadow log is the test.

## Open
1. Phase 4 shadow read. Blocked on: Du restarting (the new tick-row key only appears after restart) plus about two weeks of rows. Next action: compare `surprisal_prior.p_held` on tick rows with the later judged verdict (calibration) and with `trivial_prediction` / `heard_steady_sound`; any gate is a founder decision, not yet opened.
2. Rebuild the lane2 index periodically. The index does not learn new outcomes. Next action: `python scripts/build_lane2_surprisal_index.py`.
3. Downstream answer-quality test for curvature-weighted recall. Not built. Next action: design a replay where a model answers from walk-retrieved fragments under uniform vs curvature policy, judged blind.
4. Pursuits restates-vs-advances vector (the only Phase 2 trick untried), and a Phase 1 repeat with an axis built from non-mood-worded pairs. Not started.
5. Founder questions in the plan still open: whether moving the hot lane to llama.cpp is in scope at all, and D-0434 (no readout) review before any live use of control vectors. No `/decide` entry opened yet.

## Warnings
- `core/lane2.py` was edited (additive, shadow only). Du has not been restarted, so nothing runs live yet. Several other sessions have uncommitted edits in the shared tree; the commit `5efb60ca` staged only this session's 20 paths by name.
- Model files and the 8 GB unpacked weights live in `D:\FreshStart\swarm\models\bonsai4b\` (outside the repo). Port 11455 was used for CPU llama-server runs only; no Du port was touched.
- The Windows-drive-letter `--control-vector-scaled` parse bug above will bite any future script.
- `docs/staged/tiny_bonsai_tricks_benchmark.md` Phase 1b judge was a single Sonnet model on 150 items; treat the naturalness numbers as indicative.

## Pointers
- Plan: `docs/staged/tiny_bonsai_tricks_benchmark.md` (all phase results and caveats).
- Reports: `docs/reviews/gemini_geometry_lab_2026-11-21.md`, `..._lab2_...`, `bonsai4b_cvec_phase0_...`, `bonsai4b_phase1_...`, `bonsai4b_phase1b_...`, `bonsai4b_phase2_...`, `bonsai4b_phase2_hint_...`, `curvature_walks_phase3_...`.
- Code: `core/lane2_surprisal_prior.py`, `core/lane2.py` (`_surprisal_prior_shadow`, tick-row key near `trivial_prediction`).
- Bonsai assets and judge packets: `D:\FreshStart\swarm\models\bonsai4b\` (`phase*_outputs.json`, `judge_packet.json`).
- Ledgers: F-5469, F-5472, F-5474, F-5475, F-5477, F-5507, F-5510, F-5512; T-0176; I-0192.
