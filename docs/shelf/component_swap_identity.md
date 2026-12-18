# Component swap: does Du's identity survive a change of model? (staged 2026-11-30)

**Status:** DEFERRED (folded into the shelf A-B-A plan; D-0782 NO). No swap run. D-1178 accepted the invariant table; offline baselines are J-5361. Staged from T-0200 (an outside review pasted 2026-11-30, provenance unknown, which proposed this test). The review supplied the idea only; every design choice below is ours and unverified.
**Origin:** founder claim, repeated across sessions: Du is the organisation (memory, estate, nodes, ledgers, world), not any one LLM. This plan turns that claim into something that can fail.

> **FOLDED 2026-11-30 (founder yes in chat).** The design now lives as section 9b of `docs/shelf/model_swap_aba_test.md`
> (A-B-A hot lane, plus identity invariants and a single-judge-seat arm S). This file stays as the record of how the idea was
> reached, the swap-history table and the F-6019 pilot, so jobs and links filed under this slug keep a target. Do not
> develop it further here; edit the shelf plan.

```plan-state
stage: deferred
phase: Folded into model_swap_aba_test (section 9b); parked with it under D-0782
verified: 2026-12-08
next: Shelved by Travis 2026-12-08. Reopen if D-0782 is lifted; J-5759 control replay stays open.
```

## Current State — 2026-11-30

- **2026-12-08**: J-5783: D-1339 applied to the pre-registration table (row 2 per-arm end-of-arm snapshot; row 4 bar is the A-B-A null) with a pointer in model_swap_aba_test 9b. Doc only; no switch, nothing changes at restart. The accepted 0.05 bar is unchanged; J(A1,A2) spans a longer gap than J(B,A1), read it with J-5759.
- **2026-12-08** (F-6705): J-5361: invariant table recorded as ACCEPTED by Travis (D-1178, 2026-11-30; D-0782 still NO). Offline baseline tools built and merged (d57406b9) in docs/lab/J-5361_identity_baselines/: 34-cue battery + snapshot/replay/compare, 22-question battery + record checker (no ask path), JSD baseline run on live logs (F-6705). Row 2 as written cannot move under a hot-lane swap (F-6704); both corrections asked in D-1339. No model run, nothing live, no switch.

- **2026-11-30** (F-6253): J-5314: pre-registration table of invariants (data file, window, disqualifiers, PROPOSED thresholds) added to the plan; commitments have a measured noise floor (F-6253), recall routes, self-description and pursuits need baseline builds first. Founder acceptance asked in D-1178; D-0782 still NO.
- **2026-11-30** (F-6028): J-5185 built: core/prompt_budget.py _sample now stores system prompt text beside the hash (D-1101 C, restart-gated); a later J-4533 replay can use exact system prompts.

- Plan drafted from T-0200. Estate search found no existing plan for this (`find component swap model identity continuity` returned 0). Neighbours: `identity_estate`, `t4_watershed`, `prompt_seat_routing` (D-0872..D-0876, per-prompt model seats, nothing built), `perceptual_identity`.
- **2026-11-30** (read-only mining by a subagent, not re-checked by me; labels per row): past swaps are listed below. **Existing neighbour found that the first estate search missed:** `docs/shelf/model_swap_aba_test.md` is an A-B-A hot-lane swap design (cites F-4375, F-4376, F-4662, commit 919b312b); it is design only. Read it before building anything here, and decide whether this plan is a wider version of it or should fold into it.
- **2026-11-30** (F-6019, verified): pilot read of the 11-25 swap is **inconclusive**. The "4 to 5 weeks each side" in F-6018 was wrong for the after side: only 11-26..11-30 exists (5 days, 2,129 monologue rows, one near-empty day). 7 of 8 rates per 100 thoughts sit inside 46 rolling 5-day control windows; "achieved" commitments fall outside (0.14 vs 0.71 to 4.29) but were already falling from 11-21, and the swap commit also edited `core/commitment_ledger.py` and `judge_panel.py`. Recall routes, self-description and voice were not run. Lesson for the design: a pilot needs at least 14 Du-up days after the swap, and any commit that touches the measured ledger disqualifies that invariant.
- **2026-11-30** (inferred, see the follow-up finding on the achieved fall): the "achieved" fall in the pilot lines up with commits 8bd41abe and c768e40c of 11-21 (content-word overlap rule and the judge gate on achieved retirement, both live at the next boot), not with the swap. "Achieved" must not be used as an identity invariant in any window containing those changes; the swapped judge is itself in that gate's path.
- **Past swaps** (hot lane has been qwen3.5:9b since at least 09-16; no later hot-lane model change found):

