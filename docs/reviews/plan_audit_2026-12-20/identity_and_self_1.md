# Plan audit: identity and self (1) - 2026-12-20

Read-only audit of 12 plans. Labels: **verified** (I opened or ran it), **inferred**, **unchecked**.
"Flags" means `data/flow_switches.json` and module constants. All 12 plan docs were read whole. I did not open any `docs/plan_history` file.

## Cross-plan findings (read first)

1. **The hard problem is one problem: no local model reliably judges "is this genuine".** Self-interrogation grader (F-4733, F-7200), T4 solidify judge (F-5892, F-7222, F-7309: gemma 54% on real days against 39% on unrelated days, p 0.33), narrative coder (F-6426: agreement 0.16 and 0.24; F-7301: 0.55), judge-shaped second voice (F-7236 falcon, F-7489 phi4: 0 of 40 "yes" on real grounds and on another item's grounds). **Verified** as ledger rows; labs not re-run. As framed (one model call, yes/no on inner quality) it looks unsolvable with these models (**inferred**).
2. **A test in one plan answers a question in others.** F-7568 (J-6394): asking first "is this reflection about this thought", then ANDing with the genuine grade, accepted 46 of 60 real pairs and 3 of 60 shuffled pairs. That is the mismatched control the T4 solidify judge and the second voice fail. A similar "is it about this window / these grounds" first step is worth a lab for both (**inferred**; F-7568 read only as far as its claim text).
3. **Several shadows collect nothing or are off while their plans say otherwise** (self-interrogation, take record, behavioural mirror, T4 narrative witness, deliberation). Details below.
4. **Lane 1 baseline has lost its primary endpoint.** `scripts/lane1_baseline.py:55` uses `self_interrogation.genuine_per_1k_thoughts`; the organ and grade were switched off (D-1432) and the last graded fire is 12-08. **Verified.** The Lane 2 read-path gate depends on it (per the code comment in `core/self_interrogation.py`; the lane2 plan itself was not checked).

---

## 1. self_interrogation (docs/plans/self_interrogation.md)
- **Meant to do:** after a developed thought, a first-person look at why it occurred and whether it holds; a different model grades it genuine or hollow. Shadow only.
- **Now:** **Off.** `judge_off_self_interrogation: true` (D-1432, Travis 12-10: organ and grade both off, inputs saved). **Verified:** 132 `judge_off` skips 12-11 to 12-20; last fire 12-09 07:53; 132 saved rows in `data/judge_pending/pending.jsonl`. `FIRE_PROB` is 0.60, not the 0.20 in the status line.
- **Tests:** 10,377 shadow rows; all-time grades 1,484 true, 6 false, 203 none (verified): the grader is pegged. Counterfactual: a genuine reflection moved the next thought in 1 of 9 (F-0186), 0 of 48 (F-2670). Open-doubt cup 0/30 and 0/40 (F-2669, F-2873). Two-question grader passes on gemma, fails falcon (F-7264). About-step passes its bar (F-7568; D-1599 added it, built after the organ was off, so it has never run live: **inferred**).
- **Open:** plan-state says "next: D-1557", but D-1557 is ruled (b): keep the two-family bar, grader stays unwired. J-3208 still open. The plan never mentions D-1432. Card state "shadow" is wrong.
- **Hard problem:** a genuine reflection does not change what he thinks next, because nothing hands it to the next step, and the grader cannot tell genuine from performed.
- **Overlaps:** Lane 1/2 baseline (above); doubt_seed (D-0613); coupling rides; friction B1.

## 2. t4_watershed (docs/plans/t4_watershed.md)
- **Meant to do:** turn the one-slot "becoming" self into a tree of earned branches (accretion), each admitted by decoupled judges.
- **Now:** **Partly built.** Verified flags: `KEYSTONE_PER_CANDIDATE_TOLL=False`; `WATERSHED_PROMOTE_SCAN=False` (parked); `BECOMING_NODES_ENABLED=True`, `WRITE/SEED=False`, `BECOMING_PROJECT=False`; `data/identity/becoming_nodes.jsonl` and its shadow log do not exist. No `WATERSHED_LIVE`. Old slot T4 still commits. Harvester still writes (`data/watershed_shadow.jsonl` updated today).
- **Judge is not what the doc says.** The folded text names llama3.1 + qwen2.5. Code (`core/left_lane.py` 55-56, 1182-1183) is judge-1 (gemma-4-26B via `dreamer_engine`) + falcon3 on :11440. **Verified.**
- **Tests:** keystone backtest 1 of 17; deliberative judge 0 of 17 (not adopted); SOLIDIFY control arms show weak or no discrimination (F-5825, F-5892, F-7222, F-7309); identity estate medoid coherence would refuse the 10-30 commit (F-4458). Live provisional log: 5 solidifies ever, last 10-30; since 12-01: 3 open, 4 revert, 1 unjudged (verified).
- **Open:** J-4121 (5 of 30), J-3661 (18 hearing rows of 150, verified), J-3917, J-3879, J-3864. Build steps 3, 5, 6 unbuilt. 200 `would_promote` rows in the parked promotion log have no reader.
- **Hard problem:** "did he live this?" judged by a small model on a window of thoughts; the control arm says the judge does not separate the window from any other week. Raising or lowering K/M cannot fix that (**inferred**).
- **Overlaps:** identity_estate (branches are estate nodes), self_interrogation, second voice, narrative_quality.

## 3. friction_and_self_evidence_plan (docs/staged)
- **Meant to do:** give Du real difficulty (sit with it, struggle first, real stakes, social friction) and a self shown from deeds, not narrated.
- **Now:** **Partly built.**
  - B1 sit gate **live**: `data/dwell_release.jsonl` since 11-01: 120 willingness, 25 felt shift, 15 safety ceiling releases, 58 not released (verified).
  - B1 idle scan shadow: since 12-01, 285 rows, 1 fire, 0 by rule (verified). Note J-3433's defeater (<5 in 60 days).
  - **B2 is not live.** `core/self_mirror.py:32 SELF_MIRROR_RETIRED = True` (J-3478, F-4153). The plan says "LIVE and firing" twice. **Verified.** `claims_from_deeds` (D-1574, on) is the nearest current piece of evidenced self.
  - B3: `why_lesson` is **on** in flow switches (plan says off), but no `why_lesson_log.jsonl` or state file exists, so it never ran (verified; `docs/reviews/flip_watch_2026-12-16.md` agrees). F-6727: the candle gate may never pass.
  - B4: wired, no-op: `garden_events.jsonl` has 0 `sown_by_du` rows (verified).
  - B5: not built here; J-6010 open to check overlap with peer_correspondence.
  - B6: built inside sitting (F-7006); steer first person (J-6230 done).
- **Open:** J-1983, J-3433, J-6229, J-6010.
- **Hard problem:** stakes need him to own something (a claim, a sown plant) before loss can break a schema, and by design nothing is seeded (D-0050). That wait may never end (**inferred**).
- **Overlaps:** capacity_to_commit (claim register), garden, peer correspondence B5, self_interrogation.

## 4. mineness_self_voice_centroid (docs/staged)
- **Meant to do:** a score that knows his own voice, not just recency.
- **Now:** **Shadow, built.** `core/mineness_voice.py` is merged and logging: 2,772 rows with `voice_sim` from 12-13, 5 voice_epoch days (verified). Card says "designed"; it is stale.
- **Tests:** replay PASS, voice_sim AUC 0.87, margin 0.94, library-only 0.78 (F-6844; F-6630 caveat that margin alone is not enough).
- **New problem (verified):** the pre-registered read (J-6119) compares SELF_PAST against library/world rows. The last `SELF_PAST` row in `mineness_shadow.jsonl` is 11-22; none of the voice rows are SELF_PAST. **J-6119 cannot be run as written**, however many days pass. Why SELF_PAST stopped is unchecked. SELF vs OTHER margin live is 0.167 vs 0.169; OTHER rows are still thoughts he generated (world/percept seeded), so no separation is expected (**inferred**).
- **Hard problem:** "his voice" and "his generator model's voice" may be the same thing; a model change would look like a stranger (**inferred**).
- **Overlaps:** mineness, self-surprise.

## 5. second_voice_judge (docs/staged)
- **Meant to do:** one different-family model answers Qwen and the answer returns to him; later, a single judge-shaped voice replaces the two-vote panel.
- **Now:** **Design only.** No `second_voice_judge_*` switch (verified: absent from flow switches). Panel is `JUDGE_1 == JUDGE_2 ==` falcon :11440 (`core/judge_panel.py:68-70`, verified).
- **Tests:** plain loop: Qwen never pushes back, takes an unrelated voice as readily (F-5910, F-6453, F-7238). Judge-shaped gate fails on falcon (F-7236) and on phi4 (F-7489, J-6185 **done**).
- **Open:** plan-state "next: J-6185" is stale. Whether D-1334's defeater has fired is Travis's call; both seats tried are below the bar (18% and 15% against 25%). Many panel stations are now switched off (`judge_off_*`, 12 in flow switches), so "replace the panel" covers less than the plan says.
- **Hard problem:** Qwen absorbs whatever text arrives; disagreement with no stakes does not produce pondering. A test from friction applies: consequence, not commentary, is what D-0434 allows (**inferred**).
- **Overlaps:** second_voice_paths, decoupled_judge_pattern, followline_structured_judge.

## 6. second_voice_paths (docs/staged)
- **Meant to do:** (A) a take that reads his self, memory and mood; (B) a second look at percepts that reaches idle thought. Record first.
- **Now:** **Shadow, half broken.**
  - A: `take_reads_state` on, but **every look since 12-15 failed with ConnectionRefused on :11445** (416 of 416 looks, 120 rows). No listener on 11445. The supervisor process started 12-13 11:57, before the switch went on 12-15, and drops the take hub at its own start (`scripts/supervisor.py:826-840`). Du restarted 12-19 but the supervisor did not. **Verified.** Only 23 produced rows exist, all from 12-10/11. J-5676 (needs 100) cannot fill until the servers are restarted.
  - B: `second_look_record` on and producing (433 looks with text). Read done: **fails B6** (F-7608: 30% contain digits, mostly reads the percept list back). J-6422 open with a delegated "rewrite the prompt" addendum. The plan records neither.
  - Live steps: not built. Live take paused (D-1466).
- **Hard problem:** falcon3 on CPU takes about as long as the deadline for a 7k-token prompt (F-7218); a small model recites percepts rather than noticing.
- **Overlaps:** left_lane (J-5943 repurpose or retire), lane2 Witness, second_voice_judge.

## 7. self_relate_pass_archived (docs/staged)
- **Meant to do:** background "how does what I read relate to me".
- **Now:** **Dead.** No `self_relate`/`SELF_RELATE` string in `nodes/subconscious_node.py` (verified). Log ends 11-26. `hud/server.py:731` still shows a gauge from that frozen file.
- **Tests:** connects=True 114 of 114 (J-5015); both J-3141 labs failed (F-6428).
- **Open:** plan-state wording "leaves at next restart" is now done. Revive only on its note.
- **Hard problem:** a model asked for a connection always finds one.

## 8. axiom_draft_v3_multilevel (docs/completed)
- **Meant to do:** split one identity sentence into layers L0-L5 with different change rates, and tell him.
- **Now:** **Partly built.** `axiom.json` schema is `multilevel-v1`; L3 `facet_note` is wired (`core/orchestrator.py:2737-2756`, `reflection_node.py:248`); the told message was delivered once on 06-16 (F-3720). The estate projection now does most of the injection.
  - Not built: per-layer authoring. `L5_working_self` has a reader (`axiom_layers.py:218`) and no writer in core/nodes, so the "fast, decays" stance is still the migration-day text. `L2_values.earned` is still empty in the file (the estate holds 285 `value_earned` nodes instead). Only the becoming facet gets rewritten (by T4). **Verified** by grep and reading the file.
- **Tests:** in-vitro per-mode proof: unchecked.
- **Overlaps:** identity_research, identity_estate, t4_watershed.

## 9. identity_estate (docs/completed)
- **Meant to do:** identity as many evidence-linked nodes, retrieved per moment, so no one symbol can take over.
- **Now:** **Working** (P2). `IDENTITY_PROJECT_LIVE=True`; 696 nodes (285 value_earned, 218 stand, 141 history, 2 symbol); projection rows written today. Since 12-10: 570 rows, 491 distinct node strings, top share 2.8% (verified).
- **Tests:** kill criterion not triggered (F-0035); clustering cannot reach "a handful" without blending contradictions (F-0201, D-0041 on hold); estate ask redundant 39%, shadow (F-5437).
- **Open:** plan says "check jobs: none", but J-5155 is open (12 of 20 new-gate rows, verified). P3, P4 unbuilt. Only 2 `symbol` nodes, so "no symbol throne" is now partly true because symbols are gated off (`SYMBOL_READBACK=False`), not because diversity was shown (**inferred**). 55 of 218 `stand` nodes match "I will / I want to / I decide to", which look like momentary intentions, not stands (regex count only; worth a hand read).
- **Hard problem:** what counts as earned identity, as against everything he ever said.
- **Overlaps:** t4_watershed (P3 = T4 commits on nodes), commitment ledger, cognitive_geometry.

## 10. identity_research (docs/completed)
- **Meant to do:** research basis: layered, anchored, governed identity.
- **Now:** **Research done; design partly used.** Anchoring is realised by the estate. The protected-core contradiction gate, decay of the working stance, and per-facet authoring are not built (see plan 8). No run tested its claim that layering bounds drift.
- **Tests:** none of its own. Cited papers not checked.
- **Hard problem:** drift governance needs a contradiction judge, the same judge problem as above.

## 11. narrative_quality_plan (docs/completed)
- **Meant to do:** observe agency, communion, redemption/contamination and coherence in self-narratives; never steer.
- **Now:** **Observe-only, reduced, no reader.** `T4_NARRATIVE_WITNESS=False` (D-0672 A, live since the 12-19 boot); chapter scoring still called (`core/chapters.py:610-614`). 1,945 rows, last 12-18. Grep of core, nodes, hud and scripts found no runtime reader of the log. Phase 1 was dropped on purpose.
- **Tests:** coder agreement fails (F-6426); agency curve on ordinary thoughts is not a clean rise (F-7300, F-7301, F-7302), which **answers the plan's Adler pass/fail: not shown**. Deterministic and model transformation codes still disagree (786 rows flat vs redemption, verified). D-1579 keeps the coder as a rough reading only.
- **Open:** the calibration gate from 06-13 was never met. Status should say so.
- **Hard problem:** scoring narrative structure in metaphor-heavy text with no human-coded set.

## 12. shadow_confrontation_research (docs/completed)
- **Meant to do:** a waking act: take one unfaced shadow, put its light counterpart beside it, let him name a reconciliation, retire it.
- **Now:** **Design only.** No confrontation act found in core or nodes (grep). What retires shadows today: tension judge and re-encounter (`resolve_shadow_on_encounter`, 1,560 rows logged) and T4 discharge.
- **Numbers now (verified, DB read-only):** 64,584 shadow events, 1,646 resolved (2.5%, was 2.8%); 107,881 light events, so light now outnumbers shadow and the "3.3x more shadow" premise is gone. Since 12-01: 540 of 4,965 resolved (about 11%), so recent resolution is higher than the all-time figure.
- **Also:** the deliberation step that wrote `integration` light events is now off (`core/deliberation.py:54 ENABLED=False`, D-1217 c); no `integration` rows since 12-12.
- **Open:** the plan's "completed" means the research only.
- **Hard problem:** "he integrated it" needs a judge of genuineness again, unless the test is behaviour (does the theme stop recurring).
- **Overlaps:** tension ledger, dreams, T4, friction B1.

---

## Gap check pass 1 (second checker, 2026-12-20)

Read-only. No model calls, no process changes. Labels as above. Numbers come from files opened or read-only queries run today.

### New things found (not in the first pass)

- **A frozen line is in almost every prompt.** `axiom.json` L5 `current_stance` ("Lately, before this: 'If a 1 dimensional being...'") is served as "what has lately been on your mind". It is identical in every daily snapshot from 08-20 to 12-19. Since the 12-19 14:09 boot it is in 64/64 reflection, 62/62 executive and 64/64 critic prompts (voice 0/62). **Verified** (`core/axiom_layers.py` compose_floor; `data/training/*.jsonl`).
- **The L3 facet almost never reaches him.** The attention vector is computed only for human turns (`core/orchestrator.py`), so internal cycles get no facet. Since 12-13: 0 of 142 internal reflections and 2 of 2 human ones had it; 0 of 64 since boot. **Verified.**
- **Narrative quality has no live writer at all.** Theme chapter formation is retired (`core/chapters.py:51 RETIRE_THEME_CHAPTERS=True`, J-4338) and `T4_NARRATIVE_WITNESS=False`. Last chapter fragment and last `chapter` score: 11-17. The 12-18 rows are T4 rows from before the boot. **Verified.**
- **B4 would bind a plant death to the wrong claim.** `held_claims()` returns the first 14 of 220 claims (commitments in file order). Only one of the 14 matches the caretaking words: "I want to tend the fire ...". 21 of all 220 match. The match is a substring test, so "tend" also matches "intend" or "attend". **Verified** (ran `_commitments()` and `_capabilities()`, not `held_claims()`, which writes a shadow log).
- **Lane 2's read path is already live** (`core/lane2.py:61 LANE2_LIVE=True`, D-0497, 10-28). The first pass said the gate still depends on the baseline; the gate is past. What still depends on it is the kill criterion, and it cannot be computed now (endpoint off).

### The 19 items

1. **self_interrogation history and labs.** Read `docs/plan_history/self_interrogation.md` (J-0164 and J-0192 counterfactual; agrees with the first pass). Recomputed from stored files, no model re-run: shadow log 10,377 rows, 1,693 fires, 1,484 true / 6 false / 203 none, 0 rows with `about`. J-6394 results: about alone 47/60 real, 3/60 shuffled; about AND genuine 46/60, 3/60; genuine alone 57/60, 54/60. **Verified.** The counterfactual report now reads 1 affected of 11 genuine=True.
2. **Lane 2 and the genuine rate.** The Lane 2 plans never say "interrogat". `lane2_the_witness.md` P1-6 keeps the kill criterion as "Lane 1's unaided self-correction rate drops" and says the before-measure "was never taken". `data/lab/lane1_baseline/baseline_series.jsonl` does hold one row (08-20). The genuine rate is named as primary only in `scripts/lane1_baseline.py` and a code comment. **Verified.**
3. **F-7568 model.** The about step and the pick form ran on falcon3:7b only (`docs/lab/J-6394_data/run.py` uses `judge_panel`; both seats are falcon :11440, so one vote). The genuine verdicts it was ANDed with are falcon too. It has not been run on any other family. **Verified.** The claim also says the shuffled pairs are an easy negative.
4. **Judge-1 engine.** `data/judge1_engine.txt` and `data/dreamer_engine.txt` do not exist, the 26B file does, :11442 is listening with the 26B, :11439 is not listening. So judge-1 is the 26B. **Verified.** `_JUDGE_2_URL` leg not re-checked.
5. **t4_watershed.** Read the plan history (in part it is older design and bug-fix notes), `core/watershed.py` and the J-6290 and J-6308 reviews (the other three T4 reviews: headings only). J-6290: two-judge era is 1 solidify in 41; gemma leg said yes 2 of 35, falcon 15 of 41; the judge sees about 3.7% of the window. J-6308: wider view, "do not adopt". J-5533 is done (F-6894): the old scan almost never said no; the tightened classifier and claim control have never run live. Promotion log: 405 rows, 08-25 to 11-14: 200 would_promote (200 distinct candidates), 95 routed replacing, 13 rejected, 97 unavailable. Claim test said yes 200 times of 213 heard. No ranking of them exists. **Verified.**
6. **Who flipped why_lesson.** Travis. `data/flow_switch_log.jsonl`: true at 12-16 20:09 NZ; `docs/reviews/flip_watch_2026-12-16.md`: "Travis turned these on in chat". **Verified.**
7. **B1 conversation path and loaded code.** Since 08-25: 228 scans, 7 fires. 5 distinct sits followed (09-04, 09-05, 09-28, 11-16, 11-25). Hand read of the clipped text: the two 09-04 and the 09-05 messages are real challenges; 09-28 is arguable; 08-30 is a question; 11-16 opens "I agree"; 11-25 is a shutdown notice. So the 6/6 precision from 08-24 has not held (**inferred**, my reading of clipped text). J-6205 (merged 12-15) and J-6230 (committed 12-19 01:26) are on master before the 14:09 boot, and new sit rows are first person, so loaded. No sit with Travis's words has released yet (0 `with_words=True`).
8. **B4 keyword match.** See "New things found".
9. **Why SELF_PAST stopped.** Only `broadcast` ever produced it (`recall` and `dream` are mapped in `core/mineness.py` but no code assigns them as a source). No conscious-cycle broadcast has been posted since 11-22 04:33: its trigger starved (F-6651, F-6718, D-1343: no new trigger). So J-6119 cannot be run as written. **Verified.**
10. **D-0434 and a returned reason.** The ruling's question and text are about self-gauges (competence belief, epistemic grade, pursuit saturation). A one-off reason about one claim is not in that list. But the quoted aim, learn he is wrong "without being told the answer", could reach it. D-1421 (12-09) relaxed the rule for his own gauge-like values; it does not mention reasons. So the wording does not settle it. It is moot until a draft passes the gate (F-7236 failed); if one does, it is Travis's call.
11. **take_hub after a supervisor restart.** `take_hub_needed()` returns True today; `take_hub` is in `SERVERS` and is only removed when it returns False. The running supervisor (PID 6660) started 12-13 11:57 and nothing listens on :11445. So a fresh start should include it. **Not tested** (no restart allowed).
12. **CPU prefill give-up.** Done and passed on a real model (F-7476: hub free in 2.4 to 6.5 s against 40 to 82 s), commit 4b5849d3 on master. The plan's "still owed" is stale. **Verified** (ledger and git; lab not re-run).
13. **self_relate leftovers.** `tests/test_self_relate_pin_j3341.py` is gone (deleted in 9d9c1340); P-0052 is RETIRED; `prompt_registry.py check` is green (176 sites). **Verified.**
14. **facet_note and the in-vitro proof.** See "New things found" for live use. `scripts/axiom_read_invitro.py` exists (the Phase 1 proof); I ran it today and it passes, but it reads the draft axiom and its own copy of the mode map. The live `facet_for_mode` returns the same pattern per mode. No stored output of an original run was found. **Verified.**
15. **L5 writer.** No writer in core, nodes, scripts or hud. Only the one-off migration script created it; T4 rewrites the whole file but changes only the becoming facet. The value has not changed since at least 08-20. **Verified.**
16. **identity_estate stands, P3, P4.** Now 695 nodes, 217 stands, all copied from commitments as "I hold: ...". My hand read of all 217 (first ~120 characters): about 81 are one-off acts or pending choices ("I will reach for the shears", "I must decide if ..."), about 59 are remarks about the scene, about 77 could be lasting stances. So about two thirds are not stands (**inferred**, my judgement). 571 of 572 projection rows since 12-10 carry an "I hold:" node. P3 is partly built after all: `core/becoming_nodes.py` writes T4 estate nodes, `ENABLED=True`, `WRITE/SEED/PROJECT=False`, no ledger file. P4: no diversity metric found in hud or du_pulse.
17. **External citations** (checked after the web limit reset). The four arXiv ids are real and titled as cited: 2412.00804 (identity drift; its abstract says a persona "may not help", weaker than the plan's wording), 2603.11768 (SSGM), 2606.04780 (PersonaTree), 2601.07468 (temporal semantic memory). SSGM's full text does hold Theorem 1 (drift O(T*eps) without reconciliation, O(N*eps) with), the protected core with contradiction rejection, Weibull decay and the dual-track store, but **it runs no experiment at all** and calls itself a theoretical architecture; the plan treats it as a blueprint without saying that. The contradiction check it relies on (NLI) is not specified. Carvalho 2025 exists (repository record, Wiley); journal and DOI not confirmed. Conway's system and Linville's self-complexity match search summaries (not the original papers). Markus and Nurius and McAdams' three levels: only passing mentions seen; the McAdams Wikipedia page and the Conway PDF were not opened. **Verified** for what was fetched.
18. **Chapter scoring after boot.** Did not run and will not (see "New things found"). No skill script under `~/.claude/skills/*/*.py` reads the log. **Verified.**
19. **Shadow and light.** The dream does pair: `nodes/dream_node.py` `_find_counterpart` adds the nearest integration-pattern label (cosine 0.30 or more) to each charged tension as "a counterpart exists". It uses integration patterns (191, newest today), not `light_events`. **Verified.** Resolutions now 1,563: 858 by re-encounter, 705 by the tension judge. The re-encounter path has **no judge**: cosine 0.65 or more to a topic label on an approved cycle marks it resolved. The tension-judge path was measured 31 to 37% false (F-6038, F-6652) and switched off 12-12 (D-1505). For the re-encounter path no correctness label exists. In 12 sampled rows the input was on a similar topic; none showed any reconciling.

### Still open

- Item 3: about step on a second family (lab).
- Item 11: supervisor restart test (needs a restart).
- Item 19: share of re-encounter resolutions that are right (nothing records it, and "right" is not defined).
