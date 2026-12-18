# Percepts: the forward pass from the world into Du (2026-12-01)

Files: `percepts_lines.jsonl` (32 line families), `percepts.jsonl` (6 streams). All `file:line` read in code unless marked inferred.

## Worst losses first

1. **No percept line carries a source, and memory keeps none of the text.** `scene_line` joins up to 14 clause families into one string (`core/sensorium.py:3757-3852`). The moment row holds the thought only (`core/moment.py:130-134`); the context tables hold numbers (`core/memory/store.py:1304-1322`). Six partial sidecars exist (wandering_log, thermal/light/smell shadow logs, scene_extra_ledger, look_render_ledger, comfort_calls), each with its own key, none with `mid`.
2. **Unearned world truth reaches him.** `_world_arrival` has no location gate (`core/sensorium.py:4483`, `:4564`): garden milestones, the frost and the storm wash-up pointer land in the trail as "(you notice)" wherever he is. `world_calls` (`:2942-2982`) tells him indoors what is happening outdoors, in the idle system prompt. The study line states the weather with the curtains drawn (`:3615` vs `:3757`), a misplaced work he has not looked for (`:3755`), a woodpile count (`:2576`), and a distant cat via garden sight-lines (`core/cat.py:2571`). The school clock moves him and narrates it as his (`nodes/inner_monologue_node.py:3520-3522`).
3. **Answers to his own looks can be lost.** Look and deed answers go through `wandering.perceive` into a deque of 6 (`core/wandering.py:38-41`); `render` shows the last 4 (`:458`); a human exchange clears it (`:80`). The only durable copy is cut to 140 characters (`:105`).
4. **Consume-once clauses are spent by the wrong caller.** Voice, Executive, nature_study and composition each call `scene_line` (`nodes/voice_node.py:117, 302`; `nodes/executive_node.py:139`), so transit narration and dosed showings can be eaten before the idle prompt. Executive and Voice render the scene twice for one reply.
5. **The moment source tag is guessed.** `_moment_source = "percept"` is set at five sites (`inner_monologue_node.py:4085-4165`) but `moment._SOURCE` has no such key (`core/moment.py:37-40`), so it falls to a keyword heuristic (`:56-68`). Same for `letter`, `reading`, `frontier`.
6. **Conversation looks are done for him.** A keyword map on Travis's sentence calls `look` (`core/orchestrator.py:656-672`) and Executive is told "you just looked".

## How a line can carry source and a moment key without changing the prompt

- `mid` is `uuid4().hex[:16]`, minted inside `moment.record` (`core/moment.py:129`, `:168-175`), after the thought; `fid` is the stored fragment id (`inner_monologue_node.py:6244`); `own_moment_mid` is stamped by `stamp_own_moment` on the inner-thought fragment's two context rows (`core/memory/store.py:387-408`, called `:6550`). So at render time no moment id exists yet.
- `state.cycle_id` is not a substitute: it is minted only in `new_cycle` (`core/schema.py:921-923`, called `core/orchestrator.py:537`), and no idle code calls it (inferred: idle thoughts share one).
- Proposal: `moment.reserve_mid()` plus optional `record(mid=...)`. A new `core/percept_ledger.note(family, engine, line, place, standpoint, earned_basis)` buffers rows in process; renderers call it where they already hold the facts: `scene_line` before its return (`sensorium.py:3852`), `wandering.perceive` (`wandering.py:111`), `soundscape.percept` (`:2560`), `thermal/light/smell.percept_shadow` (they already log line + place + standpoint, `thermal.py:494`), `world_calls` (`:2982`), `comfort_call` (`:3162`). Returned strings stay byte-identical.

## The single hook (I-0223)

Two one-line calls in `_think`, each to a helper in `nodes/idle_thought/`:

- **Capture:** directly after the prompt join, `nodes/inner_monologue_node.py:4475-4479`, beside the existing capture helper at `:4510`. In hand: `seed_parts` (every user-prompt part, ordered), `_sysp` (system text holding world_calls, world_steer, comfort_call), `_scene`, `_trail`, `state.cycle_id`, `self._moment_source`. Alone it gives whole strings with no family; with the `note()` buffer it gives labelled rows.
- **Bind:** directly after `_mom.record`, `:6543-6550`. In hand: `thought`, `_inner_fid`, `_own_mts`, `_mom.current()["mid"]`. Flush the buffer to `data/percepts_by_moment.jsonl` and stamp `own_moment_mid` on this cycle's sound/thermal/smell fragments.

Caveats: the retry loop (`:4511`) reuses one prompt; a cycle that returns early (essay, `:3538`) must drop or flush the buffer unkeyed; tick events arriving between thoughts belong to the next moment.

## Needs the founder

- Stop unearned lines (world arrivals, world_calls, weather behind curtains, misplaced-title note)?
- Exempt look answers from the 4-of-6 trail limit and the clear on speech?
- Keyword-started conversation looks: keep, or offer only?

## Not checked

Light channel body; care_package, wrist_device, image_engine clause bodies; place event pools; flow counts; whether Voice v2 is live.
