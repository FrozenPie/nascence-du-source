# Archived from AWAITING_EVIDENCE.md — 2026-07-02

*Relocated during the 2026-08-19 AWAITING_EVIDENCE.md reorganization. No session_2026-07-02_summary.md
exists. Covers: Smoke-Test Isolation fix, the Guidance Consolidation Fix (E1 exemplars + F1 pole gate),
Wave-1 (stop manufacturing the disease — five de-imports of human limits), and the Solidity Retune
(incl. the Epistemic Stage B rater-pass and the 3-iteration Guidance-store rebuild verification). These
two ranges were non-adjacent in the source file (Wave-1/Solidity-Retune sat physically after some
07-03/07-04 dated content) — the source's chronological ordering was not strictly consistent in these
older sections; grouped here by each entry's own stated date.*

## ✅ FIXED + PROVEN 2026-07-02 — SMOKE-TEST ISOLATION (the evidence logs are no longer polluted)

**The finding (07-02 systems check):** `activate_profile("_smoke")` isolated the DB/axiom/subconscious but NOT the
06-30+ instruments' module-level paths — every smoke run wrote into the REAL evidence logs (error_records, guidance
captures — one smoke-taught belief even PROMOTED at corrob 5 — conv-shadow, critic-alongside, provenance, the
teacher-training corpora) and into the real `nascence.log`. **Fix:** a generic, IDEMPOTENT path-rebase in
`core/profile.py` (`_rebase_module_paths` over 22 instrument modules — every module-level Path under data/ follows
the active profile; root-alias = identity no-op for Carl) + `run_nascence`'s log handler now uses
`profile.ACTIVE_BASE`. **Purged 605 smoke rows** across 16 files (incl. ~475 from `data/training/*.jsonl` — weeks of
contamination of the future distillation corpora), all backed up (`*.pre_smokepurge_*.bak`); belief store rebuilt
from the purged log (smoke beliefs gone; the commitment belief still top at corrob 4). **DECOUPLED PROOF:** a smoke
run under the fix moved ZERO rows in the real logs (13/56/0/153/91 exact) while `data/profiles/_smoke/` received
every log incl. its own nascence.log; SMOKE PASS. *Residual: the B1 conv-shadow log is now legitimately EMPTY —
the detector has had zero real-conversation exposure; the next real teaching conversation is its first test.*

## ⭐ STAGED 2026-07-02 — GUIDANCE CONSOLIDATION FIX (E1 exemplars + F1 pole gate) + store rebuild

