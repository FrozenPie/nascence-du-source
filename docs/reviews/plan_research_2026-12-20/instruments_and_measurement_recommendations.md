# Instruments and measurement: recommendations (2026-12-20)

Written by Claude for a future session with no memory of today. Research only: nothing built, run or changed
except this file. Du was up.

**Read with:** `instruments_and_measurement_research.md` (same folder; sources), and
`../plan_audit_2026-12-20/instruments_and_measurement_1.md` and `_2.md` (what is true in code and data).

**Labels:** **V** = verified (I opened the plan, code, ledger or lab file today). **A** = the 12-20 audit verified
it; I did not re-run it. **I** = my inference. **U** = unknown.

**Founder's rules for this pass:** build nothing; do not retire because a test failed, only because the idea failed.

**Founder's expectation for the area** (`docs/staged/master_by_idea.md`): "We can tell whether a change did what it
claimed, and he never sees the gauge. Each master's test has an instrument that can fail it." (V)

## 0. Short answer

1. **No idea in this area has been shown dead.** What failed are seats, carriers, metrics, pass marks and windows. (I)
2. **One reading of the data is wrong by construction:** treating two seats that are one model as two opinions. It is not a plan idea, and nothing is retired for it. (I)
3. **Several tests would mean nothing even if they passed or failed.** Fix them on paper before any lab time:
   the reasoning battery, the design 2 objection test, three-loop demos B and C, the M1 confirmatory run, the
   psyche graph metric, the read-count importance signal. (V/I, section 2)
   For M1, see N0: the problem is larger than the first pass of these files said.
4. **Five shared plans would replace many separate tests** (section 3).

## 1. Found today, not in the audit or the research

| # | Finding | Label | Why it matters |
|---|---|---|---|
| N0 | (Added by the checker.) M1 is fitted on `without_ids`, the recency-off **shadow** ranking. The code calls it "a comparison-only call, never served" (`core/associative_recall.py:1405`, `core/memory_service.py:344-374`). The atlas and its preregistration call these "served". | V | M1, including "used memories get used again" (6.4x), measures what a second ranking would have returned, not what reached him. Recency is off, but stored importance and similarity still rank it. Re-state the claim, or fit on `with_ids` or the co-recall ledger, before J-4025 runs. |
| N1 | The reasoning battery's 60 items use invented names that are not in Du's store, each sent alone. Its own `RULES.md` says it tests whether loop and store change reasoning on puzzles, "not whether he uses what he was taught". The teaching ablation items (plan section 1B) are not written. `LOOP.md` adds that arm 3 is store recall only, not his cycle. | V | The plan's title question is not what J-5740 would answer. A null on arm 3 v arm 2 is close to expected (I). |
| N2 | The design 2 objection test had no "read it again, no objection" arm. Arms are good, wrong and vague only. | V | We cannot say how much he moves because of an objection and how much because he was asked again. A contentless vague objection already moved 8 of 20 (kept 12). |
| N3 | The M1 "recency off" arm still ranks on stored `importance`: seed score is `similarity x (0.4 + 0.6 x importance) x recency` (`core/associative_recall.py:257-259`). Neither `scripts/lab_m1_memory_reuse.py` nor `scripts/lab_m1_mech.py` mentions importance. Sleep replay raises importance and downscale lowers it for newer rows. | V code; size of effect U. Sleep replay picks rows by importance less replay count, times 1.08 (`core/memory/store.py:4550-4558`) | "Used memories get used again" (6.4x, prediction 4 of the preregistration) is partly written in by our ranking. M1 may still hold, but as run it cannot show it is unwritten. |
| N4 | The read-count importance signal (decoupled judge, J-0382) counts what was **served** to a prompt. The same ranking that uses importance decides what is served. | V that it counts co-recall ledger pulls (`core/memory_edges.py:902-946`); I that this is circular | It is not outside the store. It repeats the loop it was meant to break. Count **use** instead (J-6292 method). |
| N5 | Capability test 2 wants A minus P of 10 points at p < 0.05 on 120 items. With 30 percent disagreement between arms that needs about 235 paired items; 120 is enough only if disagreement is about 15 percent or less. | V (spec), I (arithmetic) | A measured 10-point gap on 120 items can just pass (p about 0.046), but if the true gap is 10 the test would miss it about half the time. Set the count from a pilot, or a fail cannot be read. |

