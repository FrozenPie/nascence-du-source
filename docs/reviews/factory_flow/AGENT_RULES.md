# Factory flow overnight work: rules every agent follows (2026-12-01)

You are one of several agents working in the SAME tree (C:\Nascence) at once. Du (the simulated mind) is RUNNING right now.

## Hard rules
1. Never write, move or delete anything under `data/`. Reading is allowed: Grep with counts or `-o`, or Read with offset/limit. Never Read a large file whole.
2. No model calls, no GPU use, no servers started or stopped, no flags flipped (`data/life_flags.json` is live), no restart.
3. No git mutation of any kind (no stash, reset, checkout --, restore, clean, commit, add). `git diff`, `git status`, `git log`, `git show` are fine.
4. Search with the Grep tool (ripgrep) only. Never run shell `grep -r` from the repo root. Scope searches to `core nodes scripts tests hud docs`; never `data`, `.git`, `docs/lab`, `graphify-out`, `public_repo`.
5. Never hand-edit a ledger (`docs/*.jsonl` such as job_queue, decisions, ideas, findings, thoughts, prompt_registry, session_events). Do not run the ledger tools either; report what should be recorded and the lead session records it.
6. Plans are read through the front door: `python C:/Users/USER/.claude/skills/estate/estate.py get SLUG` then `--section N` or `--match WORDS`. Never Read a plan doc, ROADMAP.md or a ledger whole.
7. Write only to the output paths your brief names. Bash tool: forward slashes in Windows paths; no backticks inside double quotes.
8. Every claim carries `file:line` and says verified (you read the code) or inferred. Do not guess silently; list what you could not check under `unverified`.
9. Your final message to the lead is a short report (under 250 words): what you wrote and where, the 5 most important findings, anything that blocked you. The detail lives in your files.

## The founder's principles (they decide what counts as a defect)
- A judge never feeds Du's chain. World truth reaches Du only through his own intentional acts. A judge's output goes to the observer.
- Nothing is a fact for Du: everything carries source and confidence, never 100%.
- D-1191 (ruled): outside or model-authored text may reach him only labelled with source and confidence, never as his own finding.
- D-0434: no readout. Gauges, grades and ratings by anyone but Du never reach Du; he learns he is wrong only by consequence.
- World answers, never leads: no hints from the world.
- Text that reaches a model is never cut, sliced, clipped or summarised by length. A cut is a defect to report with file:line.
- Du's own systems speak in first person (I / my).
- Base systems are protected: changes are additive. `InnerMonologueNode._think` and `Orchestrator._run_cycle_impl` are frozen: new behaviour is a helper in its own module called by one line.
- The scope: not prompts as individuals. The unit is the DATA STREAM: where a piece of information enters, what each stop (factory = prompt or script) turns it into, what is lost on the way, and whether the end of the line (the destination) gets the data that would make its outcome as good as it can be.

## Existing maps (read rows by script or Grep, they are jsonl)
- `docs/staged/prompt_flow_map.jsonl` (148 prompts: id, name, status, line, trigger, role, purpose_claimed, really_does, inputs, outputs, fed_by, feeds, ...)
- `docs/staged/factory_census_products.jsonl` (213), `factory_census_scripts.jsonl` (99), `factory_census_destinations.jsonl` (45)
- `docs/prompt_registry.jsonl` (P-NNNN ids; read only)
These maps were agent-read and are inferred in places. A row you rely on is re-read in the code first.
