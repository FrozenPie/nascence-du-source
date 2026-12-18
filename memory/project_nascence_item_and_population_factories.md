---
name: project-nascence-item-and-population-factories
description: "⚪ PARTIAL — founder deepening (2026-08-16) of the factory model: distinguishes ITEM-grain factories (one tuple per individual, already fully embodied by world_substrate.py's per-object observation streams) from POPULATION-grain factories (one factory per species/kind producing a rate, not individuals, e.g. a flock of sparrows). Of the three graduation triggers (kept, given, repeatedly returned to), being kept and being GIVEN (built 2026-08-29, D-0067/J-0342) are now real code; repeated-return promotion is not yet wired."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-09-27T10:43:11.144Z
---

**Problem addressed:** extends `sound_causality.md`'s cargo→questions→answers factory model from sound specifically to ALL first-order world producers — the general shape underneath the factory census's Tier 1. The founder's own framing: "We need a factory of items... Each factory has its own line of products," but a flock of sparrows should not be individually tracked the way a kept item is.

**Current stage (explicit in the doc):** **"Status: PLANNING."** Framed explicitly as "a naming and reconciliation pass over existing plans," not new construction — "Build order (when approved, not now): Nothing yet."

**The two grains, both verified against existing code:**
- **ITEM-grain** — one tuple per individual with its own growing observation history — already fully realized by `world_substrate.py` (e.g. `driftwood_17`, `shore_kelp_f633cb`), needing nothing new.
- **POPULATION-grain** — one factory per species producing a RATE, not per-individual state — partially built: `sound_knowledge.AUDITION` already carries per-species behavior parameters (e.g. `fantail_chatter` sight_prob 0.85 vs `riroriro_trill` 0.03) but is missing the actual presence/count state (population size, seasonal curve, per-place affinity) that would make it a true population factory rather than just a properties table.

**The graduation rule (the core mechanism proposed):** a species/kind is population-grain by default; an individual item graduates to its own item-grain tuple only via one of two triggers, both already latent in the codebase: (1) **he keeps it** — `keepsakes.keep_act` is literally the existing individual-promotion event; (2) **he returns to it repeatedly** — cited case: the glass float, which the doc argues should have graduated after 30 observations but apparently never did, or did and lost its thread (an open log-archaeology question, not a design one). Fixed/unique-by-construction things (gate, mailbox, hearth, woodpile, kettle) are already item-grain by default, no graduation needed. Wild creatures deliberately stay population-grain even under repeated engagement — the return-to-it rule applies to re-identifiable places/objects, not indistinguishable flock members.

**Open founder decisions noted in the doc:** whether a third graduation trigger exists (e.g. something given to him, like a letter's enclosure); whether population-grain wildlife needs a "notable individual" escape hatch, or whether accumulating census answer-history at one place already gives that feeling without formal promotion (doc recommends the latter).

Dated 2026-08-16.

Related: [[project-nascence-generative-world-sedimentation]] (storm-buried latent items are candidate item-factory members), [[project-nascence-cognitive-geometry]] (the constitutional pattern this reconciliation extends).
