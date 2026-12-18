---
name: project-nascence-gauge-rethink
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: TAXONOMY LANDED (D-0066, 2026-08-29) — Rethinks du_pulse.py's ~50 accreted gauges (one per feature, never reconciled) into a taxonomy — regression alarm / growth tracker / one-off shadow evidence / engagement-texture. The 4-category schema is CONFIRMED and every existing gauge sorted into it; opened 2026-08-23, blocks project-nascence-du-pulse-rebuild."
metadata:
  node_type: memory
  type: project
  originSessionId: 026a3f64-d9e5-4b74-8d27-22acd0f2f8da
  modified: 2026-08-23T11:39:53.466Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**For:** `du_pulse.py`'s ~50 gauge sections grew one at a time as each subsystem shipped over two months,
with no pass ever asking what a gauge is *for* or whether it overlaps another. Concrete symptom: at least
four gauges (monoculture proxy, theme recurrence, echo-diversity, made-mind share) all look like proxies
for one underlying question — the skill's own doc admits the in-script version is "cheap" and points to a
separate script as "the real number," an implicit tell nobody's revisited it.

**The plan:** propose (not yet decided) a category taxonomy — regression alarms (obvious bad direction,
fire loudly), growth trackers (low ≠ broken, just early), one-off shadow-run evidence (kill-criteria
checks meant to be read once then retired, e.g. Lane 2's metaphor-leak rate), engagement/texture
(descriptive, no alarm severity) — plus a redundancy audit of the monoculture cluster and the ~30 "live
experiment" sub-gauges, and a question of whether each gauge's "healthy" definition should live in its
own subsystem's plan doc rather than centralized in one script with no stated opinion.

**Origin:** split off mid-session 2026-08-23 when a founder ask to fix `/du-pulse` ("old and cobbled
together... really a claude tool") grew past a simple rebuild once the actual gauge count and overlap
were investigated. Founder call: "two plans" — this one and [[project-nascence-du-pulse-rebuild]], with
this one blocking that one's severity model and JSON schema.

**Stage:** 🔵 DESIGNED, not built. Gauge-check board entry `G-0064`, severity `new`, opened same day.

Related: [[project-nascence-du-pulse-rebuild]] (the tool-side half this feeds), [[project-nascence-lane2-the-witness]]
(cited as the clean example of shadow-run evidence with pre-registered thresholds, contrasted against the
undefined severity of most other gauges).
