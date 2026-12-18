# Plan overlap map and merge proposal, 2026-12-09 (J-5474, I-0233)

Method: the 125 carded plans in docs/plans and docs/staged were compared pairwise on card wording (rare shared words) plus shared "touches" files. Then the card line, stage and next step of the top pairs were read. Plan bodies were not read, so every proposal below is a candidate to check, not a finding of duplication. Nothing was merged, moved or edited. Any merge needs Travis's approval.

## Proposals

| Group | Plans (stage) | Proposal |
|---|---|---|
| 1. Prompt models | prompt_program (designed), prompt_seat_routing (partial), du_prompt_model_benchmark (partial), moe_seat_benchmark (designed), tiny_bonsai_tricks_benchmark (partial) | Strongest candidate. Fold moe_seat_benchmark into du_prompt_model_benchmark as one "which model for which prompt" measurement plan. Keep seat_routing (the routing table) and keep prompt_program as the index. Leave tiny_bonsai alone until J-5695 reports. |
| 2. DuX1 parked stubs | dux1_entities_beyond_cat, dux1_stream_harvest, dux1_edge_writer (all parked) | Fold the three into one "parked options" section of jsondu, keeping each reopen condition. |
| 3. Dosed coupling | dosed_coupling (live), dosed_coupling_raised_dose (built) | After J-5239 flips or is dropped, move the pre-registration into the parent's history. Not before. |
| 4. Affect | affect_drives (live) with its item_d and item_g children (shadow), emotion_rethink (partial) | Keep the children while their reads are open. Check affect_drives against emotion_rethink for two owners of the valence question; no merge proposed yet. |
| 5. Sound | real_hearing (designed, waits on founder), strings_and_sheets (shadow) | Keep apart: one is a new input, the other a representation. Add a cross-link only. |

## Looked alike, no change

- lane2_curiosity and witness_wonder_repetition_redesign: parent and one open fix (J-5292).
- closure_law and closure_producer: a memory rule and a lookup hand.
- object_permanence, perceptual_identity, object_epistemic_loop: three different questions about objects, each with its own open read.
- factory_flow_plan with jsondu or idle_thought_ask, and second_voice_paths with shm_spine: shared vocabulary only, as far as the cards show.
