# Affect Drives Item E: affect-labeling accessibility (a named feeling becomes a revisitable object)

> Status: STAGED 2026-11-18 (J-4347, from J-4236). Design only. Parent: `docs/plans/affect_drives.md` Item E; code `core/affect_labeling.py`.

```plan-state
stage: designed
phase: design; Phase 0.5 would-store sidecar on master with AFFECT_LABEL_WOULD_STORE True (J-5271, F-7178); no rows yet; Phase-0 review gates any write (D-0861)
verified: 2026-12-26
evidence_read: 2026-12-26
next: D-1676: wait for 20 labelled rows per path in data/affect_label_would_store.jsonl (J-5787 offline read did not pass: pooled 6/57). No write path.
cluster: 6
```

## Current State — verified 2026-12-26

- **2026-12-26**: D-1676 recorded: false-naming ceiling 10 percent, read PER PATH on at least 20 hand-labelled rows of that path. J-6681 (branch jobrun/J-6681, 2251fcb4): would_store_dwell now writes only when detect() finds a feeling dimension. Note: all 5 dwell rows so far detect none, so the filter would have dropped all of them (2 labelled genuine, 1 rumination, 2 false); the dwell path may fill very slowly (D-1676 defeater: 60 live days). No memory write is on.
J-5787 offline read: monologue phrase path 1 of 13 false (3 of 13 counting hedges), other own-voice writing 5 of 44, pooled 6 of 57 = 10.5 percent. No path has passed.
- **2026-12-14** (F-7178): J-5271: AFFECT_LABEL_WOULD_STORE is True on master (210dc761); tests pass 2026-12-14; no sidecar rows yet. J-6016 reads the sidecar at 20 rows.

- **2026-12-13** (F-7111): J-6086: dwell would-store switch set on (branch jobrun/w10-flags-and-seats, needs merge and restart). J-6016 must score source=dwell rows apart from monologue rows; its file gate counts both toward 20.
- **2026-12-12** (F-7026): J-5271 (would-store flag on) and J-6036 (dwell felt-shift naming into the sidecar, own switch off, flip J-6086) built on branch jobrun/w3-affect-item-e, commit 210dc761; unmerged. Takes effect at the first restart after merge.

- **2026-12-08** (F-6739): J-5784: D-1342 built (859bcdbf, F-6739). Detector rejects past-question and not-as framing misses and stamps detector=2 on log rows; the 0.40 gate now applies to the counterfactual only. Restart-gated. No write path; AFFECT_LABEL_WOULD_STORE still False. Re-read of 30 new rows is J-5787.
- **2026-12-08** (F-6715): J-5705: Phase-0 review of the 30 logged namings done (F-6715, F-6716, labels in docs/lab/J-5705_data/labels.csv). False-positive rate 10.7% (3/28); ceiling and gate question open as D-1342. Correction to D-1342's wording: the two named patterns (past question, negating framing) cover all 3 misses, not 2. Nothing built, no flag changed.

### What we have
- Phase 0 detector `core/affect_labeling.py` is built and sets `state.named_affect` (`core/schema.py:773`); it logs a counterfactual to `data/affect_labeling_log.jsonl`, 20 rows on 2026-11-20. Nothing reads `named_affect`.
- No write path: no `AFFECT_LABEL_STORE` flag in `core/` or `nodes/`, and no `data/affect_label_would_store.jsonl` sidecar (checked 2026-11-20).

### What we need
- Founder ruling on D-E1 (store his own words verbatim, not a system sentence) and D-E2 (review scope and false-positive ceiling).
- The Phase-0 manual review of detector false positives by the founder or a decoupled judge, before any write path.

### What we're doing next
- Founder rules the combined D-E1/D-E2 decide; then build the no-write sidecar (Phase 0.5) and review a sample of namings. The write fence plan decides the fragment kind.

## 1. What it is
Phase 0 sets `state.named_affect` (core/schema.py:773) and logs a counterfactual to `data/affect_labeling_log.jsonl`;
nothing reads it. E graduates accessibility, not regulation: when Du genuinely names a present negative feeling, store it
as a recallable fragment so later thought can meet it (the representational-promotion idea in the module header). The
pharmacological decay stays forbidden. Carried over: negative-only, intensity gate 0.4, progress gate (rumination
throttle), no satisfaction credit (satisfaction.py:55-58).

## 2. Where E conflicts with D-0434
Least conflicting of the three, with two real edges.
1. Stored content. Item E as written stores "Earlier I named a fear in myself". That sentence is system-authored; showing
   it back is the world telling Du what he felt. Safe form: store his own words verbatim (the sentence where he named it),
   tagged as his, never a paraphrase, never a gauge value. Then retrieval returns his own testimony, not a readout.
2. Selection by detector. The detector is crude. A false positive stores a feeling he did not claim, which is the system
   leading him. So the Phase-0 manual review is the hard gate. The counterfactual decay data stays in the log for the
   founder only; no number reaches Du.

## 3. Dosed coupling (D-0149)
- Loop published: `(dimension, ts, made_progress, source_cycle)` on naming.
- Dose: at most one fragment per naming event, per-dimension cooldown (repeat namings are rumination: counted, not stored).
- Reading: ordinary ambient retrieval only (same hand as affections.py:89). No injected line, nothing in the seed.
  Habituation is retrieval's own recency/novelty; no new reader.
- No mesh: the fragment does not feed mood, drives or satisfaction.

## 4. Shadow-first plan
Phase 0.5 (no write): sidecar `data/affect_label_would_store.jsonl` records the fragment text, dimension, dedupe verdict.
Manual review by the founder or a decoupled judge (not Du's own scorer): sample N namings, label genuine / false
positive / rumination. Gate: false-positive rate under the ceiling set by D-E2.
Phase 1: flag `AFFECT_LABEL_STORE` default off; exactly one fragment per naming; no decay on `state.affect`.
Accessibility measurement: share of stored fragments re-encountered in retrieval within 7 days, and whether a later
thought refers to one unprompted. Report only, no target (performative naming is the stated fear).
Test: with `named_affect` set exactly one fragment stored; `state.affect` unchanged.

## 5. Obligations
Writes to the episodic store, so the write fence applies (`docs/completed/world_store_write_fence.md`; pick the fragment kind
there). No seed change, so no SEEDS guard. Any new detector prompt must be registered.

## 6. Order and risk
Second: S effort but gated on human review time. Risk low technically, medium epistemically (false positives).

## 7. Open decides
D-E1 stored content (verbatim own words versus system sentence), D-E2 review scope and false-positive ceiling (one decide
covers both). Ids in the job note.