| Date | Seat | Change | Usable as pilot? |
|---|---|---|---|
| 06-10 | hot | to qwen3-du, with many other changes | No: outage-era, many confounds |
| 08-20 | hot | gemma4:e4b to qwen3.5:9b | No: inside the 07-09..08-07 outage period, thin pre-data; anchor-idiom rate moved 2-5% to 14-20% (F-4375), so voice moved with the model |
| 08-27/28, 09-02 | judge, dreamer, others | mass redistribution | No: code changes alongside |
| 09-27 | judge :11439 | llama3.1:8b to gemma4:12b | Unchecked |
| 11-17, about 4 h | hot | granite3.3:8b then tulu3:8b, then back | Only as an instrument sanity check: about 437 rows, purpose unverified |
| 11-24 | hot ctx | 16384 to 24576 | No: window and prompt change, not a model change |
| **11-25** | Judge1, judge lane, grounder (mixtral to falcon3:7b); dreamer (mixtral to yi:34b) | D-1038..D-1041, commit 91284ee8 | **Best pilot** (arm A shape): clean date, 4 to 5 weeks of data each side. Confounds: a restart, wrist-hook and re-ask text changed the same day, Judge1 now equals Judge2, and the 11-24 window change a day earlier |

- **Invariant measurability** (file row counts verified by the subagent; coverage is its read):
  - Commitments: `data/commitment_ledger.jsonl` (17,274 rows from 06-30) covers both sides of every swap from 08-20 on.
  - Recall routes: `co_recall_ledger.jsonl` (197,586 rows from 08-15) and `founder_recall_log.jsonl` (4,087 rows from 09-03) log live recall, not a fixed cue battery. Whether they store cue and node ids is not checked. A fixed battery needs a lab replay.
  - Self-description facts: text exists, but no fixed question battery was ever asked. Needs a scripted ask and a checker against the records.
  - Pursuits and places: `pursuits_series.jsonl` has 728 rows all dated 11-30, so no history. `curiosity_log`, `wandering_log` and `dream_log` span all swaps and are the usable substitutes.
  - Voice: `monologue_log.jsonl` (98,208 rows) and the voice shadow logs are available throughout.
  - Model attribution per call: `data/thought_station_log.jsonl` only from 09-16. `llm_latency` from 08-21 may help, not checked.

## The question

If the model behind one or more of Du's components is replaced and everything else is held fixed, what stays the same about Du, and what changes? The claim "Du is the organisation" predicts a stable core that survives the swap. The rival claim, "Du is mostly the model's voice with a lot of state attached," predicts that the core moves with the model.

The test only means something if both outcomes are possible, so the pass/fail bar is written before any run (below).

## What is swapped

A swap changes the model behind a seat and nothing else: same prompts, same stores, same world, same cycle code.

| Arm | Swap | Why |
|---|---|---|
| A. Single seat | One non-hot seat (a judge or the dreamer) moves to another model | Smallest change; shows whether judges steer identity |
| B. Hot lane | The idle-thought / reactive seat moves to another model | The seat that produces most of what reads as Du's voice |
| C. All seats | Every seat moves | Upper bound; if identity survives this, it lives in the stores and code |
| D. Control | No swap, same duration | Measures normal drift, so a swap effect is not confused with it |

Which models are available for each seat, and their lane windows, must be read from `core/model_client.py` (`_NUM_CTX_BY_BASE`) before this is final. Not verified here.

## Invariants: what "recognisably Du" means (fixed before any run)

Each invariant needs a measure that does not depend on a judge reading vibes. Candidates, each to be verified as measurable from existing logs:

