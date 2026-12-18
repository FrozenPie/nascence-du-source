# .jsondu: four outside reviews folded in, journal shape ruled (D-0905)

## Session timing
- **Session started:** 2026-11-20 09:02:18 UTC
- **Last message before wrap:** 2026-11-20 09:30:57 UTC
- **Wrapped:** 2026-11-20 09:30:58 UTC

## Summary
The founder brought four outside reviews of the staged `.jsondu` plan: two from Perplexity (a plan review, then a "brand new format" design), and two from GPT (six questions as an organising principle, then a full engineering review). Each was assessed and folded into `docs/staged/jsondu.md` or a new amendments document. The founder then ruled the journal's physical shape (D-0905). Nothing was built and nothing was committed.

## Decisions
- **D-0905 (ruled by travis, in chat: "One shape, measure first").** Phase 0 builds one text journal, one record per line, with SQLite projections and a column file for the tuple sample, and measures it against the 250 ms recall budget (D-0453) on named questions. A binary journal is built only for a volume that misses. The defeater was worded by Claude from the ruling's own condition (revisit if the Phase 0 numbers miss the budget or the size ratio is unworkable for a volume); the founder was told and has not objected or reworded it.
- This answers question 4 of plan sec 8 and effectively question 2 (JSON per line versus a custom syntax). Earlier in the session the founder had told Perplexity he wanted to "explore making it a brand new data format" that "does not need to be like json in anyway"; D-0905 is his later call after the GPT engineering review. On the adopted reading, what is new about `.jsondu` is the record model and the question-shaped access, not the encoding.

## Builds
Documents only.
- `docs/staged/jsondu.md`: sec 3.7 added (native-format exploration: record model, journal, projections, query door; the Perplexity round-1 additions adopted; cautions). Sec 3.8 added (six questions mapped onto the record model; retrieval methods are the projections; three cautions). Sec 8 question 4 added and marked answered by D-0905. Sec 9 added, a short pointer to the amendments document. Sec 2's "JSON is a tree" sentence corrected. Three `plan-state` notes; `next` now reads "Phase 0 (J-4544) per the amendments doc sec 5". The file is about 32 KB against a 40 KB lint cap.
- `docs/reviews/jsondu_engineering_amendments_2026-11-20.md` (new): GPT's engineering review taken point by point against plan sections, each accepted, accepted in part, deferred or declined with a reason. Its sec 5 is the current Phase 0 scope.
- Ledger: T-0163 (the session's first thought, open), I-0181 (native physical format idea; logged without `--session`, so it is missing from the rollup).

## Findings
None were recorded in the findings ledger. The points below are design conclusions, held in the amendments document.
- **History starts when conversion starts.** A converter cannot recover what a source has already overwritten. Appended sources (`moments.jsonl`, `geometry_tuples.jsonl`) keep full history; sources rewritten in place (`world_substrate.json`, most state files) give the journal one version per converter run. The plan's undo and revision promise covers only what the journal has seen. [INFERRED] from how those file types are written; which sources are which has not been inventoried, and that inventory is now part of Phase 0.
- **Five layers.** Information contract, history and persistence, projections, query door, outside engines. The spec is written in that order so an index or encoding change never changes what records mean.
- **Uncertainty is several fields, not one list:** origin, observation status, claim status; every number says what kind of number it is. This supersedes the single list in plan sec 3.3, which has not itself been rewritten.
- **A per-record checksum does not detect missing records or a missing volume.** One manifest per run covers all volumes with counts, sequence ranges and a completed marker; a missing or empty expected volume is an error (the F-5128 case).
- **Hidden records can leak through counts, failed lookups and bracket sizes.** The leak test runs against the query door, not the metadata.
- **Of GPT's thirteen retrieval methods, seven are indexes and six are analyses** that need results not yet in existence (a proven metric, a role source, a causal record Du may see). On Du's side "why" can only return his own hypotheses (D-0434).
- **The reviews' research citations were not checked.** None of the papers or standards-status dates was opened. They are leads only.

## Open
1. **Phase 0 build (J-4544, ready).** Its briefing predates this session and the last one's later rounds. Next action: in a fresh session, read plan sec 3 to 3.8 and sec 9, then the amendments document sec 5, and build to that scope (one shape per D-0905; five-layer spec; appended-or-rewritten inventory; all-volume manifest; damage, meaning, leak and evolution tests; inspect, validate and dump tools; p50/p95/p99 on named questions).
2. **Plan sec 3.1, 3.3, 3.7 and 4 still carry superseded wording** (the single uncertainty list, "ignore every line after X" undo, the binary journal as the explored shape, the "both shapes" caution). Sec 9 and the amendments document override them. Next action: reconcile the plan text when the Phase 0 spec is written, watching the 40 KB cap.
3. **Founder questions still open (J-4545, J-4546):** which changes get undo points; whether the name stays `.jsondu`; whether model-extracted roles are acceptable as lab-only candidates for thought-side analogy. J-4545's question about JSON per line versus custom syntax is now answered by D-0905; the job text has not been updated. None blocks Phase 0.
4. **Plan maintenance pass.** `plan_maintain.py --session` was started in the background at wrap and had not finished when this was written. [OPEN] Confirm it completed (log in the wrapping session's scratchpad, which may be gone) or simply re-run it.
5. **UDMS internal space inventory and the four maths-audit bugs (F-4028..F-4042)** remain owed from the previous handoff; untouched this session.
6. **Earlier founder directions on `.jsondu` are still not in the decision ledger** (real format, writers unchanged, JSON round trip, UDMS as geometry engine, design for later live use). Only D-0905 is.

## Warnings
- Do not build a binary journal or hand-written indexes in Phase 0; D-0905 rules it out unless the measurements miss.
- Do not re-argue format versus record model (previous handoff's warning, still standing). The cautions in plan sec 3.5 to 3.8 and the verdicts in the amendments document are Claude's reading, not founder rulings.
- Phases 3 and 4 (any live reader in Du, any store becoming `.jsondu`-first) still need a founder ruling. "Du discovers new ways of finding" is live use and sits behind that ruling.
- Script-found candidates, assessments and hidden world records must never reach Du (D-0434).
- Nothing from this session is committed. The working tree also holds the previous session's uncommitted `docs/staged/jsondu.md` and its handoff.
- The full `/session-resume` pass was skipped this session; only the previous jsondu handoff was read.

## Pointers
- `docs/staged/jsondu.md`: the plan (sec 3.7, 3.8, 8, 9 are this session's).
- `docs/reviews/jsondu_engineering_amendments_2026-11-20.md`: the amendments and the Phase 0 scope.
- `docs/session_handoffs/HANDOFF_20261120_084935_jsondu-data-format-plan-staged.md`: the previous session.
- Memory: `project_nascence_jsondu.md`.
