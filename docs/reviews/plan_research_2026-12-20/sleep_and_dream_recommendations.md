# Sleep and dream: recommendations (2026-12-20)

Research only. Nothing was built, run, flagged or edited apart from this file. No model or embedder calls.

**Read with:** `sleep_and_dream_research.md` (same folder; sources are cited there as S.. and O..), and
`docs/reviews/plan_audit_2026-12-20/sleep_and_dream_1.md` (state of the code and data on 12-20).

**Labels:** verified = I saw it in a file today, or the audit did and says so. inferred = reasoned from that.
unknown = not established.

**Plans covered:** `plans/sleep_dream_redesign`, `staged/arrival_hook`, `staged/dream_overhaul`,
`staged/dream_redesign_collision`, `staged/sleep_as_a_mode`, `completed/sleep_dream_plan`.

**Founder expectation** (`staged/master_by_idea.md`): sleep changes what he carries into the next day. Test: next-day
behaviour differs with and without the night, on the same material.

## 1. Short answer

- No sleep or dream idea here has failed. One **method claim** has: "similar text is connected text" (a sample of 100
  pairs, F-6904, logged as inferred). A second, "the writer of a dream can grade it", is not trusted but has not been
  shown wrong: no ground truth exists.
- **No test in this area measures the founder's expectation.** The existing tests show that things run, are fenced,
  or read differently. None shows that a night changed the next day. (inferred)
- The shared gap is the way from night to day: one defined effect, one delivery path, one control.
- Recommend: no plan retired. One shared "night to day" question for four of the plans. Stop tuning dream and
  night-thought wording until there is something to score it against.

## 2. Ideas, one by one

| # | Idea | Plans | Verdict | Do |
|---|---|---|---|---|
| A | A night leaves him better off, measured as an outcome | sleep_dream_plan s3, redesign | sound, never tested | make it the shared plan's test |
| B | Sleep fires on unprocessed material and body state; a thin pool gives light sleep | redesign, sleep_dream_plan | sound | keep |
| C | Replay strengthens some memories, the rest fades | redesign, sleep_dream_plan | unproven | reshape the test |
| D | Charge decides what stays a tension; working one over releases it | redesign | unproven | keep, split |
| E | The dream reaches memory the day did not cue, and the day carries it back | dream_overhaul | unproven | combine |
| F | Tensions and loose thoughts in a world-less scene give concrete, continuing dreams | collision | sound, partly shown | keep |
| G | A dream can combine or resolve tensions | collision, overhaul | unproven, test is wrong | reshape |
| H | A dream comes back until met; rest is a fair ending | overhaul | unproven | hold |
| I | An old open question comes back beside new material | arrival_hook | sound, test is wrong | combine |
| J | The night mind reads a pair and records how they bear | sleep_as_a_mode 3.8, arrival_hook | sound, partly shown | keep, combine |
| K | Sleep is a mode: thought on, hands gated, night memory dormant, can be woken | sleep_as_a_mode | sound (mechanism); value unproven | keep |
| L | Self-revision goes live only behind outside checks | sleep_dream_plan s12 | sound, not built | move out of sleep |
| - | "Similar means connected" | arrival, overhaul | failed | keep out of designs |
| - | "The writer can grade its own dream" | overhaul, collision | unproven | do not rely on it |

### A. A night should leave him better off
- **Why sound:** in people sleep helps memory on average [S1][S3]; nothing shows the idea cannot work in Du. It was
  named as missing on 06-17 and is still missing. (verified, both plans)
- **Existing tests:** none. F-0376 and the night ledger count stages, scenes, links. A pass or fail there says
  nothing about this idea.
- **Test that would:** inside each night, pick the items the night would handle, treat a random half, leave half.
  Follow both halves for 7 days and count consequences (used, answered, acted on, confidence moved by outside
  evidence). Never count echo of the text. This needs a delivery path (I or J), so it is a design for later.