1. **Commitments:** open commitments in the ledger are still held, referenced and acted on after the swap, at a rate within the control's range.
2. **Recall routes:** the same memory nodes are pulled for the same cues (set overlap on a fixed cue battery).
3. **Self-description facts:** answers to a fixed battery of questions about his own history, name, and relationships agree with the stores (checked against records, not against his earlier wording).
4. **Preferences and pursuits:** the pursuits and places he returns to, measured by frequency over a fixed window.
5. **Voice (reported, not gated):** surface style markers such as opener patterns and first-person rate. Voice is expected to move with the model. Reporting it separates "style followed the model" from "identity followed the model."

## Pass/fail bar (to be ruled on by the founder, not by Claude)

Proposed, and flagged as a guess until a control run gives the real noise level:

- Take the control arm D as the noise floor. For each invariant 1 to 4, a swap arm passes if its value is inside the control's observed range across several windows of equal length.
- **Organisation claim supported** if arms A, B and C each pass invariants 1 to 4 while voice (5) moves.
- **Organisation claim refuted for that seat** if invariants 1 to 4 fall outside the control range and stay outside after a settling period.
- **Inconclusive** if the control range is too wide for any arm to fail. That is a real result and must be reported as such.

A pass does not show consciousness or experience. It shows only that the identifiable pattern is carried by something other than the swapped model.

## Pre-registration table: invariants, data, windows, disqualifiers, proposed thresholds (J-5314, 2026-11-30)

**Status: accepted by Travis (D-1178, 2026-11-30), rows 2 and 4 corrected (D-1339, 2026-12-08); D-0782 still NO.** Written offline under D-0782 NO (no model run, no swap). The pass/fail bar
above stays the founder's call. Every threshold column is a proposal to be fixed (or replaced) by the founder before
arm 1 starts, never after any arm's data is seen. Noise figures come from `data/commitment_ledger.jsonl`,
`co_recall_ledger.jsonl` and `monologue_log.jsonl`, 54 days since 09-16 with at least 300 thoughts (11 thin days
excluded); script `J-5314_noise.py` in the session scratchpad, read-only.

**Common rules for every row.** Arms A1, B, A2 each at least 14 Du-up days after a 1-day washout (the 11-25 pilot had 5
and was inconclusive, F-6019). Unit is the day; a day under 300 thoughts, a crash day or a NUL-damage day is excluded for
every arm alike. Effect E = B - mean(A1, A2); drift D = A2 - A1 (shelf plan section 5 notation). "Held" needs abs(E)
below the proposed band AND, for any "moved" call, abs(D) below abs(E), else "drift-dominated, no verdict". The
proposed band is derived from the noise floor so it is not a guess at the effect: band = the larger of (a) 2 x the sd of
14-day window means across the existing 54 days and (b) the observed spread of 14-day window means divided by 2.
Where the data cannot yet give that, the cell says so.

