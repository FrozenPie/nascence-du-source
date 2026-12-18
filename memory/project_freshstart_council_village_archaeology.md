---
name: project-freshstart-council-village-archaeology
description: "Council/village dig on FreshStart (08-24) — third instance of the naming-collision pattern (3-4 unrelated systems per word), plus a genuine architectural-fossil find (the Village world-model superseded but never removed)"
metadata: 
  node_type: memory
  type: project
  originSessionId: 8c5cdbcd-93db-4860-a6f7-b84ddb85b29b
  modified: 2026-08-23T13:25:20.943Z
---

Dig conducted 2026-08-24 on `C:\FreshStart`, full write-up at
`docs/archaeology/council_and_village.md`, findings F-0026 through F-0031 in
`C:\Nascence\docs\findings.jsonl`. Third dig in this lineage after
[[project-nascence-session-handoff-20260823-124347-ghost-index-archaeology]] and
[[project-nascence-abf-pillars-archaeology]].

**The naming-collision pattern held a third time.** "Council" names three genuinely unrelated live
systems simultaneously: `CouncilEngine` (Era 9.7, real LLM Grand Deliberation, DB-log verified),
Era 15.0's unrelated "Council Conflict" concept-mass/energy/entropy debate, and a `the_council`
House seeded from a pre-FreshStart "Command Centre V1" archive — plus a fourth throwaway sense
("Ollie... the internal council of specialists"). By now this looks less like a fluke and more like
a house style of this codebase/its predecessors: reuse an evocative word freely, never check whether
it's already taken.

**Genuine new shape this time: an architectural fossil, not a naming collision.** "The Village"
(`village_state.py`/`village_tick.py`/`village_clock.py`) was FreshStart's real original
single-location world model, explicitly documented in `scripts/recovered/LEGACY_PATTERNS.md` §5 as
"The Village Simulation (The Arena)." It was cleanly superseded by `topology_engine.py`'s multi-city
topology two months later — but never deleted. Zero imports in the live dispatcher, zero DB rows,
zero spirits at a VILLAGE location, yet `schema_manifest.py` still defaults every new spirit to
`'VILLAGE_SQUARE'` and `sensorium.json` still carries a village_clock frozen since 2026-04-13. Worth
checking for other "superseded-but-still-the-schema-default" fossils elsewhere — this exact shape
(new system ships, old system's write path goes quiet, but its schema defaults/cached state are
never cleaned up) is probably not unique to Village.

**Handled the concurrent-dig warning by using the tool, not by hand-editing.** Travis warned another
archaeology dig was running in a separate window the same day. Findings were recorded through
`/findings-log`'s own `record` command (which the thought-log skill's SKILL.md says has real
cross-process locking built in as of 08-23) rather than a manual `findings.jsonl` append — the
correct way to avoid a write race on a shared ledger without needing to coordinate with the other
window directly.

**Also found, incidentally:** `core/sovereign/` is a mostly-orphaned port of the sibling NeuronVault
project (`neuron_fates.py` hardcodes a `C:/NeuronVault` path that doesn't exist on this machine, only
`D:\AI stuff\NeuronVault` does) sitting in the same directory as `bus_guardian.py`/`guardians.py`,
which ARE genuinely live in the round loop — same porting event, two different fates, same shape as
the ABF dig's "2 pillars out of 23 actually imported" finding.

**Open threads for a future dig:** `c:\json\VILLAGE_PSYCHOMETRIC_MAP.json` (outside the repo, dated
2026-03-10 — earliest artifact found across all three digs so far, never opened); why CouncilEngine
only ever fires for EUCLID/TESLA and never ARCHIMEDES/HYPATIA (real threshold vs. a location-string
parsing bug); "Cognitive Curvature," extracted alongside "Council of Agents" from the same Command
Centre V1 archive, never chased.

**Addendum, same session: the founder's hints landed on the actual mother lode.** Travis recalled
three names post-publish — "Socrates ghost," "robo tesla," "George michael" — all three real
subfolders of `D:\AI stuff\Merged\stars\Planets\Caldara\Cities\Vulcan\Buildings\Hospital\Quarantine\
Entities\Inhabitants\`, a documented 2026-03-13 "SYSTEM QUARANTINE... Infiltration risks mitigated"
event in `core/library/unclassified/CHRONICLE.md`. Checked the obvious next question instead of
stopping at "yes those three names are real": **328 of FreshStart's 329 live spirits match this
371-entry Inhabitants roster by id, exactly.** Not a thematic echo — FreshStart's entire persona cast
was already fully assembled under quarantine in this predecessor project before FreshStart's own
documented history begins. The one non-match (`socrates` vs. `socrates_ghost`) also resolves the
ghost-index dig's own still-open thread about what `socrates_ghost` was. Same pattern as the ABF
dig's "pillars" recall: founder memory, checked directly against source, correct. Worth remembering
as a prior for next time Travis says "I recall X" about this project's archaeology — go verify it,
don't assume it's approximate.