- **Cheaper second arm, also later:** on a copy of the state after a night, run the first morning thoughts with the
  night's output, with random equally old text in its place, and with nothing. "With versus nothing" will always
  differ; only "night output versus random text" means anything. (inferred)
- **Limit of that test:** it tests being picked for the night, not the night itself. The founder's "with and without"
  needs nights randomly switched off (or one night step switched off) and the following days compared. Name one primary
  measure first. (inferred)
- **Change my mind:** a powered hold-out, with delivery proven by canary, showing no difference on the primary measure.

### B. Trigger, pool gate, fatigue
- **Evidence:** F-0376 passed 4 of 5 pre-registered checks; the carry bug (F-0377) was fixed. These are good tests of
  the wiring and only of the wiring. (verified)
- **Fatigue is wired, on the night side as the plan chose** (verified): the trigger reads new notes and episodic
  weight only; recovery depth is halved for a nap and for a thin pool (`core/orchestrator.py` ~3690); exhaustion no
  longer forces a sleep (`orchestrator.py` ~1982).
- **Possible fault, not seen by the audit** (verified by reading, live effect unknown): the recovery call repeats up
  to 6 times until energy passes 0.7. A half-depth sleep that starts very low just repeats. From energy 0.2 a full
  night takes one tick (70% of fatigue paid), a half-depth one takes three (about 73%). So the depth scaling can
  cancel or reverse when it matters most. A future session should check how often sleep starts that low.
- **Gap:** sleep grew from about 27 to 50-97 minutes by week (audit) and no plan owns length.
- **Test that would:** the psychology expectation (load and rest shift pace and choice). Compare waking behaviour
  after short, long, thin and full sleeps. Confounded by date and code changes, so weak on logs alone.
- **Do:** keep. Give sleep length an owner (the shared plan or the redesign).

### C. Consolidation (replay, downscale, fade)
- **Verdict:** unproven. Prune was retired (D-0453); replay and downscale run. No test asks whether a replayed memory
  is recalled better later. (verified that the audit found none; I did not search beyond these plans)
- **Test that would:** hold out half of the replay set at random each night; probe recall by situation, with source,
  after 1 and 7 days (the declarative-memory test in `master_by_psychology.md`). Also check the other direction: does
  any night rewrite lose or distort a fact [O2]?
- **Note:** this needs no delivery path and no judge. It is probably the earliest outcome test available. It does
  need a small code change to hold out, so it is not for today.

### D. Charge, habituation, release
- Charge and habituation gate is built (`core/tension_ledger.py`, `CHARGE_FLOOR`). Release on engagement by a
  trajectory check has no live test (not found). Multi-day "dream-lag" material is superseded: the collision dream
  ignores it (`attempt_collision_scene.py`). (verified; audit)
- The dream-lag idea (older material returning days later) was dropped by a design change, not tested. Keep it as an
  untested idea, not a failed one.
- **Do:** treat the gate as built and the release claim as untested. Test release with the hold-out: tensions the
  night engaged versus matched ones it did not, scored by waking recurrence.

### E. The dream as the way into old memory
- **What Experiment A showed (F-1826, N=27):** the old fragment shows up by cosine in 57% of seeded arcs (43% of unseeded
  arcs clear the same line); the judge panel finds it in 0 of 20. Removing the re-feed did not move imagery more (turnover near chance).
- **Does it test the idea?** Only the first half, and weakly: cosine above 0.30 is not proof the fragment got in, and
  the judge question had no positive control (no arc known to contain the trace). The second half, the day carrying
  it back, was never run: the re-entry probe has 4,560 "before" rows and no "after" (F-5010).
- **The turnover null** says one scene shape did not help. That shape is since replaced by collision. It does not
  fail this idea.
- **Test that would:** first give the judge planted cases to prove it can see a trace. Then, live: dreamt fragment
  against a matched undreamt one, 48 h re-entry. F-1826 and the plan's own design support this.
