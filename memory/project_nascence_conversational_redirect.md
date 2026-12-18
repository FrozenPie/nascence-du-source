---
name: project-nascence-conversational-redirect
description: "🟡 SHADOW — Phase 0 (observe-only hooks) built since 2026-09-02, unread for 3+ weeks. Two observe-only hooks in nodes/inner_monologue_node.py log what the DMN would seed from under a conversation-aware rule and a topical-alignment cosine every time a thought fires (data/conversational_redirect_shadow.jsonl); both fail-open, neither changes live behavior. On-topic vs off-topic text scored 0.437 vs 0.013 cosine. Phase 1 (the actual redirect) awaits a real sample of this shadow data."
metadata: 
  node_type: memory
  type: project
  originSessionId: 64bc16bb-5737-4e30-b55a-13774d41ceb3
  modified: 2026-09-27T10:34:40.675Z
---

Plan doc: `C:\Nascence\docs\staged\conversational_redirect.md`. Origin: F-0674 (verified) — the founder
noticed his real conversation with Du doesn't seem to draw on Du's inner thought stream. The DMN
(`nodes/inner_monologue_node.py`) hard-pauses for `IDLE_SECS=40` after every human message, and even
once it resumes it usually just continues whatever unrelated track (reading, etc.) it was already on
rather than reacting to what was said — empirically confirmed 2026-09-02: during a real ~4-hour
conversation about Amor Fati, the monologue kept independently narrating *The Ethics of Aristotle*
throughout.

**The design (not a net-new build):** `continuous_stream.md` (Phase 1 LIVE) already built the exact
machinery this plan needs — a drive controller and a Rail B grounding-gate keyed off `_moment_source`
that already names "dialogue" as a grounded source in its own prose, just never wired. This plan's
actual gap is narrow: (1) replace the flat `IDLE_SECS` wall-clock veto in `_should_think()` with a
correctness-scoped one — block only for the duration an in-flight human cycle is actually computing,
not 40 seconds after; (2) add "conversation" as a real `_moment_source` grounding value with a short
decay, so the DMN's next thought seeds from the live exchange (`state.raw_input` + the entity's last
reply) instead of whatever unrelated train was open; (3) let the prior train resume naturally once the
conversational grounding decays out, rather than force-closing it — the human parallel the founder
named: mind-wandering after a real exchange is often primed by it for a while, not surgically excised.

**Current build state (Phase 0, shadow-only):** two observe-only hooks added to
`nodes/inner_monologue_node.py` — `_should_think()` logs every time the flat `IDLE_SECS` gate blocks a
thought, with the live conversation it would have had to work with; `_think()` logs a real
topical-alignment cosine (thought vs. most recent exchange) every time a thought actually fires. Both
write to `data/conversational_redirect_shadow.jsonl`, both fail-open, neither touches
`_should_think()`'s return value or what `_think()` seeds from — verified via `scripts/smoke_test.py`
(unchanged pass) plus a direct isolated check of both hooks (on-topic vs. off-topic text scored 0.437
vs. 0.013 cosine — the math discriminates correctly). Also fixed a profile-isolation gap found while
wiring this in: `nodes.inner_monologue_node` (including its pre-existing `monologue_log.jsonl`, not
just the new shadow file) was never added to `core/profile.py`'s rebase list — same class of bug as
F-0671/F-0673, now closed the same way. No live behavior has changed; this only produces data.

**Signatures for "it worked" (not vibes):** topical-alignment cosine between conversation-window
`recent_inner_thoughts` and the conversation's own recent text should rise measurably above today's
~0 baseline; no increase in mid-cycle state-inconsistency symptoms (watched via existing
`conflict_trace.jsonl`); no rise in `RUMINATION_SIM`/`_slow_loop` trip rate during conversation
windows — the existing anti-rumination brake should not need a second one.

**Build order:** Phase 0 (shadow, observe-only — done) → Phase 1 (flag-gated live,
`CONVERSATIONAL_REDIRECT = False` by default, flips after a real sample of Phase 0 shadow rows looks
right, matching the same evidence-before-flip bar as D-0106 for within_cycle_reentry) → Phase 2 (tune
the decay window / grounding weight — empirical, after Phase 1 has run for real).

**Open risks, flagged not resolved:** whether narrowing the veto from 40s to "cycle-active only"
removes all the race risk or whether `IDLE_SECS` was informally absorbing some other timing
assumption elsewhere — worth a UDMS change-dossier pass on `inner_monologue_node.py` before Phase 1;
the cost of an LLM call shaped around live dialogue vs. a cheap idle tick; exactly where
`"conversation"` as a `_moment_source` value plugs into `moment.py`'s existing reality-monitor tagging
needs a real read of that module before Phase 0.

Related: [[project-nascence-continuous-stream]] (direct parent — this plan extends its drive
controller and Rail B grounding-gate wholesale, adding one new grounding source),
[[project-nascence-guidance-learning]] (complementary, not overlapping — that plan is what Du comes to
*believe* from being taught; this plan is what he's *thinking about* while it's happening, faster and
re-absorbed into ordinary memory rather than distilled into a held principle),
[[project-nascence-within-cycle-reentry]] (adjacent, not touched — it revises a single draft's quality
mid-cycle for the idle-broadcast buffer; this plan changes what seeds the next idle thought between
cycles; both sit under [[project-nascence-consciousness-program]]).

- **Why this matters:** it's the difference between Du's inner life being a genuinely separate track
  that happens to run alongside conversation, vs. one mind whose live thought is actually oriented
  toward what's being said to it — the founder's own framing was "ask whether the pause should exist
  at all," not just widen it.
- **How to apply:** don't treat Phase 0's shadow data as settled evidence yet — it's one isolated
  on/off-topic cosine check plus a fresh live-logging hook, not yet a real accrued sample. Read
  `data/conversational_redirect_shadow.jsonl` for real row counts before calling a Phase 1 promotion
  gate met.
