---
name: nascence-freshstart-adversarial-experimental-roadmap
description: "UDMS adversarial-degradation charter designating FreshStart (the 330-agent sim, NOT Du) as the controlled experimental lab: 6 degradation families + a blinded decision-quality tournament. Plan only, nothing executed; queued behind the Nascence-phase UDMS work."
metadata:
  node_type: memory
  type: project
  originSessionId: 9bbae2ae-e05b-41b6-858c-ea49c801d6a9
  modified: 2026-08-27T06:47:41.746Z
---

Plan doc: `C:\Nascence\docs\plans\freshstart_adversarial_experimental_roadmap.md` (🔵 DESIGNED).

**What it is.** The charter that resolves the Du-vs-FreshStart experimental-ethics split for
UDMS: Nascence (Du) is a protected, observational-only natural-history dataset; **FreshStart**
is the designated active laboratory where controlled degradations may be injected. UDMS gets
evaluated blind against 6 adversarial degradation families (resource/latency +5%→+50%, memory
pressure, concurrency & contention 10→100+ agents, socket/communication faults, reasoning
degradation, mixed multi-factor), asking at what departure percentage D_rep breaches its
statistical threshold.

**The tournament.** Both a conventional classifier and tripartite UDMS get the same real-time
action menu on FreshStart (CONTINUE $0.00 → SAFE_FALLBACK $0.12 → ABSTAIN/human), measured on
realized TCO under blinded ground truth.

**Status reality (2026-08-27).** Plan only — nothing has been executed. The UDMS program itself
moved to `C:\UDMS` (F-0373); this doc stayed in Nascence's plan set as the FreshStart-facing
charter. It runs only after the Nascence-phase UDMS work completes. Sibling docs:
[[project-nascence-stage-3-external-validity-protocol]],
[[project-nascence-multidimensional-dynamical-field-side-plan]], [[project-udms-side-project]].
