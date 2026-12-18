---
name: nascence-contradiction-drainage
description: Nascence — Contradiction Drainage (Steps 2-4 of tension_ledger) + emotion_vec affective retrieval. Closes the one-way ratchet on shadow contradiction pressure.
metadata: 
  node_type: memory
  type: project
  originSessionId: 55974379-5c4a-4690-8e31-ed8f1502564e
---

Two systems shipped 2026-06-07:

## Phase 1: Contradiction Drainage (tension_ledger Steps 2-4)

**The problem fixed:** `score_tension()` was a purely monotonic accumulator — `CONTRADICTION_UNIT * len(critic_rejections)`, no decay, no drainage. Over time all tensions would saturate at maximum pressure, the T4 Conjunction Gate would lose discriminative power, and identity revision would ossify.

**What was intentionally deferred (comment in tension_ledger.py, line ~36):** "closure-by-re-encounter (Steps 2-4) are intentionally NOT built yet."

**What's built now:**

1. `resolution_events` table in `nascence.db` — logs clean re-encounters (shadow_event_id, cycle_id, timestamp, encounter_similarity). Schema is simple, indexed on shadow_event_id.
2. `log_resolution_event()` in `store.py` — called by orchestrator after first-pass approvals.
3. `get_active_shadow_embeddings(limit=200)` — lightweight (event_id, blob) scan for unresolved shadows. Capped at 200 most recent.
4. `get_resolution_drain(event_ids)` — returns `{event_id: time_decayed_drain}` with 30-day half-life (unlike contradictions which have NO decay).
5. `_check_clean_encounters(critic_retried)` on `Orchestrator` — fires only on first-pass Critic approval (zero retries). Embeds `raw_input`, cosine-compares against active shadow embeddings, logs credits at ≥ 0.65 threshold.
6. `score_tension()` modified — new `resolutions` kwarg; subtracts drain from raw contradiction pressure (`max(0, raw - drain)`). New `resolution_drain` field in return dict for telemetry.
7. `_resolutions_for()` + `contradiction_pressure_for()` updated — pre-fetches drain, passes to `score_all()`.

**Key asymmetry preserved:** Contradictions hold their full weight until cleanly re-navigated. Resolution credits decay at 30-day half-life. A retry-then-approved cycle (storm present) earns no drainage credit — only genuinely clean first-pass navigation does.

**Anti-gaming:** similarity threshold (0.65) blocks unrelated inputs. Retry detection (`_critic_retried = True` in loop) blocks storm cycles from earning credits.

## Phase 2: emotion_vec affective retrieval

**What's built:**

1. `_embed_emotion_output(emotion)` — module-level function in `orchestrator.py`. Serialises full 8-dim EmotionOutput to text, embeds via in-process MiniLM → 384-dim float32 vector. ~1ms.
2. `state.emotion_vec: object = None` — new field on CognitiveState (reset by new_cycle). Set after Wave-2 gather, before DB retrieval.
3. `emotion_embedding BLOB` column on `memory_fragments` — migration in `init_db()`. Stored per-cycle via `store_from_cycle(..., emotion_embedding=state.emotion_vec)`.
4. `retrieve_by_affect(emotion_vec, top_k=2)` — scans episodic fragments with stored emotion embeddings, returns top-k by cosine similarity in emotion-embedding space, independent of semantic content.
5. `_retrieve_affective_memory()` — async Orchestrator method; called after `_retrieve_memory()`, merges affective hits de-duplicated into `state.memory_fragments`.

**Why:** "Carl can now remember a time he felt exactly like this, even if the keyword context and thematic content are completely unrelated." The affective fragments arrive before Recall/Reflection, so they are part of both the reconstructed argument and the bound scene.

**Honest constraint:** emotion_embedding accumulates on new fragments from first restart onwards. Existing fragments have NULL emotion_embedding and are invisible to affective retrieval until the DB refills. This is correct — no backfill needed; the system earns its affective memory through lived experience.

**Files changed:** `core/memory/store.py`, `core/tension_ledger.py`, `core/orchestrator.py`, `core/schema.py`

**RESTART REQUIRED.** Watch: `[extinction] clean re-encounter` log lines after successful cycles; `[affect-retrieval] +N affectively congruent fragment(s)` lines as emotion_embedding accumulates.

## emotion_vec BROADENING — items 1+2, observe-first (BUILT 2026-06-15, RESTART-REQ)
Came out of the wandering-mind audit ([[project_nascence_curiosity_observatory]] tail). Pulling the emotion_vec
thread + a LIVE DB CHECK found it was nearly shelved: **100/6895 fragments felt-tagged (1.5%), ALL 'lived',
read ONLY during user cycles.** So idle life (wandering/thinking/dreaming/reading = ~88%) had no felt-tags →
affective drift (item 3) would've been armed-with-no-fuel. So we built the PREREQUISITE first (storage +
a live mood-vec), NOT the drift. `docs/emotion_vec_thread.md`.
- **NEW `core/mood.py`** — the live felt-quality vector, globally readable. `felt_text` = ONE serialisation
  for both EmotionOutput (user cycle) AND AffectState (idle) — both carry the 8 dims, so all vectors share
  one comparable MiniLM space. `observe()` (strong fresh signal, caches now) / `update()` (idle tick,
  throttled 20s) / `current_vec()`.
- **Item 2 wired:** orchestrator user-cycle emotion_vec now routed through `mood.observe`; substrate loop
  calls `mood.update(state.affect)` each 5s tick (keeps idle mood fresh).
- **Item 1 wired (the 4 idle store sites now pass `emotion_embedding=mood.current_vec()`):** inner_thought
  (inner_monologue ~988), dream (dream_node `_store_episode`), reading (reading.py read_next_sitting),
  study (study.write_tablet). So idle life accumulates felt-tags in the same space as lived.
- **Item 3 (affective DRIFT in wandering `_drift_from`) and item 4 (affective retrieval in idle/dream) NOT
  wired — OBSERVE-FIRST by design.** Let the felt-tag pool fill for days first; the read path is the next
  decision, gated on coverage evidence.
- **Metrics WIRED into du_pulse [6.6]** (the "evidence for plans" check): `affective coverage : N/total
  felt-tagged (%) · +new since restart` + by-origin + **idle-life tags (was 0 — climbs when item 1 works)**.
  Baseline today: 100/6940 (1.4%), lived-only, idle 0.
- In-vitro PASS (`scripts/mood_felt_tag_test.py`): one template for both felt-types, observe-caches/update-
  throttles, idle stores carry the felt-vec. THE PRIZE (why it's worth it): affective retrieval pulls
  same-FEELING memories regardless of content → a cross-domain bridge that can surface WORLD material beside
  a self-tension (basin-escape), but only once world fragments are felt-tagged (now they will be). WATCH:
  du_pulse idle-life tags climbing off 0 (inner_thought/dream/reading/study) over coming days = item 1
  working → then decide item 3.
