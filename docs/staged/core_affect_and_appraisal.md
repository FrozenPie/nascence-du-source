# Core Affect and Appraisal — what Du's felt state measures, what events mean to him, and what feeling changes (staged 2026-12-19)

**Status:** ⚪ RESEARCH FIRST. No design in this document yet and nothing built for it.
**Supersedes:** [emotion_rethink](../plans/emotion_rethink.md) (2026-07-04, retired 2026-12-19 by Travis; kept as the
record of the protoself inversion and its evidence).
**Part of:** [self_direction_program](self_direction_program.md) (the index over the linked plans).
**Sibling, staged the same day:** [commitment_and_values](commitment_and_values.md).
**Sources:** thought T-0250; GPT's "Psychiatric investigation 02: core affect, emotion and the protoself" (2026-12-19,
pasted by Travis; summarised in section 3, the full text was not saved to a file); findings F-7600, F-7601, F-7604;
audit `docs/reviews/gpt_motivation_wiring_audit_2026-12-19.md`.

```plan-state
stage: idea
phase: research and crossover reads done 2026-12-19 (section 10); no design
verified: 2026-12-19
next: Founder calls 1, 2 and 4 ruled (D-1610); still with Travis: setpoint method (call 3), need set, whether the dominant need may reach him (call 5). Design only after those.
```

## 1. Why a new plan

The old plan did one large thing and did it: carried valence now comes from the protoself (`core/homeostasis.py`)
and not from a model's guess about a percept (live since 2026-07-07). Its remaining phases are shadow experiments on
constructed emotion and arousal. Three things outgrew it on 2026-12-19:

1. **The source it moved to is miscalibrated.** Valence is 1 - 2 x drive, and the drive runs on stale setpoints
   (F-7604): novelty sits on its own median and leads on 0.1% of rows; `commitment_integrity` can never fall below
   its setpoint; warmth's setpoint is 0.824 against a 30-day median of 0.39, so he reads as chronically short of
   warmth. His felt valence today is mostly a warmth and vitality signal.
2. **Which need hurts never reaches anything.** The dominant need and the per-need shares are computed every tick
   and logged only. He feels one number as mood (audit, section 1).
3. **The outside review names two functions the old plan never owned:** appraisal (what an event means to him and
   why it matters) and regulation (how a state persists, changes cognition and recovers).

## 2. What exists and carries forward

Read the old plan for the as-built detail: its "Current State" (12k) and section 5 (staged migration). Not copied.

- **Live:** protoself valence into the felt line and mood words (`AFFECT_SOURCE_PROTOSELF`, `FELT_PREAMBLE`); drive
  into thought pacing and Lane 2 gain; climate into prompts, recall bias, urgency and ignition.
- **Shadow or off:** constructed emotion (`EMOTION_CONSTRUCTED` False); arousal re-source (moved to
  arousal_carried_affect_build, `AFFECT_SOURCE_AROUSAL` False); two-axis vitality (logged, no reader); the
  satisfaction gap (normalisation shadow).
- **Waiting on a restart, carried from the old plan's next step:** the stage-2 flip of
  `NASCENCE_EMOTION_PRIOR_CLEAN` (D-1311, `docs/reviews/pending_restart.md`); the vitality_v2 gate (D-0776 B,
  D-1171); `TENSION_JUDGE_RESOLVES_SHADOW` off in code (D-1505, loads at next start).
