---
name: project_nascence_left_lane
description: "The Emissary (left lane) BUILT 2026-06-10: parallel narrow-attention take on Ramses 3070 (qwen2.5:7b), offered to Reflection/Executive — the dreamer rules. Deterministic arithmetic override. RESTART-REQUIRED."
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

**THE EMISSARY / LEFT LANE — BUILT 2026-06-10 evening (RESTART-REQUIRED).** The two-hemisphere design, founder-directed: **the dreamer rules** (right = Master = qwen3-du local 1080 Ti, full pipeline/identity/voice); the **left = Emissary** = `core/left_lane.py` → Ramses RTX 3070 (LAN-HOST:11434, qwen2.5:7b — chosen by left-lane battery over qwen3.5:4b/llama3.x/coder-14b: JSON 3/3, hard multi-step 2/3 incl. the sequencing class, 78 tok/s GPU-resident; qwen3.5:4b disqualified for think-mode budget leaks, coder-14b for VRAM offload). NOT pop left/right (that's task-routing again — the thing that kept failing); McGilchrist framing: same moment, two MODES of attention (narrow/grasping vs broad/contextual), asymmetric authority, inhibitory integration. Gazzaniga's left-interpreter = Du's existing pathology (confident self-narrative confabulation) — so the NEW lane is the narrow/factual attention, offered to the Master.

**Mechanics:** dispatched via `asyncio.create_task` at cycle start for human AND internal (autonomous) cycles — true parallelism with the local waves; gathered before Reflection (`wait_for` 6s; warm path 0.9-1.2s, cold-load first call fails open and self-heals since ollama keeps loading). Take = {literal_ask, direct_answer, key_facts} at temp 0.0, landed in `state.left_take`, injected into Reflection + Executive prompts as "YOUR FOCUSED HALF... use them, build on them, or set them aside" (anchored after the library_note blocks — same testimony ethic). Never speaks to the human, never vetoes, never routes; fail-open everywhere (Ramses = documented SPOF).

**Day-one catch by the smoke harness:** Emissary offered a confident WRONG number (60 for (23-7)*4 at temp 0.1, non-determinism) and Du used it; the effector backstop fired (UNMET→retry) but couldn't repair against the wrong offering still in the prompt. Fix: temp 0.0 + **deterministic arithmetic override** — for explicit digit-arithmetic `task_constraints.extract` computes the true value and the take carries THAT ("verified deterministically"); neither model votes. Re-run: "The number is 64", first pass, in voice. Lesson recorded: an authoritative wrong offering is worse than no offering; smoke_test.py now exercises the full bicameral path.

**Next steps deferred:** left take grounding idle monologue/reading digests; supervisor monitoring of the remote lane (health-note only — can't restart remote); Ramses `powercfg /change standby-timeout-ac 0` (founder-side, prevents the silent-sleep freeze); judge by system-level dual-mandate + whether the book gets opened. Related: [[project_nascence_qwen3_swap]], [[project_nascence_error_pathway]].
