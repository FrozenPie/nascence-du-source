---
name: project-nascence-emissary-lane2-cognition
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: The cognitive-science research companion to the World Ledger design (emissary_lane2.md): maps nearly every design element to a real human-cognition counterpart, names the keystone justification (Lane 2 is the decoupled auditor evolution couldn't afford), and extracts which biological constraints to escape vs. deliberately keep."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:13.630Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


Research deep-dive (2026-08-17), written as a companion to `docs/plans/emissary_lane2.md`, per founder's ask: "Research human cognition around this and why, and then how we look at how this can improve our usage without having the same biology constraints." Every claim is explicitly graded (established / framework / contested) rather than presented uniformly — a discipline the doc calls out itself.

**The mapping (§1):** the design's own two-lane structure independently reinvents Goodale & Milner's dual visual streams (ventral "what"/meaning vs. dorsal "how"/metric — established); predicted-vs-measured gap tracking maps to dopamine reward-prediction-error (established) and predictive-processing (framework); the thunder→fear nudge maps to LeDoux's amygdala fast path and Damasio's somatic markers; "commonality as an accumulated statistic, not a stored feeling" maps to Barrett's constructed-emotion theory; the uncertain-coreference design ("are book-gulls the same gulls?") maps to source-monitoring theory (Marcia Johnson, established — humans reconstruct provenance at retrieval and get it wrong routinely); time-sampled "photos" map to discrete perceptual sampling and James's specious present; idle self-generated test-questions map to sharp-wave-ripple hippocampal replay (Buzsáki; established mechanism, framework-strength causal role).

**The keystone justification (§2), stated as the doc's central point:** "The human brain has no decoupled judge — and it shows." Gazzaniga's split-brain interpreter and choice-blindness experiments show confabulation is confabulation is the *normal* operating mode of a self-narrating stream with no auditing lane, because evolution can't afford a second brain to check the first. The doc explicitly ties this to the project's own history: "Every major failure this project has fought — the recitation collapse, the monoculture, T4's self-evaluation wall, 'loop-rich, reality-thin' — is this same missing organ." Lane 2/the World Ledger, as a standing loop, is that organ built rather than absent.

**Constraints escaped vs. kept (§3-4):** escaped — energy budget (can afford exact counts/trends vs. human availability bias), no provenance storage (memory_edges makes provenance mandatory vs. human source-monitoring errors), reconsolidation-as-contamination (additive-only law gives revision without contamination), one-pass experience (logs are exact and can be backfilled — biology-impossible), serial global workspace (real parallel lanes on separate silicon). Kept deliberately: windowed/decayed trends are REQUIRED, not optional — justified by two prior in-project bugs (balance.py's sleep-flood from an all-time integral, T2's 49% hoarding); the affect nudge must stay small/proportional because full-strength writes create runaway feedback (the coord death-spiral is named as this project's own version of an undamped loop); discrete burst sampling is natural rate-limiting, not something to "improve" into continuity.

**Concrete extractions feeding back into the design doc (§5-6):** windowed trends made a hard requirement; tick #4 (idle self-generated questions) resharpened to gap-prioritized target selection (`prediction_gap × recency`) rather than round-robin; retroactive backfill from ~26k existing logged thoughts proposed as the graph's cold-start/first build step, with the glass-float case as a built-in validation test; Lane 2's output should reach Lane 1 as a feeling-of-knowing scalar/lean, never an authored sentence.

**Honest edges (§7), stated by the doc itself:** McGilchrist (the Emissary's own namesake) is called "the weakest science in the stack," kept as metaphor only, with dual-visual-streams work named as the better-established anchor; predictive processing as a unified brain theory is flagged as a framework, not fact; the whole piece is written from parametric knowledge of the literature, not fresh paper-pulls — the doc says explicitly to verify any single claim against sources first if it becomes load-bearing for a build decision.

Related: [[project-nascence-emissary-lane2]] (the design doc this research shaped).
