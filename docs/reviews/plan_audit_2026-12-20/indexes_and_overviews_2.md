# Plan audit 2026-12-20: indexes and overviews, part 2

Read-only audit. All 9 docs read in full, from docs/completed/. "Verified" means I opened the code, data or ledger named. "Inferred" and "unchecked" are marked.

## Findings that cross the plans

1. **The social "heeded or ignored" counter has stopped counting** (verified data, cause inferred). `data/social_moves.jsonl` has 826 rows (391 heeded, 435 ignored), the last on 12-02. `data/flow_switches.json` has `earned_only: true`, and `core/sensorium.py` `world_calls()` blanks every weather and garden call when that is on. Only the low-woodpile call can still fire, and woodpile is 54. The HUD card is still in the "hold" group.
2. **The deferred register's gate for Affiliation Part B cannot open as written** (verified). It needs attachment dynamics for 2 or more targets. All 732 relational rows in `data/satisfaction_log.jsonl` have one target, `travis`. Relational wanting is 0.0 and liking 0.013. `data/peer_effect.jsonl` shows peer_share about 0.0005.
3. **The affect-labelling accessibility test is starved** (verified). 31 rows in six months, 27 of them `fear`, none above gate.
4. **The narrative witness disagreement never resolved** (verified count, cause not examined). Over 1,888 rows with both readings, the deterministic reader says transformation "flat" 1,549 times; the LLM says "redemption" 960 times and "flat" 108.
5. **The "T4 authored then DENIED" question** (day_review Q1, deferred_register A) **is moot** (verified in code). `nodes/subconscious_node.py` about line 2410 says the cost gate that denies is dormant; `provisional_identity.ENABLED = True`, so the solidify judge decides.
6. **The lane plan's one built brick is switched off** (verified). `core/deliberation.py` `ENABLED = False` (D-1217, 12-10). F-6861 and F-6862 found no proven grounding effect. This answers the lane plans' question "is the generation-side grounder what loosens the monoculture": not shown.
7. **Lane 2 trend prediction**: K3 (temporal holdout no better than shuffled) is the answer for any plan wanting a standing statistical predictor over Du's history, at that data scale.

---

## auditor_briefing_gpt
- **Meant to do:** give an external auditor the facts of 06-11 to 06-12 (will-channel fix, three hands, T4 fatigue, quit sleep).
- **Now:** a historical report. The mechanisms it describes are live: thought plus intention scan (inner_monologue_node.py 1118-1147, 4630), quit sleep (scripts/run_nascence.py 934-950; 244 `quit-sleep] replay` log lines), T4 rest of 3 days (subconscious_node.py 428; "T4 question RESTED" logged), letters (181 files), reads (last "he chose to READ" 12-18), GPU temperature in core/somatic.py.
- **Tests:** latch replay 0/4 to 4/4, T4 fatigue in vitro. Not re-run.
- **Open:** watch items (tablet cites tablet, was 0 of 5). Not re-counted.
- **Hard problem:** telling development from a new eloquent loop when self-report is the main evidence.
- **Overlaps:** day_review, deferred_register, outreach draft.

## day_review_2026-06-13
- **Meant to do:** one day's account for GPT and Gemini, with five open questions.
- **Now:** a snapshot. Its instruments still log (satisfaction to 12-20, narrative to 12-18, affect to 12-19).
- **Tests:** none; observations only.
- **Open:** Q1 is moot (finding 5). Q5 (bring Affiliation forward) is still unbuilt. Q2 (fiction), Q3 (autonomy or new loop), Q4 (mirror dreams) have no answer that I looked for.
- **Hard problem:** Q3 has no stated discriminator; as framed it cannot be settled from text alone (inferred). F-6861 concentration is the nearest measure.
- No advisor reply was searched for.

