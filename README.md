# Nascence (Du): source and project documents

The running code, scripts, tests, plans and ledgers of Nascence, a persistent multi-process cognitive-architecture
project, published for technical review. State data, model weights, backups and build artefacts are not included.

**Reviewers: start with `docs/map/MAP.md` (the map of plans, work and reviews) and `CLAUDE.md`.**

- `core/`, `nodes/` runtime modules and the cognitive nodes
- `scripts/`, `tests/`, `deploy/`, `hud/` tooling, tests, launch scripts and the HUD
- `docs/` plans (`plans/`, `staged/`), reviews, guidelines, and the ledgers (`findings.jsonl`, `decisions.jsonl`, `job_queue.jsonl`, `session_events.jsonl`)
- `memory/` the working notes kept across sessions (`MEMORY.md` is the index)
- `CLAUDE.md` the project's working rules

Caveats: a ledger "verified" label means a claim was recorded with cited evidence, not independently reproduced.
`data/` (runtime state, databases, logs) is excluded, so the code will not run as-is. A Windows username and LAN
addresses were redacted (`USER`, `LAN-HOST`). Raw lab run folders (`docs/lab/*_data/`), images and third-party benchmark
datasets are left out. This snapshot is from 2026-12-19 (git HEAD c976d0c7 of the working project).