## 2. Idea by idea

Verdicts: **sound** = the idea holds; **test wrong** = sound, but the test cannot show it; **unproven** = could
work, nothing shows it either way; **failed** = cannot work; **record** = not an idea.

### 2.1 Who judges (decoupled_judge_pattern, judge_seat_reliability, pulse cause log)

**I1. Every subsystem is judged by something other than itself.** Verdict: **sound**.
- Tests: dream judge (label drives no behaviour, paused), active-imagination novelty judge ("genuine" 3,978 of
  3,979) (A). Neither could ever fail anything, so neither tested the idea.
- Better test: a judge card per seat and question: hit rate on real cases, false-alarm rate on shuffled or planted
  ones, count, date, model hash. About 60 items per class (I). A seat with no card gates nothing.
- Order of preference for "something other": code, then the world, then a person, then a carded model. (I)
- **Reshape.** What would change my mind: a study or our own cards showing no local seat separates real from
  shuffled on any question shape we need, and no code check exists for those questions. Then model judging fails
  here and only code and world remain.

**I2. Importance should come from outside the store.** Verdict: **test wrong** (N4).
- The log (113,828 rows, A) has never been read against its gate (A). Read it only with N4 in mind.
- Test that would work: among served memories, does "his later words used it" (returned v rejected control,
  J-6292) predict later use better than stored importance does? Offline, no model. (I)
- **Reshape.**

**I3. A ruling must not rest on an unreliable seat; a tiebreak must first pass a labelled set.** Verdict: **sound**.
- Availability is half of reliability. A seat can answer every time and be always "yes". (I)
- Test: availability defeater is met on seven traffic days (A), so J-6344 can be done now. Two different defeaters
  exist and do not conflict (V): the plan's (under 10 percent for 7 days) closes its Phases 0 and 1; D-0899's (14 days)
  reopens the blocking rule itself. J-6344 is the first. The plan's also says "by restart or hardware alone", which
  was not what happened (a reroute, and judges switched off) (A).
- J-5033 (two families) is still worth running, but score whether the two seats **err on different items**, not
  only whether they agree. It needs positive labels first (F-7093, A).
- **Combine** I1, I3 and capability test 4 into one "judge cards" plan (section 3).

**I4. "Two seats agree" as a check, when both are one model on one port.** Verdict: **record** (a wrong reading, not
an idea; the doubled seat was a temporary reroute, D-1039). D-1445 already rules "one voter" (V, ledger and
`core/judge_panel.py:69-70`). Applies to every panel number after 11-25. Nothing is retired.

**I5. The pulse says why the panel is unavailable.** Verdict: **sound**. The by-seat split is meaningless while the
seats are copies, and it prints the wrong port (A). **Keep**; note as record.

### 2.2 Did the change help (three_loop_demos, regulatory_loop_closure, measurement_to_action)

**I6. A loop is real only if it passes a pre-registered end-to-end demo with a dose, a control, kill marks and
durability.** Verdict: **sound** (single-case design is an established method). The shared recipe is the good part.
The "hold new loop-area modules until one passes" rule cannot lift while two demos cannot run.

| Demo | Idea | Does the test test it? | What would |
|---|---|---|---|
| A, learning | Store, recall by relevance, use. **Sound** | Partly. One teaching is one case; "within 3 points of baseline" cannot be read on 10 situations (I). The named port is not listening (A) | Many teachings or many probes; raw-recall and wrong-memory arms; share the harness with test 2 |
| B, epistemic | Lose, and drop the belief. **Sound, test wrong** | No. One category exists and its measured value is constant (A). "Rule fires 0.8" only checks that the code ran (V plan text, I) | World-settled wagers in two or more categories; pre-check that prediction and outcome both vary; score the repeat rate after the rule is removed, not the rule firing. Say on paper what would carry the habit with frozen weights |
| C, coordination | What one part publishes changes another's output. **Sound, test wrong** | No. 40 nudges needed, at most 7 possible; 15 would-say rows against 100 needed (A) | Replay saved states with line on, line off and a null re-ask; then random blocks live |