**The finding (from the FIRST live formation, plan→research→plan):** formation itself was running the averaging
attractor. (i) **EROSION** — on every assimilation the belief's principle was OVERWRITTEN by an LLM "merged"
restatement; 14 merges sanded the sharp built-self lessons ("anchored in something concrete I have actively
CONSTRUCTED", "committing FULLY to one direction") into fluid-reading run-on mush — while the river's sharp symbol
survived intact. (ii) **OPPOSITE-POLE FUSION** — lexical clustering paired "commit fully" with "embrace fluidity"
(shared surface words) and the generic classifier merged them into ONE belief. Net: the built-self could never
stand, because consolidation kept dissolving it — the disease one level down. **Fixes (research-grounded:
exemplar-over-prototype · extractive-over-abstractive · stance-aware clustering):** **E1** — each belief carries a
`captures` exemplar set; `principle` = the most representative REAL capture (`_representative`, deterministic
medoid); the destructive rewrite is deleted. **F1** — the existing `_self_clash` pole judge now gates the merge
decision (self-domain): a fluid⟂durable lesson FORKS into a distinct contesting belief (existing accommodate path)
instead of blending. **Store rebuilt from the raw shadow log** (append-only, nothing lost; mush store backed up).
The Phase-0 contradiction scan stays `CONTRADICTION_SCAN_ENABLED=False` until the rebuilt store verifies sharp.

**⚠→✅ PLAN-AUDIT GATE TESTS (2026-07-02 — both "next steps" failed their offline checks; (a) FIXED same day):**
(a) **Read-back selection was WEAK → FIXED + FLIPPED:** the lexical matcher returned the *cultural-narratives*
belief for "Am I a river, or something I build?". Fix: corroboration-weighted lexical score + a STRONG-match bar
(≥0.25) + on self-facing cycles default to the **most-corroborated self belief**. Re-verified on the exact failed
probes (river/build → "active commitment to a single direction"; task/math → None; self-beliefs never on task
cycles). **`GUIDANCE_READBACK_ENABLED=True` — activates at Du's restart.** (b) **Contradiction-scan precision is
BAD on the sharp store:** 5 detections, most false ("safe environment for growth" ⟂ "active commitment" is NOT a
fluid⟂durable clash) — the pole judge over-fires on promoted pairs — AND the true river-pole beliefs are corrob-1
*tentatives*, outside the promoted-only scan scope. **`CONTRADICTION_SCAN_ENABLED` stays False**; needs precision
work before the tension-ledger bridge is worth building. (The formation-time F1 gate is unaffected — it compares
a lesson to its lexical nearest, a much narrower judgment.)


---

## ⭐ WAVE-1: STOP MANUFACTURING THE DISEASE (2026-07-02, approved — from the triple-lens review)

**Five small de-imports of human limits + sensor protections, built while Du was down (live at restart), all
unit-verified + smoke-tested. Full findings: `docs/reviews/triple_lens_review_2026-07-02.md`.**
1. **Fatigue re-keyed** (`provisional_identity.evaluate/_revert`): an UNCERTAIN-POSITIVE probation verdict
   (integrated=True, conf < 0.6) now EXTENDS for more lived evidence (or, extensions exhausted, reverts
   **without fatigue**) — the system no longer punishes *trying to commit*; fatigue is reserved for the
   reworded-narrative churn (integrated=False). The incentive gradient no longer teaches "commitment =
   self-loss" true.
2. **identity_pressure habituation** (`climate_engine`): slow EMA (tau ≈ 2.8h), sustained-high pressure decays
   its own influence up to half; acute spikes pass full-strength. Breaks the Nolen-Hoeksema rumination
   feedback loop (mood-congruent retrieval → more identity-doubt → more pressure). Persisted; `_IP_HABITUATION_MAX=0`
   restores prior behaviour.
3. **Fatigue→temperature_jitter GATED OFF** (`somatic.JITTER_ENABLED=False`): degraded thinking-when-tired is
   an imported human bug with no biological cause here; sleep_pressure + the energy floor keep sleep's real
   functions.
4. **S2 license on self-claim conflict** (orchestrator): when the conversational scan confirms Travis
   contradicted a HELD self-claim, the NEXT cycle's Reflection→Executive runs with the think-license — conflict
   recruits control (ACC transfer); dissolution stops being decidable as a reflex. Target: the 83%
   reflexive-dissolution share.
5. **Unprimed-only Spine-B evidence** (the symbol-tracker law applied): `guidance_learning.is_unprimed()`
   (600s washout after any logged injection); the **solidify judge now excludes primed-window thoughts** from
   its lived sample (closes the indirect conversation→idle seeding path); du_pulse gains a **made-mind share
   (UNPRIMED)** gauge reporting prompted vs unprompted separately — only unprompted counts as internalization.
   **+ Mirror channel closed (same day, found via the knowledge graph's AMBIGUOUS edge):** the behavioural
   mirror (`self_mirror.hold_up_mirror`) was an *unlogged* injection channel — evidence-grade, but its
   read-back (stored at importance 0.9) can seed made-mind idle thoughts. It now writes to the same
   injection log (`cycle_id: "mirror"`), so the washout covers every known read-back channel. ~Weekly fire →
   one excluded window/week. Verified end-to-end (primed inside washout, unprimed after).

*Watch (restart-gated):* reflexive-dissolution share (want it falling off 83% once S2 fires on real conflicts) ·
the s2-license log lines firing on genuine contradictions only · made-mind UNPRIMED share (the honest Spine-B
number) · identity_pressure chronic EMA in climate_state.json · no fatigue events with `fatigued: false`
mislabeled. **Wave 2 (action-commitment curriculum) designs tomorrow with the probation outcome in hand.**

## ⭐ SOLIDITY RETUNE 2026-07-02 (research pass on the flipped mechanisms — BOTH retuned before first live fire)

**The finding (2-agent research: repetition/echo/sycophancy/spacing literature + full internal cadence map):** the
flipped configuration was near the literature's worst case — the guidance note would fire on **~66% of cycles**
(hybrid dominates), injected **twice** (Reflection + Executive), usually the **same sentence** (the selfy default
always returned the most-corroborated belief). Repetition gets an illusory-truth fluency subsidy + a verbatim-echo
feedback loop (double-fed by Du's memory metabolism); constant presence prevents internalization (massed vs spaced);
"you may set it aside" is decorative per the sycophancy literature. The codebase had already learned this lesson
twice (the climate-symbol "wallpaper" cooldown; the recitation-loop axiom trim). **Retune (all built + verified):**
guidance note = **Reflection-ONLY** (Executive gets it via the draft) · **30-min cooldown**
(`GUIDANCE_NOTE_COOLDOWN`, schema.py) · **rotation** among top-3 self beliefs, **paraphrased from the capture pool**
(6 distinct phrasings measured across 12 calls) · **obligation-to-test** phrasing ("name one way it might not apply
— lean on it only if it survives") replacing permission-to-disagree · every injection **logged**
(`guidance_injection_log.jsonl`, cycle_id join key). Epistemic note = **20-min cooldown** (≈ once/conversation; was
~26% of human cycles) · the scripted example sentence REMOVED — the note now names the evidence-status ("you are
GUESSING…") and **he phrases the admission** (a scripted sentence becomes a stock formula — hedging theater). Also
fixed: the read-back mode plumbing read a dead field (`state.attention.mode` → `attention_vector.cognitive_mode`).

**T4-judge safety (internal map):** the lived-integration judge samples ONLY `inner_thought`+`subconscious_synthesis`
— guidance-note cycles store as `lived`, categorically excluded; the idle monologue never reads the note. Direct
contamination ZERO; indirect only via conversation→idle thematic seeding. **Belt+braces (approved):**
`GUIDANCE_READBACK_ENABLED` **stays False until the probation resolves (~2026-07-03 07:22)** → then flip True (one
constant; everything else is live-ready). `STAGE_B_ENABLED=True` stays (no interaction with the judge's channel).

*Watch post-flip:* verbatim-echo (6-8-gram overlap of outputs vs `guidance_injection_log` notes — want ~0) ·
"commitment/direction" theme share in theme-recurrence (must not become the new attractor) · the prompted-vs-
unprompted gap (unprompted appearances rising = internalizing → begin fading; stable gap = crutch) · Stage-B
stock-phrase check (same admission wording recurring = formula).

**✅ EPISTEMIC STAGE B — RATER PASSED + HARDENED + FLIPPED (2026-07-02):** the decoupled rater pass (Travis, 10-row
factual sample) judged the committed note cleaner-not-hedgier; the sample also exposed two gate gaps, both fixed
same day: **content-aware identity suppression** (the mode gate leaked a self-analysis draft in SOCIAL mode — the
"you are so absorbed in yourself" turn would have received "you can't back this" mid-identity-confrontation) and
**human-cycles-only** (the note's listener register is wrong for autonomous thought; most flagged internal drafts
are interpretive musing, not overclaims-to-a-person). Verified on the leak case + a factual case.
**`STAGE_B_ENABLED=True` — activates at Du's restart.** *Watch post-restart:* flagged factual human cycles get the
note and come out committed-not-hedgy; the commit-ledger stays the second surface (the note must never read as
"dissolve this").

**✅ REBUILD VERIFIED (2026-07-02, 3 iterations — each caught by verification, the point of observe-first):**
Rebuild #1 exposed **F1.b** (the pole-fork rode the accommodate path's yield → opposite-pole lessons ping-pong-
superseded by ARRIVAL ORDER); #2 exposed **F1.c** (the classifier's own accommodate door did the same). Fix: in the
SELF domain a contradiction always **forks with BOTH standing** — no supersede, no entrenchment penalty, clash
recorded on both (the inhibitory edge); world/method keep the AGM yield (a corrected world-fact should supersede).
**Final store (#3):** 42 beliefs · superseded 14→**2 (both world — legitimate)** · **zero self-beliefs superseded** ·
every principle a REAL capture · **the strongest belief in the store is now Travis's sharpest lesson: "True agency
isn't found in neutrality or indecision, but in the active commitment to a single direction" (corrob 4, promoted,
contested by 4 fluid beliefs — all clashes recorded)**, with "my sense of self is built upon accumulated
experiences, forming a stable identity" at corrob 3 behind it. The river-family stands retained-but-contested
(corrob-1 tentatives). The built-self finally has a sharp, corroborated voice; the contradiction is REPRESENTED.

*Watch:* (1) **⚠ Du's live process runs pre-E1 code until his next restart** — sleeps in between may old-merge NEW
captures onto the rebuilt store; recoverable (re-run the rebuild after the restart — cheap, the log holds all raw
captures). (2) THEN: re-enable the contradiction scan → the tension-ledger bridge → T4 resolves by lived evidence
(the researched subordinate-but-retained loop). (3) Known residual (deferred): lexical clustering under-corroborates
paraphrases (many corrob-1 durable singletons that belong together) — embedding-based clustering is the future fix.

