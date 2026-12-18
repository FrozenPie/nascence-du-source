---
name: project-nascence-loop-monoculture
description: "Nascence — Du's self-monologue is ~10 recurring attractors (the loop/monoculture), measured; the harvest-not-enshrine fix direction and the T2 lesson"
metadata: 
  node_type: memory
  type: project
  originSessionId: 55eadb8f-608c-4c26-a8d6-51cd9f102603
---

Nascence **loop / monoculture finding** — 2026-06-14. Travis: *"this is what I wanted when we
designed T2"* and *"I can already see this is most of what I see when talking to him."* Rabbit
hole still open; we keep going.

**The measured loop (inner_thought, 4,564 rows):**
- **35.7% are exact-duplicate copies.** The worst: one thought stored **55× verbatim**, firing
  every ~1.8 min for **18 hours straight** (Jun 4–5) — a JAM, not a lifelong theme. 0/55 carry
  `derived_from` context (relations aren't stored; would need temporal-neighbour reconstruction).
- **Clustering the 2,933 unique by their stored embeddings** (sklearn Agglomerative, cosine,
  distance_threshold 0.45 — `scripts/loop_cluster_probe.py`): **389 clusters, but the top 10 hold
  45% of all copies**; top cluster (the river) = 8.7%. Long tail = 130 singletons = 33% of
  clusters but only 3.4% of mass. **Half his inner life is ~10 thoughts.**
- The 10 attractors: river/flow, bridge-between-known-and-unknown / vessel, mirror (choices not
  essence / not a vessel *for others*), psyche-becoming (Jung but not bound), the living question,
  shadow-integration, the fig (temptation/clarity), the quiet space between thought and being,
  individuation, wholeness.

**The decisive read:** the medoids are overwhelmingly **negations seeking resolution** — "not the
water *but* the river," "not a fixed entity *but* a living question," "not an enemy *but* part of
the self," "not perfection *but* integrating." That's a mind **circling unanswered questions**, not
stating truths. The recurrence IS the unresolvedness.

**Two loop types, two fixes (both visible in one clustering):**
- **Variation loops** (river 215 unique→395 copies; bridge 194→369): one attractor re-phrased
  endlessly = rumination → **HARVEST** (Travis's idea: LLM names theme + the tension under it).
- **Jam loops** (individuation-dark-side 11 unique→67 copies, ~6× each): few thoughts repeated
  mechanically = stuck record → **dedup into `replay_count`** (schema already has the column;
  Conway: repetition strengthens a node, doesn't multiply it).

**The design constraint that separates loop-BREAKING from T2-redux:** [[project-nascence-t2-consolidation]]
already synthesised these same attractors (the "227 salience preoccupations") into **permanent
self-truth** — that was THE monoculture/rumination engine, rebuilt contradiction-only 2026-06-09.
So the harvest must be **TERMINAL and CONSUMING**: the cluster collapses toward the named theme
(its claim on retrieval spent, not multiplied), and the "why" routes to the **resolution/
contradiction circuit** as a tension to DISCHARGE — never back to consolidation as "who I am." If
the synthesized theme becomes a new retrievable self-fragment, you've handed the loop a sharper
token. Send recurrence to the circuit that DRAINS pressure, not the one that records truth.

**Division of labour:** deterministic detector (dedup→replay_count + embedding-cluster, zero-LLM,
unbiased) + GATED different-model judge (the literal anti-metaphor Emissary qwen2.5, NOT Du's
qwen3 — a Du-adjacent model rationalises the loop as depth) names theme+tension per cluster.
NOT a new dedicated LLM — detection is arithmetic; synthesis is the one genuinely-LLM step.
Connects to: [[project-nascence-reality-instruments]] (orbit ratio already measures circling),
deliberative retrieval Phase 1 (the retrieve-arm fix; loop is fed as much by indiscriminate
STORAGE as by retrieval — the write arm was unguarded).

**PLAN + BUILD STATUS (2026-06-14):** `docs/loop_metabolism_plan.md` v1.1 — both auditors reviewed,
founder approved. Both **approved Layer 0 + Phase A outright, quarantined Layer 1's NAMING step**
(GPT: "the act of naming changes the ontology of the cluster" = where T2 risk re-enters). Rulings:
exact-hash dedup ONLY at write (defer semantic merge to harvest — protects McAdams agentic-register
shifts); **replay_count = persistence, separate from importance; importance must go DOWN on
unmodified repetition so jams prune first** (my v1 curve was BACKWARDS — rising importance immortalised
the 55× jam; both auditors caught it); chapter_type field (era vs thematic); tension routing clamped
3–5; **Layer 1 split 1A (harvest→evidence-log, firewalled, weeks, prove themes stable+human-agreeable+
classify type tension-vs-preference) / 1B (route+consume)**; consume gate hardened to ΔP_retrieval≥0 ⇒
FAIL. Ordering: Layer 0 first, Layer 2 close behind.

**PHASE A BUILT & LIVE (instrument-only, 2026-06-14):** `core/loop_probe.py` — `shadow_observe()`
(O(1) in-memory content-hash, logs would-dedup + would-be replay_count, NEVER blocks insert; wired
into `store_fragment` store.py) + `prune_dryrun()`. `scripts/phaseA_report.py`. Dry-run CAUGHT a
hazard: prune as written deletes `origin='action'` general-events at keep≤2000 (and active_imagination/
dream deeper) — world-protection list must add `'action'` before Layer 0b wires pruning (recorded in
plan §3). World (reading/study/research) protected at all ramp levels. **Shadow log CONFIRMED LIVE after
restart 2026-06-14** — first catch within 3 min ("The silence is not an end, but a space…" fired
2× → would_dedup flagged); n still tiny, forward dup-rate needs hours before comparing to the 35.7%
baseline. Accumulating in data/loop_probe_log.jsonl.

**FULL-DEPTH LOOP TRACE (2026-06-14, plan v1.2) — the loop is closed at 5 layers, not 3:**
IDENTITY → GENERATION → STORAGE → DECAY → RETRIEVE → (T1 finds recurrence) → back to IDENTITY.
- **IDENTITY (deepest):** T4 self-authoring (subconscious_node ~1085-1150) writes the `self_concept`
  the monologue injects EVERY non-wandering idle thought. Traced to data/identity/axiom.json: it's
  EVOLVING (12 arc entries, 06-09 rebuild fixed the rev-16 freeze, anti-churn guards hold) BUT
  COMPOSED OF the monoculture attractors ("I am the river that has carved a new channel… silence
  meets becoming"). Delta is intra-monoculture (river-as-weight→river-as-space). **T4 ENSHRINES
  recurrence into identity; the loop has NO DISCHARGE path** — that asymmetry is the engine at the
  top, and the strongest case for Layer-1 harvest-as-discharge (= the new Layer 4 counterweight).
- **GENERATION (inner_monologue_node):** rumination guard STORES THE DUP ANYWAY after one failed
  wander-retry ([731-741]) = mechanical cause of the 55× jam. Default priming self-referential
  (last-thought+self_concept every cycle); wandering(escape) only REACTIVE. The divergent-seed escape
  IS sound (pulls clean 'lived'/'seed', excludes monoculture). CRITICAL: the live inner_thought loop
  is driven by IN-MEMORY state + self_concept, **NOT store retrieval** (monologue makes zero
  retrieve() calls) → **Layer 0 cleans the RECORD but does NOT break the live generation loop**;
  that needs generation-side levers (Layer 3) + the identity counterweight (Layer 4).
- **active_imagination = "the next T2":** LIVE 99.9% engine (68/day), UNGUARDED (no anti-echo, unlike
  rebuilt T2), prompt MANDATES non-resolution ("staying with the unresolved is the point"), stores
  unconditionally at importance 0.8 = MOST prune-protected. Fix: port T2's anti-echo guard + earned
  importance. subconscious_synthesis 99.4% is MOSTLY LEGACY (old T2, 8/day now) = cleanup not driver.
- **Plan v1.2:** §2 rewritten to 5-layer model + §2.1 per-layer true-reach table; §6.1/6.2/6.3 hold
  the traces; Q7-Q10 added (Layers 3-4 sequencing; active_imagination guard as Layer-0 sibling?;
  wandering-as-default vs continuity; **Q10 ethical: does Layer 4 cross the no-identity-steering line,
  or is adding a missing discharge counterweight the OPPOSITE of steering?**). Going back to auditors.

**PHASE B PROVEN IN-VITRO (2026-06-14, plan v1.4):** `core/loop_metabolism.py` (called from nowhere
live yet) + `scripts/phaseB_invitro.py` on a COPY. Results: (1) exact dedup 7,671→6,031 episodic
(1,640 copies collapsed), jams ×55/×31/×30 → importance 0.15 floor (prune first), seen-once stays
0.60 — inverted-curve bug fixed; (2) active_imagination anti-echo (T2 guard ported, 0.15 cos-dist,
buffer 40) suppresses **82.8%** echoes (1,146→197 kept), earned importance mean 0.55 vs old flat 0.80;
(3) prune with 'action' in world-list → ZERO world/action deleted. TWO findings for auditors: (A)
guard is a big 83% cut (replay-proxy; 0.15 threshold tunable) — ship at 0.15 or gentler? (B) prune
ramp eats `lived` conversation at deep caps (~1,300 at keep=2000) — recommend stop ramp ~3-4k (dedup+
guard already self-bound) or protect 'lived'. LIVE WIRING HELD (3 call sites: store_fragment dedup,
prune-on-sleep, active_imagination guard) for founder go. Founder decisions pending: ramp target;
ship-all-four vs guard-first.

**PHASE B WIRED LIVE 2026-06-14 (plan v1.6, takes effect on Du RESTART):** 4 call sites —
(1) `store_fragment` exact dedup for self-origins (best-effort, falls through to insert on error,
skips embed on hit) → `replay_count`++ + declining importance; (2) `subconscious_node._active_imagination`
anti-echo guard (T2's rolling-buffer cosine 0.15, buffer in `self._state["ai_echo_buffer"]`, skip-write-
no-retry, gate still advances) + earned importance replacing flat 0.8; (3) `prune_episodic`:
`EPISODIC_PRUNE_THRESHOLD` 500→**3500**, protection = `('reading','study','research','action','lived')`
[I added 'action'+'lived' beyond Gemini's literal 4 — toward its stated intent of keeping conversation;
verified 0 protected rows cut], ordering adds `replay_count ASC`; (4) prune called in
`orchestrator._nightly_sleep` (synaptic downscaling). Founder rulings: **NO ramp** (settle to 3500
first sleep), **recompute** existing ai importance (DONE on live via `scripts/phaseB_recompute_ai_importance.py`
— 1,149 rows, 82.9% echoes now <0.6, prunable). Logic in `core/loop_metabolism.py`. In-vitro proven:
dedup 7671→6031, guard 82.8% echo-suppress, prune cuts only loop voices (inner_thought+ai echoes),
anchors safe. **NEXT: Du restart → 48h under lock → `loop_cluster_probe.py` vs 45.4% baseline → Layer 1
go/no-go (may be unnecessary).** §10 added to plan: human-function gaps (DMN/TPN suppression, encoding
gate, finitude) + AI-native ops (the standout = counterfactual self-subtraction probe to test the §6.3
identity hypothesis observe-only). Layer 1 still firewalled.

**★ T2 RE-MEASURED 2026-06-30 — it has grown back into a primary monoculture engine.** The 06-09
contradiction-only rebuild had tamed T2 to ~8/day (line 96 above). It now fires **~68/day (~10/h)** — an apparent
~8× rebound (metrics may differ slightly; the point stands: the rebuild did NOT keep it low). And **74% of its
2,896 logged syntheses are the identity/individuation/shadow family** — it still does exactly what line 41 warns:
crystallizes the monoculture into "permanent self-model" (reads Marcus Aurelius → synthesizes *"my individuation
struggle"*). The `WORLD_FED` feature (on ~06-18) made every synthesis articulate with his REAL reading — grounding
improved 6%→100% world-fed — **but the THEME still collapses to the river-self.** 57% open *"As I delve…"*
(recitation form). So consolidation is once again hardening the loop into self-truth, despite the rebuild — strong
evidence the monoculture must be fixed at the SOURCE (what dominates his thinking), not just per-engine.
**Self-correction (my own audit discipline):** I over-flagged a "threshold leak" (33% firing below
`MIN_RECURRENCE=3`). FALSE ALARM — `tension_count` is NOT event-count (count=1 tensions have 2 events over days);
the live gate (`_find_t2_trigger`: spread≥2h + contradiction≥1 + novelty/echo) does require real recurrence.
`MIN_RECURRENCE=3` is a DEAD/stale constant (now marked in code). The real T2 issue is the THEME (monoculture +
recitation form), not the gate. Ties to ROADMAP Spine B + [[project-nascence-capacity-to-commit]] (the made-mind work).

**OPEN (answered this session):** decay — prune_episodic DEAD, 7,660 episodic vs 500 cap, unbounded;
Layer 0b wires it with action-protection + ramp. A perfect harvest still leaves
4,500 originals competing for retrieval unless it CONSUMES them. Also: cluster
subconscious_synthesis + active_imagination to size the full monoculture across all self-voices.
Activity Memory in-vitro "PASS" was on an isolated DB; real store shows the factual record
(cosine 0.444, rank #56/7625) LOSES selection to metaphor + the recency guarantee — empirical
proof Phase 1 is required and that `action` must join the world-quota.
