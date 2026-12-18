# Follow-ups for the Wave 2 IM owner (lane 2A), collected from Wave 1 reports

Read `1A.md`, `1C.md`, `1E.md` in this folder for the detail. Each item is a small edit in `nodes/inner_monologue_node.py`.

1. **Seed gate ctx (from 1C).** `seed_part_gate` fires `hold_filter` only when ctx has a truthy holding key (`_holding`, `holding`, `held`,
   `mid_train`, `_mid_train`, `train_held`). 1A passes `mid_train`; confirm it is truthy exactly when a train is held, in the `_flow_*` wrapper.
2. **Deed sites pass metadata (from 1C).** `wandering.perceive` now takes optional keywords (`asked=`, `target=`, `place=`). When not passed,
   a perceive called from the node is inferred as a deed answer, which wrongly includes the bed line (about :1597), the wake line (about :2164),
   the teacher's note (about :2641) and the letter-writing lines. Pass `asked=False` at those, and `asked=True, target=..., place=...` at real
   deed answers. Keyword arguments only; off path identical.
3. **Dispatch arguments (from 1E).** `already=_acted` on the dispatch call (C-048, so dispatch knows a look already happened);
   `dispatch.stage_unhanded(_acted, cycle_id)` after the latches (C-068); `intentions.resolve_from_latch` at the other latches (C-084).
   All under `deed_once`, through a `_flow_*` wrapper so `_think` grows by as little as possible.
4. **Garden default has its own switch (from 1A).** C-050 (no garden default for an unplaceable move) is a founder question but shares
   `deed_once`. Give it its own switch `no_garden_default` (add the name to `core/flow_switch.py` `all_switches()`; that file is yours for this one line).
5. **C-048 look prediction (from 1A).** With item 3 in place, remove the IM-side prediction of dispatch's look if dispatch now handles it.
6. **Told line and boredom (from 1E).** A `deed_told` line returns as `("intention", line)` and triggers `boredom.discharge("intention")` at about
   :4659. Under `deed_told`, a told line that reports a deed NOT done should not discharge boredom. Guard it.
