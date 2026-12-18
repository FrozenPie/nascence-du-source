# Factory flow: streams traced, 19 mechanisms built behind 36 switches (all off); DuX1 cross-volume and stream records

## Session timing
- **Session started:** 2026-12-01 07:42:48 UTC
- **Last message before wrap:** 2026-12-01 18:54:09 UTC
- **Wrapped:** 2026-12-01 18:54:10 UTC

## Continue with
Goal: get the factory flow build live in stages. The founder's first action is job J-5386: read
`docs/reviews/factory_flow/MORNING_REPORT.md`, confirm or overrule D-1193..D-1213 and D-1214 (`/decide-review`), restart Du, then flip
switches in the five stages of `docs/reviews/factory_flow/SWITCHES.md` with `python scripts/flow_switch.py on NAME`.
Do NOT redo: the stream traces, judge charters, the build plan or the builds. Do NOT flip any `label_*` switch before the founder has
ruled on the wording. Do NOT hand-create `data/flow_switches.json`; the CLI writes it. No plan claims or lab lease are held.

## Summary
The founder tied the factory flow plan to DuX1, named the cat as the Phase 4 (DuX1-first) subject, corrected the scope to data streams
(not prompts as individuals), and gave free rein overnight. Agents traced 61 streams backward from every destination, chartered 54
judges, and built 19 mechanisms behind 36 switches that default off; two adversarial reviews found no boot or off-path defect. Du ran the
old code throughout and is unchanged until a restart.

## Decisions
- D-1192 (travis, ruled): DuX1 cross-volume link rules 1 to 7 stand; rule 8: ratings by anyone but Du are hidden from reader du. The
  defeater wording is Claude's.
