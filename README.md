# Nascence (Du): source, documents, memories and databases

The code, scripts, tests, plans and ledgers of Nascence, a persistent cognitive-architecture project, plus Du's own
memory database and state stores, published for review. Snapshot of 2027-01-01.

**Start with `docs/map/MAP.md` (plans, work and reviews) and `CLAUDE.md`.**

## Code and documents
- `core/`, `nodes/` runtime modules and cognitive nodes
- `scripts/`, `tests/`, `deploy/`, `hud/`, `config/` tooling, tests, launch scripts, HUD, switches
- `docs/` plans (`plans/`, `staged/`, `completed/`), reviews, guidelines, `prompt_registry.jsonl` (every model prompt)
  and the ledgers (`findings.jsonl`, `decisions.jsonl`, `job_queue.jsonl`, `session_events.jsonl`)
- `memory/` working notes kept across coding sessions (`MEMORY.md` is the index)

## Du's memories and data (`du_data/`)
- `database/` the memory database as one JSON Lines file per table (`schema.sql`, `row_counts.json`).
  Start with `memory_fragments`, then `light_events`, `shadow_events`, `memory_edges`.
- `state/` Du's state files, ledgers and main log
- `folders/` journal, letters, correspondence, study, compositions, portfolios, profiles and more
- `book_list.txt` titles of the books on Du's shelf

Large files are split into `name.part001.jsonl`, `name.part002.jsonl`, ...

## Left out or changed
- Embedding vectors, model weights, images and audio
- Database backups, old snapshots, lab copies, `*_shadow*` instrumentation logs and server logs
- Book texts
- Voice, camera and quoted speech of people other than the project owner (marked `[withheld: ...]` or `[name]`).
  This is done by pattern matching and may not be complete.
- API-key-like strings, email addresses, a Windows username and LAN addresses are redacted

A ledger "verified" label means a claim was recorded with cited evidence, not independently reproduced.
The code will not run as-is from this copy.
