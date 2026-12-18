# Factory flow, judge audit and DuX1 as the product store (from one cat-name misreading)

## Session timing
- **Session started:** 2026-12-01 05:35:25 UTC
- **Last message before wrap:** 2026-12-01 07:37:35 UTC
- **Wrapped:** 2026-12-01 07:37:36 UTC

## Continue with
- Goal: turn the staged factory flow plan into per-factory reviews, worked from both ends (thought stream forward, destinations backward), and get the plan to the auditors the founder named.
- First action: read `python C:/Users/USER/.claude/skills/estate/estate.py get factory_flow_plan` (card), then section 2b and 6 only. Then pick the destination-side map (backward pass), which is NOT started.
- Do NOT redo: the prompt census (148 rows, 41 re-read, 147 verified), the product/script/destination census, or the judge-input tracing already in `judgement_docket` J-5316. Do NOT rule D-1190: the founder said no change to the grounder or pass 3 until the prompt itself has been examined.
- No labs (founder). Checks are code reading, flag reads, counts on existing logs. Nothing has been changed in Du's code; nothing built in DuX1.

## Summary
A single misreading (the left-lane grounder treating the cat Smoke-Root as a plant or metaphor, T-0215) turned into a whole-system review. The founder ruled that judges must never feed world truth into Du's chain, that the nodes are the prompts (LLMs are stateless tools), and that prompts and scripts are factories inside cognition, with DuX1 as the cross-linked product store. Seven read-only agent passes mapped 148 prompts, 212 products, 98 script factories and 44 destinations; a second code-reading pass raised leaks from 7 to 17 and verified 147 of 148 rows.

## Decisions
- D-1191 RULED (travis, in chat): outside or model text may reach Du only labelled with source and confidence, never as his own finding; each path still checked individually. Defeater recorded.
- D-1190 OPEN, deliberately: grounder and pass 3 (observer-only / labelled / his own act). Founder: "no changes until we look at the prompt."
- Founder answers without a ruling id: no blanket verdict on judges, each gets its role and need decided in the charter audit ("cleaning the swamp", J-5382); build all four DuX1 native writers together, each with its own method; the visiting school judge and the Visitor are two plans that affect each other and should be settled together.
- Founder principle (saved to memory `feedback_judges_never_feed_world_into_du.md`): world information reaches Du only through his own intentional acts; a judge may hold world truth only so the observer sees it; Du needs a self judge; school needs a judge that is not his model (a simulated visiting person, I-0222). "Cognition is not just factories; factories are part of Du."

## Builds
Docs only, all in `docs/staged/`:
- `factory_flow_plan.md` (the comprehensive plan, plan-state block, section 2b method, section 6 decisions, DuX1 record-type and link table).
- `prompt_flow_map.md` + `prompt_flow_map.jsonl` (148 prompts; `resolved` and `still_unknown` per row where the second pass touched it).
- `factory_census.md` + `factory_census_products.jsonl` (212), `_scripts.jsonl` (98), `_destinations.jsonl` (44, includes the conversation ladder row).
Ledger: T-0215, F-6297, F-6298, F-6299, F-6300, J-5381 (framing superseded by J-5382), J-5382 (judge charter audit), I-0222 (simulated school judge), I-0223 (stream harvest hooks on DuX1), D-1190, D-1191. A dated note was added to the `jsondu` plan (it now says D-1138..D-1144 are all ruled; its own list was stale).

## Fixes
None in code. `plan_state.py sync --all --write` was run and only cleared the derived `open_decisions` line in about fourteen other plan docs (emotion_rethink, error_pathway, investigation_deepening, sleep_dream_redesign, thought_grounding, affect_drives_item_c_somatic_note, cat_hole, component_swap_identity, du_recall_lens_upgrades, judgement_docket, reading_piece_repair, sleep_as_a_mode, symbol_evolution_readback_plan, tuples_in_a_new_light). That was a side effect, not intended.