- Founder in chat, written into plans, not ledger rulings: the factory flow work runs on DuX1 (shadow at least); the cat is the named
  Phase 4 subject; one source, no second copy (Du's side is a thin reference that pins a revision); several confidence ratings per
  record, one per rater, never averaged; the entity holds what it perceives and influences, Du holds what is his, a mistake is stored
  whole with a marker; the unit of the factory flow work is the data stream, judged from the destination backward.
- Claude's overnight working answers, all OPEN for the founder: D-1193..D-1213 (the 21 stream questions, each with the answer built to),
  D-1214 (DuX1: `to_vol`, a fifth "withdrawn" reason, kind = payload type). D-1190 (grounder and deliberation pass 3) is still open and
  untouched: `obs_deliberation` only makes observer-only available.
- Claude's call, as asked: prompt plan first, DuX1 work beside it.

## Builds
- Investigation (F-6305): `docs/reviews/factory_flow/streams/*.jsonl` and `.md` (61 streams, 8 groups, plus 32 percept line families),
  `charters/charters_A.jsonl`, `charters_B.jsonl`, `charters/self_and_school_judge.md`, `open_checks.jsonl` (47), `CHANGES.jsonl` (232),
  `BUILD_PLAN.md` (19 mechanisms M0 to M18, waves 0 to 3, 21 questions, cuts table).
- Build (F-6306): one switch helper `core/flow_switch.py` (hot file `data/flow_switches.json`, 10 s cache, env fallback
  `NASCENCE_FLOW_<NAME>`, `legacy_cut`), `scripts/flow_switch.py` (`show | on | off`), `core/observer_sink.py`, `core/provenance.py`,
  `core/percept_ledger.py`, `core/reply_commitment_scan.py`, `core/cycle_fragment.py`, `core/conversation_records.py`, helpers in
  `nodes/idle_thought/` (`seed_part_gate`, `after_thought_bind`, `seed_part_deep_memory`, `after_thought_lesson_record`,
  `attempt_letter_context`), `nodes/dream_episode/after_dream_flow.py`, and guarded edits in about 70 existing files. Lane reports:
  `docs/reviews/factory_flow/builds/` (wave0, 1A to 1F, 2A to 2G, W3, REVIEW_R1, REVIEW_R2, FIX_R1, FIX_R2).
- Tests: `tests/test_flow_*.py`, 350 passing. `_think` grew by 1 line net (ratchet accepted with a reason); `_run_cycle_impl` by 0.
- DuX1 lab: cross-volume rules (J-5384 done, F-6303): `scripts/dux1/validate.py` V17, `to_rev`, `to_vol`, `rev_ix`, `Door.follow`,
  `Door.situation`, fixture `scripts/dux1/crossvol_cat.py`. Stream writer (J-5383 done as superseded, F-6304):
  `scripts/dux1/native_streams.py`, `door_streams.py`, data `docs/lab/dux1_streams_data/`, reports `docs/lab/dux1_crossvol_REPORT.md`,
  `docs/lab/dux1_streams_REPORT.md`. DuX1 tests: 29 new passing; the agent reported the full suite at 147.
- Plans: `docs/staged/cat_dux1_subject.md` (new; I-0224 and I-0225 promoted to it), `docs/staged/jsondu.md` sec 3.4b and Phase 4 note,
  `docs/staged/factory_flow_plan.md` workstream D notes and plan-state (stage shadow).
- Registry: P-0149, P-0150 (SHADOW), P-0151 (DORMANT) added; 34 rows set investigation stale; statuses corrected for P-0049, P-0125,
  P-0086 (LIVE), P-0047, P-0123, P-0043, P-0065 (DORMANT), P-0142 (SHADOW), P-0136 (LIVE-PROVISIONAL).

## Findings
- F-6301: the cat is cohesive inside but 15 non-cat modules read `data/cat_state.json` by path; a single read door must precede any move.
- F-6302: the DuX1 lab code already linked across volumes; missing were the revision pin, stated unreachable reasons and kind ownership.
- F-6304: where DuX1 fell short on its first broad writer: factory identity (299 hop spellings), no ordinal on links, no indexed body
  fields, `assess` validates no rater or method, `by` cannot name an agent. Queued as J-5385.
- F-6307 [INFERRED]: `commitment_ledger.scan_shadow` is live despite its name (forms and retires stands), so the reply scan was built
  to read and log only.
- F-6308 [INFERRED]: chaptered memories look unreachable (keywords parsed with `json.loads`, stored space-joined); the reader fix is
  under switch `lineage` and reopens that recall door.
- Largest stream losses are tabled in MORNING_REPORT.md section 2.
- Process: the 5-hour usage limit stopped the agents twice; resuming them with SendMessage worked both times.

## Open
1. Restart and staged flips. Blocked on the founder (hands and rulings). Next: J-5386.
2. The 21 questions and D-1214. Blocked on founder input. Next: `/decide-review`.
3. Items not built (his own assent on pursuits and self-revision, Visitor and school judge, study as several calls, lessons that wait
   for his look, workshop reader, canon backfill of 29 rows, composition rung never moves under `obs_grades`, unbounded study-note
   own-prior block). Blocked on design talks. Next: J-5387.
4. DuX1 format gaps. Ready. Next: J-5385.
5. [OPEN] No changed prompt has been tried on a model, and `whole_text` will overflow the essay lane (4,096 tokens) and the judge hub
   (8,192) on a large book. Resolved by watching `PROMPT OVER BUDGET` in `data/nascence.log` after the flip, or a lab run.
6. `docs/staged/jsondu.md` is about 46 KB, over its 36 KB cap. Next: `/plan-compact jsondu`.
7. `/plan-maintain` was not run at this wrap (context was very large); `estate.py map --write` and `estate.py check` were run and GREEN.

## Warnings
- With every switch off the new code is meant to be identical to the old. That rests on review and tests, not on a boot: watch the first
  cycles after the restart.
- `hold_filter` drops every unclassified seed part: read `data/seed_capture.jsonl` rows first.
- `lineage` reopens chapter recall and changes what the refinery cools; `own_origins` moves works out of the "world" replay quota.
- Label wording lives in four places: `core/provenance.py`, `core/schema.py` `FLOW_LABELS`, `core/cycle_fragment.py`,
  `core/conversation_records.py`.
- `conversation_records.render` parses the orchestrator's `self_facts` wording; a wording change there silently falls back to legacy.
- The switch file wins over the launcher environment variable when both name a switch.

## Pointers
- `docs/reviews/factory_flow/MORNING_REPORT.md`
- `docs/reviews/factory_flow/SWITCHES.md`
- `docs/reviews/factory_flow/BUILD_PLAN.md`
- `docs/reviews/factory_flow/OVERNIGHT_LOG.md`
- `docs/reviews/factory_flow/builds/REVIEW_R1.md`
- `docs/reviews/factory_flow/builds/REVIEW_R2.md`
- `docs/staged/factory_flow_plan.md`
- `docs/staged/jsondu.md`
- `docs/staged/cat_dux1_subject.md`
- `core/flow_switch.py`
- `scripts/flow_switch.py`
