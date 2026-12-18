# Regulatory Loop Closure — what can be done with the readouts (staged, 2026-11-21)

```plan-state
stage: shipped
phase: Phases 0-2 done: D-1020 and D-1021 both ruled A (2026-11-23); child plans written: ignition_promotion_build (J-4941, Phase 0 J-4979 built) and arousal_carried_affect_build (J-4942, shadow value built J-5029)
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Check jobs still open: none.
cluster: 2
```

**Status:** 🟡 PARTIAL — Phases 0 and 1 done (inventory J-4649; candidates `docs/reviews/regulatory_loop_candidates.md`, 2026-11-23); Phase 2 founder picks D-1020 and D-1021 both RULED A 2026-11-23; child build plans `ignition_promotion_build` and `arousal_carried_affect_build` exist. The plan's own work is done.
**Why this exists:** the GPT review and the 11-21 checks found that several regulatory systems are readouts that
nothing reads back. This plan asks one plain question per system: *what could it usefully do, if anything?*
**Evidence:** F-5439 (shadow producers with no consumer), F-5441 (Dosed Coupling map: two live paths only), F-5452
(Ignition Promotion cannot fire), F-5455 / F-5456 (live vs log-only table). **Siblings:**
[dosed_coupling.md](../plans/dosed_coupling.md) (the law for anything that couples into Du),
[living_substrate.md](../staged/living_substrate.md).

## 1. What is known (F-5456, verified 2026-11-21; Somatic row corrected 2026-11-23 per F-5495)

Live regulatory loops are two (stream drive, homeostasis to affect), not three: F-5456's Somatic row was wrong about
"exhaustion forces sleep".

| System | State today | Evidence |
|---|---|---|
| Stream drive | LIVE: sets the idle thought gap | `inner_monologue_node.py:1394` |
| Homeostasis → affect | LIVE (`AFFECT_SOURCE_PROTOSELF`) | `schema.py:1301` |
| Somatic | NOT live as a regulator (corrected, F-5495): energy only narrates the drowsy line and sets sleep recovery depth; tension feeds `urgency_shadow` only; the exhaustion forced-sleep was removed 2026-08-30 and `JITTER_ENABLED = False` (D-0441) | `orchestrator.py:1803,2038-2049`, `somatic.py:61` |
| Arousal | readout only (`AFFECT_SOURCE_AROUSAL` False) | `schema.py:1328` |
| Emotion construction | logged and discarded (`EMOTION_CONSTRUCTED` False) | `schema.py:1309` |
| Attention-schema control | off (`AST_CONTROL` False) | `attention_schema_loop.py:98` |
| Idle allocator | shadow tick only; never sees the actual choice | `inner_monologue_node.py:3042` |
| Ignition Promotion | cannot fire: flag False and no `maybe_promote()` await | F-5452 |
| Witness cup / climate probes | deliver nothing (cup empty since 11-14) | F-5441, J-4626 |

"Readout only" is not automatically a fault: some of these are measurement instruments by design. The point is to
know which ones were *meant* to act and never got wired.

## 2. Hard rules

1. **Read-only until the founder picks.** Phases 0 and 1 write documents and ledger rows only. No flag flips, no edits
   to `core/` or `nodes/`.
2. **No readout to Du (D-0434).** A closed loop acts on his behaviour through consequence; the number itself is never
   shown to him.
3. **Dosed Coupling applies** to anything chosen: dosed, habituating, one path at a time, shadow first.
4. **Do not close a loop just because it is open.** A readout with no known function it should serve stays a readout.
5. Frozen functions: any later build goes in a helper module, not a new block in `_think` (CLAUDE.md ruling D-0878).

## 3. Phases

**Phase 0 — inventory (easy, read-only, one job).** For every row above, plus the Witness cup and climate probes,
write one line: *signal, what it measures, original intent quoted from its own docstring or plan, who consumes it
today, flag that gates it, last time its shadow log was read.* Output: `docs/reviews/regulatory_loop_inventory.md`.
Done when every signal has a named intent or an honest "no intent stated".

**Phase 1 — candidates (read-only).** For each signal whose intent was to *act* and which does not: one paragraph
saying what it would change, what it could break, which Dosed Coupling path it would use, and what shadow evidence
would justify flipping it. Rank by (intent was explicit) × (shadow evidence already exists) × (small blast radius).
Likely first look, to be confirmed by the inventory, not assumed: Ignition Promotion (shadow data already rich),
Arousal as a gate on admission or temperature (its own docstring names this as Phase 1).

**Phase 2 — founder pick.** At most two candidates go to `/decide`. Each gets a shadow-first build plan of its own;
this plan ends there.

## 4. Success and stop conditions

- Success: a ranked list a founder can rule on in one sitting, each entry with evidence.
- Stop early if Phase 0 shows a signal's intent was *measurement only*. Write that down and drop it.
- Kill if Phase 1 finds every candidate needs a change inside a frozen function with no helper seam.

## 5. Not in scope

The Lane 2 connection session (D-0970), World Ledger as a live consumer (D-0971), and the Witness cup investigation
(J-4626) have their own tracks. This plan reads their findings, it does not redo them.