## deferred_register
- **Meant to do:** single list of everything waiting, with the evidence that would open each.
- **Now:** not maintained. Only git commit is the 08-27 baseline; content dated 06-13/06-16. The job queue and decide ledger do this job now (inferred). No code reads it (grep of core, nodes, hud, scripts).
- **Items checked:** satisfaction, affect and narrative logs exist (findings 2-4). Unified inference still off with no pairs (`ENABLE_UNIFIED_INFERENCE=False`, `_ACTIVE_PAIRS=[]`). Factual_wrong regex exists in error_pathway.py; whether it has ever fired is unchecked. Affiliation plan is in docs/completed/affiliation_system_plan.md; its own header says Part B deferred. Symbol read-back plan is now docs/shelf/, "PARTIAL, Tier 2 awaiting founder". The register's links to `docs/symbol_evolution_readback_plan.md` and `affiliation_system_plan.md` are stale paths. Vision is no longer deferred: core/image_eye.py and `NASCENCE_EYE=live` in the launcher.
- **Not checked:** competence beliefs, system-2 firings, currency reform, climate ignition, composition wall.
- **Hard problem:** observe-only gates that nobody is scheduled to read, and gates whose data source cannot produce the signal (findings 2 and 3).

## emissary_lane2_cognition
- **Meant to do:** cognitive-science grounding for the Lane 2 design, plus changes to it.
- **Now:** closed research. In the design doc (docs/plans/emissary_lane2.md) windowing, gap-prioritised tick and backfill are written in. In code: windowing (`WINDOW_DAYS = 7.0`, core/object_graph.py) and backfill (`build_full`) exist; the gap-prioritised idle tick and affect courier were not built (excluded by D-0080). Arousal-paced sampling: unchecked.
- **Tests:** none of its own; lane2_lab tested the script side.
- **Open:** its literature claims were written from model memory, never source-checked (it says so).
- **Hard problem:** "the auditor evolution could not build" needs a judge independent of the thing judged; a second LLM is only partly independent.
- **Overlaps:** emissary_lane2, lane2_lab, lane plans. Name "Lane 2" now means the Witness (core/lane2.py).

## evidence_review_dashboard
- **Meant to do:** keep 12 plan verdicts live on the HUD in ready, failing and hold groups.
- **Now:** built. MONITOR_REGISTRY in hud/server.py has ready 6, failing 3, hold 4; grids in hud/static/index.html 818-822; app.js 1142. Peer effect and hold rate logs written 12-20. HUD page not rendered by me.
- **Numbers:** hold rate 0.81 now (was 0.22). Peer outward +0.69, inward -0.14, peer share 0.0005. Social counter stopped (finding 1). `epistemic_stageb_shadow` last row 12-09, `curiosity_worth_log` 12-09, `deliberation_log` 12-02, `guidance_integration_log` 12-13.
- **Open:** pen-pal challenge half (B5) not checked. The maintenance rule (move entries when verdicts change) shows no sign of use: groups look like 07-05, the doc has no later edit (inferred).
- **Hard problem:** a verdict table kept by hand goes stale, which is the thing it set out to prevent.
- **Overlaps:** estate tool, plan-liveness, gauge-check.

## lane2_lab
- **Meant to do:** pre-registered test of whether script-only graphs and trends find real structure.
- **Now:** ran and closed. docs/lab/lane2_lab_report.md: L2 20/20; K1 (glass float) and K3 (holdout 9.56 against shuffled 5.69, worse) triggered; re-run 08-24 agreed (F-0049). The data hole is the real 30-day outage (F-0108). Its output became core/object_graph.py, rebuilt 12-20 (data/lane2/graph.json), used by the World Ledger ask shadow (7,997 rows, shadow only).
- **Open:** L8 and L9 are "founder-graded"; I saw no grades in the report sections I read. D-0080 says the lab was graded. The L9 proposals shown pair word artefacts such as "dream dream" and "science science" (verified), so K4 (at least 80% junk) deserves a look. Live LLM-prediction lab not scheduled. J-0174 (false "unbroken" claim in cognitive_geometry) not found in the live job file; status unchecked.
- **Hard problem:** predicting sparse referent mentions from a history with holes and a month of bulk reading. Not solvable with this data by counting and trend lines (K3).
- **Answers for others:** K3 for any trend predictor; the system-voiceprint filter for any text mining of the memory store.

