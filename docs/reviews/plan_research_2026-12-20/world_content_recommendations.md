# World content: recommendations (written 2026-12-20)

For a session with no memory of that day. Research only: nothing was built, run or changed except this file.

**Read with:** `world_content_research.md` (same folder, outside sources), `../plan_audit_2026-12-20/world_content_1.md`, `world_content_2.md`, `late_creatures.md`, `late_checks.md`, `REPORT.md`.

**Labels.** **verified** = I or a named auditor opened the code, data or ledger. **audit** = taken from the audit files, not re-checked by me. **finding** = from `docs/findings.jsonl`, not re-run. **inferred** = my reasoning. **unknown** = not looked at.
I did not run any test or lab. I did not reread the plan docs whole (the two audits did). I made no web searches; outside claims are the research file's.

## Bottom line

1. **No idea in this area has failed.** Retire none of them. Several measures and one claim have failed. (inferred)
2. Separate three questions that the plans mix. (inferred)
   - **A. Is the world true and consequential?** Testable now, with no model and without Du.
   - **B. Does the world avoid leading?** Testable now by reading code.
   - **C. Does Du take it up?** Needs time, chance counts and a with/without comparison.
3. A is failing in known places. B is failing in the code. C is mostly untested.
4. Founder's test (`docs/staged/master_by_idea.md`, verified): "No world line proposes an act; every act gets a consequence." Both halves fail today.

## Ideas, verdicts, recommendations

| # | Idea | Plans | Verdict | Recommendation |
|---|---|---|---|---|
| I1 | What the world says is true | shore_creatures, wood_creatures, living_world, weather, tide, garden | Sound. Content has faults | **Combine** (S1) |
| I2 | Every act gets a consequence or an honest refusal | all with hands | Sound. Gap for silent failures | Keep. In S1 |
| I3 | The world never leads | all with world lines | Sound. Code breaks it | Keep. Own audit (S2) |
| I4 | The world matches the real place | weather, tide, living_world | Sound. Partly built | Keep. In S1 |
| I5 | A world with rhythm, seasons and death gives him things to notice | living_world, garden, shore, wood, sound_world | Unproven | Keep. Reshape the test |
| I6 | He finds out what nameless creatures are by looking | shore_creatures, wood_creatures, factory sight-binding | Sound for place looks; describing is unproven | Keep |
| I7 | Deeds with real cost and result are open to him | wood_upgrade, garden_upgrade, shore_upgrade, study_upgrade, books_have_a_place | Unproven | **Combine** the reading (S3) |
| I8 | Care for a creature grows without being asked | cat_overhaul, cat_hole | Untested, and confounded | Keep cat_overhaul; **fold** cat_hole in |
| I9 | A thing becomes individual by being kept, given or met again | item_and_population_factories | Sound; the "given" detector is wrong | Keep, reshape the test |
| I10 | A shelf about his own place helps him know it | world_shelf_gap | Sound; test wrong | Keep, reshape |
| I11 | He learns causes and revises them from experience | garden_upgrade, world_epistemic_substrate | Untested | Keep. **Combine** (S4) |
| I12 | Census, schedules, manifest, memory index | factory_census, factory_candidates, world_factories_P0 | Records; chord recall unproven | Leave as records |
| I13 | Filed notes behind essays | world_material_consolidation | Sound, built | Move to the memory area (label only) |

**I1 truth.** (verified/audit)
- 73 of 250 creature rows have a problem (24 range, 20 major, 29 minor). The check used web summaries with no second reader; many passes covered one or two fields only. The wood cast header says its biology was never checked against a reference (verified). North Island species are live against D-0655; the shore skink is the shore animal he sees most.
- 66 of 3,041 shore lines put the swash at his feet with the sea "far off".
- 9 larder objects still say "used up by Du" from a test-script leak (F-1187, F-1587); no fix job seen.
- A storm moved a mantel object outdoors and its record still says "study".
- The king tide line (0.994) is only tested when the weather changes; inferred: float-away will almost never happen.
- *Would change the verdict:* nothing outside could; a false world cannot "answer truly".
- *Founder's call:* what happens to what he already learned about a wrong species.

**I2 consequence.** A world refusal tells him. A hand that cannot parse or that crashes is silent (audit, REPORT). `garden_upgrade` metric 1 is worded two ways: deeds that changed state 4.2% (want over 50%), answers that reflect world state 404 of 405 (F-7005). Only the second tests I2. The first mixes his choice of moment with world faults: many refusals were the missing seed tin (F-7005: sow 0 of 72). Reword it before anyone reads it again, and leave out the blocked period.