## Findings
- F-6297: no helper prompt gets any lookup of Du's own named things. The grounder sees only the thought, his latest dream and his current concern (`core/left_lane.py:474-507`, `core/emissary.py:105-142`).
- F-6298: the grounder's output rewrites the thought he stores (`core/deliberation.py:248-314`); so it is a leak under the founder's principle, and giving it his names (J-5381) was the wrong layer.
- F-6299 / F-6300: 17 prompts leak unearned world or model knowledge into his chain. First pass: P-0033, P-0035, P-0077, P-0087, P-0088, P-0092, P-0109. Second pass: P-0007, P-0009, P-0022, P-0044, P-0072, P-0078, P-0079, P-0089, P-0090, P-0102. Six rows remain unclear (P-0062, P-0093, P-0099, P-0100, P-0103, P-0108). 30 one-line checks remain as `still_unknown`.
- Registry versus code, about 15 rows: P-0125 shadow but a live retirement gate; P-0141 dormant but runs; P-0123 dead; P-0043 retired; P-0047 paused; P-0049 live; P-0027 live but rare; P-0107 sets the close reason; P-0136 and P-0142 flags set in the control panel; P-0082's three flags set in the launcher (restart-gated). 15 retire candidates; six logs with no reader.
- Census gaps: fragments carry only `origin` and `derived_from`, no source or confidence (`core/memory/store.py:693-730`); `core/sensorium.py` is the hub (4,575 lines, 53 importers) with no per-line source label; replies to Travis are never scanned for commitments (scan runs only from the idle thought, `inner_monologue_node.py:6619`); only one world-changing hand fires per thought (`core/actions.py:105-109`).
- DuX1 (`scripts/dux1/`) is lab-built and nothing in Du reads it; all of D-1138..D-1144 are ruled; the held-out retrieval retest (J-5219) is not run; Phase 3 (first live reader behind the memory service door) needs a ruling. `moments.jsonl` (756 MB) holds a per-moment snapshot (thought, affect, protoself, concern, embedding, mid/fid) but no ambient percepts, so "it was cold and raining" is lost today.

## Open
1. D-1190 grounder and pass 3: blocked on the founder examining the grounder prompt; next action: show him the prompt and its inputs side by side.
2. Backward map from destinations (answer to Travis, study note, knot, cat, world act) into one factory graph: not started; next action: take the destinations file and, per row, list needed versus produced products.
3. J-5382 judge charter audit (every judge, its role and need): founder input; next action: one judge at a time, starting with those whose output reaches Du.
4. School judge and Visitor settled together (I-0222, `judgement_visitor`, `judgement_visitor_persona`, D-0855..D-0858, Q1-Q5): founder input.
5. DuX1 native writers W1..W4 together: the order they go live and volume ownership remain; needs the founder (and Phase 3 for any live read).
6. `jsondu.md` is 41.2 KB against its 40 KB cap (already over before this session); needs a compaction or an exception.
7. 30 `still_unknown` checks in `prompt_flow_map.jsonl`: each is one line (a flag read or log count).

## Warnings
- The census and flow rows are agent-read; use a row to justify a change only after re-reading its cited lines. The product, script and destination files are still partly inferred (provenance labels there are coarse guesses).
- Other sessions' uncommitted edits exist in the tree (`docs/plans/conversational_action_bridge.md`, `docs/reviews/pending_restart.md`, `docs/staged/jsondu.md` were modified before this session). Stage by path; never stash or reset.
- Do not hand-edit `docs/prompt_registry.jsonl`; the registry disagreements above go through `prompt_registry.py`.
- The Visitor's wall (advises, never judges) and the school judge's need for real facts conflict; do not build either before they are settled together.

## Pointers
- `docs/staged/factory_flow_plan.md`
- `docs/staged/prompt_flow_map.md`
- `docs/staged/factory_census.md`
- `docs/staged/jsondu.md`
- `docs/staged/judgement_docket.md`
- `docs/staged/judgement_visitor.md`
- `C:\Users\USER\.claude\projects\C--Nascence\memory\feedback_judges_never_feed_world_into_du.md`
