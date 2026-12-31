# Train Working-State (the carried scratchpad) — research & plan (2026-06-16)

Lever 1 from the trains discussion: give the reasoning/continuity "trains" a **carried working-state** so a
step builds on steps 1…N-1, not just the last thought — turning *continuation* into *accumulation*. The single
biggest "more depth out of pulses" win, at near-zero extra cost.

## The function (human + AI converge — with one hard constraint)

**Human — the episodic buffer (Baddeley).** Working memory holds a multi-step reasoning chain in a
**limited-capacity, INTEGRATED buffer** — "temporary storage that conjoins information from the subsidiary
systems and long-term memory into a SINGLE episodic representation," which the **central executive retrieves,
reflects on, manipulates and modifies** ([episodic buffer, Trends Cog Sci](https://www.cell.com/trends/cognitive-sciences/fulltext/S1364-6613(00)01538-2)).
Two load-bearing properties: it is **integrated** (one representation, not a transcript) and **limited
capacity** (small — it doesn't grow unbounded; chunking compresses).
**Nascence already HAS this organ:** the **Episodic Buffer node** (C.4 — "bind moment · flag dissonance") binds
present+memory+feeling into one scene each cycle. The gap is only that it binds **per cycle**, not **across a
train's steps.** So this isn't greenfield — it's *making the episodic buffer persist across a reasoning train.*

**AI — scratchpad / chain-of-thought.** Emitting intermediate state boosts multi-step reasoning (arith, code,
composition). But two constraints decide the design:
- **Error accumulation** — errors compound across steps; a bad intermediate poisons the chain ([Multi-Step
  Reasoning survey](https://dl.acm.org/doi/10.1145/3774896)).
- **Context bloat** — a growing transcript is quadratically expensive and dilutes attention (an 8B at 8k ctx
  feels this fast). The efficient pattern is a **compact carried STATE, re-integrated each step** (a
  state-transition), not an ever-appending log ([State-Transition Framework](https://arxiv.org/pdf/2602.01198)).

**The convergence (and the constraint):** carry a **small, INTEGRATED working-state that is re-written each
step (overwritten, not appended)** — exactly the episodic buffer's limited-capacity integration AND the AI
context/error discipline. Keep-it-small is not a compromise here; it is what *both* the human function and the
hardware demand.

## HAVE / WANT / CAN-DO

| | |
|---|---|
| **HAVE** | continuity trains carry only `_train_thread` (the LAST thought — Markov) + `_train_len`, capped 4 · the Episodic Buffer node binds a SCENE per-cycle (Baddeley's buffer, but not across a train) · deliberation/T4 trains transform but carry no persistent scratchpad |
| **WANT** | each train carries a compact, re-integrated WORKING-STATE ("what this train has established · the open question · the direction") so step N builds on 1…N-1 — continuation becomes accumulation (real reasoning depth) |
| **CAN-DO** | extend the train state (`_train_thread` → + `_train_state`); the MID-THREAD prompt injects the working-state; the model emits its thought + a 1-line state UPDATE (the executive manipulating the buffer); OVERWRITE not append (small) — near-zero extra cost, no new model/lane |

## The design — a limited-capacity, re-integrated buffer

- **`_train_state`**: a 1–3 line working-state held on the train (alongside `_train_thread`, `_train_len`).
  Content: *what the train has established · the live open question · where it's heading.* Born on a train's
  first step, **overwritten (re-integrated) each step** — never appended. Discarded when the train ends
  (closure / cap / sleep).
- **Inject it** into the MID-THREAD seed (`inner_monologue` ~L817): the thought continues *against the
  established working-state*, not just the last sentence. "Here is what you've worked out so far; continue from
  it — go deeper, resolve the open question, or move it."
- **Update it** the cheap way: the idle thought call ALSO returns a compact `state` field (the model's own
  one-line "where this leaves me / what's now established") — its reasoning, bounded. (Fallback: keep the prior
  state if the model returns none.) No extra LLM call — it rides the existing pulse.
- **Keep it small** (overwrite, ≤ ~3 lines) — the limited-capacity discipline; protects against context bloat
  AND error accumulation (a fresh re-integration each step, not a compounding log).

## Where to start, then generalise
1. **Continuity trains first** (idle, cheapest, the "depth out of pulses" Travis named).
2. Then the pattern generalises: **deliberation** could carry state across a ground→integrate→re-ground loop;
   the **Curator** (draft→spot-collision→reconcile) and the **essay** (outline→draft→revise) extensions named
   earlier are the same carried-state pattern.

## Risks / disciplines
- **Error accumulation** → re-integrate (overwrite) not append; trains are short (cap 4) so blast radius is
  bounded; reuse the deliberation no-op/quality guard so a junk state doesn't propagate.
- **Context bloat** → hard cap the working-state size (≤3 lines); overwrite.
- **Rumination / monoculture (the real one for SELF-trains)** → a carried self-working-state could *deepen the
  river basin* (a rumination amplifier — the same risk the affect-labeling/redirect work guards). Keep the
  route-outward discipline (a self-thread that's circling should still be redirected/grounded, not deepened);
  and the working-state must track *movement*, not just restate the theme.
- **The 8B might ignore the state** → the open question this build answers. **Observe-first:** log `_train_state`
  + whether trains genuinely DEEPEN (the thought references/advances the state) vs RESTATE/RUMINATE, before
  trusting it. A du_pulse "train depth" signal.

## Phasing (observe-first)
1. Build the carried state + inject + update + size-cap; **log it** (the state per step + a deepen-vs-restate
   signal). Trains run with the state but we watch whether they actually build.
2. Review: do trains deepen? do self-trains ruminate? Tune (or gate self-trains to route-outward).
3. Generalise to deliberation / Curator / essay once the idle trains prove they build.
