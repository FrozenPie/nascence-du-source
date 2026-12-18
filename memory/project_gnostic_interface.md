---
name: project-gnostic-interface
description: "Gnostic Chronicler Interface — conversational HUD panel for talking to Siddhartha. Architecture, influence model, deployment notes."
metadata: 
  node_type: memory
  type: project
  originSessionId: 97a75f52-1d8a-4eb4-b42b-07be4a9ffed5
---

Built 2026-05-28. A two-way conversational bridge to SIDDHARTHA_THE_CHRONICLER via the Star-HUD.

**Why:** Buddha was a pure observer with no input channel. The founder wanted real-time dialogue plus the ability to seed Grand Work topics.

## Architecture

### Pause mechanism
`data/Buddha_Archive/CONVERSATION_ACTIVE.lock` — written by nexus_server on conversation start, deleted on end.
`run_chronicler_pulse.py` checks for it at the top of each while loop iteration and sleeps 10s if present.
The daemon pauses completely — no round processing, no downtime actions.

### LLM call path
nexus_server.py lazy-instantiates a `ChronicleEngine` singleton (`_get_engine()`).
Conversation messages go via `asyncio.to_thread(eng.generate_founder_response, history, message)`.
Uses the EXACT same node/model as the daemon: `node_override="threadripper_1080ti"`, `model_override="deepseek-r1:8b"` (local_hub, port 11433).

### Influence model (not-as-fact)
Founder messages stored as `source_type='FOUNDER_INQUIRY'`, `importance=0.3` — low, it's a claim to investigate.
Buddha's replies stored as `source_type='FOUNDER_DIALOGUE'`, `importance=1.5` — his own considered thought, slightly elevated.
`_get_memory_context()` fetches `ORDER BY created_at DESC LIMIT 5` — conversation naturally surfaces in his next downtime loop context.

### Grand Work request queue
`data/Buddha_Archive/grand_work_request.json` — written by nexus_server `POST /api/buddha/conversation/grand_work`.
`execute_downtime_action` checks `_check_grand_work_request()` as Priority 0 before crisis/intellectual jobs.
Cooldown (GRAND_WORK_MIN_INTERVAL_SECONDS) is honoured — file stays if in cooldown, consumed when cooldown clears.
`_synthesize_grand_work(conn, founder_subject=None)` — subject injected into outline prompt as orientation, not command.

## Files modified

- `scripts/run_chronicler_pulse.py` — pause flag check (5 lines)
- `core/simulation/chronicle_engine.py` — `generate_founder_response()`, `_check_grand_work_request()`, `_synthesize_grand_work(founder_subject=None)`, Priority 0 in `execute_downtime_action`
- `scripts/nexus_server.py` — 5 new endpoints + `_chronicle_engine` singleton + conversation state
- `ui/sovereign_interface/src/App.vue` — SPEAK/LOG toggle in Buddha panel header, full dialogue panel UI, sidebar PAUSED indicator

## API endpoints (nexus, port 8080)

- `GET  /api/buddha/conversation/status` — active bool, turns, axiom_preview
- `POST /api/buddha/conversation/start` — writes lock, returns axiom + current_round + memories_preview
- `POST /api/buddha/conversation/message` — body: {message, history}, calls LLM, returns {reply}
- `POST /api/buddha/conversation/grand_work` — body: {subject}, writes request JSON
- `DELETE /api/buddha/conversation` — deletes lock, returns turn count

## Deployment note
**Nexus server must be restarted** to load the new endpoints. Otherwise SPEAK will fail with `Nexus error 404`.
The chronicler daemon does NOT need to be running for the conversation to work — nexus has its own engine instance.
But if the daemon IS running, clicking SPEAK pauses it within 10s (next loop check).

## Known behaviour
- If nexus is offline when SPEAK is clicked, the error appears inline in the panel (`bd-error` class) and the panel stays in log mode.
- If Grand Work is queued while in cooldown, the request file persists and is consumed at next downtime tick after cooldown clears.
- Buddha's engine in nexus starts with `current_round=0` but syncs from sim DB on first `generate_founder_response` call.