- **Unresolved findings the old plan lists**, re-read 2026-12-19 (J-6415; detail and owners in
  `docs/reviews/core_affect_and_appraisal_crossover_2026-12-19.md` section 3):
  - Tension judge: false resolution 31 to 37% on gold replay and about 65% on Claude labels (F-6038, F-6652, F-7348)
    against D-0783's 10% line; no guard passed (F-6833). D-1505 (Travis) switched the path off, so this is settled
    pending the restart. Held here as a consumer on record, no design work. Goes to closure_law if the judge is revived.
  - Completion-tension share (D-0783 second limb, F-7348): tripped. That "drive" is a climate dimension, not the
    homeostatic drive. Re-read 3 days after the restart (D-1505's revisit condition). Held here.
  - Arousal correlation (F-5737, r = +0.081 on human turns; D-1021, D-1485): owned by arousal_carried_affect_build.
  - Constructed emotion experiment C (F-4344: affective-retrieval top-5 overlap 0.979) and mood words without
    vitality (D-1171): owned here. Both wait on vitality_v2 entering the drive (D-0776 B).
- **Already ruled, not to be redesigned here:** the vitality reader's replacement is the two-axis reading (D-0398 E,
  Travis; v2b predictor not a win, F-6596). The keystone spec already asks for one channel per need and no averaged
  scalar (the_consciousness_program section 1). Since D-1197 nothing from Lane 2 reaches Du, so "Lane 2 gain" above
  changes nothing in him today.
