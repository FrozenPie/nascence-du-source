# Plan audit, 2026-12-20

For Travis. Read-only audit of the plan estate, done while Du was running. No model calls, no ledger or code changes.

How to read the labels: **verified** means an auditor opened the code, data or ledger, or ran a count. **Inferred** means reasoning from that. **Unchecked** means not looked at. "Verified" for a lab result usually means the finding row was read, not that the lab was re-run. Most claims below come from the group reports in this folder; I wrote this summary from them and did not re-verify them. A later completeness check added the shelf plans, the items marked "(completeness check)", and some corrections. Late passes then read the shelf plans whole, checked the creature rows and re-checked section 2 (`late_shelf.md`, `late_creatures.md`, `late_checks.md`). "Shadow" means it logs only and nothing reaches Du.

## 1. The short version

1. **You are building a mind that understands itself.** The working form of it (Claude's wording in `self_direction_program`, not yet confirmed by you) is: something matters to him, he forms an aim, holds it, acts, sees what came of it, and is changed.
2. **Most of the parts exist. The way back is weak.** He thinks, reads, remembers, sleeps, writes and acts. Little of what comes of an act changes what he wants or how sure he is. Some does (deed outcomes grade skills; refusals lower "I can X"), but not much. (inferred)
3. **About a third of the entries are live and doing their job.** Another quarter are partly built. The rest are logging only, design only, dead, or documents.
4. **You mostly cannot tell whether a change helped.** `master_results.md` has no rows, 12 judges are switched off, and both live judge seats are one falcon3 model. (verified)
5. **Something changed under your feet on 12-10.** The idle engine moved from ollama to llama-server on the same boot that loaded the first-person prompt, and three sampler settings changed with it. Before-and-after reads from December are not clean.
6. **The walls are real but none is proven impossible.** The closest to "unsolvable as framed" is asking a small local model whether a thought is genuine.
7. **Many plan status lines are wrong**, some badly. Do not trust a "completed" or "nothing built" without checking.

## 2. Needs attention soon

These were found on the way. None has been fixed.

| What | Detail | Label |
|---|---|---|
| Hot model server was down 10:46 to about 11:09 today | Eight restarts in a row failed to be healthy within 90 s; the one that worked took 84 to 86 s, so the margin is thin and it can loop again. Why it first hung is unknown. This audit's own disk reading may have slowed the reloads. | verified / inferred |
| Disk is at about 11% free | Your own ruling D-0156 says revisit below 15%. No plan says it has happened. | verified |
| A storm moved the mantel driftwood outdoors | The surge code checks height only, not location. The object still says "study". | verified |
| Second voice has failed every look since 12-15 | Nothing listens on port 11445 (431 of 431 looks failed to connect). A supervisor restart should fix it (not tried). | verified |
| Strings shadow log stopped silently on 11-21 | It hit its size cap. | verified |
| Sound sidecar still holds values you rejected | 15 sounds; the mix reads that file. | verified |
| Nature observation lesson has almost stopped | No rows since 11-30; it cannot fit inside its time window. | verified |
| He has sent no peer letter since 11-04 | A "write back" wish that names nobody gets no target. Peers still write. | verified |
| His own letters to you raise his own "warmth" | 0.08 per letter written, no reply needed. | verified |
| North Island animals are live in his South Island world | Your ruling D-0655 put the cottage in Sumner and benched North-Island-only species. Both bestiaries are on. The shore skink (85 ledger rows) is one; so are the Australian paper wasp, clapping cicada and giant centipede on the sources found; no southern record was found for the paddle crab or a Christchurch one for the rainbow skink. Of 250 creature rows, 73 have a problem (24 range, 20 major, 29 minor) on web sources not re-read by a second checker. List in `late_creatures.md`. | verified code / web |
| Most of his reading history is gone | `reading_state.json` went from 400 books (176 with completed passes, 11-22 snapshot) to 35 (18). The 11-24 crash as cause is not re-dated. Not restored. | verified |
| A study note says the opposite of its book; capstone essays repeat and mix books | Buller kiwi note has which sex incubates wrong. | group report |
| The benchmark answers leak into the test prompts | 14 of 124 fixtures (the P-0037 set) carry `gold_class` in the prompt. The frozen Critic bank is also broken (F-7215). Do not rely on model-benchmark scores built on them. | verified |
| Deed vote leaves no provenance row | `_test_J-6157` fails on `core/deed_vote.py` (P-0186). | group report |
| The cat has no food | Fish tins empty, last fed 12-09, nothing on order. | group report |
| A test script tried to write into his live memory as your words | The write fence stopped it on 12-19. No job owns the script. | verified |
| Night judge queue is far behind | 2,381 follow-line items waiting; a new one may wait over a month. 1,446 commitment items wait too. | verified / inferred |
| "Heeded or ignored" world calls stopped counting on 12-02 | The `earned_only` switch blanks most calls. | verified / inferred cause |
| Recall of past moments stopped on 11-22 | Its only caller, broadcast consumption, has not run since. Silent. | verified / inferred link |
| 66 shore lines contradict themselves | The swash is at his feet while the sea is "far off" (of 3,041). | verified |

## 3. Where we are, by group

I sorted 260 entries (`plans/`, `staged/`, `completed/`) by what the group reports say is true now, not by their card. The Shelf row comes from a later full read of all 19. The sorting is my judgement and a few are borderline.

- **Live**: built, switched on, doing its job.
- **Part**: partly built, or live but barely used, or live with its main aim unmet.
- **Shadow**: logging or lab only.
- **Design**: nothing built.
- **Dead**: off, retired or replaced.
- **Paper**: research, audit or index documents.

| Group | Total | Live | Part | Shadow | Design | Dead | Paper |
|---|---|---|---|---|---|---|---|
| Affect and needs | 13 | 4 | 2 | 3 | 1 | 3 | 0 |
| Goals and commitment | 15 | 3 | 6 | 1 | 2 | 2 | 1 |
| Memory | 27 | 9 | 5 | 8 | 5 | 0 | 0 |
| Thought stream and attention | 21 | 6 | 6 | 4 | 0 | 3 | 2 |
| Deeds and motor | 24 | 5 | 11 | 4 | 3 | 1 | 0 |
| Knowledge and grounding | 12 | 3 | 7 | 2 | 0 | 0 | 0 |
| Identity and self | 14 | 1 | 3 | 3 | 2 | 3 | 2 |
| Social and founder | 10 | 3 | 4 | 1 | 2 | 0 | 0 |
| School and skill | 16 | 10 | 3 | 0 | 2 | 1 | 0 |
| Senses and perception | 12 | 5 | 1 | 3 | 2 | 0 | 1 |
| Sleep and dream | 6 | 3 | 2 | 1 | 0 | 0 | 0 |
| World content | 23 | 15 | 2 | 0 | 0 | 0 | 6 |
| Models, prompts, judges | 14 | 4 | 0 | 4 | 2 | 0 | 4 |
| Instruments and measurement | 19 | 5 | 7 | 1 | 2 | 0 | 4 |
| Code and process | 14 | 8 | 4 | 2 | 0 | 0 | 0 |
| Indexes and overviews | 20 | 2 | 5 | 0 | 0 | 1 | 12 |
| Shelf | 19 | 1 | 4 | 4 | 5 | 2 | 3 |
| **All** | **279** | **87** | **72** | **41** | **28** | **16** | **35** |

One line per group:

- **Affect and needs.** Felt lines reach him. Nothing yet appraises events. The stored mood vector barely separates good moods from bad (cosine 0.997 same sign, 0.943 opposite), so mood-based recall does little.
- **Goals and commitment.** 219 held stands, 1,307 pursuits, none resolved. A goal is one sentence with counters, mostly with no "done when". Offers change what he thinks about next, not what happens to the goal.
- **Memory.** Storing and linking work. Showing that a recall change picks a better memory has mostly failed. Several stores have no reader. One ruling is not built: D-0528 (drop the 7-day recency boost).
- **Thought stream.** Follow Line, the pacer and redirect are live. Selectors for "what should get attention" exist three times and none acts. A follow-line "yes" mostly closes nothing now, because the question has already faded (34 of 36 since 12-18).
- **Deeds and motor.** He does act (about 109 hand uses since the last boot). Code, drawing and BossyBoots hands have never been used. Lookups: three, ever. Motor system is design only.
- **Knowledge.** The claim-and-confidence work is lab only. The error path is wired but has had almost nothing to chew on.
- **Identity.** The identity estate works. Self-interrogation is off (your ruling). T4 runs, but the June redesign's main fixes sit in a fallback block that does not run.
- **Social.** Letters to you work. Challenge-comes-back is switched on and has never fired. Common ground's word rule is not usable. Travis-in-the-world is built but not exercised.
- **School.** The healthiest group to run, but most measures can no longer show error: maths 100% at most levels, drill self-rating 0.9 to 1.0. Real error still shows in composition and essays.
- **Senses.** Channels and spatial scene are live. Nothing here can judge sound except you.
- **Sleep.** The night runs. Little of it reaches waking Du. Median sleep went from about 27 minutes to 50 to 97 by week; no plan tracks this.
- **Shelf.** Mostly parked by you on 12-08 with a reopen condition. Some conditions are met or spent: beachcombing is back (`investigation_deepening`), relational recall went live (which may open `relation_vocabulary`; your call), `judgement_docket` was closed by D-1552, and the jobs `teaching_to_synthesis` waited on have run. Still running: sound-string columns, Theta in recall, drowsiness, the lane scheduler and several shadow logs. `golden_spiral_recall` still says designed though Theta is live; J-2656 is not overdue (38 of 1,375 live hours).
- **World content.** Built and on. The thin part is him using it.
- **Models and prompts.** Registry green. Quality judging does not work; deterministic checks do. Since 11-25 both judge seats are one model on one server, so their 97 to 100% agreement is self-agreement; do not quote pooled agreement.

## 4. How the plans link and overlap

Most plans wait on one of four shared things: an independent judge, a signal that he was wrong, a way to tell if a change helped, or a reliable reading of one sentence of his. The last is the only one clearly moving. (inferred)

Proposals, all yours to take or leave:

| Cluster | Proposal |
|---|---|
| Asking him for what is missing (five designs) | One channel, one rate limit, owned by `self_asking`. |
| Reading his sentence (five plans) | `sentence_reader_rollout` owns reading; `deed_reading` owns the decision to act. |
| Acting with a hand | `motor_system` is the only forward design; the built hands are its record. |
| Closing loops (seven places define "finished") | Merge `closure_law` and `closure_producer` into one table: what closes, who says so, live or shadow. |
| "How sure am I" (four different word sets) | `knowledge` owns one set. |
| "Is memory useful" | One memory-on/off harness (J-6318), reused. |
| DuX1 side notes | Fold into `jsondu`. Plain stores answered as well as DuX1 in the test, so argue for it on its own purpose, not on retrieval. |
| Sounds | `sound_likeness` and `real_hearing` are phases of `strings_and_sheets`. |
| Judges | One lab window for two different judge models (J-5033) unblocks several plans. It does not unblock the second-voice jobs. |

The two master matrices do not cover integration well. `dosed_coupling`, `the_consciousness_program` and `prompt_program` are in neither (`shm_spine` is in the psychology one). Nothing tests that the parts act as one mind.

## 5. Where one test answers another question

Each result is solid for what it tested. Carrying it elsewhere is a hypothesis.

| Result | What it may answer |
|---|---|
| **Sampler change on 12-10** (below) | Repetition rise, train length, witness repetition, and part of the first-person worry. |
| **Smoke-Root's name**: used in 41 of 834 thoughts when the prompt showed it, 0 of 2,189 when not | "He took it up" is often echo. Any uptake claim needs the same prompt with the item removed. An act can be echo too, because the action menu names her. |
| **A boredom felt-note raised move and world acts from 2.1% to 29.2%** in replay; naming his hands did nothing | The strongest tested lever on acting. It shows the next step only, not that he learns to choose. |
| **Shuffled pairs**: an "is this about this thought" step passed 46 of 60 real and 3 of 60 shuffled | Run a shuffled control before any judge gates anything. |
| **Small judge given a fact computed by code**: false flags fell from 73 of 98 to 2 of 98 (but it then caught only 14 of 20 planted contradictions) | Turn the question into facts first; let the model judge the remainder. |
| **A forced output format parses every time and judges no better** | Stop spending on structure in judge plans. |
| **Self-rating by forced choice failed in every arm** (two small models, one wording) | Do not build on his self-confidence. |
| **Labels and features picked memory no better than plain wording** (weak test) | Ask an arm to beat wording before building a new index. |
| **Ignition** raises the next thought's acting by little or nothing (+2.5 to +4 points) | Do not expect promotion to produce deeds. It did not measure the ignition cycle itself. |

**The 12-10 change in detail** (verified): before, the hot lane ran ollama with presence_penalty 1.5 and top_k 20. llama-server now runs 0 and 40, and adds min_p 0.05. Nobody sends the old values. Near-repeats rose from about 0.3% to about 2%, causal words fell from about 8% to 2%, and F-7041 read this as the first-person prompt. Its "before" was ollama plus the old prompt and its "after" llama plus the new one. The finding itself says the cause is not isolated, and about 110 commits landed in the same gap, so the engine is a suspect, not a conviction. No finding, decision or job mentions it.

## 6. Walls

| Wall | Where it stands | A way round |
|---|---|---|
| **He rarely finds out he is wrong** about beliefs and meanings | Maths, composition, deeds and the teacher can tell him. For beliefs almost nothing does. | Use the places with real failure: composition, deed outcomes, teacher marks. The composition retry does not show him his previous tune. |
| **No judge can say "genuine", "true" or "met"** | T4 judge says yes to real days 54% and unrelated days 39%. Tension judge 37% false. phi4 said yes 0 of 40 times. | Shuffled controls; code-computed facts; keep the rest observe-only. Whether a judge can tell hollow from specific is untested, not proven impossible. |
| **Echo looks like uptake** | See Smoke-Root. | Remove the item from the same prompt and compare. |
| **He is offered things and may not be pushed** | Hands and lookups go unused. | A state-only felt line (your D-1034 allows state, not commands). |
| **No measure of whether something helped** | Similarity "usage" tests are near chance. | With-and-without replay (needs a Du-down window). |
| **A shadow log cannot show benefit** | True by construction. Some shadows have still been promoted. | Short live trial with a kill line written first and a named owner. |
| **Events the reads wait for are rare** | 22 logged human lines in December to the 20th, against 1,674 in June. | Constructed replay cases; close reads whose gate cannot fill. |
| **Thought-born goals have no end** | A topic has no finish line. | Accept "faded" as an ending (built for pursuits, still shadow); keep "met" for deeds. |

Also unsolvable as far as anyone has found: proving a retold memory has both changed and stayed faithful; and getting him to use a named feature without a hint, then measuring it within weeks. (inferred)

**Your written tests in the two master plans.** Several cannot pass or fail today for want of an instrument. Three can be read now:

- **World never leads: fails on the code.** `comfort_call` says "you could light the fire" (1 fire on 12-06, 1 on 12-18) and a shore look says "you could pocket it" (63 seed rows, mostly his trail replaying it). Weather calls are blanked.
- **A meant thing becomes a deed or an honest "I cannot": partial.** A world refusal tells him. A hand that cannot parse or that crashes is silent. An unhanded intention is later called "the moment passed", not "I cannot".
- **Goals "he can say why": cannot be tested fairly yet.** The set-down prompt does not ask why.

## 7. Plans whose stated state is wrong

The most misleading ones. This is not the full list.

| Plan | Says | Actually |
|---|---|---|
| `deliberative_retrieval_plan` | completed | Only the observe probe exists |
| `affiliation_system_plan` | completed | Part B never built |
| `curiosity_burst_plan` | completed | Never built |
| `modulation_field_plan` | completed | Built, used only by a test |
| `curiosity_goals_dreams` | item 2 live | Returns a neutral score; not working |
| `closure_law` | independent judge decides | No judge asked; his own yes closes (your D-1433) |
| `jsondu` | S3 on hold | Door built and merged, switch off |
| `deed_reading` | nothing built | Two-of-three vote live |
| `self_asking` | nothing built | S0 and S1 done |
| `motor_system` | no research yet | Review written, changes not applied |
| `own_act_grounding` | built, off | On; flip job still open |
| `record_built_prompts` | next P0 | P0, P0b, P1 done |
| `dosed_coupling` | raised dose off; witness cup live | The reverse on both |
| `mineness_self_voice_centroid` | designed | Built and logging |
| `pec1_entity_world` | idea | Phases 0 and 1 done |
| `world_material_consolidation_plan` | filing off | Filing fully on |
| `item_recall` | not merged, off | Live |
| `DEFERRED_PLANS` | needle triage never called | Called, logging daily |
| `reasoning_battery` | job open and ready | You parked it on 12-09; a job run could pick it up |
| `two_lane_architecture_plan` | design, gated | Superseded |
| `memory_multiway_linking` | verify switch not set | Set; both named jobs done |
| `memory_as_a_service` | next: J-5563, J-5646 | Both done; only J-3432 left |
| `maths_of_mind_atlas` | grounded share rises with time awake | No longer holds (0.36 to 0.33) |
| `boredom_redirection_research` | Lehman and Stanley warn of thrashing | The paper does not say that |
| Shelf: `judgement_docket`, `investigation_deepening`, `drowsiness_phase` | waiting; nothing live; section 2 unbuilt | Closed; recap line live; built |

Also: a dozen commits marked "unmerged" in status blocks are on master. Five of the plans named for retirement in one cross-report are already in `completed/`. The `:11439` judge label on the pulse is wrong on screen.

**Two auditor findings that the second pass overturned**, so ignore them if you see them: the deed vote did not lose any walks, and the reader's "cat" mistakes come from the translator and verb list.

## 8. Decisions only you can make

In rough order of how much they unblock.

1. **The gauge review you owe (D-1421).** For now you relaxed "no readout" for his own values and said a review was owed. No job exists. 55 plan docs cite the old rule (D-0434), which still binds until you review it.
2. **D-0434's revisit condition cannot fire.** It needs a pursuit to close by "done when" and doubt to be engaged, and both paths are off or missing. Restate the condition or repair the paths. This is not an argument for adding a readout.
3. **Felt note.** D-0663 retires it once shadow data is in, in favour of a world cue that has not shown a lift. The replay tested the middle "tired" wording, which live has delivered zero times; the mild one is in 8 of about 3,800 prompts. Compare them before retiring (J-6088 is your open Stage 1 call on the cue).
4. **World lines that offer an act.** Change the lines, or change the test to say what is allowed.
5. **Has D-1334's defeater fired?** Both seats tried for the second voice are below the bar. Until you say, the deferred judge jobs have no exit.
6. **Who flips the finished shadows?** Ignition promotion and arousal-carried affect each wait on a ruling that nobody has opened.
7. **D-1440.** You cleared `literal_will` to Phase 1. Its Layer 0 classifier already decides which thoughts reach the hands (`core/dispatch.py`), but no job or build for Phase 1 gating exists and the plan still says no-go. Build it, or replace the ruling.
8. **A Du-down window** for two judge models (J-5033), the sampler replay and the memory on/off test.
9. **Things that need your hands or ears:** pair BossyBoots; try Travis-in-the-world once (and say go on slice D); read the 20 idle thoughts (J-5167); microphone for real hearing.
10. **Smaller calls:** second-look result (J-6422); whether to drop the old drill self-rating, which can only return a near-constant; whether D-1399 meant to stop study notes feeding wandering; Ramses items (J-4928); design talks on self judge, school judge and Visitor (J-5387).

11. **Revisit conditions that have tripped and nobody raised** (completeness check added this item). `lane2_the_witness` D-0427: grounded share over 7 days is 0.336 against a 0.35 floor (re-run today). Group reports also say D-0455 (world deeds per week) and D-0568 (grounded study notes) have tripped. D-0668 live weather was ruled and never built or queued. Also: D-0114 (build the `contradicts` edge once relational recall is live) has fired with no job; D-0908 (felt recall) is half met. The fall in world acting after 09-28 is not one of these: it has a tested cause and you accepted it (D-0455, 10-17).

12. **Left with no owner.** I-0208 (about 105 wrongly filed gists over 2,114 fragments; a later finding suggests accepting it). The small self-memory step after D-0185. The provenance fence and the sweep of rows memory levels never revisits. D-0293's courier rerouting (inferred stranded).

Hand-read sheets (dream night arrivals, visitor letters) may not need you: you have let Claude judge eval labels (D-1600).

## 9. What remains unchecked, and why

The late passes did every item they had listed as checkable. This is what is left.

- **Needs model calls or a lab window (the largest set).** No benchmark, replay or judge score was re-run, and no test that loads the embedder. This covers the recall, deed-reading, maker, common-ground, ask-back and challenge tests, the sampler replay, `run_regression.py`, the near-duplicate rate (J-3778) and the bare-model word baseline.
- **Needs you.** Whether you read the live closure fragments or look at the ghost panel; live checks of the composer map, letters card, BossyBoots and the outreach post; the Ramses memory layout; your 30 idle-executive picks (J-6088); a few rulings on wording.
- **Needs time.** Gates not met: strings (128 of 168 live hours), spatial tide (87 of 720), wood journeys (199 of 336), nature window (213 of 720), T4 verdicts (332 of 720), J-2656 (38 of 1,375), essay groups (0 of 3), school rungs (0 of 5), take reads (23 of 100, cannot fill while the second voice is down), name exclusion (16 of 20), investigation rows (9 of 10).
- **Was never recorded.** First cause of the server hang; why the essay lesson closed books with few notes; why the talk ledger shrank (probably data loss, cause inferred); whether anything was trained on `voice.jsonl` outside the repo; smaller items listed in `late_checks.md` section 4. The teaching figure and the finished-book question, listed here before, were answered.
- **Could not be settled from sources.** Five creature rows (two name no species; three have no usable reference). Many creature passes cover only one or two fields. Arguments of the two McGilchrist critiques, McGilchrist's own wording and the Gazzaniga description.
- **Still partial.** Outside-research citations in the shelf plans were only spot checked. Not read: `staged/jsondu.md` and parts of the three long memory and world plan docs outside their histories and status. No later read was found for J-4081 and J-4082. D-0011's allocator share was not recomputed.

One side effect to know: the audit ran some read-only tools and two test scripts, opened the HUD Monitors tab, ran one recursive grep under `data/` by mistake (stopped), and added disk load during the server outage. The creature web searches included public place names beside species names; no project or personal names.

## 10. Suggested next steps

1. Fix the small live faults in section 2, starting with the server load limit and disk space.
2. In one Du-down window, replay saved idle prompts with and without the old sampler settings. Read no December before-and-after as clean until then.
3. Add one rule to both master plans: an uptake claim counts only against the same prompt without the item.
4. Hold the gauge review (D-1421), then restate D-0434's condition.
5. Compare the felt-note wordings with the world cue before retiring anything.
6. Use composition as the first place to test "does losing teach him", and show him his previous attempt.
7. Correct the status blocks in section 7, and give unbuilt parts of "completed" plans an owner or close them.
8. Stop writing new plans that wait on a two-model verdict until there are two models.
