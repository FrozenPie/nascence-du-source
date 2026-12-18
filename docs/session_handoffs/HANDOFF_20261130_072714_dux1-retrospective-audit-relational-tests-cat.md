# DuX1: shelved-plan audit, carriers, two null retrieval retests, moment key reconciled, the cat's thin observations

## Session timing
- **Session started:** 2026-11-30 04:22:57 UTC
- **Last message before wrap:** 2026-11-30 07:27:13 UTC
- **Wrapped:** 2026-11-30 07:27:14 UTC

## Continue with
Goal: fix the cat's observations (job J-5225, needs the founder; design first, nothing built), then clear the DuX1 jobs it touches. First action: `python C:/Users/USER/.claude/skills/estate/estate.py brief J-5225`, then read `docs/lab/dux1_subject_truth_inventory_REPORT.md` Part B and F-6085/F-6095. Do NOT run J-5219 (gated on J-5220, now reported; its design must change first), do NOT re-run J-5199..J-5221, do NOT edit `core/activity_memory.py` before a founder ruling, and do NOT treat any Claude label or truth rule as the founder's. This window released all its claims; nothing is held. Nothing from this session is committed (manifest below).

## Summary
GPT suggested old plans may have been shelved because of representation limits. The audit (J-5199) found no verdict resting on old stores losing data; the J-5193..5195 gaps were the DuX1 converter losing data and writers that never fired (F-6046, F-6051). We then built the D-1145 carriers (J-5209), ran two pre-registered held-out retrieval tests (J-5209, J-5211): both null, the big SERVING gain is leakage, a time window explains the rest. Founder noticed the cat is interacted with constantly; the data shows 304 cat observe events that are only timestamps and labels collapsed onto one counter fragment (F-6085).

## Decisions
Founder rulings by chat, recorded by travis: **D-1145** carry fragment_context (CONTEXT/1 plus exact at_moment), field relations (chapter_id, derived_from, encounter_id), memory_edge_flags as an edge attribute, co_recall_ledger as SERVING/1 event blocks with no pair edges; identity_estate out of scope until an identity-geometry test exists. **D-1146** fields only: add shadow-only seed ids, seed scores, importance and trail ids to the M2 shadow rows; no memory_links arm. Founder yes (no ledger entry needed) to: queue J-5199, J-5200, J-5201, run them, merge the retests into J-5209, queue J-5220 and J-5221, and fix the cat in a new session. Open decisions D-1138..D-1144 untouched. Claude only recommended, never ruled.

## Builds
- **J-5199** audit of 26 of about 64 candidate plans: `docs/lab/dux1_retrospective_audit_REPORT.md`; F-6046, F-6048..F-6051 (17 no change, 4 conversion repair, 2 representation repair, 2 new experiment, 1 still rejected).
- **J-5200** memory_links as a second adjacency in M2 replay: `docs/lab/J-5200_memory_links_replay_REPORT.md`; F-6059..F-6063. Adds reach, below the 0.4 bar; replay approximate (shadow log has no seed ids).
- **J-5201** relational stores the converter ignores: `docs/lab/J-5201_nondb_relational_stores_REPORT.md`; F-6054..F-6057.
- **J-5209** (merged build and retest): `scripts/dux1/carriers.py`, `j5209_*.py`, `tests/test_carriers.py`, `docs/lab/dux1_merged_retest_REPORT.md`, `docs/lab/J-5209_data/`; F-6064..F-6067. Carried counts equal source counts; validator 0 errors, round trip 0 mismatches; 95/95 suite (I re-ran it); relation coverage 24.45% to 76.89%.
- **J-5211** new frozen set of 202 questions (sha256 e9f8422d...): `docs/lab/dux1_new_questions_REPORT.md`, `scripts/dux1/j5211_*.py`; F-6075..F-6077. Null.
- **J-5221** moment key reconciliation: `docs/lab/dux1_moment_key_reconciliation_REPORT.md`; F-6093, F-6094.
- **J-5220** subject and truth inventory: `docs/lab/dux1_subject_truth_inventory_REPORT.md`; F-6095..F-6097.
- Two pasteable reviews for GPT: `docs/reviews/dux1_retrospective_findings_2026-11-30.md`, `docs/reviews/dux1_plan_status_for_gpt_2026-11-30.md`. GPT replied (in chat, not saved to a file) with an independent assessment and a recurring-subject proposal.
- Jobs added: J-5199, J-5209, J-5210, J-5211's spawns J-5212 and J-5219, J-5220, J-5221, and agent-spawned J-5200 follow-ups J-5207, J-5208 (closed as ruled), J-5222, J-5223, J-5224; and J-5225 (the cat fix).

## Fixes
No existing code was changed. New files only (list in the manifest). Ledger rows written through their tools. J-5222 was logged without a session id, so it is missing from this session's rollup.

