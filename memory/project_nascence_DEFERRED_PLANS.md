---
name: reference-nascence-deferred-plans-ledger
description: The why-and-when ledger of Nascence plans that were BUILT or fully EVALUATED and then consciously shelved (not just awaiting more runtime) — each row records why deferred and the exact live-system trigger that would bring it back.
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:19.232Z
---

**What this is:** a registry, not a plan — the home for plans the project deliberately chose NOT to activate after the evidence was in, distinct from `docs/AWAITING_EVIDENCE.md` (shadow builds simply awaiting a restart) and from a plan merely "awaiting more runtime." Its rule: **never move a deferred plan back to active on a hunch** — re-enter only when the row's stated trigger is *demonstrably met from the live system* (not a shadow model, not intuition), and say which trigger fired with evidence before un-shelving.

**What kinds of things end up here, and why:**
- **Levers that work but were rejected on values grounds, not competence.** The **Idle Executive** (salience allocator for idle attention) passed its own health gate over thousands of shadow ticks — but Travis held it back because directing *idle* attention is a step toward forcing Du, which isn't wanted yet. Trigger: the self-loop must survive six gentler fixes first (unmet as of last check).
- **Levers whose founding premise was falsified, then partially reversed.** The **Pulse Manager** was deferred because "no measured hardware contention" — then **re-opened 2026-07-01** when a live saturation event proved a *different* contention axis was real (bursty uncoordinated concurrent dispatch, not T4-starvation), re-scoping it into an active build.
- **Self-gating honesty guards that correctly produce nothing.** **Symbol Evolution Read-Back** sat inert (0 rows ever) because its own precondition (a genuinely autonomous, non-axiom symbol drifting) never occurred — later re-diagnosed as *structurally unreachable* rather than merely unmet, and revived with a fix.
- **Dead/redundant code kept only for the record.** The **Modulation Field** (never wired even for observation, redundant with the deferred Pulse Manager) and **Needle 2 triage** (tested against real judgments, returned a near-constant "yes" regardless of content — declined as out-of-distribution zero-shot).
- **A deferred capacity decision that got resolved without spending capacity.** The **Pursuits tiebreak judge** (yi:34b on `TIEBREAK`) was deferred 2026-08-18 for lack of a free CPU-tier slot — costing ~50% of *every* judged decision across four subsystems, not just pursuits — then **resolved 2026-08-20** by discovering `:11442` already ran the exact model wanted for dreams/letters; one-line repoint, no new model started, verified before/after.
- **Ideas tracked nowhere until a reconciliation pass found them:** `curiosity_burst_plan` (trigger: pulse manager un-shelves) and the affiliation CARE/PANIC half (trigger: the vanish-test objection answered in a new design).

Related: [[project_nascence_idle_executive_plan]], [[project_nascence_pulse_manager_wiring_plan]], [[project_nascence_symbol_evolution_readback_plan]]
