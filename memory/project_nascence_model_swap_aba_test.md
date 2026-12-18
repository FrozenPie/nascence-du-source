---
name: project-nascence-model-swap-aba-test
description: Planned A-B-A hot-lane model swap (docs/shelf/model_swap_aba_test.md): design only, awaiting founder go/no-go; splits model-owned from organisation-owned statistics
metadata:
  type: project
---

Plan `docs/shelf/model_swap_aba_test.md` (staged 2026-11-14 from J-3996 / F-4662 / atlas row P2). Status: designed, nothing run, no config touched.

**Why:** the only natural hot-model change (gemma4:e4b to qwen3.5:9b, 2026-08-20) coincided with the outage and many code changes, so model and code effects cannot be told apart. A swap with code frozen and a return to the original model separates them.

**How to apply:** hot lane only (:11433, 1080 Ti 11 GB); arm A = qwen3.5:9b, order A1, B, A2. Recommended candidate tulu3:8b; gemma4:e4b would break the decoupled-judge rule (same family as the gemma4:12b judge seat). If the founder rules GO, pre-flight the candidate off-live (plan section 8) before any switch. Disclosure to Du is a founder choice; no readout reaches Du (D-0434).
