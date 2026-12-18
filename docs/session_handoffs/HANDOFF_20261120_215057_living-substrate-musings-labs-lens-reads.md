# Living Substrate: musings preserved, five synthetic labs, and read-only reads of Du's recall lenses

## Session timing
- **Session started:** 2026-11-20 11:59:03 UTC
- **Last message before wrap:** 2026-11-20 21:50:57 UTC
- **Wrapped:** 2026-11-20 21:50:57 UTC

## Summary
The founder and GPT brainstormed giving information structures a mechanical "material" state (sticky springs, fields, percolation and more). It was logged as thought T-0166, promoted to idea I-0187 and staged as `docs/staged/living_substrate.md`, with the musings kept whole in a companion file. Five synthetic labs found no case where springs are decisive, and two read-only reads of Du's live recall-lens shadow logs found small effects. The calendar date in the founder's timezone was 2026-11-21 throughout; the UTC stamps above straddle it.

## Decisions
- No `/decide` ruled this session. The founder reframed the work as "in addition to, not replacing" (springs as an add-on to weights), and that reframe drove the A3 and outage labs.

## Builds
All are synthetic or read-only. Nothing touches Du's live stores, prompts or model calls, and no prompt-registry entry or `_think` change is involved.
- `docs/staged/living_substrate.md`: the staged plan, with plan-state block and Experiment A design.
- `docs/staged/living_substrate_musings.md`: both brainstorm rounds, about 35 ideas plus the cautions, as a faithful digest with image links stripped. It is not byte-for-byte; the raw pastes are not stored anywhere else.
- `scripts/lab_substrate_hysteresis.py` (v1, result F-5361), `scripts/lab_substrate_hysteresis_v2.py` (F-5446), `scripts/lab_substrate_additive_v3.py` (F-5447), `scripts/lab_substrate_outage_v4.py` (F-5448), `scripts/lab_substrate_bridges_v5.py` (F-5449). Result JSONs are in `docs/lab/substrate_*_results.json`.

## Findings
- F-5361: v1 plastic-spring lab passes the pre-registered T0, T1 and T2, but the signal was planted (burst-vs-spaced) and the control sat at ceiling. Weak evidence.
- F-5446: v2, with no planted signal and a non-ceiling control, the spring does not beat a tuned decayed weight (0 of 5 histories, best +0.9 pp recall@10).
- F-5447: adding spring features to a four-timescale weight baseline gives a real but tiny gain (up to +0.8 pp), beating a shuffled-feature null and zero in the control. It misses the 1 pp bar in all five histories.
- F-5448: after a 60% outage the spring adds +0.16 to +0.39 pp, the same size as the no-outage control. 0 of 5 at 1 pp.
- F-5449: summing all weak 2-hop routes beats following the strongest route by +0.6 to +3.6 pp as density rises (3 of 5 conditions pass), and 4-hop Katz is better still. The structure-destroyed null stays at chance. This is the known link-prediction result reproduced.
- F-5450: Du's live lens-1 spectral-diffusion shadow is nearly greedy (66% of 1,839 retrievals identical). The fragments it adds are only marginally closer to the next thought (+0.0059 cos, sign p=0.045). 27% of rows add a walled fragment.
- F-5451: lens 2 (diffusion plus a fixed day/night fact seed) shows +0.0174 cos to the next thought (121 rows, p about 6e-6), positive in both day and night. [INFERRED] part of this may be circular, because the fixed fact text shares vocabulary with thoughts written in that context; lens 2 versus lens 1 could not be paired because the two logs' parent timestamps differ.
- Two harness fixes caught by pre-registered guards, both before a confirmatory run: v1 decoy fraction 0.11 to 0.30 (ceiling), v2 event rate and strength spread lowered (control ceiling), and the bridge null leaked labels through edge weights (fixed). Every change is recorded in the script headers.
- Pattern across the labs: the spring is a compact nonlinear event-history filter worth about 0.2 to 0.8 pp over good weights on ranking. No task found where it is decisive.

## Open
1. Lens 2 circularity control: spawned as J-4646 (from F-5451), needs a throwaway worktree, a copy of `data/embedding_matrix.npz` and a live-store hash canary. Next action: run it per the briefing in the job, with true, opposite, random-vector and neutral-sentence fact seeds, and also pair lens 1 with lens 2 on the same thoughts.
2. Four lab jobs queued after the wrap, on the founder's answers: J-4650 scars as traversal cost (scar-kept vs reset), J-4651 reaction-diffusion territories vs shuffled-edge null, J-4652 competing geometries and strain-triggered reorganisation, J-4653 spring as compact storage and change detection. All synthetic, ready, lab-timed, isolation-required. Next action: `job_queue.py next` or `/job-run`; briefings say to pre-register thresholds in the script header first.
3. Not queued, still parked in the musings: dormant seeds, topological surgery, resonance, osmotic boundaries, crystallisation, metabolism/recycling, immune responses, active matter, morphogenesis, structural inheritance, own-mathematics.

## Founder rulings (answered in chat 2026-11-21, recorded as a plan note, not a /decide entry)
- Substrate work stays a FREE-STANDING lab; no coupling to `geometry_tuple_index`.
- Synthetic-first is enough: STOP spring-for-ranking work; no real-edge replay of springs.
- Musings stay in ONE growing file with dated sections (`docs/staged/living_substrate_musings.md`).
- Queue labs for scars, reaction-diffusion territories, competing geometries + strain-triggered reorg, and spring compact-storage/change detection.

## Warnings
- `plan_state.py note` was first run without `--session` for the F-5361 note, so that one note is missing from this session's rollup. Later notes passed `--session`.
- `plan-maintain` was not run this session. Run it before relying on the plan index.
- The repo has many unrelated uncommitted changes from other sessions; nothing here was committed. The new files are untracked: the two staged docs, five lab scripts, result JSONs under `docs/lab/`, and this handoff.
- The musings file is a digest, not the raw paste; if verbatim text matters, ask the founder to re-paste.

## Pointers
- `docs/staged/living_substrate.md` (plan, Current State holds the dated notes)
- `docs/staged/living_substrate_musings.md`
- `docs/lab/substrate_hysteresis_results.json`, `substrate_hysteresis_v2_results.json`, `substrate_additive_v3_results.json`, `substrate_outage_v4_results.json`, `substrate_bridges_v5_results.json`
- `core/associative_recall.py` lines 469-576 (lens 1), 625-760 (lens 2), 969-1010 (lens usage logging)
- `data/associative_recall_lens1_shadow.jsonl`, `data/associative_recall_lens2_shadow.jsonl`
- Ledger ids: T-0166, I-0187, F-5361, F-5446..F-5451, J-4646
