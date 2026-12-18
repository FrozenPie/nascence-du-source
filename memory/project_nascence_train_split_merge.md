---
name: project-nascence-train-split-merge
description: "PARTIAL: gives the Idle Line's thought-trains IDs, then a fork-at-would-be-close / prove(Lane 1)-vs-disprove(Lane 2, one claim only) / merge-typed-cargo mechanism so a thought earns 'open' by producing genuine disagreement instead of needing the model to self-report unresolved — Step 1 (train IDs) shipped 2026-08-22, Step 2 (fork/merge) designed but not built."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T11:00:31.646Z
---

2026-08-22 design, arising the same evening as a train-length investigation with founder Travis.
The pathology it treats: trains are short not because of any length cap but because of a
**self-report gate** — every step before the soft cap only continues if the LLM's own JSON says
`unresolved: true`/gives an intention/contains a literal `?`, and 90% of all train endings (4,496 of
4,988 logged) are `thread-end` — a confident declarative thought (exactly the shape of the current
grounding-template attractor) structurally fails this gate. Contributing findings from the same
audit: a coherence-check renormalization bug was found and fixed (flipped 6/80 real checkpoint
verdicts); the slow-loop detector (`theme_recurrence`) is confirmed inert (exact-match vs Du's
paraphrasing); the existing junction (`_develop_or_branch_seed`) is wired to the two rarest closes,
not the two commonest; and no train identity existed anywhere before this plan.

**Stage:** "STEP 1 SHIPPED (behaviour-neutral, RESTART-REQ) · STEP 2 DESIGNED, not built" as of
2026-08-22, per both the plan doc and ROADMAP's confirming entry. Step 1 = `core/trains.py` (new
registry: open/update/close(reason)/active/status, protected fields `id`/`parent`/`opened_ts`,
events to `data/trains_log.jsonl`) plus wiring train IDs through `inner_monologue_node.py` and the
centroid-renormalization fix. Founder rulings, verbatim: "Step 1 is 100% a go. Step 2 is lab
testable after that. Then we can decide on more."

**Mechanism (Step 2, not yet built):** at a would-be-close, instead of resetting to empty, the main
train FORKS into a `prove` child (inherits the ledger, runs on Lane 1) and a `disprove` child
(receives ONLY the bare claim, never ledger/self-narrative, runs through Lane 2's existing
`_judge_prior` panel on separate silicon — preserving the `lane2_the_witness.md` boundary that Lane
2 never reads Lane 1's content). Both branches run 1-2 steps then MERGE: outputs become typed
`cargo` on the parent (`claim`, `support[]`, `objection[]`, `status: held|objected|UNDETERMINED` —
richer shape adopted from a GPT auditor review the founder forwarded without individual rulings).
UNDETERMINED is explicitly a legal, successful merge outcome (the Wu Wei law) — the design must not
become a certainty machine. Pre-registered kill criterion: forking on most closes = a new
monoculture attractor; success is measured as selective branching plus cargo that measurably changes
later cognition, not "trains get longer." Step-2 build order: write kill criteria as numbers → replay
real logged would-be-close moments offline through fork→merge → founder reads a lab batch → shadow in
the live loop (no feedback) → founder reads a night → only then feed cargo forward.

Related: [[project-nascence-train-registry]], [[project-nascence-thought-cycle-as-manifest-loop]],
[[project-nascence-transport-manager]], [[project-nascence-lane2-the-witness]].