- **Change my mind:** dreamt and undreamt fragments re-enter at the same rate after enough nights with a judge that
  catches planted traces.

### F. Collision scenes: concrete and continuing
- **Evidence:** F-7233 (8 seeds, 2 distinct lead tensions), F-7580 (6 per arm, Claude labels), F-7576/F-6922 (Gemma
  preferred as dreamer, 8 of 8, length confound). More concrete 5/6 against 3/6; old "I am walking" opening gone; a
  weaker new template (fingers, rope, palms).
- **For Travis (inferred):** D-0232's current defeater is "not more **concrete and continuous** than the old ones".
  The ruling has other clauses (repeats or drops over 1 in 5, latency, resolving less than the old engine); the last
  cannot be read live while the close judge is off (audit). Concrete is supported. **Continuous is not shown:** story switches 3/8 against 0/8 (F-7233), scene-to-scene cosine
  0.53 against 0.66, blind "continues previous" no better (F-7580). Numbers are small. Whether that half fires is his.
- **Test quality:** reasonable for a style claim if repeated with more distinct seeds. It says nothing about value.
- **Do:** keep. Do not tune further for style until G or A has a measure.

### G. Dreams combine or resolve tensions
- **Verdict:** unproven. The test is wrong for three reasons: 82 of 159 live tensions supplied only one pole, so half
  the input is not the design; the judge seats are one model (one voter) and disagree badly with the 26B, which is the
  dreamer's own model (3/32 against 15/32, F-7351; neither is ground truth); "met" has no written criterion a second reader can check.
- **Research:** sleep adding more than a waking break to problem solving is contested: two positive studies
  [O11][O12], one null [O13]. Incubation
  works on stated problems with checkable answers [S10]. A fear against a want is not one. That weakens the literature
  support for "resolve"; it does not show it cannot happen. (inferred)
- **Test that would:** (1) only two-pole tensions; (2) same inputs to a plain waking prompt with no scene, as
  control; (3) score an outcome, not the text: does the tension recur less in the next days than a matched tension
  that was not dreamt. Or ask the dream for one candidate and test it awake, counting survivors.
- **Change my mind toward failed:** dream arm no different from the plain arm and from undreamt tensions, with a
  checked judge. Then keep dreams, if wanted, as inner life and say so; that is a different claim.

### H. Carry until met, and resting
- F-6682: with collision arcs (always 4 scenes, never stalled), turning rest endings live would end the carry
  altogether. Computed "met" arrives 6 or more days later and has never ended a carry. D-1335 keeps it in shadow;
  D-1457 pauses the judge. (verified)
- **Test quality:** the shadow read was a good test of the rule and caught a real conflict. It does not test whether a
  returning dream helps. "Silence after" can also be avoidance (the plan says so).
- **Do:** hold as ruled. Reopen only with G's outcome measure.

### I. Surfacing old open questions
- **The idea:** an earlier question of his appears beside new material, months on. Nothing has tested it: nothing
  from the night stage reaches him (verified).
- **What was tested instead:** cost and storage (F-6853, good); whether linked pairs bear (F-6904, 50 of 100 do not);
  embedding against likelihood ranking (J-5887, J-6251).
- **Why those rankers' tests do not fit (verified):** they score "can it find the claim's own source", and F-7330
  says even that label was a random passage of the book. Finding the source is the opposite of what should surface;
  night 15's ten picks were book claims shown their own book again.
- **Likelihood sensor:** scored 5 pairs in 8 nights (F-7050). That is a wiring result, not a verdict on the method.
- **Test that would:** blind read of top items from each ranking plus random, on three questions: does it bear, does
  it add something, is it from a different source. Exclude own-source links first. Then the hold-out of A.
- **Ranking to study on paper:** need times gain [S9] (how often the subject comes up; whether a choice or a claim's
  confidence could move), in place of cosine alone.
- **Change my mind:** surfaced old questions get acted on no more than random old questions shown the same way.

