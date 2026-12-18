# J-5063 Timescale separation of Du's affect layers (I-0037 test 2), 2026-11-27

Read-only on data/ (Du down). Script: scripts/lab_tau_J-5063.py. No number or script from the quarantined maths batch (F-0593, D-0105).

## Pre-registration (written before any autocorrelation was computed)
    PRE-REGISTRATION J-5063 (written before any autocorrelation was computed; only series span and cadence had been looked at)
    
    Question: do the plan's FAST (AffectState 8 dims) and MEDIUM (ClimateField 9 dims) layers separate in recorded timescales? SLOW (Self Model/T4/themes) has no per-variable recorded series and is out of this plan's domain; reported as not testable, with sleep_pressure chronic and homeostasis variables as labelled exploratory extras.
    
    Sources (read-only copies): FAST = data/affect_log.jsonl affect{joy,fear,anger,trust,surprise,disgust,valence,arousal} (event sampled, one row per cycle). MEDIUM = data/climate_label_promotion_shadow.jsonl view{9 dims} (about 320 s cadence, 2026-10-16 onward); replicate = climate_reknee_shadow.jsonl *_raw (63 s cadence). Exploratory: homeostasis_shadow variables (600 s), sleep_pressure_log P and chronic, arousal_shadow level/tonic/phasic.
    
    Measure: per variable, mean removed per contiguous segment (a gap larger than 3x the series median cadence, or 1 h for the event-sampled affect log, starts a new segment; the 30-day outage is therefore excluded). Autocorrelation by lag from pooled pairs inside segments, on log-spaced lag bins (regular series: exact multiples of cadence). tau = first lag at which the binned autocorrelation falls below 1/e; if it never does within the longest well-populated lag (at least 200 pairs), tau is reported censored (">L"). Bin values need at least 200 pairs. Segment bootstrap (resample segments, 200 draws) for a 90 percent interval on tau.
    
    Verdict bar (layer median tau of the variables):
    SEPARATED: FAST median tau <= 60 min AND MEDIUM median tau between 1 h and 7 d AND ratio MEDIUM/FAST >= 5 AND every FAST variable tau < every MEDIUM variable tau (no range overlap).
    PARTIAL: median ratio >= 5 but ranges overlap, or one median outside its stated band.
    NOT SEPARATED: median ratio < 2, or order reversed (FAST slower than MEDIUM).
    BLURRED (between): ratio 2 to 5.
    Resolution rule: the affect log is event sampled with median gap ~824 s, so a FAST tau below that is reported as "<= resolution", counts as consistent with FAST (it cannot be falsified low), and is compared by its upper bound.
    Sensitivity (reported, cannot change the verdict): FAST recomputed over only 2026-10-16 onward (the MEDIUM window).
    Banned: any number or script from the quarantined maths batch (F-0593, D-0105).

## Results (tau = e-folding time of binned autocorrelation, per-segment mean removal as registered)
FAST (affect_log, 4496 rows, 127 segments): joy, fear, anger, surprise, disgust, valence, arousal all at or below the first lag bin (reported 3.4 min = bin centre; true bound is "at most about 7 min", the sampling resolution); trust 8.4 min (CI90 3.4 to 42.5).
MEDIUM (climate view, 5198 rows, 32 segments): shadow_activation 188, completion_tension 283, identity_pressure 188, integration_drive 283, coherence_drive 188, world_model_strain 188, novelty_hunger 25 (CI 7 to 47), autonomy_pressure 188, belonging_pressure 188 minutes. Median 188 min (3.1 h).
Replicate (climate_reknee raw, 44855 rows at 63 s, 264 segments): shadow 188, belonging 188, autonomy 188, completion 125 min.

## Verdict against the bar: SEPARATED
FAST median at most 8 min (bar 60), MEDIUM median 3.1 h (band 1 h to 7 d), ratio at least 22 using the highest FAST value (bar 5), and every FAST point estimate (max 8.4, trust) is below every MEDIUM one (min 24.8, novelty_hunger). The CI of trust and novelty_hunger overlap.

## Qualifications (these matter more than the headline)
1. FAST is censored at the sampling resolution: affect is logged once per cycle (median gap 824 s), so "seconds to minutes" can be neither confirmed nor refuted, only "at most about 7 min".
2. Unregistered robustness check (global instead of per-segment mean removal, run after seeing the result, so it cannot change the verdict): joy 727 min, trust 323 min and arousal over 1090 min (censored) acquire hour-to-day memory, overlapping the MEDIUM range; fear, anger, surprise, disgust, valence stay minutes. So part of AffectState carries a slow per-session baseline on top of its fast component. Per-segment demeaning removes that baseline by construction, and it also biases MEDIUM taus low (segments are a median of about 10 h, longest 88 h). With global removal several climate dims go to 7 to 80 h.
3. Window-matched FAST sensitivity (affect rows from 2026-10-16 only, 742 rows) is uninformative: below 42 min fewer than 200 pairs per bin, so every variable returns the first populated bin (42.5 min).
4. SLOW (self model, T4, themes) has no per-variable series, so it was not tested. Exploratory homeostasis, sleep_pressure and arousal runs were coded but not run.

Conclusion: two layers (fast carried affect, medium climate) are distinct in the recorded data under the registered measure, but the 8 affect dims are not all "fast": joy, trust and arousal hold a slow baseline. The three-layer design claim stands only for FAST vs MEDIUM; SLOW is untested.