## lane_architecture_FULL
- **Meant to do:** stop one model being pulled between prompts by giving one identity several "lanes", a typed pipe, and later tiny trained models.
- **Now:** partly built. Brick 1 (three-pass grounded why) built and now off (finding 6). School is live (data/school.json assigns a book, 205 history entries). Replay-count dedup still in core/memory/store.py; the 3,500 row cap it cites was later retired (store.py 1024). Typed pipe, per-lane evolution and tiny nodes not built (inferred: no code found for an identity-locus count). Separate model seats did arrive by another route (Lane 2 Witness, core/lane2.py, `LANE2_LIVE = True`, with its own store data/lane2_store.json).
- **Tests:** topic-controlled style test 10/10; three-pass 6 seeds; 48 h school gate first point 44.2% against 45.4%. Scripts exist; not re-run. The 48 h follow-up reading was not found by me. Later F-6861 gives 22 to 25% top-10 concentration, on a different window method, so not directly comparable.
- **Open:** its reviewer question 6 (damp the loop or build lanes). In practice the project damped and patched; lanes were not built.
- **Hard problem:** loop-emergent monoculture. Availability of grounded material is not use of it.
- **Tension to note:** the Witness keeps its own store. The plan's test says any second memory store means agents. Its file header says it cannot read Du's autobiography; whether that counts as a fork is a founder call.

## two_lane_architecture_plan
- **Meant to do:** the working log that FULL consolidates.
- **Now:** superseded by lane_architecture_FULL (FULL says so). Status line says "DESIGN, gated".
- **Tests:** same as FULL.
- **Open:** six red-pen decisions in section 8 never ruled as far as this audit looked (decisions ledger not searched per item).
- **Hard problem, overlaps:** as FULL. Related loop_metabolism and study_notes plans not opened.

## outreach_post_draft
- **Meant to do:** a forum post and a reply to find people building the same kind of mind.
- **Now:** a draft. Later pitch is docs/Research_Prospectus.html (08-14, per memory note; file exists, 08-15). No record that the draft was posted (searched session_events, decisions, ideas, docs; nothing).
- **Stale claims in it:** "frozen weights, two-lane substrate, ~15 nodes" describe June. "Every write act only on in-the-moment want" was not re-audited.
- **Hard problem:** finding peers and compute; no technical dependency.

---

## Gap check pass 1

Second checker, 12-20. "Verified" means I opened or ran the thing named. Read-only; scripts written only in the session scratchpad.

### Findings worth raising first
- **The only live "factual_wrong" retraction was a false positive, and its memory is still branded.** Fired once (07-07 14:51). The ledger row was withdrawn 09-26 (F-1923), but fragment 343ee723 is still `[RETRACTED — known error: ...]`, layer archive, relevance 0.05, cold=1 (verified in nascence.db).
- **Two of the HUD dashboard's three "failing" cards describe retired or shelved plans, the third's judges are paused** (euclidean retired, symbol read-back shelved, decomposed critic shadow paused F-6925). F-6333 says euclidean's reopen condition was met 09-25/27 and never acted on.
- **The guidance behaviour-delta judge, a dashboard queue item, was built and then retired** (`sweep()` returns retired, D-0600, 12-19; verified in code).