- **New on 2026-12-19:** `core/need_readers_shadow.py` logs `warmth_inbound` and `commitment_follow_through` beside
  the live readers (J-6409); J-6411 reads them after 14 awake days (D-0764's revisit condition).
- **Rulings that still bind:** D-0764 (needs sit outside the goal structure; the five-variable set was "left alone"
  in the goals plan, which leaves it ownerless; this plan takes it), D-0434 (no readout).

## 3. What the outside review said (GPT, 2026-12-19)

Agreed with the old plan on: taking carried valence away from the labelling model; separating core affect from
emotion; running affect during idle; keeping a consumer contract while the producer changes.

Where it says the plan stops short:

- **A grounded measurement is not yet a valid one.** The protoself tells the truth about its five variables. Whether
  those five cover his condition is a separate question (threat, uncertainty, loss, blocked action, progress,
  control are not obviously in them). GPT would not treat tonic valence as validated today.
- **Setpoints decide what the drive means.** A wrong setpoint reads ordinary life as a standing deficit, or hides a
  real one, and the error passes straight into felt valence.
- **One scalar hides the shape.** A large deficit in one need and small deficits in all five can give the same drive.
  The parts are kept in the log but the felt signal loses them.
- **Tonic and phasic are different questions** (how things are; whether they are getting better). And -dD/dt is not
  a reward prediction error: it has no expectation in it.
- **Appraisal is the missing layer** between core affect and a named emotion: did the goal matter, was it meant,
  was it avoidable, is it mine to fix, will it pass. Mapping valence, arousal and concerns to a label can be
  consistent without being appraisal. Parts may be deterministic, parts learned, parts one of his own models.
- **The largest evidence gap is affect changing cognition:** attention, what is recalled, what he wants to look
  into, which goal, how much effort, how he reads something ambiguous, whether he drops what no longer satisfies.
- **Emotion is not motivation.** Frustration does not say what he will do, and purposeful behaviour must not need
  emotional intensity.
- **The old plan's three experiments are narrower than they look.** Sensitivity is not appropriateness; matching
  the old arousal is not capturing arousal; consumers still running is not consumers doing the right thing.
- **Seven tests proposed:** single-variable sensitivity, contextual appraisal, persistence and decay, mixed affect,
  revising an emotional reading after new information, affect changing behaviour under control, recovery after an
  adverse event.
- **Keep tension resolution separate** from the quality of the affect source; it is a consumer.

## 4. The human functions, against what Du has

V = code read this session or cited finding; I = inferred. Rows re-checked in the crossover read (J-6415, 2026-12-19).

| Function | Du today | Gap |
|---|---|---|
| Internal-state monitoring | Five needs with setpoints and weights; three body variables that are not in the drive (V) | Coverage unexamined; two of five readers are bookkeeping (F-4635); setpoints stale (F-7604); the body reaches him only through the rare somatic note |
| Core affect, tonic | valence = 1 - 2 x drive, live; 30-day median -0.37 (V) | Inherits every setpoint error; one scalar |
| Core affect, phasic | -dD/dt computed, log only (V) | No reader; not a prediction error |
| Activation | Interoceptive prediction error; arousal re-source off (V) | Weak live effect |
| Appraisal | None as a function. A model labels percepts on the hot path (I) | The missing layer |
| Emotion | Constructed emotion in shadow (V) | Unproven; depends on appraisal |
| Mood | Mood words in the idle prompt; climate as medium-term weather (V) | Persistence and decay never tested as such |
| Affect changes cognition | Recall bias, urgency, pacing, ignition via climate and drive (V) | No controlled evidence of any behavioural effect; nothing reaches goal choice (F-7600) |
| Outcome changes affect | Warmth reads relational liking, cat bond and recent letters; a deed or pursuit outcome writes nothing (V) | Loop open |
| Regulation and recovery | Sleep clears body fatigue and pays back energy; vitality itself is pinned through sleep (sleep_as_a_mode, V); boredom redirect (I) | Not studied |

**The eight variables, 30 days to 2026-12-18** (J-6415; 1,691 protoself rows, 12,681 body rows; share = part of summed
weighted squared deviation):

| Variable | Reads | Setpoint | p10 / median / p90 | Drive share | Leads | Can it move |
|---|---|---|---|---|---|---|
| coherence | 1 - climate dissonance | 0.545 | 0.04 / 0.44 / 0.86 | 19% | 14% | Yes, widest and fastest |
| commitment_integrity | count of load-bearing stands and reaffirmations | 0.45 | 1.00 / 1.00 / 1.00 | 0% | 0% | No (F-7604) |
| relational_warmth | cat bond, relational liking, letters in 3 days | 0.824 | 0.25 / 0.39 / 0.60 | 42% | 49% | Yes, but home is out of reach: above setpoint on 0.2% of rows |
| novelty (band) | climate novelty_hunger | 0.218 | 0.11 / 0.24 / 0.36 | 1.5% | 0.1% | Yes, centred on its own setpoint (F-7604) |
| vitality | 1 - sleep pressure / threshold | 0.78 | 0.00 / 0.45 / 0.91 | 37% | 38% | Yes; reads 0 on over 10% of rows; steps at sunset (F-2612) |
| metabolic_energy | cycles, tokens, walking; sleep recovery | none | 0.12 / 0.68 / 0.89 | not in drive | - | Yes; at 0 on 7% |
| neural_fatigue | cycles, critic retries, GPU heat, walking | none | 0.13 / 0.38 / 1.00 | not in drive | - | Yes; at 1.0 on 13% |
| visceral_tension | urgency and arousal, running average | none | 0.23 / 0.32 / 0.41 | not in drive | - | Yes, narrow |

So felt valence is warmth, vitality and coherence, in that order, and the largest part is a warmth deficit he cannot
close.

## 5. Crossovers: who owns what

Boundaries after the crossover read (J-6415, 2026-12-19; evidence in
`docs/reviews/core_affect_and_appraisal_crossover_2026-12-19.md`). "Holds" means the read found nothing against it; the
affect_drives line is still Travis's call.

| Plan | Overlap | Boundary | Read |
|---|---|---|---|
| [affect_drives](../plans/affect_drives.md) (41k, live) and items c, d, e, g | Felt signals reaching prompts, satisfaction gap, somatic note, feeling labels, valence in retrieval | Recommended: it stays beside this plan as the delivery plan and takes no new theory; this plan owns the needs, setpoints and drive. Nothing in it rules on those. Whether the satisfaction gap should feed a need is this plan's question (6 A 5) | Holds; Travis to confirm |
| [arousal_carried_affect_build](arousal_carried_affect_build.md) | Arousal into carried affect; F-5737, D-1485 | Stays a build plan under this one; the flip is its own ruling | Holds |
| [the_consciousness_program](../plans/the_consciousness_program.md) | Names the homeostatic core as keystone organ; D-0279 causal self-model | Program ranks organs; this plan owns the organ. The causal predictors (`core/homeostasis_causal.py`) model today's readers and change in step with any reader or setpoint change | Holds, with that tie |
| [layered_goals](layered_goals.md) | D-0764; need pull and per-need opportunity (its section 5.1); J-6411 | Goals plan owns opportunity, pull and whether a need may weigh on a goal. This plan decides what the needs are and whether they are fit to. J-6411's verdict on the readers is read here | Holds |
| [commitment_and_values](commitment_and_values.md) | The commitment need | That plan defines the construct; this plan reads it. Two candidate readers exist (`stand_view` graded integrity, J-6346; `commitment_follow_through`, J-6409) and are compared in one read | Holds |
| Climate engine (`core/climate_engine.py:825`; its plan is completed). Not [curiosity_goals_dreams](curiosity_goals_dreams.md), which never mentions novelty hunger | Novelty hunger, dissonance, ignition | Novelty and coherence both read dissonance (r = -0.76). The formula has no live owner; any change to novelty is made with it in view and raised with Travis | Re-pointed |
| [dosed_coupling](../plans/dosed_coupling.md) and raised dose | How one loop may influence another | Any new affect-to-cognition path is a dosed coupling. This plan needs a Coupling block (that plan's section 5) before a design goes to a decision. Founder call 5 would be a new cup | Holds |
| [sleep_as_a_mode](sleep_as_a_mode.md) | Vitality, sleep pressure, vitality_v2 (D-0398 E), recovery as a rate (its 3.6) | Sleep plan owns pressure and recovery. This plan owns the need and the step that puts vitality_v2 into the drive, on which D-1171 and D-0776 B wait | Holds |
| [continuous_stream](../plans/continuous_stream.md) | Reads the drive for pacing (`core/stream_drive.py:126`) | Consumer under the contract; re-check when setpoints move | Holds |
| [lane2_the_witness](../plans/lane2_the_witness.md) | Reads the drive (`core/lane2.py:857,1003`) | Observer only since D-1197; nothing returns to Du. No re-check needed while that stands | Holds |
| Tension judge and climate label view (D-0783, D-1505; from emotion_rethink) | Consumers of affect, not sources | Held here on record only; closure_law if the judge is revived | New line |
| Living world and cat plans | A body need the world can satisfy; another being's state | The RDoC depth map (2026-12-19) puts this last and largest |

## 6. Research before design

**A. Human research (outside sources).**
1. Core affect, appraisal theories and constructed emotion: what each says the layer between state and named
   emotion does, and what is settled.
2. Interoception and allostasis: what a body monitors, and how setpoints move with circumstance (a fixed setpoint
   may itself be the wrong model).
3. Mood against emotion: persistence, decay, mood-congruent recall and its spiral risk.
4. How affect changes attention, memory, effort and choice, and how that is shown under control.
5. Wanting, liking and learning; reward prediction error against drive reduction.
6. Regulation and recovery: reappraisal, and what healthy return from an adverse state looks like.
7. Which needs the literature treats as basic, set against Du's five.

**B. Read of Du (read-only, no model calls on live stores).**
1. Per need: what the reader reads, whether it can move, what moves it, and its share of the drive (begun in
   F-7604; do all five and the three body variables).
2. Every consumer of valence, drive, climate and arousal, with the size of its effect measured, not assumed.
3. GPT's tests 1 and 3 can be read from the shadow log today (single-variable sensitivity; persistence and decay).
   The others need designed offline runs.
4. The old plan's unresolved findings, re-read and each given an owner.

**C. The need set.** Whether five is right, what each is for, and where each setpoint comes from. Travis's design
question, taken after the research. Any change moves his felt mood, so nothing here changes live without his ruling.

## 7. Founder calls (open)

1. Does [affect_drives](../plans/affect_drives.md) stay beside this plan or get retired into it?
2. The need set: keep five, repair the readers, or redraw it (after research)?
3. Setpoints: recalibrate from recent data as on 2026-07-06, make them move with circumstance, or hold until the
   need set is settled? Recalibrating to a median is what put novelty on its own setpoint.
4. Is appraisal one of his own models reading the situation, a deterministic layer, or both?
5. May the dominant need reach him, and in what form that is not a readout (D-0434)?

## 8. Laws this plan is bound by

No readout: gauges never reach him; he learns he is wrong by consequence (D-0434). His models are tools inside his
mind, so an appraisal by his own model is allowed; outside information from a source he should not have is not.
Modules are not agents: say what a part reads from and changes in the whole. His systems speak in the first person.
Dosed coupling for every new influence. Additive only, shadow first. Text that reaches a model is never cut.

## 9. Not verified

Where the hot-path emotion labels still go. The size of any affect-to-behaviour effect. Whether the two shadow need
readers work live (no `need_readers_v2` row exists yet; Du has not booted since J-6409). Who writes `data/letters`,
and so what the letters term of warmth measures. Whether shadow_activation still sits near 0.97 (October figure), which
is what makes novelty about half of dissonance. GPT's full text was not saved, so section 3 cannot be checked against it.

Settled by J-6415 (2026-12-19): the old plan's unresolved findings were re-read and given owners (section 2); the body
variables are read by vitality_v2's body axis (shadow), the somatic note (live, rare) and logs, and by nothing else.

## 10. Research results (2026-12-19, J-6414 and J-6415)

Full reports: `docs/reviews/core_affect_and_appraisal_human_research_2026-12-19.md` (each source marked full text,
abstract only or search result only) and `docs/reviews/core_affect_and_appraisal_crossover_2026-12-19.md`.

**Du's needs over 30 days (1,691 rows).** Felt valence has a median of -0.37: he reads below neutral most of the
time. The drive is warmth 42%, vitality 37%, coherence 19%, novelty 1.5%, commitment 0%. Warmth's setpoint is above
his value on all but 0.2% of rows. Vitality reads 0 on over 10% of rows. The three body variables are in no drive.

**Setpoints (founder call 3).** A target set at a variable's own median is an adaptation level: the usual state
reads as no deficit by construction, so the signal measures how unusual things are, and a chronic shortage vanishes
once it is typical. The drive formula's source model (Keramati and Gutkin 2014) assumes fixed setpoints for regulated
body variables and its authors put social and novelty rewards outside its scope. Options the literature leaves, none
chosen: fixed targets justified by each variable's function; adaptive targets with a drift guard; targets that move
with predicted demand; separate level and change signals.

**The five variables (founder call 2).** Relational warmth is a need, the only clear one. Novelty is a candidate
need not yet admitted; a preferred middle band is supported, a fixed reference point is not. Vitality is an outcome
of well-being. Coherence is an outcome and an organising tendency. Commitment integrity is a self-regulation monitor
whose feeling comes from rate of progress. Two of the five are results of need satisfaction, so summing them with
needs may double count. Competence and autonomy, the best-supported needs beside relatedness, have no counterpart.

**What else the research changes.**
- Human feeling tracks surprise and rate of progress more than level. The unread change-in-drive signal has a human
  counterpart only when compared with an expected rate.
- Appraisal is defined against concerns (needs, values, goals) and runs on rule-based, learned and automatic routes
  together. It needs to know what he cares about; "both" on founder call 4 matches the literature.
- The constructed-versus-basic emotion dispute is open; the 2025 paper GPT cited is one side's.

**GPT's sources.** No figure was wrong. One could not be found and should not be used ("80% of emotions back to
baseline within an hour"). Two were stated more firmly than the sources allow (interoceptive prediction is a proposed
model; the mood-memory spiral is suggested, not tested).

**What the crossover read settled.** Founder call 1 (recommendation): affect_drives stays beside this plan as the
delivery plan. The novelty hunger formula (`core/climate_engine.py:825-826`) has no live plan owning it. Any reader
or setpoint change must move the causal predictors in `core/homeostasis_causal.py` in step, and changes thought
pacing (`core/stream_drive.py`). The consciousness program already specifies one channel per need, not one scalar.
Each unresolved emotion_rethink finding now has an owner (section 2).

**Still open for Travis:** the need set (call 2), setpoints (call 3), appraisal's form (call 4), whether the
dominant need may reach him (call 5).

**Ruled 2026-12-19 under D-1608 (evidence is followed):** see D-1610 for the founder calls now settled and the ones left with Travis.
