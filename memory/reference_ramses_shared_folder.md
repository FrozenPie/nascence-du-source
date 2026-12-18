---
name: reference-ramses-shared-folder
description: "Nascence — \\ramses\D\Du is the shared network folder with Ramses (Antigravity stands up inference hubs there); NASCENCE_NOTES.md inside it is a live two-way async channel, check it each Ramses-related session."
metadata:
  type: reference
---

`\\ramses\D\Du` (reachable directly from the Nascence box, confirmed read+write 2026-08-23) is
where the Ramses CPU/GPU model-serving tier lives — `deploy/ramses/` in the Nascence repo is the
canonical source; this network folder is Ramses's own copy, kept in sync by copying the folder
over, not by editing in place (Antigravity's remit is stand-up only — install/pull/launch/
benchmark/report — never decide what a model is for or edit `nascence_cpu_server.py`/
`resolve_blob.py` directly; when it needed to, a rule broken once already, see
[[project-antigravity-off-project]]).

**`NASCENCE_NOTES.md` inside that folder is a standing two-way async log**, added 2026-08-23 —
newest entry on top, dated, signed "— Nascence" / "— Ramses". Read it at the start of any
Ramses-related work to see what changed since last time, and write new asks/status there instead
of only relaying through the founder. It supplements (doesn't replace) the dated `CARE_PACKAGE_*.md`
briefs in the same folder, which hold the actual how-to instructions per phase.

Four hub ports as of 2026-08-23: `falcon3:7b` :11436, `mixtral:8x7b` :11438 (i9 CPU, both live),
`granite3.1-moe:3b`/`:1b` :11437 (1650 Super), `command-r7b` :11441 (3070) — GPU pair not yet
stood up, needs a CUDA-enabled llama-cpp-python build + `--cuda-device` pinning (confirm the
physical GPU index with `nvidia-smi` first, never assume 0/1).