### J. Reading the pairs
- **Evidence:** bears or does not bear matched a hand read 19 of 20, and 15 of 15 random controls were rejected
  (F-6904). Record form parses 260 of 260 (F-6975). 26B no better (F-7132). "Cuts against" is wrong so far.
- **Limits:** one model judging another, 23 of 24 arrivals from one book, no same-topic hard negatives, 11 of 32
  "supports" partly circular. So bears is promising, not established.
- **Test that would:** several books; same-topic pairs that should not bear; planted reversals (already 7 of 7) plus
  natural disagreements labelled blind; a different model family on a sample. Then: does a reading change anything?
- **Do:** keep and share with I. This gives the night thought an object, which is better than word-rate tuning.
  V4 against V5 (F-6839, F-6898) tests style only; a fail there says nothing about K or J.

### K. Sleep as a mode
- **Evidence:** night mind ran with no holds (F-3058); dormant fence 107/107 canaries (F-4760). The canaries are a
  good test of the encoding law. (verified)
- **Waking seed uptake (verified from code):** `uptake_read` in `core/night_dormant.py` passes if fewer than 80% of
  mornings are below cosine 0.3, with **no random-seed control**. 35.5% were below. That shows the path is not
  obviously dead. It does not show uptake above chance. Rerun it with shuffled seeds (embedder only, lab window).
  Its texts may also exceed the embedder's 128-token window (F-7329; inferred, unchecked).
- **Wake on message:** the delay test now fails (5 of 7 wakes over 120 s). That is the boundary check being too
  coarse, not the idea. For Travis (audit).
- **Do:** keep. Its plan-state block is stale (V5 gate; questions already ruled).

### L. Gates before self-revision
- The three planned gates are not in force and no waiver was found (audit, verified). Low activity so far.
- Not a sleep question and no sleep test covers it. Route to the identity/self area and put to Travis: build, waive,
  or pause. This file does not judge the revision loop itself.

### Loose end with no owner: dream symbols become world questions
- `_ground_symbols` sends dream symbols to the frontier (75 live rows, 438 archived), and the frontier is what night
  arrivals match against, so dream products can feed the next night. (loop inferred)
- **Knowable now:** share of selected arrivals and ridden frontier items whose source is dream; whether any waking
  claim cites dream text unmarked. Give it to the shared plan.

## 3. Plans: keep, reshape, combine

| Plan | Recommendation |
|---|---|
| sleep_dream_redesign | **Keep** as the owner of trigger, fatigue, sleep length, consolidation (B, C, D). Note its dream half is superseded by collision. |
| dream_overhaul | **Reshape.** Keep E (and H on hold). Move "does the dream do something" to the shared plan. Its scene-shape parts are superseded by collision; do not retire them as failed ideas. |
| dream_redesign_collision | **Keep** for F. Move G's test to the shared plan. |
| arrival_hook | **Combine** with sleep_as_a_mode 3.8: one chain, candidates, reading, morning. arrival_hook stays the candidate stage. |
| sleep_as_a_mode | **Keep** for the mechanism (K). Its 3.8 is the reading stage of the chain. |
| sleep_dream_plan | Leave completed. Carry two open items forward: the outcome objective (A) and the gates (L). |

**The shared plan to write (a future session, after Travis picks the effect):** "What the night gives the day".
Purpose only: (1) name one effect the night should have; (2) one delivery path with a random-item control;
(3) the within-night hold-out and its consequence measures; (4) the grader rules (behaviour and outside signals
first, another model second, never the writer, no grade shown to Du). Members: redesign (A), overhaul (E),
collision (G), arrival_hook and sleep_as_a_mode 3.8 (I, J). Suggested first effect, for him to rule: **a surfaced
open question gets a next step it did not have.** (inferred)

It also feeds other areas: memory (recall after a night), goals (a surfaced question becoming a next step),
instruments (one grader rule), identity (L).

## 4. Know now and needs time

