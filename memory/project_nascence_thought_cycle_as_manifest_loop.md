---
name: project-nascence-thought-cycle-as-manifest-loop
description: "RETIRED 2026-10-18 (D-0474, travis): the Hub/Train/Bus/CompletionJudge manifest-loop reframe is superseded by closure_law (D-0423). Run 1 MIXED, Run 2 (J-2218, F-3063) template-not-routing; decomposer idea salvaged as I-0096. Earlier: stalled design doc with zero load-bearing code under core/ (verified 2026-08-23)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T04:50:38.695Z
---

DRAFT parent control-flow frame (2026-07-05, founder Travis session), treating the disease that the
old linear cycle (reflex-floor → perception → wave-2 → memory → reconstruction → reason → decide →
effector → observers → body) can only decompose an input shallowly in one pass, cannot grow its
agenda mid-flight, and — the critical gap — has a negative brake (stop because the loop is going
bad) but no positive signal that a thought is DONE. This is named as the structural face of the
[[project-nascence-capacity-to-commit]] disease: a thought that never concludes.

**Stage — corrected 2026-08-23:** STALLED, not "direct ancestor of shipped work" as previously
recorded here. A code audit ([[nascence-stale-plan-audit-2026-08-23]]) found P0 offline
replay Run 1 (07-06) came back MIXED with named fixable confounds; Run 2 was never executed and no
code for it exists. None of the load-bearing new pieces — CompletionJudge, Bus class,
ManifestItem/CargoItem — exist anywhere under `core/` (grepped, zero hits). The companion doc
`dual_memory_stores.md` this plan depends on doesn't exist. `core/trains.py` (built 2026-08-22 for
the separate, later `train_split_merge.md` plan) only borrowed the "train" naming idea, not this
plan's manifest/cargo/bus architecture — it is NOT this plan's realized descendant (independently
confirmed by `docs/ROADMAP.md:25`, added 2026-08-23). 5 open design questions in §9 remain genuinely
unresolved.

Win-condition signatures were pre-registered (§0) but never measured against real shadow data: a
measurable share of trains must complete via a purpose-satisfied judge rather than the runaway
brake; one input must demonstrably decompose into ≥2 typed sub-requests routed to different lanes
(the "2+12" worked example: arithmetic → Emissary, schoolroom association → Dreamer); identity-tagged
items must defer to idle metabolism, never resolve inline. Kill criterion: if shadow trains almost
never reach positive completion, or the completion judge can't be made decoupled/non-gameable, revert
to the pipeline.

**Mechanism (as designed, not built):** a thought = a manifest (open agenda) + cargo (typed
CargoItems, each carrying a `satisfies` link to the manifest need it fills — the load-bearing rule;
untyped cargo degrades the completion judge to "does this text look finished," the fluency trap). A
Hub/dispatcher spawns Trains (id, ledger, purpose/completion-criterion) and Buses (child fetch-errands
with a parent-train-id return address); stations READ/LEAVE/ADD against the manifest+cargo (closing
the write-only asymmetry named in [[feedback-write-only-cognitive-systems]]). Routing's first station
is a "smart thalamic gate" decomposer, tiered so an LLM (candidate: Bonsai-8B-Q1_0, resident on the
Threadripper CPU, validated in a first-test single-shot AND in Run 1 of 43 replayed turns — 91% valid
JSON, but degeneration on abstract inputs flagged as the real weakness to fix before Run 2) fires only
on genuinely new/unclassified needs; a cheap deterministic router (the existing `_thalamic_gate`)
handles routine reloops. Identity = cargo consolidated when a train completes and delivers, resolving
the axiom-injection-vs-emergent-consolidation question as two ends of one circuit rather than rivals.

Phasing is P0 (offline replay of the 43 real historic `human:` turns from `nascence.log`, Du OFF) →
P1 (completion judge, shadow) → P2 (single live train) → P3+ (concurrency). Only P0 Run 1 has actually
happened. Companions named in the doc: `dual_memory_stores.md` (the two lanes' stores, does not
exist), `cognitive_geometry.md` (the springs that route trains, itself still Phase-0/not live).

**Why:** this plan coined the "train"/"cargo" vocabulary now live elsewhere in the codebase
(`core/trains.py`), which has caused confusion about lineage — it looks like an ancestor of shipped
work but its own actual mechanism (CompletionJudge, typed Bus/Manifest plumbing) is 100% unbuilt.

**How to apply:** don't treat `core/trains.py` or `train_split_merge.md` as evidence this plan
progressed. Before any further engineering time goes into this plan, get the founder to explicitly
rule resume (run P0 Run 2) / supersede (defer to the split/merge line) / shelve (pending
`cognitive_geometry.md`) — see the plan doc's own "Current State — verified 2026-08-23" section for
the concrete next action.

Related: [[project-nascence-train-registry]], [[project-nascence-capacity-to-commit]],
[[nascence-stale-plan-audit-2026-08-23]].
