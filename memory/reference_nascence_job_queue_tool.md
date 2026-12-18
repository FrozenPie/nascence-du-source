---
name: reference-nascence-job-queue-tool
description: "/job-queue (built 08-23, hardened same day) — urgency-weighted work queue split by autonomy (ready vs needs_input), lab_mode (timing: suited to a Du-down window), and isolation (safety: must run against a sandboxed copy via lab_env.py, never live state). `spawn --kind ... --from decision:X|plan:Y` is now the preferred way to create a job from a plan/decision read. `next` prints a self-contained briefing for a FRESH Claude Code Desktop window."
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T09:58:04.069Z
---

Built 2026-08-23 for Travis's described workflow: find jobs, weight them, split ready-to-execute from
needs-founder-input, then open a NEW Claude Code Desktop window on the project and hand it a
self-contained briefing — no dependency on the conversation that found the job. Script:
`C:\Users\USER\.claude\skills\job-queue\job_queue.py`. Store: `C:\Nascence\docs\job_queue.jsonl`.

Wired into `/plan-maintain`'s run order as a read-only status line (job-queue is manually curated,
not a rebuild target like the other 6 tools).

**Hardened same day (2026-08-23, after a real incident):** a session's own verification trace for a
job (J-0005, music-listening bug) temp-pathed a module's own log/state globals but missed a
TRANSITIVE write into the live memory DB through a shared store call — leaked 22 fake fragments,
caught/backed-up/cleaned with founder approval. Fix, now load-bearing in the tool itself rather than
just a memory to recall: `lab_mode` (renamed conceptually, field unchanged) is TIMING-only now;
a new `isolation` field (`"none"`/`"required"`) is SAFETY — defaults to `"required"` for the new
`test`/`lab_experiment` categories. `~/.claude/skills/job-queue/lab_env.py`'s `isolate()` context
manager patches `core.memory.store.DB_PATH` at its one choke point (covers every transitive
`store_fragment`/`_connect` call automatically) plus any module-specific globals passed via `also=`.
Any `test`/`lab_experiment` job's briefing gets this reminder auto-appended by `spawn`. See
[[feedback-test-isolation-live-stores]] for the underlying lesson.

Also added: `spawn --kind build|analysis|backfill|test|lab_experiment|doc --from decision:D-XXXX|
plan:slug` — sugar over `add` that sets `category`, `spawned_from` (a STRUCTURED link, not just the
free-text `source` string — graphable by memory-links/plan-liveness), and the right `isolation`
default in one call. Prefer this over `add` when a job comes directly from reading a plan/decision.

Seeded with 5 `ready` jobs 2026-08-23 morning from that session's `/decide` rulings (J-0001..J-0005,
D-0001/D-0006/D-0007/D-0010/D-0012). By session's end the same day, a full hospital-triage pass (see
[[reference-nascence-gauge-check-tool]]) had grown the queue to 58 open jobs, including 16 freshly
spawned (J-0043–J-0062 range) covering every one of the 19 P0/SHADOW-stage plans.

**Why:** a ruled `/decide` entry often implies real follow-up work, and that work was previously
living only in chat or a plan doc's prose "What we're doing next" — easy to lose track of, and
useless to a fresh session with no memory of the conversation that found it.

**How to apply:** when a `/decide` ruling or investigation surfaces concrete follow-up work, use
`spawn` (not `add`) with a genuinely self-contained briefing (file paths, background, acceptance
criteria). Set `isolation required` (or use a `test`/`lab_experiment` kind) for anything that will
run or trace live-touching code, and point the briefing at `lab_env.py`. Run `next` / `next --lab`
to get the next thing to paste into a new window. See [[reference-nascence-liveness-decide-tools]]
for the decision ledger this usually sources jobs from, and
[[reference-nascence-gauge-check-tool]] for the triage layer that now feeds it in bulk.
