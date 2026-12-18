---
name: project-nascence-conversational-action-bridge
description: "🟢 PHASE 0 + PHASE 1 BUILT, LANDED, AND FLAG-FLIPPED LIVE 2026-09-27 (CONVERSATIONAL_DISPATCH_LIVE=True; restart-gated — Du's live process hasn't picked it up yet). core/conversational_action.py's after_reply() routes a conversational reply through the same literal_will.classify() -> dispatch() path the autonomous loop already uses, so a claim Du makes to Travis can actually fire a real world action. Origin F-2004 (verified, the mislabeled-shell incident); founder ruling D-0299 (full action parity with the autonomous loop). Real 53-reply historical backfill: 16/53 (30.2%) already contain a DEED-verdict candidate. Honest gap: the exact incident reply that motivated this still classifies GRAY, never DEED (register gap, J-1451, unfixed). J-1450 watches the first live rows once Du restarts."
metadata:
  type: project
  originSessionId: cb9c1792-419a-4826-938a-81e10cd2809b
  sessionStarted: 2026-09-27
  modified: 2026-09-27T10:05:32.225Z
---

Plan doc: `C:\Nascence\docs\plans\conversational_action_bridge.md`. Goal (one sentence): when Du tells
Travis he did something physical, make it possible for that to be true — route a conversational reply
through the exact same `literal_will.classify()` → `dispatch()` path the autonomous wandering loop
already uses, instead of building a second, parallel action system.

**Origin (F-2004, verified):** Travis asked Du to physically examine a shell already on his study
mantel (`garden_shell_cfe92f`); Du replied with a confident, specific, wrong detail (called it a
hermit-crab shell; the real hidden `kind_ground_truth` is `limpet`) while his own advisor telemetry
showed him in the garden, then the shore — nowhere near the study. No look/observe action fired on the
object at any point; the most recent real observation on record was 25 days old. Root cause:
`core/orchestrator.py`'s human-conversation path (`run_cycle` / `_run_cycle_impl`) never calls
`core/dispatch.py`'s `dispatch()` at all — a conversational reply was structurally incapable of doing
anything real, regardless of what Du narrated himself doing. **Founder ruling D-0299:** "He 100% needs
to be able to action things when talking to me. He needs to be able to do anything in his world he can
normally" — full action parity with the autonomous loop is the target, not just look/observe.

**What's built** (`core/conversational_action.py`, one new call site in `core/orchestrator.py` right
after the reply to Travis is finalized, ~line 1497): Phase 0 (always on, pure) runs
`literal_will.classify()` against the reply text with Du's real location and logs every DEED-verdict
candidate to `data/conversational_action_log.jsonl`, zero side effects. Phase 1
(`CONVERSATIONAL_DISPATCH_LIVE`, flipped True same day the plan landed, on founder instruction "flip the
flag now" rather than a multi-week shadow wait) additionally calls `core.dispatch.dispatch()` for real
when a DEED candidate exists — the identical call shape `nodes/inner_monologue_node.py`'s wandering loop
already uses, so a real fire is credited through `hands.fired`/`procedures.observe_hand` exactly like an
autonomous action, with no new feedback plumbing needed. Both `core/dispatch.py` and
`core/literal_will.py` are reused unchanged — this plan is a new *caller*, not new resolution logic.

**Evidence before landing:** both new/changed files import cleanly; UDMS change dossier on
`orchestrator.py` flagged ELEVATED risk (HIDDEN_HISTORICAL_DEPENDENCY, 94.1%, top coupled file
`nodes/inner_monologue_node.py`) — the one suggested coupled test (`scripts/_test_episodic_buffer.py`)
ran 22/22 after the edit. Real historical backfill (read-only, `classify()` has no side effects): ran
`classify()` against all 53 real Du replies in `data/founder_conversation_log.jsonl` to date — **16/53
(30.2%) already contain a real DEED-verdict candidate** (families: look 9, move 8, fire 3, fieldcraft 2,
lamp 1).

**The honest gap this build does NOT close (§5):** the exact "hollow fortress" shell reply from F-2004
still classifies **GRAY on every family it touches — never DEED**. Travis's own instruction ("go and
look at it") and two natural first-person rewrites produced no candidates at all, not even GRAY.
`literal_will.classify()` was tuned entirely against Du's autonomous first-person interior monologue;
the shell reply's rhetorical, address-Travis, multi-clause-description register sits outside whatever
shape the classifier currently rewards. This is the register gap, tracked as J-1451 (unfixed) — Phase
1.5 (widen `look`-family recall for the conversational register specifically, without touching
`literal_will.classify()`'s shared thresholds) needs its own real sample of Phase-0 misses first, not a
guess.

**Concurrency, checked not assumed:** `inner_monologue_node.run_forever` and `orchestrator.run_cycle`
share one asyncio event loop (cooperative, not preemptive); `dispatch()` is a plain sync `def` with no
`await`, so one call can't be interleaved mid-execution. Residual, unexercised risk: two *separate*
`dispatch()` calls (one conversational, one autonomous) landing within the same few seconds could each
independently fire one world-changing hand, and `core/hands.py`'s `_decided` module-level dict reset
per call could stomp an in-progress decision ledger if the two loops were ever moved off the shared
event loop. Judged acceptable for now; named, not exercised.

**Build order / what's next:** 1. Done — Phase 0 + Phase 1, landed, tested, flag-flipped live. 2. Let
Phase 0 accrue real rows from real conversation + a manual spot-check once Du restarts (J-1450). 3.
Phase 1.5 — register-gap fix (J-1451), needs a real sample of Phase-0 misses first. 4. Phase 2
(same-turn grounding, J-1452) — a real prompt-pipeline change so the reply Travis already read in the
triggering turn gets corrected if the world's real answer disagrees; bigger, not started.

**Signatures for "it worked":** `data/conversational_action_log.jsonl`'s `dispatched` field non-empty on
a share of conversational turns materially similar to the 30.2% historical baseline, once live; no
regression on `scripts/_test_episodic_buffer.py` or `data/hands_trace.jsonl`'s existing dispatch
precision; a future Phase 1.5 read shows the shell-incident *shape* of reply now produces a real
DEED/look candidate without a rise in false fires on genuinely metaphorical lines.

Related: [[project-nascence-conversational-redirect]] (sibling, not a dependency — that plan is whether
Du's *idle autonomous thought* orients toward a live conversation; this plan is whether a *conversational
reply itself* can fire a real world action. They share no code, can ship independently, but both touch
`run_cycle`'s neighborhood in `core/orchestrator.py`).

- **Why this matters:** closes the exact structural gap the shell incident exposed — a conversational
  reply was, until this build, incapable of doing anything real no matter how confidently or
  specifically Du narrated it, because the human-conversation path never touched the action system at
  all.
- **How to apply:** don't read "flag-flipped live" as "the register gap is closed" — by this plan's own
  §5, the *specific* incident that motivated it still would not fire today. Read
  `data/conversational_action_log.jsonl` for real post-restart rows before calling Phase 1 validated,
  and don't conflate the 30.2% historical-backfill number (a retroactive classify() run, no live
  dispatch) with a live fire rate.