## Findings
- GPT's claim that old stores limited old plans is not supported: nothing was found created then lost; most edge gaps were never written (F-6046, F-6051 inferred). The writers that never fired or fired late are the most common cause; "mechanism: writer never fired" belongs in any failure-type table.
- Both retests are null. The SERVING gain is answer leakage (275 of 275 dream question-answer pairs co-served in `source=dream` ledger rows, F-6066). A time window alone matches or beats every relation (F-6067, F-6076). Only truth family TI x DF is both independent and unflagged near n of 60 (F-6096), and every arm scored 0 at n=12 there.
- The 32% versus 100% moment discrepancy is solved (F-6093): the 32% counted uncut text, not the same thought; moment thoughts are cut at 220 characters in about 63% of rows (I counted 52,274 of 82,630 myself). `own_moment_ts` equal to the moment ts is a safe identity key for 16,207 moments (19.6%), 0 text contradictions; F-6021's "not a safe key" is withdrawn for those. `moment_ts` is never a thought key. The 61,665 prefix pairs beyond the key stay "reconstructed, labelled" [INFERRED, F-6094].
- Cat: 304 cat observe events, 420 oystercatcher, 76 driftwood in `activity_events` (db `data/memory/nascence.db`, read-only), only ts, action, target label and fragment_id. All 152 'the cat' events share one counter fragment with no context and no edges. The 152 versus 215 mismatch is the table starting 2026-08-29 (F-6095), not lost events. The world substrate has no cat objects. Identity is labelled by a text-cue rule for 704 of 9,725 referent-ledger rows (tom 415, grey 289); 14 of 16 tom-labelled look rows fall outside tom's visit windows (J-5223). The writer is `core/activity_memory.py` (summary text built near line 59, inserts near lines 150 and 190).
- Dandelion b443 is not rare (222 observations on 11 days); thyme 250 on 48 days; driftwood 101 on 36 days: these have object ids, the cat and oystercatcher do not.
- 76.89% coverage by family: chapter 42.3%, encounter 34.1%, ledger 31.5%, links 21.7%, moment keys 14.4%, derived_from 11.8%, edges 3.5%, dream part_of 1.5%. The unrelated 46,395 fragments: 59.0% ordinary thoughts with no writer, 21.8% created before the writers, 11.2% action counters keyed by label, 6.2% origins with no relation type, 1.75% undetermined [INFERRED reasons].
- The 220-character cut on stored moment text may matter beyond DuX1 if that text reaches a model (repo no-cut rule); not checked (J-5222).

## Open
1. **The cat fix, J-5225** (needs founder; options A carry activity_events in DuX1 [J-5224], B fix the writer so each sighting is its own fragment with context and subject identity, C both). Blocked on: founder design call. Next: bring options to him; open a decide entry; no code before ruling.
2. **J-5224** founder call on carrying activity_events (cat, oystercatcher, driftwood) in DuX1. Blocked on: founder input.
3. **J-5223** cat identity label versus world windows. Ready. Next: `estate.py brief J-5223`.
4. **J-5222** does the moment embedding embed the 220-cut text, where is the cut applied, check the far-apart own-key pairs. Ready.
5. **J-5219** scale question set to n~60: gated on J-5220; its design must first use only independent truth cells (J-5220 report). Blocked on: redesign.
6. **J-5207** why 38,265 `embedding_matrix.npz` vectors differ from the DB (37,104 are readings). Ready.
7. **J-5210** build the shadow-logging fields (D-1146): additive, helper module, restart-gated, run `function_size_ratchet.py check` and `cut_census.py --check`, UDMS dossier first. Ready.
8. **J-5212** mark source=dream SERVING rows as copies and add `test_carriers.py` to the suite list. Ready.
9. D-1138..D-1144 and J-5203/J-5204/J-5206 from the earlier handoff remain open.
10. The plan doc `docs/staged/jsondu.md` Current State and "next" line are stale (still says to re-run the retest). I offered to update it; not done.

## Warnings
- Nothing is committed. The shared tree has other windows' uncommitted work (`git status` shows many modified ledgers and docs/map files). Commit explicit paths only; never `git stash/reset/checkout --/restore/clean`.
- Agents' reports are model output. I verified existence, ledger rows, the 95/95 suite, hash and time ordering of the frozen sets, and the 220-length count; I did not recompute per-plan audit verdicts or retest tables. Several leakage checks were added after seeing results (post hoc). Class ii n is small; no multiple-arm correction.
- The scratchpad holds about 4 GB of DB copies and volumes and will not survive; rebuild with `scripts/dux1/j5209_full.py` if needed.
- Du was down for every read (log ends "Nascence shutting down." at 12:43). If Du is running, do no DB copy work.
- Visibility of CONTEXT blocks (du for non-hidden fragments, lab otherwise) is the agent's reading, not a ruling.

## Pointers
- Commit manifest (explicit paths; none staged): `docs/lab/J-5200_data/`, `docs/lab/J-5200_memory_links_replay_REPORT.md`, `docs/lab/J-5201_data/`, `docs/lab/J-5201_nondb_relational_stores_REPORT.md`, `docs/lab/J-5209_data/` (4 MB retest_results.json), `docs/lab/J-5211_data/` (10 MB retest_results.json), `docs/lab/J-5220_data/`, `docs/lab/J-5221_data/`, `docs/lab/dux1_retrospective_audit_REPORT.md`, `dux1_merged_retest_REPORT.md`, `dux1_new_questions_REPORT.md`, `dux1_subject_truth_inventory_REPORT.md`, `dux1_moment_key_reconciliation_REPORT.md`, `docs/reviews/dux1_retrospective_findings_2026-11-30.md`, `docs/reviews/dux1_plan_status_for_gpt_2026-11-30.md`, `scripts/dux1/carriers.py`, `scripts/dux1/j5209_*.py`, `j5211_*.py`, `j5220_*.py`, `j5221_*.py`, `scripts/dux1/tests/test_carriers.py`, and this handoff. The shared ledgers (`docs/*.jsonl`, `docs/map/`) also changed but hold other windows' rows too.
- `docs/staged/jsondu.md` (plan), `docs/plan_history/jsondu.md`
- `core/activity_memory.py` (the writer to look at for the cat), `data/cat_referent_ledger.jsonl`, `data/cat_state.json`
- `docs/lab/J-5211_data/questions_frozen.json` with `questions_frozen.sha256`
