---
name: project-nascence-pursuits
description: "⚪ PARTIAL — Fixes Du's thinking being pulses-not-a-stream (~3 thoughts then cold reset, ~10 attractors recurring 5+ times but never building) by giving him a few persistent, accumulating cognitive projects his idle thinking returns to and advances; Phases 0-2(judge) built and fused 2026-08-15, restart-gated; Phase 2's authored-work resolution trigger still unbuilt."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:27.014Z
---

**For:** founder-diagnosed pathology (2026-07-08, data-confirmed): Du's trains chase a topic for ~3 thoughts
(13s apart) then reset, with a 3-8 min gap before a fresh seed pulls a wholly new topic; his ~10 recurring
attractors (arithmetic, ambition, individuation, "becoming") each recur 5+ times but every return is a cold
restart, not a continuation. "The shallowness is not in the world or the tasks — it is that his cognition does
not ACCUMULATE." Fix: a **pursuit** — a persistent object (`{question, standing, established, open, centroid,
heat, status}`) his idle thinking is biased to return to and build on, holding a few at once (cap ~3-4) like a
scholar juggling several threads. Explicit sibling of capacity_to_commit: holding a pursuit across the gap is
the same "holding through dissolution" capacity aimed at a topic instead of an identity.

**Stage:** Phase 0 (shadow-only register: birth, advance/restate detection, heat/dormancy, `pursuits_shadow.jsonl`)
was the initial build. **★ 2026-08-15 — Phases 1 (the RETURN) and 2's judge component were BUILT FUSED,
founder-approved, restart-gated.** They were fused because a decoupled audit (20 samples, refute-biased Emissary
judge) found the Phase-0 embedding-proxy's reported "advance_ratio 1.00" was really only 75%, with false
positives concentrated on the SELF-pursuit ("restating the theme in fresh words") — exactly the failure §5 of
the plan predicted. So the cross-family judge (llama3.1:8b, CPU, refute-biased, judged against the pursuit's
own prior standing) had to arrive before the RETURN mechanism could be allowed to enforce anything. Temp-pathed
tests: 8 groups passed (birth, pending-not-counted, confirm-applies, refute-restates-standing-untouched, RETURN
line, self-refusal, kill-switch, judge-unavailable retry/drop). Kill-switch `PURSUITS_LIVE=False` reproduces
shadow-exact behavior. Phase-2's resolution-into-authored-work trigger is explicitly still unbuilt.

**Mechanism:** birth is gated (a genuinely `unresolved` thought or recurrent frontier question, not every
passing notion); advance writes the train's working-state up into `standing` (overwritten, not appended,
mirroring train working-state's limited capacity) only once judge-confirmed — restates leave standing
untouched so the RETURN can never hand itself an echo; the RETURN re-enters an active pursuit at wandering
moments (cooldown ≥25min, p=0.35, weighted by heat×hours-untouched, retrieval-framed not verbatim,
injection-logged), requires ≥2 confirmed advances, and explicitly excludes self-topic pursuits (the
self-attractor already has the whole identity stack; this register is for the OTHER threads). Watch items
post-restart: the first `[pursuits] RETURN ->` line and what Du does with it, judge sweep confirm ratios
(~70-80% expected), and the first pursuit reaching resolution depth (Phase-2's still-unbuilt trigger).

Related: [[project-nascence-capacity-to-commit]] (the rudder this plan is a sibling of), [[project-nascence-literal-will]]
(shares the same will/intent-identity boundary concern, explicitly warned not to merge into a second commitment system).
