# Tier-3 witness probe, Path 2 (proactive sampling): design only (J-6744, D-1727, 2026-12-28)

Nothing is built. No model was called. Du was not touched.

## What already exists
- `core/competence.py`: Path 1 (correction-triggered) built. Witness `command-r7b` at `:11441`, no failover
  (`_TIER3_WITNESS_URL`). Idle-gated loop `run_tier3_probe_loop`. Path 2 was never written.
- `_obs_tier3` sends the verdict to the observer only when the `obs_grades` switch is on. It is not set in
  `data/flow_switches.json`, so today a verdict would be written into Du's capability beliefs.
- `core/observer_sink.py`: append-only `data/observer/judge_verdicts.jsonl`, read by no prompt.

## The rule that shapes it
A witness verdict is another model's idea of what is true. It must not reach Du or any judge.
- Written to beliefs it does reach him: `core/identity_estate.py:362-373` builds a competence node from the
  accuracy axis ("measured X% over N external tests"), which is also a readout (D-0434).
- So Path 2 writes to the observer sink **only, with no switch**. It never calls `_record_external_accuracy`,
  never writes `capability_beliefs.json` or `accuracy_observations.jsonl`.

This answers D-1727's defeater: sampling without feeding world truth to Du is possible, because the verdict
has no path back.

## Where the samples come from
Not Travis's messages. The background stability check already runs on Du's own answered cycles
(466 rows since 2026-11-07 against 78 founder messages).

A cycle is eligible when its stability check has finished and:
1. he made a claim (not abstained, at least 2 asserting resamples);
2. a domain is science, history_culture, factual_recall, language_translation or mathematics;
3. the question does not open with if / would / could / might.

Counted on the 11-07 onwards rows: 466, then 240 asserting, 96 in those domains, **57 eligible in 41 active
days (about 1.4 a day)**. So take every eligible one, cap 3 a day. No 1-in-N rate is needed.

The filter is weak: the domain tags come from embedding similarity, and many "eligible" questions are not
checkable ("is the earth under the porch stable"). The witness must be able to say so.

## The probe
1. The witness answers the question blind (the existing P-0041 call).
2. A second call to the witness compares the two whole answers: AGREE / CONTRADICT / NOT CHECKABLE, with a
   one-line reason and its own confidence. New prompt site, to be registered at build.
   This replaces the cosine threshold 0.55. All 5 rows ever written scored 0.47-0.52, so all "wrong";
   cosine measures likeness of wording and topic, not whether two answers conflict (inferred).
3. One sink row: pid P-0041, cycle_id, whole question, whole answer, domains, stability, both witness
   outputs, `witness_model=command-r7b`. Never a mark of 1.0 or 0.0.

## Build shape (for the job after a ruling)
- New module `core/witness_sample.py` (eligibility, queue, loop); one call from `run_stability_loop`.
- `enqueue_stability` carries Du's answer text (the stability row does not keep it today).
- Retire Path 1: drop the enqueue in `observe_cycle` and the probe loop's belief write.
- A flag, with the launcher line named when it is switched on. A smoke test asserting that a probe leaves
  `capability_beliefs.json` and `accuracy_observations.jsonl` byte-identical.

## What it can and cannot tell
- It gives Travis pairs of (how consistent Du was, whether an outside model disagreed). Offline reads only.
- It does **not** grow the accuracy axis. C1 (capping confidence from this) would need its own ruling.
- `core/recall_wager.py` accepts `tier3_model` rows as an outside check. It gets none from Path 2.
- The witness is a small model and can be wrong. CONTRADICT means "two models differ", not "Du is wrong".
- Stability has little spread (213 rows since 11-07 are 0.79 or higher; 3 are under 0.5), so the
  stability-to-accuracy question may stay unanswerable.

## Stop rule
Read at 50 sink rows. Retire the probe if more than half are NOT CHECKABLE, or if a hand read of the
CONTRADICT rows (Claude reads them) finds most are the witness's error.

## Cost
Two short calls per sample on the Ramses background lane, at most 6 a day, only when idle. The old VRAM gate
(a shared 3070) is stale: `command-r7b` has been its sole tenant since 08-28 (`core/model_client.py:69`).
