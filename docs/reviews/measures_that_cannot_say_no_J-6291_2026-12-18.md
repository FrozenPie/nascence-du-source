# Measures that look good and are not (J-6291, 2026-12-18)

Read-only. No model calls, no writes under `data/`, no code changes; Du running. "20 percent effect" below means 20
percentage points. Power figures are simulations (20,000 draws, two-sided 0.05, two-proportion test), not measurements.

## Short answer

| Instrument | Can it say no today? | Why |
|---|---|---|
| Competence "positive" (98.5 percent) | Hardly | The outcome is the scene's own self-rating; a fail needs it under 0.5 |
| Science confidence 0.974 vs accuracy 0.376 | Neither number holds | 0.974 is that self-rating; 0.376 is built from verdict labels the code itself calls false positives |
| tier4_user "monotone" table (n=32) | No | All 32 rows predate the detector fix; "predicted" is a running average, not a statement of his |
| Guidance beliefs, primed vs unprimed | Not at this n | Current-scope n is 23 vs 9; positive control never passed |
| Recall confidence | No | The fed outcome is 0.5 on 933 of 933 wagers; the shadow outcome is 1.0 on 110 of 110 |
| Scorecard "predicted vs measured" r = -0.5 | It says something false | Artefact of pooling domains: -0.505 (n=845) becomes 0.038 (n=287) without factual_recall |
| Maths and music drills | Yes, downward only | Real right/wrong, but at ceiling |

## 1. Competence outcome (`core/competence.py`)

**What counts as an outcome.** `coherence_outcome()`: `scene.coherence - 0.15 * introspective_passes`, clipped. Positive
means `>= 0.50` (`_POS_NEG_BAR`), and 0.50 is also the parse default for coherence.

**Who scores it.** The episodic buffer model, rating its own scene. It is not a test of the domain task. J-3557 (module
docstring) found the number did not differ between entries an outside judge found supported and unsupported.

**Is positive automatic?** Close to it. Belief file: 6,849 positive, 107 negative (98.46 percent). Log, 06-07 to 12-18:
6,879 updates, 54 with outcome under 0.5 (0.8 percent), 5 exactly 0.5 (counted positive), 48 correction docks. A cycle
with no scene produces no evidence at all. One cycle is counted once per domain whose anchor it resembles.

**It also moves without a test.** Mean outcome by month: 0.766, 0.760, 0.769, 0.788, 0.824, 0.859 (November), 0.925
(December, 289 of 460 at 0.95 or more). Cause not established (a model or prompt change is my guess).

**Power.** If real skill in a domain fell 20 points, this number moves only if the self-rating moves, and no link between
the two is shown. More rows do not help. The learning rate 0.10 means confidence follows roughly the last 20 ratings:
science's last 30 average 0.962, hence 0.97.

**Downstream.** `core/self_claims.py` renders every domain at 0.70 or more as "I am capable at X": 16 of 17 (all but
fieldcraft, which has no updates). `core/climate_engine.py` reads the surprise.

**Cheapest change that can say no.** Do not count the self-rating as competence. In shadow, keep a second axis fed only
by deeds with a right or wrong answer (drills, lesson grades, world checks) and show "not measured" where none exists.

## 2. Science 0.974 vs 0.376, and the n=32 table

**What produces "accuracy".** `tier1_eval` (arithmetic check), `tier3_model` (a model witness), `tier4_user` (Travis's
next message opens with a cue word), plus drills. Science has no drill: its 12 observations are 10 `tier4_user` and 2
`tier3_model`. history_culture (0.2) is 3 `tier4_user`.

**The labels.** `TIER4_DETECTOR_FIX_TS` is 2026-11-07. All 32 `tier4_user` rows are older (last 11-01). Six of the 24
distinct verdict turns could be replayed from full text (475 to 3,625 characters): today's detector calls all six
"none". The other 18 are logged only to 80 characters, so their replay is not evidence. One, "Yes the approach is
correct, but you have not done the task so that is a fail" (06-10), is stored as 1.0. Some older ones are real
("No, 4+4 are..."). F-3826 records that the three tier3 probes were all triggered by false corrections.

**The exclusion exists but is narrow.** `is_legacy_tier4` is used only by `bootstrap_report()`. The belief file still
holds science 0.376, and `data/accuracy_tier4_relabel.json` was never written (the built-in timestamp applies).

**"Predicted" is not his expectation.** `record_accuracy` sets `predicted = accuracy if set else confidence`: the running
average of earlier labels (or the self-rating for the first one).

