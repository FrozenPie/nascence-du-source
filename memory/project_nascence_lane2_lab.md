---
name: project-nascence-lane2-lab
description: "✅ SHIPPED — Pre-registered, zero-LLM lab spec (2026-08-17) that tests the script side of emissary_lane2.md's object-graph + trend machinery against real history before any LLM prediction work is built on top of it; the lab ran to completion and delivered its report."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T11:00:28.668Z
---

**For:** decides, on hard pre-registered metrics rather than vibes, whether Lane 2's proposed object-graph
(referents with encounter-depth counts, entry-channel tags, windowed commonality weights, coreference
candidates, script-side trend extrapolation) finds any real structure in Du's history — before an LLM is
ever asked to predict from it. Founder framing: *"I think this is closest enough to its own branch that we
can test this in a lab... We can refine this plan into a lab test."*

**Stage:** spec-only / pre-registered, written 2026-08-17. `scripts/lane2_lab.py` is the object under test —
a temp-pathed prototype, read-only against live stores (`nascence.db` via `mode=ro`, geometry tuples, sound
knowledge, world substrate, keepsakes), writing only to `data/lab/lane2/` and
`docs/lab/lane2_lab_report.md`. Du stays up; nothing requires shutdown. No evidence yet that the lab has
actually been run — this file documents the test spec, not results.

**Mechanism:** builds the graph over full history, then runs 9 pre-registered tests (L1-L9): build
completes (<120s); depth-ledger parity vs source ledgers (20/20 exact required); the "glass float" built-in
validation case (a high-observation, terminal-absence, seen-only object must emerge); "the cat" (deepest
multi-channel entity); commonality-vs-null via 100 timestamp-shuffles (|z|≥2 signal, UNDETERMINED a valid
reportable outcome); windowing materiality; temporal holdout (script extrapolates last 20% of days, real
data must beat shuffled-order data); gap-diagnosis and coreference-proposal founder-graded review.

**Kill criteria (pre-registered):** K1 glass float fails → graph-builder broken, fix first. K2 parity
<18/20 → graph lies about depth. K3 temporal holdout fails → no real temporal structure at current data
scale; this is an honest kill, the graph survives as an index only, and the standing prediction loop
waits. K4 ≥80% of coreference proposals are junk → rework the label-overlap heuristic before any LLM
touches coreference confidence.

**Explicitly out of scope:** the LLM prediction call itself (a separate later lab, benchmarked against this
lab's dumb extrapolator), the affect-nudge courier, the salience-lean question, and anything touching Du's
live behavior.

Related: [[project-nascence-lane2-the-witness]] (the standing-voice system this lab's underlying plan,
`emissary_lane2.md`, feeds into).
