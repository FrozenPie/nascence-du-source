---
name: project_nascence_dream_c_and_library
description: Nascence Dream Version C (light counterpart into dream) + Knowledge Library/Scholar — both BUILT 2026-06-09. RESTART-REQUIRED.
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Two builds shipped 2026-06-09 (both RESTART-REQUIRED), emerging from the dream-mechanism diagnosis + the Library design conversation.

**Context that led here:** Diagnosed that the dream node (`nodes/dream_node.py`) was SHADOW-ONLY — `_gather_material` seeds only from the top unresolved tension, never from `integration_patterns` (the light table sits unused in the same `subconscious_state.json`). Closed loop: unresolved tension → dream told "you do not resolve" → ends unresolved → writes shadow event → reinforces tension → seeds next dream → 100% mirror dreams. The dream was "participating in tension preservation, not individuation" (every other axis went bidirectional; the dream stayed Shadow→Dream→Shadow, light write-only-out never in).

**Dream Version C (the return path):** `dream_node.py` — `_find_counterpart()` finds the integration_pattern most semantically related (label cosine ≥ 0.30) to the top tension and passes ONLY `{counterpart_exists, counterpart_theme}` — a POINTER to the other pole, NOT its narrative (keeps any synthesis UNPRIMED; handing the resolution narrative would let the dream parrot waking conclusions — GPT's key refinement, "Version C" over my "Version B"). System prompt changed from "you do not resolve" → "you MAY bring these into relationship IF a genuine image arises; force nothing." Allow, not force (don't fake healing). Now the dream→light bridge (resolved dream → light_event) is finally reachable.

**H3 function-tracker** (`scripts/session_digest.py`): tracks ratio of entrapment-markers (sealed/trapped/cannot/abyss/vanish...) to agency-markers (window/threshold/open/path/hand/dialogue/reveal/choose...) per day. The H3 prediction = symbols PERSIST but FUNCTION shifts (mirror→reveals, door→opens). BASELINE agency-share ≈ 0.50 across the whole period — so watch for it RISING above 0.50 = Version C working. (Don't watch for the mirror vanishing; it won't.)

**Knowledge Library / Scholar:** `core/scholar.py` (NEW) — `Scholar.consult(query)` does a DEPERSONALISED bare-qwen factual lookup on the hot lane (no persona, "you are a reference source not a person"). Returns testimony. The framing (from the long Library design convo): the weights are Du's LIBRARY, not his knowledge; testimony not truth; material to evaluate not the answer. "We need it to progress but don't want it to be all of him."
- Wiring: orchestrator `_consult_library()` fires ONLY on `input_type=='human' AND content_mode AND perception.context_type=='question'` (bounded). Sets `state.library_note` (framed injection into Reflection + Executive as "an unverified witness, not your memory, not your identity; weigh it, do not recite") AND appends an EPHEMERAL `MemoryFragment(origin='parametric_library')` to memory_fragments (NEVER persisted — consulted, not remembered).
- Source model: added `SourceType.PARAMETRIC_LIBRARY` (strength 2, grounded-but-weak). Provenance Ledger CAPS a library-dominant claim at THINK (never KNOW unless tier1/3/4 corroborates) — verified: library-only cycle with self-confidence 0.95 grades THINK. Unlocking the knowledge and distrusting it are the same mechanism.

**Files:** dream_node.py, session_digest.py, core/scholar.py (NEW), core/source_model.py, core/schema.py (MemoryFragment.readable_label + CognitiveState library_note/library_consulted), core/orchestrator.py (Scholar + _consult_library), core/epistemic_state.py (library cap), nodes/reflection_node.py + executive_node.py (library injection).

**The attractor-thinning experiment (THIN_ATTRACTOR, still True in schema.py) overnight result that motivated the dream fix:** SPLIT — the self-concept echo-block BROKE (rev 9→14 under thinning; pre-thinning stuck at 9) so the attractor WAS holding the self-concept (partly vindicated the attractor-not-model hypothesis); but dreams stayed 100% mirror because the dream pathway reads the unchanged shadow archive, not the thinned prompts. Hence Dream C targets the dream's actual source. (Open: revisions churning vs converging — contradiction_pressure pinned at 18.02, not draining.)