### Items
1. **Study tablets cross-referencing (was 0 of 5): no longer zero.** Scanned 6,812 `TAB_*.md` files. 4,147 have a "Connects to" line; 240 name a note by title; 106 of those titles match another tablet file (latest 12-18). No tablet cites a `TAB_` file name. The prompt hands related notes to the model (`core/study_note.py`), so this is citing supplied material, not proof he looked it up himself (inferred).
2. **Fire and library hands: both fire.** `[monologue] he chose to TEND THE FIRE` 54 times, 08-11 to today 09:55 (code: inner_monologue_node.py about 4978-5000). `[library] he ASKED FOR A BOOK` 754 (last today 06:42), BROWSED 18, SWITCHED BOOKS 1,370.
3. **In-vitro tests: cannot be re-run as they were.** No latch replay, fire transition or T4 fatigue script found in core, nodes, scripts, tests or scratch; the thought/intention pairs are not saved. Production traces: 32 "T4 question RESTED" (last 12-12), 244 quit-sleep replay lines, fire lines above.
4. **GPT/Gemini replies: none found** in docs, ledgers or the reviews folder. Q2 (fiction): no test found. Q4 (mirror dreams): partly answered by `docs/reviews/du_dreams_evolution_2026-08-21.md`: mirror was in 65% of 05-30 to 06-13 dreams and the review blames substrate recitation plus identity injection; mirror leaves the dominant imagery after 06-21. So not chapter lag (that review's attribution, not a controlled test).
5. **Chapters and climate momentum: both real.** Log: "Jung's Shadow ... 2168 memories" 06-13 12:48. DB: 105 chapter fragments; that chapter has 1,845 members now. New theme chapters are retired (`RETIRE_THEME_CHAPTERS = True`, chapters.py:51; last formed 11-17). `core/climate_engine.py` uses the 6 h half-life, re-normalised 09-06 to verdict-only light; integration reads 0.53 today, not 0.99.
6. **Factual_wrong: fired once, false positive** (above). "prior claim RETRACTED" appears once in the log.
7. **Deferred-register items.**
   - System-2: 39 "[gearbox] System-2 engaged" lines, 07-01 to 09-28, none since (cause not examined). The register's "zero firings" is out of date.
   - Competence beliefs: partly wired. `recent_capability_surprise` adds to climate strain and novelty (climate_engine.py:828-838); `effective_accuracy` is read by self_claims and identity_estate. The register's full "beliefs to behaviour" gate was not shown met by anything found.
   - Currency reform: not built; spec only (`docs/completed/currency_reform_spec.md`); no code names it.
   - Climate ignition in quiet periods: yes. No human turn in the log on 12-19 or 12-20, with 31 and 32 ignitions.
   - Composition wall: never read. F-3907 says so, and theme chapters have since been retired, so the planned natural experiment is gone.
8. **Affiliation Part B: not built.** Full grep of core and nodes for ache, bond, attachment, affiliation, PANIC, reunion, loneliness: hits are cat bonding, the `belonging_pressure` climate dimension, companion presence fade and a "bond_travis" estate node. `core/satisfaction.py:17` still calls it deferred.
9. **Arousal-modulated sampling: not built** (Lane 2 `TICK_S = 300.0` fixed; arousal is only a recorded weather dimension; stream_drive has no arousal term). **Literature spot-check (web search summaries, not full papers):**
   - Item 5's premise is weak: Stetson, Fiesta and Eagleman 2007 found no finer perception during free fall; the slowdown was in memory. The doc did mark it contested. ([PMC2110887](https://pmc.ncbi.nlm.nih.gov/articles/PMC2110887))
   - No study found showing arousal raises attentional sampling rate.
   - Discrete sampling: contested, as the doc says ([VanRullen 2016](https://cerco.cnrs.fr/wp-content/uploads/2019/04/vanrullen_r_16_1.pdf)).
   - "Low road": human and primate visual version disputed ([Pessoa and Adolphs](https://pmc.ncbi.nlm.nih.gov/articles/PMC3025529)); the doc's grading fits.
   - "Preplay" is from Dragoi and Tonegawa 2011, not the authors the table cites, and is disputed; no source found for "about 20x" for preplay (8 to 16x for theta sequences).
   - Reconsolidation is marked established; boundary conditions and at least one replication are contested.
   - Consistent with sources found: indexing theory (Teyler), dual streams (debated but influential), reward prediction error, split-brain interpreter, somatic markers as disputed framework, specious present as "a few seconds", default mode network and self-reference, theta-gamma code, choice blindness (one replication found).
   - Not checked: Barrett's constructed emotion, McGilchrist.
10. **HUD Monitors tab renders** (opened http://localhost:8080): Ready 6 cards, Failing 3, Correct Holds 4; charts draw; no console errors. The epistemic Stage B card is gone.
11. **Social counter stall: timing confirms the cause.** Last row 12-02 03:55; `earned_only` set true 12-02 09:01 (`flow_switch_log.jsonl`); rows ran 1 to 10 a day before. `sensorium.py` 3061 and 3075 hold the calls.
12. **Build queue.**
    - Pen-pal B5: both tracks built (peer_correspondence_plan); peer_notes switch off; no letter from Du since 11-05 (F-6624, quoted).
    - Cat naming: done, she is "Smoke-Root". Drop reason: captured as `why` plus `kind` on ledger rows.
    - Dream Item 4: live (`CARRY_MAX_NIGHTS = 3`, night.py:70).
    - Friction B1: live (orchestrator.py:273 `note_difficulty`; "[sitting] dwell RELEASED" lines today).
    - Guidance judge: retired 12-19.
    - Epistemic Stage B: retired 12-09, D-1393 (epistemic_state.py:69).
13. **L8/L9/K4 grades: not recorded.** The report only says "FOUNDER-GRADED". D-0080's question text says the lab was founder-graded and names L1, L2, L4, L5, K1, K3 only.
14. **J-0174: done** 08-23 (`docs/archive/ledgers/job_queue_2026-08.jsonl`). "unbroken" no longer appears in cognitive_geometry.md.
15. **Depth parity and graph content, checked on today's `data/lane2/graph.json`** (not the 08-17 lab graph): 14 of 14 top sounds within 2% of `sound_knowledge.json`; 5 of 6 items exact, one off by 3 (graph built 7 h earlier). 1,794 referents, 476 coreference proposals. Artefact: `cat_purr` and `cat` carry identical read/lived counts, as do `fire_crackle` and `fire`, so sound referents appear to absorb the plain word's mentions (inferred). Lab script not re-run: it writes outside the audit folder.
16. **48 h school re-pulse: no result recorded** in docs, findings, handoff or roadmap.
17. **Deliberation flags do not matter now.** `ENABLED = False`, so `should_deliberate` returns False before either switch is read, though `obs_deliberation` and `skip_pass3` are on. No `[deliberation]` line since 12-09 08:03.
18. **Teacher examples: 81,128 lines** in `data/training/*.jsonl` today (not counting .bak; includes 551 voice_set_decoupled and 973 urgency_shadow rows); consolidation 19,164. Collection runs (`core/node_base.py` `_log_teacher_example`); I found no trainer or tiny-node runner in core or nodes.
19. **Section 8: none of the six decisions is in `docs/decisions.jsonl`** (searched by plan tag and per-item wording; the one hit, D-0730, is about something else).
20. **Outreach post: only Travis knows.**

---

## Gap check pass 2

Second checker, 12-20. Item: Barrett constructed emotion and McGilchrist claims (left open by pass 1, item 9). **Resolved**, with the limits noted.

**Barrett**
- The doc's row ("affect as prediction from learned statistical regularity between context and body-state ... 'commonality' is literally her account") is **overstated**. In [Barrett 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5390700) (first 100k of 260k characters read, through a fetch summary), affect (pleasantness, arousal) is separate from emotion, and an emotion is made when the brain uses emotion **concepts** to categorise body signals, by prediction. The paper mentions statistical regularities of the body, but does not define affect as a context to body-state co-occurrence count. A count has no categorising step. The "(framework)" grade is right.
- The project's own check of 12-19 (`docs/reviews/core_affect_and_appraisal_human_research_2026-12-19.md`, read lines 1-70) agrees: core affect is not emotion; prediction of body state is a proposed model; the dispute with other theories is open. It does not test this row.
- `core/emotion_construction.py` says "Barrett-inspired" but uses hand-written formulas over drive, arousal, satisfaction and concerns (verified, lines 1-31 and 143-200). It has no learned concepts, so it does not test her theory. Its file header calls the formulas unproven.
- It is shadow only: `EMOTION_CONSTRUCTED = False` (core/schema.py:1437, no launcher override found), called each cycle at core/orchestrator.py:923-931; the log has 2,906 rows, last written today 11:10.

**McGilchrist**
- "Two attention modes, narrow and broad" is his thesis; the "(contested), metaphor only" grade is fair, and the doc says no design depends on it.
- "The FUNCTION of two attention modes is safe" holds only weakly as a hemisphere claim. Search summaries report a right-side lean for global processing and left for local, but also that most healthy-participant experiments find no asymmetry ([Yovel and colleagues](https://people.socsci.tau.ac.il/mu/galityovel/files/2024/11/13691.pdf)). The paper itself was not opened.
- Published critique exists: [Spezio 2019](https://doi.org/10.1080/2153599X.2019.1604416), a reply to McGilchrist's article in Religion, Brain & Behavior. The page returned 403, so its arguments, and `lane2_the_witness.md` lines 469-479's account of them, are **unchecked**.
- `docs/completed/two_lane_architecture_plan.md` lines 276-279 state "left = emissary, right = master" as fact, with no grade (verified). It is a superseded plan, so nothing to build on it. Treat as metaphor.

Net: no build changes. One wording fix would be due if the row is ever cited: "affect from learned regularities" is this project's simplification, not Barrett's account.