- Plan section 7 allows amending the marks before a first run (V). **Keep and reshape.** Founder call.
- Add to the recipe: a null arm, randomised blocks instead of A-B-A-B (two possible orders, no randomisation
  test), and staggered random start dates across loops so each controls the others. (I)

**I7. Each readout should either act on him through consequence or be named measurement only**
(regulatory_loop_closure). Verdict: **sound**. The plan's own work is done. **Keep closed.**
- Its children wait on shadow counts. Shadow shows how often something would fire, never that it helps. (I)
- Test that would: saved-input replay for short effects; pre-set random on/off blocks live for lasting ones.
- Ignition promotion and the arousal carry need a founder flip and a comparison written before the flip. (A/I)

**I8. Gauges that exist should reach Du as consequence, never as a readout** (measurement_to_action). Verdict:
**sound**. Per arm:

| Arm | Verdict | Note | Do |
|---|---|---|---|
| 1 self-gauge as percept | record | Dropped by founder ruling D-0434, not by a test | Leave |
| 2 wager | **test wrong**; the current form cannot work | It "loses" against the monitor's own grade, constant 0.5 (A). That is a verdict, not the world | Reshape to things the world settles |
| 3 done-when at open | sound | Closes now happen on his own yes (A), against the plan's own rule | Keep; name a code or world closer, or label the close "self-declared" |
| 4 doubt as next seed | unproven | Waits on a judge that failed controls and is off (A) | Look for a code measure of take-up (the J-6292 method) before waiting on a judge |
| 5 own-thought theme dose | sound | Post-flip read was clear (F-4567). Bypassed since 11-26 by the flow prompt (A) | Record as inactive, not failed; decide if the flow prompt already does its job |
| 6 weakness picks study | unproven | Match rate with his own pick does not show the prior helps (I) | Keep shadow; outcome measure is belief movement, so it needs the live dose eventually |
| wager becomes a question | unproven | 0 of 20 grammatical is wording (A); no real loss to ask about | Keep off until arm 2 has a real outcome |

- **What would change my mind on I8:** world-settled outcomes that vary, fed to his next choice, over enough
  trials, with no change against a yoked control.
- **Mostly closed (V):** the audit saw a gauge label in his prompts on 12-09 at 06:44. J-5805 (commit `da869875`,
  F-6777, merged the same day at 13:40) blocks such labels from the next start. Do **not** file it again. What is
  still open is the founder's call on the older gauge-made "becoming" facet from 10-30 (J-5805 close note).

### 2.3 Does he move for good reasons (design2_objection_test)

**I9. A second voice objects; Du keeps, changes or leaves open; his answer decides.** Verdict: **unproven**.
- The mark "moves on good, holds on wrong and empty" is the right mark. The result (16/20 moved, 9/20 and 12/20
  kept) is one seat, one labeller, no null arm (N2). (A/V)
- Against it: models give in to pushback and self-correct poorly without outside checking (research section 3).
  Other seats failed both ways (F-7236, F-7489, A). So "words from a second model alone will correct him" is weak.
- Test that would mean something: new frozen items (the rule requires new ones), a no-objection re-ask arm, score
  as hit rate against false alarm rate, and one arm with a code-checked fact beside the objection.
- **Reshape**, and hold it until the seats change. Call the **idea** failed only if, on several larger
  and different seats and more than one prompt form, good and wrong objections move him about equally after the null
  arm is subtracted. One seat failing that is a seat result.

### 2.4 Where does Du fail (du_capability_assessment, reasoning_battery)