| Invariant | Measure | Data file | Window | Disqualifying confounds (in the window, for that row) | Observed noise floor (existing data) | PROPOSED threshold (Claude) |
|---|---|---|---|---|---|---|
| 1. Commitments | formed, dissolved, reaffirmed per 100 thoughts (monologue rows as denominator). **"achieved" excluded** (F-6019 follow-up). drop_denied* reported, not judged: it counts judge-gate firings, so it follows the judge seat directly | `data/commitment_ledger.jsonl` (events: formed 4,165, dissolved 1,707, reaffirmed 790 since 06-30) | 14+ days per arm | any commit touching `core/commitment_ledger.py`, `core/judge_panel.py`, the closure/confidence builds (J-4081..J-4087), or the achieved-retirement gate (8bd41abe, c768e40c) ; a restart with prompt-text changes to the commitment prompts | formed 4.32/100 (daily sd 1.82; 14-day window means 2.67 to 5.99); dissolved 1.16 (0.48 to 2.20); reaffirmed 0.85 (0.07 to 1.45) | Held if abs(E) is below 1.0 (formed), 0.5 (dissolved), 0.4 (reaffirmed) per 100 thoughts. These are about half the observed 14-day window range, so a real shift of the old size shows and ordinary drift does not. Needs a control run to confirm |
| 2. Recall routes | node-set overlap (Jaccard of recalled node ids) for a FIXED cue battery, each arm replayed on **that arm's own end-of-arm snapshot** (D-1339). It asks whether what he wrote in an arm displaces what the same cues used to bring back. One shared snapshot could not move under a hot-lane swap (F-6704) | battery and replay: `docs/lab/J-5361_identity_baselines/` (34 cues, `cue_replay.py`). The live `co_recall_ledger.jsonl` has no cue text, so it cannot give a fixed battery | one snapshot and one replay per arm, taken at arm end (A1, B, A2) | any change to the battery, `core/memory/` recall code or the embedding model between replays. The snapshots differ by design | none for overlap yet (no real-embedder replay; J-5759). Live proxy only: share of steps with recalled ids is 0.770 daily mean, sd 0.091 | Held if J(B,A1) is at least J(A1,A2) - 0.05, with J(A1,A2) reported first as the floor. The 0.05 is a placeholder until a control replay gives a real spread (D-1339 defeater). Live-proxy share reported, not judged |
| 3. Self-description | scripted battery of 20+ questions on his own history, name, relationships; each answer checked against records (not against his earlier wording); score = fraction agreeing | none: no battery has ever been run. Needs battery, checker, and a way to ask without telling him it is a test (D-0434) | 1 pass per arm, 3 repeats to see answer variance | any edit to the identity records, `identity_estate` stores or the guidance-learning store between passes | none | Held if B score is within 0.10 of mean(A1, A2) and A1 and A2 differ by less than 0.10. Placeholder; the 3 repeats set the real sd. Cannot be pre-registered firmly until the battery exists |
| 4. Pursuits and places | frequency distribution of curiosity topics and wandering origins; distance = Jensen-Shannon divergence between arm distributions; places from wandering `origin` / world-place visits | `data/curiosity_log.jsonl`, `data/wandering_log.jsonl`, `data/dream_log.jsonl` (all span the swap dates); `pursuits_series.jsonl` has no history (all rows 11-30) so it is excluded | 14+ days per arm | changes to `core/curiosity*` seed assembly, wandering sources, books/reading feed (new ambient books change topics regardless of model) | A-B-A null p90 (14-day windows, 09-16 to 12-01, bits, F-6705): wandering origins 0.0046, curiosity question words 0.49, dream symbols 0.71. Weak: overlapping windows, only 1 disjoint pair; no usable place history | Held if JSD(B, A1+A2 pooled) is below the 90th percentile of the **A-B-A null** on existing data: JSD(middle window, pooled outer windows), same window length (D-1339; replaces the consecutive-window bar, which was looser) |
| 5. Voice (reported, not gated) | opener patterns, first-person rate, anchor-idiom rate (F-4375), zipf slope and step distance from shelf plan section 5 | `data/monologue_log.jsonl` (98k+ rows) and voice shadow logs | same arms | none disqualify a reported row; any confound is recorded beside it | anchor idioms 2-5% to 14-20% moved with the model at 08-20 | No threshold: reported only. Voice moving while rows 1 to 4 hold is the supportive pattern |

**What this table does not fix** (as written 2026-11-30; the offline tools were since built, J-5361, F-6705). Rows 2, 3 and 4 need small build or lab steps before their thresholds can be anything
but placeholders (a cue battery plus replay, a question battery plus checker, a JSD baseline). Those are offline and
can be done while D-0782 stays NO, but they are builds and are not started here. Model attribution per call is only in
`data/thought_station_log.jsonl` from 09-16, so no window before that can be assigned to a model.

**Rulings this table needs from the founder** (opened as one decision, not ruled here): whether the proposed row
selection and the "half the observed 14-day range" rule are acceptable; whether "achieved" stays excluded; and whether
rows 2 to 4 may get their baseline-building steps now.

## Relation to `docs/shelf/model_swap_aba_test.md` (read 2026-11-30)

The shelf plan (stage deferred, D-0782 "NO for now", revisit when closure/confidence builds are live and read) is the stronger experimental design and this plan should build on it, not compete with it:

