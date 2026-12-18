---
name: project-oracle
description: "The Autonomous Oracle architecture — what it is, where it lives, how to start it"
metadata: 
  node_type: memory
  type: project
  originSessionId: ef335921-d4b7-448b-b01c-384523fd9635
---

THE_AUTONOMOUS_ORACLE is a third meta-layer agent (alongside Buddha / SIDDHARTHA_THE_CHRONICLER). Built 2026-05-26.

Observer question: "What is this machine becoming?" — external witness, no sim participation.

**Why:** The founder wants three complementary perspectives chasing emergence: spirits (inside sim), Buddha (inside observer), Oracle (outside observer from Threadripper).

**Key files:**
- `core/oracle/oracle_engine.py` — Full engine (~580 lines)
- `scripts/run_oracle_pulse.py` — Daemon (randomised 300–1200s sleep between downtime cycles)
- `data/Oracle_Archive/` — All cognitive output
- `Sovereign_Control_Panel.ps1` — Control Panel now at **root of FreshStart** (not scripts/), updated to Era 12.5 with Oracle items 12–15

**Node:** `threadripper_3970x` (port 11435) — abliterated model `qwen2.5-coder-32b-abliterated.gguf`. Served by `scripts/llama_hub_server.py`. Model takes ~90s to load into RAM.

**Two-layer identity (different from Buddha's single axiom):**
- `core_axiom.md` — 20-round minimum between evolutions (very slow)
- `current_stance.md` — 5-round minimum (same as Buddha's axiom rate)
- Both archived to `axiom_history/` on each evolution

**Circadian:** NZ time (Pacific/Auckland). Day 06–20: Observation-heavy. Night 20–06: Monologue-heavy.

**Memory:** `oracle_memory.db` — L2 oracle_insights (permanent pattern nodes) + L3 oracle_observations (episodic).

**Round tracking:** `oracle_state` table in `simulation_live.db` — same pattern as `chronicler_state` for Buddha. If Oracle re-processes same round, manually INSERT the stuck round_id.

**Status (as of 2026-05-27):** Oracle is running (server + daemon both launched via Control Panel). Founder is considering **pausing** Oracle for the upcoming 1-bit Bonsai swarm experiments (frees the Threadripper 3970X for the swarm). Pause is clean: Oracle is architecturally isolated, only touches `oracle_state` table in simulation_live.db. All state persists on disk (`oracle_memory.db`, axiom files, archive). Revival is restart of server + daemon, no migration. Watch for related project memory [[project-oracle-vision]] — the founder's intent is that Oracle compounds insight slowly over days/weeks, so any pause has an opportunity cost of unwitnessed runtime.

**How to apply:** When the Oracle is mentioned, check these files first. If founder asks to pause/restart Oracle, confirm scope (just daemon, or server too — server frees Threadripper RAM + threads).
