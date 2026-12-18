# Judge charters, part B (P-0106 to P-0147, 27 judges) - 2026-12-01, J-5382

Rows: `charters_B.jsonl` (one JSON line per judge). Read from the code, no model run. Builds on judgement_docket
(J-5316): nothing here re-classifies blocking vs deferrable.

## Verdicts

| Charter | Judges |
|---|---|
| rewire | P-0109 |
| keep (explicit live role) | P-0117, P-0125, P-0128, P-0131, P-0141 |
| merge | P-0107 into P-0141 |
| retire | P-0111 |
| observer_only (already so) | P-0106, 0108, 0110, 0112, 0114, 0118, 0119, 0120, 0121, 0122, 0123, 0124, 0126, 0129, 0130, 0134, 0135, 0146, 0147 |

## The one breach

**P-0109, Lane 2 prediction judge** (verified). The panel compares the Witness's guess with the ambient world tuple
(`core/lane2.py:1359-1390`). A `broke` verdict places a cup (`core/coupling_rides.py:791-808`) and the idle seed gets
"Something that seemed settled about the {topic}, {when}, turned out not to hold. Nothing more is known about it than
that." (`nodes/inner_monologue_node.py:378-385`, `:4008-4012`; `LANE2_LIVE = True`, `core/lane2.py:59`). A judge
verdict on world state Du did not earn reaches his chain, the world nominates a topic, and the line has no source or
confidence. D-0497 ruled it live, so the change needs the founder.

## Live gates that are defensible (no world truth, his own text on both sides)

- P-0117 same-lesson: only an explicit `true` skips the pole gate (`core/guidance_learning.py:864-871`).
- P-0125 achieved-retirement: a real gate (`core/commitment_ledger.py:75`, `:641-645`), registry says SHADOW.
- P-0128 set-down: accepted note rests the goal (`core/goal_offer.py:616-637`).
- P-0131 closure gate, enforce (`core/closure_gate.py:50`, `:198-205`); a lookup yes also writes a memory fragment
  (`core/closure.py:508-544`). Template wording not read: check it carries source and confidence.
- P-0141 poles-met: decides light event, shadow event or nothing (`nodes/dream_episode/after_dream_extract.py:89-94`,
  `nodes/dream_node.py:750-777`). Founder question: may a panel verdict create a light event.

## Cuts on text a judge reads (11 judges)

- P-0106 `core/guidance_behavior_judge.py:120`
- P-0107 `nodes/dream_node.py:836`
- P-0108 `core/social_cognition_shadow.py:262-273`, `:288-293`
- P-0110 `core/lane2.py:1695-1696`, `:1757`
- P-0111 `core/lane2.py:2353` (and whole entries dropped to fit, `:2328`)
- P-0114 `core/left_lane.py:822`
- P-0118 `core/judge_panel.py:861-863`
- P-0120 `core/voice_fidelity.py:120-122`
- P-0124 `core/ground_grade.py:123`
- P-0125 `core/commitment_ledger.py:582-583` feeding `:496` (a LIVE gate reads a 300-character stand and deed)
- P-0131 `core/closure_gate.py:98`

## Registry labels that do not match the code (for the lead to record; I ran no ledger tool)

- P-0125: SHADOW in the registry, live gate in code.
- P-0141: DORMANT in the registry, `DREAM_COLLISION_ON = True` (`nodes/dream_node.py:205`).
- P-0135: SHADOW in the registry, `shadow_check` has no caller in `core` or `nodes` (built, never wired).
- P-0119: SHADOW in the registry, no runtime caller (script-only tool).
- P-0123: built, flag off (`nodes/subconscious_node.py:382`), no owner named.
- P-0134: flag True in code, comment says "default OFF" (`core/stand_deed_link.py:43`).

## Other notes

- P-0107 and P-0141 judge the same dream ending on collision nights; P-0107's label changes nothing
  (`core/dream_rest.py:90`). One judge is enough.
- P-0121: `faithfulness_status()` has no caller; an unsupported refinery insight is still written and read by him.
- P-0124 exists only to measure the grounder leak (F-6298); it goes when the grounder is rewired.

## Unverified

Prompt bodies not re-read for slices: P-0119, 0121, 0122, 0123, 0126, 0130, 0135, 0146, 0147 (marked inferred in the
rows). Script readers of P-0108 come from the flow map. Whether `climate_engine` reads the witness coords live, the
closure fragment template, and whether T4 reads dream light events were not opened. Live flag state of the running
process was not checked (`data/` flags are not read here).
