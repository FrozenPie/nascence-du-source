# J-5682: what capability would justify serving the hot lane from llama-server (D-1087)

2026-12-08. Read-only: ledgers, source and `--help` only. No model was loaded, nothing was switched. Du was up; the job-queue
contention override was used under the read-only allowance.

## What Travis meant (inferred, strong)
**Control vectors**: a direction added to the model's hidden state at chosen layers, so a tone is carried inside the model
and not written into the prompt. The trail:
- T-0176 (11-21): pasted Gemini idea, "RepE control vectors for sub-symbolic affect".
- I-0192: "control vectors blocked: hot lane is Ollama qwen3.5:9b".
- I-0199 (11-22): move the 1080 Ti to llama.cpp "so control vectors / steering ... can reach the hot lane".
- D-1087 (11-27), Travis: "the ability to embed our emotions or whatever it was".

It is not the embeddings endpoint: `--embeddings` is documented as "restrict to only support embedding use case", so a
generating hot lane cannot also serve it.

## What llama-server offers here
- Ollama 0.35.1's own `llama-server.exe` and `C:\llama.cpp\bin\llama-server.exe` (build 9038) both list
  `--control-vector`, `--control-vector-scaled FNAME:SCALE`, `--control-vector-layer-range`. (verified, `--help`)
- The Qwen3.5 graph applies them (`C:\llama.cpp\src\models\qwen35.cpp:155`, `build_cvec`). Checked in the local llama.cpp
  source, not in Ollama's binary, and never run on this model. (verified for the source)
- Ollama's API exposes no control-vector option (I-0192; inferred).
- Also listed: logit bias, DRY and XTC samplers. These are not what D-1087 describes and were not compared with Ollama.

## Limits that size it
1. **Launch-time and server-wide.** `common.cpp:1291-1300` applies the vector when the context is built. The server source
   has no per-request control-vector field (per-request `lora` only). So one fixed vector would colour every call on
   :11433 (idle thought, replies, JSON calls). A tone that follows Du's mood would need a restart per change or our own
   patched server.
2. **D-0862 (2), Travis, 11-18: no activation steering of generation by mood.** The capability named in D-1087 is the thing
   that ruling refused. D-1087 is later but does not mention it. Only Travis can reopen it. D-0434 (gauges never reach Du)
   is the stated concern behind the original question.
3. **No vector exists for qwen3.5:9b.** The only results are on Bonsai-4B (F-5474, F-5475, Phase 1b): the vector matched
   prompt wording for calm tone with half the overt mood words, and was about half as strong but more natural for agitated.
   One tiny model, one judge. It does not carry over to qwen3.5:9b.
4. **Serving cost.** No speed gain (F-5862). The J-4616 test ran at 8192 context; the hot lane is now 24576, so VRAM and
   speed at that size are unmeasured on llama-server.

## Size of the work
- Offline measurement: about 1 to 2 days with Du down. No `llama-cvector-generator` binary is in `C:\llama.cpp\bin`; the
  source is in `tools\cvector-generator`, so it has to be built (or the HF-weights route of
  `scripts/_lab_bonsai_cvec_phase0.py`, which needs unpacked weights).
- Going live afterwards: the J-4373 branch exists and is off (`NASCENCE_HOT_LLAMA`); it also needs the supervisor
  `hot_llama` spec, a 24576-context check, and a new ruling.

## The measurement that would show it is worth having
Du down, spare port, qwen3.5:9b, real idle prompts, calm and agitated axis, three seeds. Arms: no mood; mood worded in the
prompt; control vector at two or three doses. Read by judges from two model families, blind to arm.
Proposed bar (set here, change before running): on at least one axis the vector gets at least 75% of the worded prompt's
tone shift, naturalness no more than 0.2 below the no-mood arm, overt mood words at most half of the worded arm, JSON
parse at least 99% on the lane's JSON prompts with the vector loaded, and no rise in repeated or degenerate text.
Miss it and D-1087's reason to go is gone.

## Next
A decision is open for Travis on whether D-0862 (2) stands. The measurement job is filed and gated on that answer and on
Du being down.