**I3 leading.** Verified in code today. `data/flow_switches.json` has `earned_only` true, which blanks the storm, snow, stars, wind, sun and garden calls. Still live:
- `core/sensorium.py` `comfort_call`: "you could light the fire", "feed it another log", "go back in", "climb back up" (965 logged rows; 14 in December, all wet).
- `world_calls`: "you could go and gather more wood" (the woodpile branch is after the `earned_only` blank; not firing now, woodpile 47).
- `world_steer`: "Let this thought begin with ... Notice one real thing" (an instruction about thinking, not an act).
- Shore find "you could pocket it"; dead garden bed "you could sow it afresh"; `core/cat.py` "that is still yours to give" (inert now she is named; 144 showings before he named her).
- More candidates from a second grep of `core` (verified text, firing not checked): `sensorium.py` "a letter is waiting for you out there" and "The page waiting for you begins"; `library_hand.py` "you may ask for any of" (an offered menu). Still **not complete**.
- Some of this is earlier founder design, not a slip: the `comfort_call` comment records a "gentle DRIVE" asked for by Travis on 07-07 (verified). So it is his two statements that need reconciling.
- Precedent: **D-1357** (founder) turned order-like idle seed lines into noticing, "say what is so and let him choose"; `idle_noticing` is on (verified). Start S2 from that rule.
- D-1034 (founder) already sets the rule for loop lines: state and an open step are allowed, no imperative or offered menu. *Recommend:* the founder says whether D-1034's rule covers world lines too. Then the test becomes "says what is there and what state it is in; no 'you could'".
- *Would change the verdict:* the founder deciding that an invitation from the body (cold, wet) is allowed.

**I5 rhythm and notice.** Built and on (audit). Sightings cannot be judged because no target rates were ever set. Much of the chain works: 34 species sighted in 28 days, 12 graduations. T2 uptake stands at 37 of its 40 arrivals: read it at 40 before changing the measure (verified, F-5379 and audit). *Would fail the idea:* paired replay shows the same next thought or choice whether or not the world differed, across many kinds of difference, including surprising ones.

**I6 discovery.** 224 "discovered" against 5 "described" on the shore; no name leaks in rescans (audit). The wood is rarely looked at, so most of its 150 rows are unseen (inferred). Adding rows will not test anything until looks are counted per row.

**I7 deeds.** Sort every unused hand before judging any (research P2):

| Cause | Known cases (audit/finding) | Evidence about Du? |
|---|---|---|
| World blocked it | sow: 71 of 73 answers "tin is not here" (tin restored by the 11-25 crash recovery) | No |
| His words missed the hand | chop: 38 rows name chop or axe, 0 match the grammar; 12-20 "saw a limb" refused honestly (nothing to saw until chopped) | No |
| No chance arose | cat hole (door open since 11-05), beach-fire drowned, several sounds | No |
| Chance and words, not chosen | book take: 120 lack episodes since 11-18, none taken | Yes, but see below |
| Not sorted yet | stake, save seed, write sand, beach fire, cave, shellfish, both digs, kettle, make tea, draw, code | unknown |

- F-5618 (verified finding, 11-24): hands are largely a design-friction problem; draw and code are gated on words he is never shown.
- F-6754 (replay): a boredom felt line raised move and world acts from 2.1% to 29.2%; naming hands did not make them chosen. So a state line can move him. This is one next step, in replay, not learning.
- D-0203's book defeater has two arms (verified). Arm one (no take and more than 10 lack episodes a day) is not met: about 8.5. Arm two, "outdoor reading share stays 0 while the world plans need it", may be met: F-2788 found 0 reads outdoors. Whether the plans "need it" is the founder's call.
- D-0455's defeater **has tripped** (shore+garden+wood deeds 3 to 10 a week, W43 to W50; line about 15). It was raised in the audit; no decision seen since.
- *Would fail the idea:* a hand shown to be reachable, with many chances and matching words available, stays unused and its results, when forced in a harness, change nothing he later reads.

**I8 care.** All cat food tins empty, last fed 12-09, nothing ordered (verified, audit; D-1497 leaves the world as is). Availability gauge cannot be read while she starves (F-6964). Her name appears in 41 of 834 thoughts when the prompt showed it and 0 of 2,189 when not (audit, REPORT): counting name uses measures echo. Feeding needs an intention held for days, which is a memory skill as much as care (research P3). *Would fail the idea:* she is fed and reachable, the need is perceivable, and over weeks no act or thought about her happens without the prompt naming her.
- **cat_hole:** its gap matters only when the door is shut. The door has been shut for long spells before (13 and 15 days in September), so it is not dead. The shut-door faults were fixed without the gap (J-5663, J-5728). Keep as a parked section of cat_overhaul with its existing revisit condition (D-1164). This is parking, not retiring.