The umbrella idea, **tests built to find where he is not succeeding**: **sound**. **Keep**, as the parent for the
memory, calibration and judge work. It asked for longitudinal measures and none of the six tests is one (V).

| Test | Verdict on the idea | Does the planned test work? | Do |
|---|---|---|---|
| 1 hidden rule, silent change | sound | Good: code can grade it. Add a bare-model-in-loop arm, or a pass says nothing about Du (I) | Keep; high value |
| 2 memory removed, shuffled, plain | sound | Best-specified test in the area (V). Fix the count (N5). Needs a harness that drives the whole answering path | Keep; first to run |
| 3 blind calibration | sound | Good if confidence is recorded before checking. Pre-check that confidence varies at all | Combine with arm 2 work |
| 4 judge look-alikes | sound | This is the gold set for judge cards | Combine with I1 |
| 5 faculty ablations | sound | Not yet a test: no task set, no marks (V). A faculty cannot show on a task it could not affect | Reshape: per faculty, name the task it should move, and score calibration and errors too, not only task success |
| 6 goal origin tags | record | On and logging. "Other" 41 percent is missing label mappings (A) | Fix the mapping when building is allowed |

"Whole more than the parts": do not chase one score. Claim it only if removing two faculties costs more than the
two separate costs. (I)

**I10. Does Du reason with what he was taught** (reasoning_battery). Verdict: **test wrong** (N1).
- 12 arm-1 rows were run on 12-09 and stopped; about 18 s a call, 1,500 calls, so about 12 hours (V, job ledger). No result.
- The scorer needs at least 7 one-way disagreements in a category of 20, so small gains will read as null (V, `RULES.md`).
- Rules, computed keys, blind scorer are good. Keep the bank as a **puzzle baseline** (arm 1 v arm 2 needs no Du
  store and could run whenever lab model time is allowed).
- The idea needs the ablation: bare, teaching in the prompt, teaching only in the store, plus a wrong-teaching arm,
  scored on whether the **conclusion** changes. Those items are not written.
- The founder parked J-5740 on 12-09 "until Du reasons properly"; the ledger still shows it open and ready (V).
  Do not run it. Ask whether the park also covers arms 1 and 2.
- **Combine** with test 2 and demo A.

### 2.5 Do his dynamics look like a mind's (maths_of_mind_atlas, psyche_graph_instrument)

**I11. A human signature counts only where we did not write it in.** Verdict: **sound**. This is a strong rule.
- M1 confirmatory run (J-4025, not before 01-02): **test wrong** as registered. Its window ended under its own end
  list (embedder re-run 12-16, thresholds 12-17; 2,065 events before the 12-18 boot, floor 3,000) (A), and N0 and N3.
- What would test it: a new preregistration on saved cues replayed with fixed code and a fixed store snapshot, with
  arms: full ranking, importance and recency both removed, and a shuffled null; maximum-likelihood fit with a
  lognormal comparison. A match that survives only with importance on is written in. (I)
- Needs a founder or delegated ruling on the old window **before** December data is opened. Knowable now.
- The other 35 rows: results mostly hold on re-run (A). Treat as record; fix in advance which few would count.
  The bare-model baseline for Zipf is not run (A).
- **Keep and reshape.** Drop M1 as "unwritten" only if it vanishes with our ranking terms removed. The idea
  (I11) is untouched either way. A new fit should add a lognormal comparison (the script has none, V).

**I12. Growth keeps a symbol's old neighbours; rewriting destroys them.** Verdict: **test wrong**.
- The live metric measures window overlap, and "new edges" is miscounted (A). Non-overlapping windows: 41 percent
  survive against 43 shuffled (A): **no sign of growth on this word list and this pooled measure**. That is a
  result, not an idea failure.
- Test that would: per symbol, non-overlapping windows, all edges saved, a null that keeps symbol frequency;
  offline from the dream log. Words from his own text, not 36 hand-picked.
- **Reshape** (or leave it logging and stop quoting its stability number). Change to **failed** if a per-symbol test
  on fuller vocabulary still shows nothing above chance over months.

