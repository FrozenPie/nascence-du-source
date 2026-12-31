# Late audit: the 19 shelved plans (docs/shelf/), 2026-12-20

All 19 read whole. Checked read-only against code, launcher, data/ and ledgers; no tests or models run.
**V** = verified (method in brackets). **I** = inferred. **U** = unchecked. "Doc" = the plan's own claim, not re-run.

## What differs from REPORT.md

1. **Reopen conditions already met or spent, not only golden_spiral:**
   - investigation_deepening: "when beachcombing happens again". It has: 7 P2 rows since 11-22 (six on 12-12, one 12-20) (V, data/investigation_deepening_p2_shadow.jsonl). J-3923's 10-row gate is nearly met (I: 2 earlier + 7).
   - teaching_to_synthesis: "when the gemma hub is free for J-5130/J-5131". Both ran; J-6181 then found gemma unfit (V, job_queue; F-7339 Doc). The reopen line is spent.
   - judgement_docket: plan says "D-1552 ruled" is the gate. Travis ruled it 12-15: close the experiment (V, decisions.jsonl). The plan is finished, not shelved.
   - relation_vocabulary and antigravity (D-0114): both wait on D-0022 "toward live". D-0287 made relational edge-aware recall live 09-26 (V, ledger). Travis's call whether that counts.
   - model_swap (D-0782), companion (D-0812): wait on "closure/confidence builds live and read". J-4081..J-4087 are all done (V). J-4086 is titled shadow; "live and read" U.
   - pulse_manager: "if sleep_as_a_mode's switches go live and hold, mark steps 3-4 superseded". Night mind and dormant layer are on (V, that plan's plan-state); "hold" U.
2. **golden_spiral:** J-2656 is gated on 1375 live hours, not only its 12-15 date (V, job row). REPORT's "due 12-15 and still open" is not an overdue job by itself; hours accrued U. The real stale item is the plan-state.
3. **More runs than the Shelf line lists:** investigation P0/P2 shadow and its P1 frontier line in the daily recap (core/journal.py:196, live, although plan-state says "nothing live"); idle_allocator, pulse, theta, R, speech-timing, symbol recurrence and tier-2 shadows, all writing up to 12-20 or 12-18 (V, file dates).
4. **Re-sorted Shelf row** (my judgement), Live/Part/Shadow/Design/Dead/Paper = 1/4/4/5/2/3, against REPORT's 1/3/4/7/2/2.
   Live: drowsiness. Part: golden_spiral, fragment, investigation, pulse. Shadow: idle_executive, symbol, speech, geometry. Design: companion, relation, ledger, model_swap, component_swap. Dead: lod, docket. Paper/finished lab: antigravity, teaching, substrate.

## Per plan

| Plan | Meant to do | Exists / runs now | Tests and results | Reopen condition: met? |
|---|---|---|---|---|
| in_world_companion_mind | A second small mind in Du's world; a labelled line to Claude | Nothing for the second mind (I). Composer bridge and core/companion.py exist | None | D-0812 builds done; "read" U. 1650 Super use U |
| judgement_docket | Queue deferrable judge calls, batch rule them | Census and harness only | ~11,300 rulings/week; blind-vs-blind drift 19/60 = 0.317 over the 0.30 line (Doc F-7248) | Closed by D-1552 (V) |
| relation_vocabulary | One grouping of edge words with an evidence rule | Paper. memory_edges has 13 types, none precedes/influences/causes/contradicts (V, DB read). `made_from` (52,892) and `about` (29) are not in the plan's table | P1 census 23.9% coverage; P2 closed by J-5200 (Doc) | Named reader: none found beyond `about` in core/memory_edges.py:1058 (U whether that counts) |
| speech_thought_concurrency | Measure speech waiting on thought, then decide | core/speech_timing_shadow writing; 106 human rows | My recompute since 11-20: 10 of 39 arrivals collided; median wait 89 s vs 79 s. Method: arrival inside a monologue-labelled call, wait to next voice call (I) | D-0759 (>30 s extra) not met (I). 5% kill line is exceeded, so not killed. J-2240 open; its gate counts from about 12-11 |
| cognitive_ledger | Evidence, claim, model, identity layers; claims earn permanence | Nothing; no claim table in nascence.db (V) | None | Named consumer: none found (I; DuX1 lab overlap U) |
| pulse_manager_wiring | One lane scheduler, then a wake/sleep gate | Scheduler on: LANE_ENABLED True, MAX 3 (V, core/lane_scheduler.py:30-31). No phase gate flag (V, grep). pulse_shadow still logging | 07-05 review: no contention (Doc) | T4-crowded trigger U; sleep_as_a_mode see above |
| investigation_deepening | Hand him where he was up to at a place | P0, P1 (recap line), P2 shadow | Archive repeat fixed 59% to 0% in replay; earlier picks place-blind (Doc F-2163, F-2578) | Met (beachcombing resumed, V) |
| teaching_to_synthesis | Does taught material reach him by his own recall | Lab only | Gemma applicability judge fails registered bar twice (Doc F-7226, F-7339) | Spent; no judge or labelling path is named |
| living_substrate | Do edges with mechanical history beat weights | Synthetic labs only | Spring adds 0.2-0.8 pp, under the 1 pp bar; scar beats reset 0.602 vs 0.493, synthetic (Doc F-5849..F-5856) | Founder go for a real-graph replay: none found (I). Phase-2 bridge question partly covered by recall lens 1 shadow |
| model_swap_aba | Swap the hot model A-B-A to split model from organisation | Design only; J-5475 bare-model baseline | Bare qwen explains about two thirds of the "yet" frame (Doc F-7196) | D-0782: builds done, "live and read" U |
| lod_staged_retrieval | Recall by detail level (raw/gist/theme) | Code in core/memory/store.py:2267-2300; LIVE False, SHADOW False (V). Log stops 12-09 (V) | Lab 98/113 on replayed questions; 1,229+ live pairs, 0 judged (Doc) | second_voice_judge deferral not lifted (I, via REPORT's D-1334 item). J-4278 open |
| component_swap_identity | Identity invariants under a model swap | Offline tools in docs/lab/J-5361_identity_baselines/ (V, listing) | Baselines only (Doc F-6705) | D-0782 as above; J-5759 control replay open (needs no swap) |
| fragment_carries_the_string | Sound memories keep what the sound was like | SOUND_STRING_FIELDS True; 782 rows, 26 keys, onset=tail on all 782, direction and exemplar empty (V, DB). No live reader: SOUND_COORD_MATCH and FELT_RECALL_LIVE False (V) | 11-18: coverage 100%; felt vs mood r=-0.0005 (Doc F-5078) | strings_and_sheets Object A: not landed (V, onset=tail) |
| drowsiness_phase | A felt run-up to sleep | Grace window (V, 260+ "deferring" log lines); core/drowsy.py DELIVER True; since 12-08: 8 onset, 8 fatigue_high, 7 floor events (V) | Hypnagogic read inconclusive (Doc F-3380) | No go found for 5(a). Whether delivery misbehaves: U. Plan body still calls section 2 unbuilt |
| golden_spiral_recall | Age, phase and detail as recall axes | THETA_LIVE_RECALL True (V); 1,591 theta rows in 7 days, 35% older than 14 d; R shadow 3,671 rows, 0 crowded, max last-week 57% (V) | J-2632: only a 24 h rhythm survives (Doc F-3397) | D-1167 80% clause not met (V); self-seed clause U. D-0305 was ruled 09-27 "needs more design" although the plan calls it open (V) |
| symbol_evolution_readback | Feed a symbol's changed meaning back | SYMBOL_READBACK False (V). Tier-2 log 810 rows, 0 verbatim hits (V); recurrence log writing | Lens metrics missed bars (Doc F-5538, F-5925) | J-2220: 2 beliefs with 5+ cycles (26, 6), needs 3 (V). D-1168 >0.7 metric: none known (I) |
| antigravity_proposals | Triage nine outside ideas | 6 resolved; items 5, 7, 8 not run. No drive_note (V, grep). docs_site/ no longer exists, though item 10 says it does (V) | LOD pass, compression and bottleneck killed (Doc) | Affect Item D not graduated (I from no drive_note) |
| idle_executive | One salience picker in place of coin-flips | Shadow logging: 103,472 rows, `actual` empty in all (V); log is 316 MB | Self-share gate passes; never compared with what happened (V for the latter) | D-0011 self-loop trigger U since 10-16. Plan `next` is stale: J-3698 is done, its 30 picks await Travis (Doc F-7032) |
| geometry_tuple_index | Point-in-time index over time, knowledge, memory | P0/P1 offline script; ghost world index file current | P0 killed for recall(); grade flips reversed 76.7% of the time (Doc F-0279); tuple does not predict next (Doc F-5850) | Second site over 10% near-duplicates U; J-3778 open. Plan says MOMENT_READBACK False; it is True (V, core/moment.py:253), and the recall log has no rows since 11-22 (V), cause U |

## Overlaps and answers between plans

- **Judge wall (I):** docket drift 0.317, teaching's gemma judge, LOD's 0 judged pairs, symbol's lens bar and relation's unbuilt `contradicts` all stop on the same missing second judge.
- **Already answered elsewhere:** J-4714 answers geometry's predictive targets (next state not predicted). Living substrate's bridge idea is largely recall lens 1 (Doc F-5449). KIP became memory_edges harvesters (made and `resolves` rows now exist, V).
- **Pairs that should be one (I):** component_swap already folded into model_swap; idle_executive with transport_manager's scorer; golden_spiral's phase columns with geometry's time axis; drowsiness's onset line with affect_drives Item C; fragment with strings_and_sheets.
- **Speech (I):** the extra wait from collisions is about 10 s on a 79 s base, so the serial pipeline (pre_speech_pipeline_latency) remains the larger cost.

## Stale plan text to fix (nothing edited)

docket (D-1552), teaching (reopen line), golden_spiral (D-0305), drowsiness (section 2 built), investigation ("nothing live"), geometry (MOMENT_READBACK), idle_executive (`next`), antigravity (docs_site).

## Still unchecked

- No plan's lab result or F- finding was re-run; rows marked Doc rest on the plan or ledger text.
- "Live and read" for the closure/confidence builds; whether night mind "holds".
- J-2656 live-hours count; J-3923's exact gate count; D-1167 self-seed share; D-0011 echo and self-share now.
- Near-duplicate rate (J-3778); Ramses 1650 Super use; drowsy-line quality; J-3698 founder picks.
- Why moment recall stopped logging; whether J-5765 lets J-2220's count move again.
- Whether any plan's UDMS or outside-research citations are accurate.