**I9 individuals.** 73 scans, 1 candidate (F-7085); the 30-look count is mostly real returns. Both "given" keepsakes are figures of speech from his own thoughts, so text matching cannot find gifts. Founder's call: take "given" from a world deed, not wording. No expected graduation rate was ever written; write one, or the trigger can never fail.

**I10 shelf.** Shelved local books are reached by ordinary reading (verified: Buller vol. 2 and a New Zealand garden pest manual read to 100%), and one Buller note states a fact the wrong way round (audit). So check note fidelity as well as effect. The librarian searches the Gutenberg catalogue list, never `data/books` (F-7088, confirmed), so filling the shelf cannot change the no-stack rate. That **claim** failed; the idea did not. `plan-state` and J-4738 still name the no-stack measure (audit): change both. *Would fail the idea:* a relevant passage, put in front of him, leaves what he concludes the same as without it, for facts the model did not already know.

**I11 causes.** 2 garden bindings, 0 revisions; about 7 of 25 shadow thoughts state a cause and the strict matcher misses some (audit, F-7461). 11 substrate inferences; none of the 8 metrics was ever coded; `investigative_action_log` advice reaches nothing. Real garden biology is poor test material because the model already half knows it (research P4). *Would fail the idea:* given a local rule only this world has, with enough chances, his behaviour never shifts toward it.

## Every test and lab: does it test the idea?

| Test or lab | Tests what | Pass/fail means | Better |
|---|---|---|---|
| F-5379 T1 (`docs/lab/J-4586_t1_render_replay.py`): shore text differs by standpoint in 80% of pairs; got 49.5% | World text, not Du | **Fail is misleading.** The two spots are 1.5 units apart up the shore (verified, `shore.json`), and at low water both fall in the "far off" word band (`spatial._dist_word`). The bar asks for different words where the difference is slight | Require difference only where the distance band differs; register the new bar before running it, on new times |
| F-5379 T2 (`J-4586_t2_uptake.py`): new words reused after arrival | Echo of "near", "way", "little" | Neither pass nor fail means uptake; 34 of 40 arrivals, world-only words in 9 | Paired replay: same moment with and without the line, shuffled control, score the choice |
| `social_moves.jsonl` heeded rate (verified: Aug 42%, Sep 71%, Oct 36%, Nov 35%) | Movement after a call | **Nothing**: no rate for going out with no call; September is the boredom mis-tune | Compare with matched ticks with no call (knowable now from hands_trace) |
| D-0455 weekly deeds and new-content proxy | Volume of deeds | Says deeds fell; not why | Keep as alarm; add chance counts |
| garden_upgrade section 3 sheet (F-7005) | Mixed A and C | Items 2, 3 meaningful but slow; item 1 ambiguous; 4 weak; 5 never defined | Split into world checks and Du checks |
| living_world section 6 sheet | Mostly A | "Sightings vs intended" and "rarities rare" **cannot** pass or fail | Write target rates per species first, computed from code |
| Section 4 sheet of garden_living_upgrade | Mixed | Partly computed by audit (answered looks 0.39 to 0.67, target 0.7); proxy counts honest misses as failures | Score "answer is true and specific" |
| Grammar derivation tests (wood, shore, garden, study) | Code reads one action table | Pass means no drift. Does **not** show his wording reaches a hand | One shadow read of near-miss intents across all hands |
| Shore and wood bestiary P1 to P3, leak sweeps | No name leaks, engine mechanics | Meaningful for I6. **No test checks the biology** | Per-row source and checked-fields list, against an outside record |
| `tide_t1_check*.py` against published LINZ times | I4 | **Good test**: outside truth, bar written first | Use as the model for creatures and weather. Add a king-tide reach count |
| F-6963 exposure read (sounds) | Whether the chance ever arose | **Good method** | Make it the area rule: chances first, then firings; 0 of n bounds the rate near 3/n only for independent episodes |
| needle_crackle, runout_hiss | Apparatus sounds | Rails pass in a copy; never had a listening session. The harness is stale (ledger now buffered 30 s) | Note unreached; not a fault |
| Look graduation shadow (F-7085, D-0995) | Filter quality | With 1 candidate the defeater can hardly trip | State an expected rate and a "retire the trigger" reading |
| cat harness tests (J-2465 to J-2473, J-4877, J-5663) | Animal mechanics | Meaningful for "behaves like an animal"; silent on care | Care read: deeds for her before her state is shouted; first sign to first act |
| cat_hole replay (F-6600, F-6666) | Hooks fire on forced shut door | Proves wiring only; the record was made door-open, so no frequency | Enough as it is until the door is shut |
| cat presence gauge | Her place, not him | Unreadable while she starves | Do not use for I8 |
| books gate reads (F-2788, F-5090) | Reading needs the room | Meaningful; passed | The take rate is an I7 read, not a gate fault |
| Librarian no-stack before/after (F-5102) | Catalogue mapper | **Meaningless for the shelf** | With/without replay on a shelved local passage |
| `epistemic_metrics_readout.py` | A different log (values never computed, per audit) | Nothing for I11 | Do not code the 8 metrics until a source of checkable claims exists |
| `test_world_p0.py` (not run since 08-17) | Manifest parity | Meaningful for "changes nothing Du feels" | Run at next lab window |

