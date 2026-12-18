# .jsondu: a data format for Du's records, staged from three GPT rounds

## Session timing
- **Session started:** 2026-11-20 08:08:54 UTC
- **Last message before wrap:** 2026-11-20 08:49:34 UTC
- **Wrapped:** 2026-11-20 08:49:35 UTC

## Summary
The founder brought three rounds of a GPT conversation proposing a Du-native data format, working name `.jsondu`: typed blocks with their own ids, relations as records, and overlapping "brackets" that group records without owning them. Each round was checked against the live stores and folded into a new staged plan, `docs/staged/jsondu.md`. Nothing was built; Phase 0 is queued as J-4544.

## Decisions
No `/decide` entries were opened or ruled. The founder gave these directions in chat, and they are quoted or noted in the plan. They are not in the decision ledger, so a later session that needs them as rulings should open them with `/decide` and ask him for the defeater.

- **It is a real format with its own files.** I first recommended a record model over the existing database instead of a new format. The founder rejected that: "I want us to take the new data format more seriously."
- **Writers do not change.** The models and existing code keep producing JSON; scripts convert to `.jsondu`; it must always convert back to plain JSON; undo points on some changes.
- **The 2026-11-20 Windows crash is not this plan's problem** ("cant do much about that").
- **"UDMS itself" is the geometry engine.** Asked whether "UDMS" in GPT's text meant Du's tuple geometry or the UDMS project at `C:\UDMS`, he chose UDMS.
- **Design it so Du can use it live eventually, "maybe if useful".** Live use still needs a ruling (plan Phases 3 and 4).

## Builds
- `docs/staged/jsondu.md` (new, staged, stage `designed`). Section 3 is the format: one JSON record per line, record kinds block, rel, bracket, member, rev, checkpoint; an author on every record; a checksum per line; a rebuildable sidecar index. Section 3.5 is the relational layer from round 2 (assess, pattern, concept blocks, rule-defined brackets, UDMS as the engine with `.jsondu` as the contract between the two projects). Section 3.6 is round 3 (space, geom and measure records, a typed times map). Section 6b is the design-for-live-use list. Section 8 holds the open founder questions.
- Ledger: T-0162 (promoted to I-0178), I-0178 (promoted to plan `jsondu`), I-0179, I-0180.
- Jobs: J-4544 (ready, Phase 0 build, lab only), J-4545 (needs input, three questions), J-4546 (needs input, two questions, the first now answered).

## Findings
- **F-5294 (verified).** Du's 2026-11-11 dandelion hypothesis (`inf_garden_plant_dandelion_b443_1794339815_4`) is stored nested inside its object in `data/world_substrate.json`. The 13 thoughts within ten minutes that name the dandelion sit in `memory_fragments` with 0 edges each. Objects, observations and hypotheses are not endpoint kinds in `memory_edges`. This is the concrete case the format answers and the first worked example for Phase 0.
- **F-5295 (verified).** Store inventory: 126 `.db` files (9.8 GB), 648 `.jsonl` (4.2 GB), 378 `.json` (330 MB) under live `data/`. `memory_edges` is already a typed relation table (28,160 rows, 11 edge types) and `part_of` carries 1,872 membership edges.
- **GPT's round 2 leaned on data that cannot support its headline experiment.** The experienced tuple (`data/geometry_tuples.jsonl`, about 1.4 KB a row) describes Du's situation (place, weather, body, affect, sounds), not the structure of an idea. A concept's footprint is computable from it; a structural analogy (who transmits what to whom) is not, because nothing in a tuple carries roles. Roles exist in world engine event records; for thoughts a model would have to extract them.
- **Mining world records mostly rediscovers the engine,** so every result needs the engine-rule baseline of I-0148.
- **The live geometry is thinner than the vocabulary.** `core/mapping_census.py` lists 12 spaces, all discrete. Continuous spaces with real axes are sound (six), affect (eight values) and body (three). Geometry beyond a point exists only in sound (string, ribbon, mix). The 2026-10-31 perturbation sweep (`docs/lab/geometric_perturbation_sweep_2026-10-31.md` line 132) found all ten experienced coordinates behave as labels.
- **Concept-like records keyed by a word already exist:** `symbol_tablets` (329 rows), `symbol_centroids` (6 symbols), `memory_themes` (37). They are the first material for a footprint experiment.
- **UDMS has a maths library kept for Du-data analysis** (`C:\UDMS\core\math\`, six modules), an evaluation harness, and eight verdicted trials on Du's data, several null or not helpful. Its snapshot of the tuple file was 25,035 rows when the live file had 171,723 (F-4042).
- GPT's round 3 citations (cognitive geometry sec 2.1, the six-axis sound string, the per-coordinate triple, the SOLID/BRANCH box rule, the trial verdicts) were spot-checked and hold.

## Open
1. **Phase 0 build (J-4544, ready).** Spec, converters for `world_substrate.json` and the memory database (read-only), five real examples starting with the dandelion, round-trip test, undo demonstration, size ratio. The job briefing predates rounds 2 and 3; the plan's latest note adds one space volume (the 12-space roster plus sound) and the F-2017 ribbon as a geom example. Next action: run J-4544 in a fresh session, reading plan sections 3 to 3.6 first.
2. **Founder questions, J-4545.** Which changes get undo points; one JSON record per line or a custom bracket syntax; whether the name stays `.jsondu`. None blocks Phase 0 (defaults are in the job).
3. **Founder question, J-4546.** Question 1 (what "UDMS" means) is answered: UDMS itself. Question 2 is open: for analogy between thoughts, accept model-extracted roles as lab-only candidates, or keep mining to world event records. The job still lists both; close or re-word it when he answers.
4. **UDMS internal space inventory.** [OPEN] Neither GPT nor this session read UDMS source beyond module names. It is owed before UDMS is wired to the format. No job filed yet.
5. **The four maths bugs from the November UDMS audit (F-4028..F-4042).** [OPEN] Not checked whether they are fixed; the plan requires that check before any `core/math` module is used.
6. **Plan maintenance pass.** `plan_maintain.py --session` was started at wrap and ran past ten minutes in the background; confirm it finished and that `jsondu` appears in the plan index.
7. **Founder directions are not in the decision ledger** (see Decisions).

## Warnings
- Do not re-argue format versus record model; the founder settled it. My cautions are kept in plan sections 3.5 and 3.6 and are my reading, not his rulings.
- The plan's Phases 3 and 4 (any live reader in Du, any store becoming `.jsondu`-first) need a founder ruling. Phase 0 touches no live store and writes nothing under `data/`.
- Script-found concepts, candidates and assessments must never reach Du (D-0434); the author and status fields exist to make that separable.
- One `job_queue.py add` failed mid-session with a Windows access-denied on the atomic replace (another window was writing). The store was checked intact (4,545 rows parsed) and the retry succeeded as J-4546.
- Nothing from this session was committed at the time of writing unless the commit line below says otherwise.

## Pointers
- `docs/staged/jsondu.md`: the plan.
- `core/memory_edges.py`: the existing typed relation table the format generalises.
- `core/mapping_census.py:45`: the 12-space roster.
- `docs/staged/tuples_in_a_new_light.md`, `docs/staged/strings_and_sheets.md`, `docs/plans/cognitive_geometry.md`, `docs/plans/udms_du_capability_trials.md`: the prior work GPT's rounds draw on.
- `C:\UDMS\core\math\`, `C:\UDMS\docs\plans\udms_lens_atlas.md`: the UDMS side.
- Memory: `project_nascence_jsondu.md` (the rulings, written mid-session).