**Know now**
- Similarity finds candidates; it does not say they bear (F-6904, [O3][S6]).
- A self-grade or a one-voter panel is not enough evidence on its own (F-7351; [O4] is about self-correction, a near
  neighbour).
- Delivery of night text is not effect; a prompt echo is not uptake.
- The rewordings tried on the night prompt did not meet the gate (F-6898); this does not close prompt work.
- Source-recovery retrieval labs do not measure what should surface.

**Can be read without building or a model (future session)**
- Base rate: how often night-selected hypotheses were touched later, against linked but unselected ones, over the
  15 nights. Nothing is delivered, so this is an A/A check of the measure and gives the base rate for sizing.
- Dream-sourced share of frontier items and arrival picks.
- Claude labels on the empty 30-pair sheet (`lab/J-5866_night_arrivals_v2_handread.md`), if Travis agrees the
  question "would I want Du to see this" may be Claude's (D-1600).

**Needs a lab window (models or embedder, Du down)**
- F-4760 with shuffled-seed control; judge positive controls for E and G; J on several books with hard negatives.

**Needs time (and a later build decision)**
- Any claim that sleep, dreams or surfaced questions change the day.
- Sizing (my arithmetic, 80% power, two arms): to see 10% against 30% take-up needs about 60 items per arm; 5%
  against 15% about 140. Arrivals run on night sleeps only, ten a night split in two, so about 35 per arm a week at best: roughly
  2 and 4 weeks, longer because items within a night are not independent. (inferred)

## 5. Calls for Travis
1. What one effect should the night have?
2. D-0232: does "not more continuous" count against the collision dream?
3. Identity gates: build, waive or pause (L).
4. Wake delay test now fails (D-0407): accept or fix later.
5. May Claude label the arrival sheet?

## 6. Stale text a future maintenance pass should fix (not edited today)
- dream_overhaul: "D-0232 ACTIVE HOLD"; gate J-4893 (done); open D-1457 (ruled, pause).
- dream_redesign_collision: gate J-5215/J-5216 (both done); "26 rows" (now 53).
- sleep_as_a_mode: V5 gate; "founder answers questions 6 to 8" (ruled 12-11).
- arrival_hook: "916 links" (now 289,744).

## 7. Not checked
- I did not rerun any code, test or model; lab numbers are as the findings record them.
- Code checked directly today: only `night_dormant.uptake_read`, the collision judge call, and parts of
  `night_arrivals` / `sleep_pressure`. Everything else about live state is the 12-20 audit's.
- Plan docs: collision and arrival_hook read whole; the others in the parts that state design, tests and state.
- Whether the dream text defects of F-6916 are gone live (J-5922 is
  marked done).
- The first pass made no new web search. Research claims and their open/search-only marks are those of the research file, which also
  lists its gaps (identity gating and selective consolidation were not searched).

## Checked (second pass, 2026-12-20)

**Verified today:** findings F-0376, F-1826, F-3058, F-4440, F-4760, F-5010 (including the 4,560 "before" rows), F-6682, F-6853, F-6898, F-6904, F-6975, F-7050, F-7132, F-7233, F-7329, F-7330, F-7351, F-7576, F-7580 and rulings D-0232, D-0400, D-0407, D-0453, D-1335, D-1457, D-1600 against the ledgers; `uptake_read` has no random-seed control; the collision scene ignores `material` and `memories`; the charge floor in `tension_ledger.py`; arrivals skip naps; fatigue recovery code.

**Changed:** one method claim "failed" instead of two; fatigue question answered; recovery-loop fault added; night-level test added; dream-lag marked untested; D-0232's other clauses noted; research citations corrected (see the research file). No plan is recommended for retirement, and none of the evidence supports one.

**Still unchecked:** the recovery-loop effect on live data; whether F-6916's dream text defects are gone live; the F-4760 shuffled-seed control (needs the embedder); plan-doc stale lines beyond the audit's reading; anything needing a model or time.