**Consequence for the GPT briefing.** `du_for_gpt_part4_2026-12-18.md` 1a ("higher stated confidence went with better
outcomes", "written before the check", "a question put to him") is not supported on any of the three points: these were
conversation turns, labelled by cue words. 1c's "over-confident where it matters" for science and history_culture rests
on the same labels. If either has been sent, it needs a correction.

**Since the fix:** no `tier4_user` row at all (116 logged human lines in November and December). The instrument is now
close to silent: at this rate a calibration table will not fill.

**Power.** To tell 70 from 90 percent accuracy between two confidence groups needs about 62 graded answers per group
(81 percent power). There are zero valid verdicts in science.

**Cheapest change.** Blind known-answer probes with confidence stated first (already item 3 of
`docs/staged/du_capability_assessment.md`). Offline it needs no new live path.

**Correction to the job briefing:** `calib_pairs` is not empty per domain. 10 of 17 domains hold pairs (the 7 "skill"
domains hold none). `calib_pairs_verdict` is empty everywhere.

## 3. Guidance beliefs

**Numbers.** 246 beliefs: 41 promoted, 192 tentative, 13 superseded. Only promoted ones are judged.

**The "32 vs 62" figure** is aligned counts from rows the code now excludes: 32 of 120 primed (26.7 percent), 62 of 294
unprimed (21.1 percent). J-3211 excluded them because most were conversation turns, where the belief was often captured
from the question. The current scope (idle thoughts, 11-07 to 12-12, 7 beliefs): 10 of 23 primed (43 percent), 3 of 9
unprimed (33 percent). `data/guidance_behavior_judge_control.json` does not exist, so `status()` withholds rates.

**What the data say.** Neither "lift" nor "no lift".

**Power.** For .33 against .53 at 23 and 9 rows: 18 percent. For 80 percent power, about 90 per group (84 percent at
100). The unprimed group gained 9 rows in 35 calendar days, so that is most of a year or more.

**Design limit.** Primed vs unprimed compares two states in which he already holds the belief. It cannot show that
holding it changed anything.

**Cheapest change.** (a) Run the positive control that is already built (`scripts/guidance_behavior_control.py`; model
calls, so a Du-down or cleared window). (b) A placebo arm: the same judge on idle thoughts dated before the belief's
`first_ts`. That gives the judge's floor, costs no live change, and has far more rows available than the unprimed arm.

## 4. Recall confidence

**How it is produced.** The recall model writes `confidence` in its JSON ("how much genuine material was available").
Nothing outcome-linked sets it. n=3,468: 0.85 (1,319), 0.95 (969), 0.9 (846): 90 percent in three values. Monthly sd
0.070 falling to 0.044; mean 0.922 in December.

So the briefing's "stored constant" is loose: it is a model's habit with three usual values, not a constant in code.

**The outcome.** The wager feeds `measured` = the SUSPECT grade score: 0.5 on 933 of 933 rows in
`prediction_error_log.jsonl`. It can be "lost" by the stated number alone. The shadow outcome (`memcheck_store`) is 1.0
on 110 of 110 scorable rows. This is already known: D-1262 keeps `REAL_OUTCOME` off, and the follow-up found the check
only asks whether the reply's words appeared in memory before. The count is now past the 100-row mark in that ruling's
defeater, without the variety it also asks for.

**Power.** With a constant or one-sided outcome, none at any n. With a real outcome, n is ample (about 62 per confidence
group for a 20 point gap).

**Cheapest change.** The world check for place claims is built (`core/recall_world_check.py`, J-5846, shadow) and can
return wrong. `data/logs/recall_world_check.jsonl` does not exist yet, so it has n=0. Read it before building anything.

## 5. The scorecard rows

`calibration_r` pools every domain. Maths measured is 1.0 and factual_recall is 0.5, so the sign comes from which domain
had more rows. November: -0.505 all (n=845), 0.038 without factual_recall (n=287). December without it: -0.123 (n=56,
55 of them measured 1.0, so meaningless). The row label "negative means he is surer where he does worse" should not be
read off it. `pred_gap` pools the same way. `confidence_sd` measures the recall model's habit, not calibration.

**Cheapest change.** Compute r within each domain, print "cannot say" where measured has no variance, and leave
constant-outcome domains out of the pooled gap.

## Options for the founder

1. **Label only (cheap).** Mark these rows "cannot say no" in the scorecard and correct the briefing parts. No change to Du.
2. **Measure from deeds, in shadow (recommended).** Option 1, plus the deed-fed competence axis, the placebo arm, and the
   scorecard fix. Nothing reaches Du.
3. **Change what he is told about himself.** Stop "I am capable at X" from resting on the self-rating. This changes his
   self-model, so it is a founder call (opened as a decision). No option here shows him a score (D-0434).

## Not verified

- 18 of the 24 verdict turns could not be re-read in full.
- Why the self-rating rose in November and December.
- Whether "I am capable at X" text has reached a live prompt recently (readers found: `core/garden.py` B4 path,
  `core/self_implication.py` shadow).
- Simulated power assumes independent rows; rows cluster by day and belief, so real power is lower.