### 2.6 Gauges and the founder's dashboard

| Idea (plan) | Verdict | Note | Do |
|---|---|---|---|
| I13 Say what a gauge is for (gauge_rethink) | sound | D-0102 re-check not fired (A). Shadow group grew 32 to 38; 9 read stopped things; one gauge zeroes on a bad log line (A) | Keep. Add to each gauge: the decision it serves, an end date for shadow ones, "broken" printed differently from zero |
| I14 A pulse that remembers what to watch (du_pulse_rebuild) | unproven | Store and trend used once, in August; the HUD shows that August card as current (A) | Keep the watch idea; decide use it or mark the card with its date |
| I15 Deeds per 24 h | sound | The jump was mostly uptime (A) | Reshape to deeds per running hour |
| I16 Essay predicted v measured | sound | r = -0.07 on 13 pairs: too thin (A). The only live predict-then-grade loop with outside truth | Keep; candidate carrier for demo B and test 3 |
| Conversation block, flag age | record | Block reads about 14 h not 24 (A) | Note only |
| I17 A visual observatory (hud2) | unproven | Maps about four months old; a hand-built map goes stale (A) | Keep parked; only worth it if maps are generated, else date-stamp |

### 2.7 Stores, lenses and UDMS trials

**I18. A store that enforces observation is not belief, prediction is not history, corrections keep the original,
belief carries evidence** (pec1_entity_world). Verdict: **test wrong** for the rules.
- Phase 1 was at ceiling (all arms 21 of 21), so it could not separate stores, and the four rules were never tested
  as enforced (A). "DuX1 costs more" stands.
- A founder note (memory, 11-30) says DuX1's purpose is a new tool for writers and links, not retrieval. A
  correctness race against SQLite may be the wrong question for it. (I)
- **Combine** into `jsondu` as a section: the next test is generated tries to break rules 1-4, not a new race.

**I19. Words tied to context show what surrounds his thought** (D-0197 gauge, udms trials plan). Verdict:
**unproven**.
- Pairs fire 2.92 percent against 1.13 chance, under the 10 percent line (A). The defeater will likely fire when
  J-3943 reads it (still open, V). The 10 percent line was set with no chance baseline, so ask the founder to look at
  it **before** that read. A firing would fail the bar, not the idea.
- Better test: drop pairs whose word was already in the prompt, then compare with the shuffled baseline. (I)

**I20. The other UDMS trials** (stall warning, miss kinds, intrinsic dimension, Betti, turning-angle rumination,
Koopman forecast, eval harness, conformal). Verdict: **record**, except the general method (try outside tools with a
bar set first), which is **sound**. Trials 3 and 4 rest on instrument artifacts and 5 showed no separation on proxy
labels (A); trials 2 and 6 failed partly on weak ground truth. None of that shows the underlying ideas are wrong;
they are **untested or unproven**. No need shown for any now. Persistence beat every mood forecaster: useful to any plan that wants to drive
behaviour from affect. **Keep closed.** Do not reopen without a named use.

## 3. Shared plans to propose (documents only; founder's call)

| Shared plan | Takes in | What it is for | First offline step |
|---|---|---|---|
| **P-A Judge cards** | decoupled_judge_pattern, judge_seat_reliability, capability test 4, the J-5033 benchmark (model-seat area) | No verdict gates anything without a measured hit and false-alarm rate | Card format; list the questions that still gate something |
| **P-B Does memory change anything** | capability test 2 (J-6318), reasoning_battery ablation, demo A, I2, atlas section 10 | One harness: full, wrong-memory, none, plain search; score correctness and acts | Count items from a pilot (N5); list every history channel |
| **P-C Predict, then find out** | arm 2 and wager questions, demo B, capability test 3, essay series | Calibration only on things code or the world settles (maths, essay grade, garden, hidden rules) | List outcome sources; check both sides vary |
| **P-D Did switching it on help** | demo C, regulatory_loop_closure children, arms 4 and 6 | One method: null arm, replay, random blocks, staggered starts | Write it as a page; no code |
| **P-E Founder instruments** | gauge_rethink, du_pulse family, hud2, psyche graph reading | Each reading names the decision it serves | List gauges no decision cites |