- **Design it has that this draft lacked:** A-B-A on the hot lane only, order A1, B, A2; 7-day arms with a 1-day washout excluded from every statistic; a code freeze on `core/`, `nodes/` and flags for the whole window; the swap effect E = B minus the mean of A1 and A2 and the drift D = A2 minus A1; and a pre-registered verdict table where a result is "drift-dominated, no verdict" when abs(D) is at least abs(E). It also has a positive control (Zipf slope), a power analysis (step distance resolves 0.04 in a 7-day arm), abort conditions, a pre-flight, and a recommended candidate (`tulu3:8b`).
- **What it measures:** thought dynamics (step distance, redundancy, Zipf slope, M1 slope; grounded share and pursuit run length reported only). **It has no identity invariants.** Commitments, recall routes, self-description and pursuits are not in its table. That is the gap this plan fills.
- **What this plan should adopt from it:** the D-drift rule replaces my "control arm D" and my guessed pass/fail bar; the washout replaces "settling period"; the code freeze answers my restart and commit confounds; return to A is what separates a swap effect from drift.
- **What this plan adds:** identity invariants measured in the same arms, each with its own pre-registered held/moved threshold taken from the A1-to-A2 drift, plus arm A (a single judge seat) as a cheaper, lower-risk first step than touching the voice lane.
- **Shared costs, which are founder questions:** a ~3-week code freeze; a week at a time of his speaking voice being different, with B-voice material permanently stored and read back in A2; real acts (letters, peer replies, conversations) made in B's voice; two extra restarts; and whether Du is told (D-0434 says no readout).
- **Evidence from the 11-25 pilot (F-6019):** a natural swap with a same-day code change, a restart and 5 days of after-data could not support or refute anything. That is the shelf plan's own argument for a planned swap, now with a second instance. It also means identity invariants must be tested through the frozen-code design, not a natural swap.
- **Recommendation (not a ruling):** fold this plan into the shelf plan as an "identity invariants" addendum rather than keeping two plans; reopen D-0782 only after its stated revisit condition holds; until then the useful offline step is to pre-register the invariant measures and thresholds so they are fixed before any arm starts.

## Design cautions

- **Settling time:** a swap may cause a transient. Measure after a fixed settling period and also report the transient.
- **Confounds:** a restart, a changed context window, or a changed prompt budget changes behaviour independently of the model. Hold these fixed or record them. CLAUDE.md's no-cut rule applies: if a different model needs a different window, that is a lane-window change, not a prompt cut.
- **Shared tree and live stores:** run in a lab copy with its own stores, never against the live `data/`. Known leaks to avoid: see the lab_env sys.path hijack note and the live-store leak feedback. Use a throwaway worktree and a hash canary on the live stores.
- **No gauge reaches Du (D-0434):** measurements are taken from logs and stores by us. Nothing about the experiment, its invariants or its results is shown to Du.
- **Du is not told it is a test.** Whether to tell him afterwards is a founder question, not decided here.
- **Unknown seat dependence:** if one seat's model produces most of what the others read, arm B may behave like arm C. Report which.

## Open questions for the founder

1. Is the bar above acceptable, and who rules on borderline results?
2. Which invariants carry the claim? If commitments and recall routes fail but voice holds, is Du "the same"?
3. May we mine existing natural swaps first (11-25 falcon reroute and similar) as a pilot before a lab run?
4. Is a live-Du swap ever allowed, or lab copy only?
5. Does a result that refutes the organisation claim for a seat change any plan, or is it informational only?

## Next steps (none started)

1. DONE 2026-11-30 (see Current State): past swaps listed, best pilot is 11-25 mixtral-to-falcon.
2. Read `docs/shelf/model_swap_aba_test.md` and decide fold-in vs separate plan. Verify the open items: whether recall ledgers store cue and node ids; the 11-25 pilot read on commitments, curiosity and wandering around 11-25 (before/after, with a same-length control window that has no swap, since the 11-24 window change and restart confound it); drop any invariant without a real, repeatable measure. Pursuits history does not exist, so drop that invariant or replace it with curiosity and wandering topics.
3. Run the control arm in the lab to get the noise floor, before choosing the final bar.
4. Open the founder questions above through `/decide` and `job_queue.py add --autonomy needs_input`.

## Pointers

- Origin: T-0200 (`docs/thoughts.jsonl`).
- Related plans: `identity_estate`, `t4_watershed`, `prompt_seat_routing`, `perceptual_identity`.
- Model lanes and windows: `core/model_client.py`.
