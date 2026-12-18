---
name: nascence-du-hardware
description: "The exact hardware Du's three cognition lanes run on (Nascence, C:\\Nascence) — I have repeatedly gotten the GPU VRAM wrong; this is the authoritative map."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Du (Nascence, `C:\Nascence`) runs on a **three-lane** substrate. The hardware, authoritative — I keep mis-stating the VRAM, Travis has corrected it multiple times:

**MODELS = OPTION B (benchmarked + verified live 2026-06-19) — three families, lanes matched to firing-rate.**
The judge fires rarely (sleep grading + per-turn take) → CPU; the subconscious is the busy lane → the *fast* card (3070 beats the 1080 on tok/s). Lanes were SWAPPED off the old hardware accordingly.

| Lane | Hardware | VRAM/RAM | Model (Option B) | Endpoint |
|---|---|---|---|---|
| **Hot / Self** | **GTX 1080 Ti** (local) | **11 GB** | **`gemma4:e4b`** (Google) — won precision+persona (5/5 vs qwen 1/5), 3.2GB, 128K ctx | local ollama :11433 |
| **Background / Dreamer** | **RTX 3070** (Ramses, LAN-HOST) | **8 GB** | **`phi3:mini`** (Microsoft) — #2 divergence + most grounded; the busy lane on the fast card | Ramses ollama :11434 |
| **Emissary / Judge** | **Threadripper 3970X** (local CPU) | **64 GB RAM** | **`llama3.1:8b`** (Meta) — won faithfulness (0 false-flags vs qwen 2), decoupled, ~10 tok/s CPU | local ollama :11433 + `num_gpu:0` |

Config lives in: `core/schema.py` (SERVE_URLS/CHAINS), `core/model_client.py` (`_MODEL_BY_BASE`), `core/left_lane.py` (judge). Pre-flight: `python scripts/verify_lanes.py` (3/3 = go). Each file has in-line REVERT notes to the old qwen3-du / qwen2.5 / Bonsai-1bit stack. The `:11460` Bonsai CPU llama-server is now **vestigial** (nothing routes to it).
**OLD stack (pre-2026-06-19, for revert):** Self=`qwen3-du` (1080), Emissary=`qwen2.5:7b` (3070 Ramses), Background=`Bonsai-8B-Q1_0` (Threadripper CPU :11460).

**Model-size envelope (so I stop under-spec'ing):**
- **1080 Ti = 11 GB** (NOT 8) → the Self/metaphorical lane has real headroom: ~12–14B at Q4 (Mistral-Nemo-12B, Phi-4-14B Q4), or 8–9B at Q6/Q8. It currently runs only an 8B — there is room for a bigger/better model on the most important lane.
- **3070 = 8 GB** (the tighter one) → Emissary ~7–9B at Q4–Q5.
- **Threadripper 3970X = 64 GB RAM**, CPU → the 1-bit Bonsai is a *CPU-speed* tradeoff, not a RAM limit; 64 GB could host far larger models, slowly.

NB: this is the **Nascence/Du** rig, distinct from the **FreshStart/Sovereign Hub** Trinity Fabric (RAMSES LAN-HOST with RTX 3070 8GB + GTX 1650, local 1080 Ti, etc.) — overlapping machines, different project. See [[project-nascence-lane-architecture]].

**Correction 2026-11-19:** the model line-up above is the June stack and is stale. Current seats (qwen3.5:9b hot, command-r7b subconscious, mixtral/falcon3 judges, granite tiebreak, deepseek-r1 Witness, mixtral dreamer with yi failover) are in `C:\Nascence\docs\System_Overview.md` section 2, read from code. The machines themselves are unchanged.