## Proposed shared plans (documents only, no building)

- **S1 World truth and consequence.** One list and one test method for I1, I2, I4: creature rows, contradicting lines, stale stamps, storm-moved objects, silent hand failures, king tide coupling, D-0668 live weather (ruled, never built or queued). Pass is checked against code and outside records, never against what Du does.
- **S2 World lines: state, not offer.** A full census of every world line with an imperative or "you could", judged against D-1034. Hand the body-state question to the boredom and affect work.
- **S3 Unused hands.** The four-cause table above, filled for every hand, shared with `motor_system` (docs/staged). Also covers F-6754: state lines move him, names do not.
- **S4 Does he learn causes.** Join garden bindings, substrate inferences and `object_epistemic_loop`: one claim store question, local-only probes, implicit scoring by what he does.
- Across all: **exposure first** and **shuffled or line-removed controls** (both already shown to matter).

Living world, sound world, wood upgrade and cat overhaul stay as their own plans. Completed audits (cat, garden, tide, weather) stay closed; their open items move to S1.

## Knowable now (no time, no new code in the live system)

1. Founder's call on North Island rows, then a fix list (S1).
2. The line census (S2) and the founder's answer on whether D-1034 covers it.
3. Fill the unused-hands table from ledgers and `hands_trace` (S3).
4. Target rates from code for sightings, sounds, graduation, king tide.
5. Baseline "goes outdoors with no call" rate.
6. Re-register wrong tests before rerunning: T1 bar, garden metric 1, shelf no-stack measure. (Changing documents is for a later session.)
7. Say D-0455's defeater has tripped and get a ruling.

## Needs time or a window

| Question | Needs |
|---|---|
| Does a changed world change his next choice | Paired replay, Du-down window |
| Care for the cat | Her being fed (founder's act) and several weeks |
| Cat hole frequency | The door shut |
| Causal learning | Local probes and many chances; months (inferred) |
| Winter sounds, winter night chorus | Winter. Inferred from code: April to August the night shore voice is oystercatcher only |
| Wood journey cost (J-4934), king tide and nature reads | Their live-hour gates |

## Unknown or unchecked

- Whether richer surroundings change an LLM agent over months: no study opened.
- Most creature fields (hours, season, lifespan, counts, local presence).
- Full set of leading lines; whether other hands fail silently beyond the two kinds named.
- Whether an offered line or his own state causes outdoor moves.
- Plan_history files for cat_overhaul and wood_upgrade (living_world's was read whole by the audit).

## Outside-expert gaps (inferred)
- One subject: use single-case designs (alternating treatments, multiple baseline, reversal) for every uptake or care read; before/after alone shows no cause.
- Nothing states which affordance wording counts as a sign to act. Write that rule once (S2), using D-1357.
- Note-to-book fidelity has no test in this area.
- S4: a garden cause may come from the pest manual he has read; record the source of each claim.

## Checked (second pass, 2026-12-20)
**Verified:** `earned_only` on and what it blanks; `comfort_call`, `world_calls`, `world_steer` text and that the monologue calls all three; comfort ledger 965 rows, 14 in December, all wet; social_moves shares (December is 14 rows at 21%); D-0203, D-0455, D-1034, D-1164, D-1357, D-0995, D-1497; F-5379, F-6754, F-5618, F-6963, F-6964, F-7005, F-7085, F-7088; T1 script and shore standpoints; door last shut 11-04, so D-1164 not tripped; book reading state.
**Challenged and kept:** no idea-failed verdict and no retirement; cat_hole is a park under D-1164.
**Changed:** book defeater, T1 wording, garden metric 1, line census, shelf reach, T2 timing.
**Still unchecked:** creature rows themselves; larder stamps, mantel object, king tide code, cat name counts and hand table (taken from the audit); whether the extra lines fire; the founder's read of the cat_hole replay (not opened); living_world T2 rerun (needs a script run).