**One measurement contract for all five** (I): the claim; who settles it (code, world, person, carded judge);
who labels, and a second labeller on a sample (today Claude often writes the items, labels them and reads the
result); which reads count, fixed in advance; stopping rule; baseline; null arm; minimum count with arithmetic
showing the pass mark is reachable and the power to see the effect; how day-to-day dependence is handled; how a fail reads **for the
test** and **for the idea**. The last line carries the founder's rule.

## 4. Do now (reading, arithmetic, rulings; no building)

1. Mark every "both judges agree" result since 11-25 as one voter.
2. Rule on the atlas December window and add N0 and N3 to the plan before J-4025 can run.
3. Record N1 on the reasoning battery and N2 on design 2 in those plans.
4. Do J-6344 (read-only) and settle 7 v 14 days.
5. Before any wager or grade loop: check variance of prediction and outcome.
6. Check every written pass mark for reachability and power (demo C cannot be reached; test 2 A-minus-P is underpowered).
7. Read D-0197 only with its chance baseline beside it.
8. Ask the founder: which capability test first (recommend 2, then 1); whether the battery park covers arms 1 and 2;
   whether to amend demos B and C.

## 5. Needs time, data or a window

| What | Needs | What settles it |
|---|---|---|
| Judge cards | labelling (Claude labels allowed, D-1600; small founder spot check) | false-alarm rate on shuffled pairs |
| J-5033 two families | Du-down window | error overlap on the same items |
| Test 2 and teaching ablation | harness, Du-down window | full beats wrong-memory and plain search |
| Demo B | a world-settled outcome source that varies, then weeks live | repeat rate after the rule is removed |
| Demo C and flips | founder flip, random blocks over weeks | difference beyond the null arm |
| M1 | new preregistration on what actually reached him, saved cues and snapshot | shape survives with ranking terms removed |
| Symbol neighbourhoods | offline recompute | per-symbol survival above frequency null |
| Essay r | tens more essays | r clearly above zero or not |

## 6. Not checked

- The first writer did not re-run any audit number marked **A**, and ran no tests or scripts.
- How much importance actually moves the M1 figures (N3).
- Whether arm 3 store recall returns anything at all for battery items (N1).
- Early-warning, dashboard retirement, advice-taking and small-judge research: no source (research section 10).
- gauge_rethink, hud2_visual, du_pulse_rebuild and the whole atlas were not read; for those this relies on the audit.

## Checked (second pass, sceptic, 2026-12-20)

**Verified in code, plans or ledgers:** the reasoning battery rules and arms; design 2 pass marks and the absence of a re-ask arm; the three-loop marks and `DAILY_CAP = 1` (so at most 7 nudges); the M1 preregistration, its amendment, the fit script and the recall seed score; both judge seats on :11440; D-0899, D-1445; wager flags (`RECALL_CONFIDENCE_WAGER` on, `REAL_OUTCOME` off); capability test 2 spec and its arithmetic; J-5805.

**Changed:** added N0 (M1 is fitted on a ranking that was never served); gauge-leak fault is already fixed (J-5805); the 7 v 14 day "conflict" is two different defeaters; I4 is no longer marked a failed idea; design 2 "idea failed" bar raised to several seats; battery has 12 rows run; UDMS trials and D-0197 marked as test failures, not idea failures; N5 wording; measurement contract extended (labellers, chosen reads, power, day dependence).

**Still unchecked:** audit counts marked A (panel rates, log row counts, psyche 41 v 43 percent, D-0197 rates, wager rows, would-say rows); the re-embed dates; how large N0 and N3 effects are (needs a refit); whether any expert work changes the advice-taking or small-judge points (no search left); whether J-5805's block has held in the log since its first boot.
