# DuX1: purpose reset to "native writers and new links", first native writer built, cat sighting shadow writer shipped

## Session timing
- **Session started:** 2026-11-30 07:36:12 UTC
- **Last message before wrap:** 2026-11-30 08:20:12 UTC
- **Wrapped:** 2026-11-30 08:20:13 UTC

## Continue with
Goal: build DuX1 native writer #2 (the founder picks: a hypothesis with its supporting observations and thoughts, or relationships such as Du and the cat), and read the first live rows of the cat shadow log once Du has run. First action: `python C:/Users/USER/.claude/skills/estate/estate.py get jsondu --section 1`, then open `docs/lab/dux1_native_cat_REPORT.md` and `scripts/dux1/native_sightings.py` as the pattern to copy. Do NOT judge DuX1 by retrieval gain or the open moment-key decisions (D-1138..D-1144 are deferred), do NOT re-run J-5199..J-5224, do NOT edit `core/associative_recall.py` before a founder go (J-5229). No claims are held.

## Summary
Continued the 11-30 DuX1 work: ran five lab jobs in parallel (J-5222, J-5223, J-5207, J-5212, J-5224), the founder ruled option C on the cat observations (D-1149), and I built the DuX1 activity_events carrier plus a log-only shadow writer in Du. The founder then reset the purpose of DuX1: the dandelion was only the spark; it is a tool for writing and linking things JSON never could (knowledge, confidence, relationships, everything). I recorded that, wrote the plan, and built native writer #1 (cat sightings as claims with plural assessments). Du was restarted by the founder at wrap time.

## Decisions
- D-1149 (travis, option C, 2026-11-30, via AskUserQuestion): fix the cat's observations by BOTH carrying `activity_events` in DuX1 (J-5224) and building the writer fix (J-5226), additive, shadow first, restart-gated. Defeater: revisit if world cat identity is not recoverable, or the shadow writer changes recall.
- Founder purpose statement (chat, not a decide row): DuX1 exists so we can have writers for things we never could and new ways to link things: memories, knowledge, confidence, relationships. Saved as memory `feedback_dux1_purpose_new_tool_not_retrieval.md` and plan `docs/staged/jsondu.md` section 1 item 6. The plan's `next` line was reset (plan-state).
- Founder OK'd killing a stuck grep that blocked `findings.jsonl` (it had already exited).
- Retrieval-driven decisions D-1138..D-1144 remain open and are deprioritised by this purpose; not ruled.

## Builds
- J-5224 done (F-6105): `scripts/dux1/carriers.py` `select_activity`/`activity_records`/`activity_to_json`, types ACTIVITY/1 and ACTED_ON/1; 18,353 events, 5,585 counter fragments; full-copy run validator 0 errors, round trip 0 mismatches (`docs/lab/J-5224_data/full_result.json`, wired into `j5209_full.py`).
- J-5212 done (F-6102): `select_dream_sets`, `copies: DREAMT_FROM` on 563 of 571 dream SERVING rows; `test_carriers` in the suite.
- J-5226 shadow half BUILT, job still open (F-6106): `core/activity_sighting.py` `attempt_sighting_shadow`, one call line in `core/activity_memory.py` `record` via `_sighting_shadow`; hot flag `activity_sighting_shadow` set TRUE in `data/life_flags.json` (git-ignored); writes `data/activity_sighting_shadow.jsonl`. Test `scripts/_test_J5226_sighting_shadow.py` 5/5, `_test_J-3395` ALL PASS, function_size_ratchet, cut_census, prompt_registry green. Design note `docs/staged/cat_observations.md`.
- Native writer #1 (F-6108): `scripts/dux1/native_sightings.py` + `tests/test_native_sightings.py` (suite 117/117), report `docs/lab/dux1_native_cat_REPORT.md`, output `docs/lab/dux1_native_cat_data/`.
- Commits: `3baa4311` (carriers, shadow writer, reports), `b46815a0` (purpose in plan, native writer #1).

## Fixes
- Spawned: J-5226 (writer, open), J-5229 (fix `associative_recall._refresh`, needs founder go), J-5230 (rebuild embedding cache on a copy and re-read J-5200 recall instruments, ready, isolation required). J-5225 and J-5224, J-5222, J-5223, J-5207, J-5212 closed.
- Plan edits only: `docs/staged/jsondu.md` (section 1 item 6, next line), card `cat_observations`.

## Findings
- F-6100 (J-5223): tom look labels are text cues; only 2 of 16 fall in a tom visit window; the window check is circular (same writer); grey has 3 look rows and no world window. Claude's rules, not the founder's.
- F-6101 (J-5222): the moment embedding is the MiniLM vector of the 220-char cut text (cosine 1.0, 200/200); cut removed in 451dd687 (J-4961); 3 of 10 far pairs follow the moment by 20,398 / 82,895 / 509,577 s, unexplained.
- F-6102: dream-copy marking (see Builds).
- F-6103 (J-5207): 38,265 stale vectors in `embedding_matrix.npz`; `_refresh` never re-reads cached vectors; 37,104 are readings rewritten by the J-5113 repair (11-28) with no timestamp bump; 1,161 by `activity_memory.py:139` and others; live `recall_trail` scores with the stale vector; 49 of 109 served events since the repair contain one. J-5200 recall shadow instruments were measured on stale vectors.
- F-6108: native writer #1 standing counts: 2 claims corroborated by both methods, 22 by one method (14 label only, 8 window only), 3 against only, 364 no evidence. A look outside every window is `no_evidence`, never `against`.
- Operational: `findings.jsonl` was write-locked for about 25 minutes by a runaway `grep -a -oE ... docs/findings.jsonl` started 8:40pm local from another window; `os.replace` fails while any process holds the file open. Subagents could not record findings meanwhile; I recorded F-6101..F-6103 afterwards.

## Open
1. Native writer #2: founder picks hypothesis+evidence (my recommendation) or relationships. Add the cat state-machine location (from the shadow log) or `cat_presence_gauge her_location` as an "against" method so assessments can truly contradict.
2. First live read of `data/activity_sighting_shadow.jsonl` after Du has run: check rows exist, `tom_location`/`tom_activity` filled, `cat_target` true only for real cat sightings. Then a founder ruling on promoting sightings to their own fragments (J-5226 phase 3).
3. J-5229 fix recall cache invalidation, needs founder go; J-5230 rebuild cache on a copy (ready).
4. J-5210 (D-1146 shadow-log fields) not built; J-5219 (scale question set) needs redesign first; J-5222 loose end: three far-apart own_moment pairs.
5. D-1138..D-1144 open, deprioritised. Schema volume does not yet declare the new native type names (ENTITY, SIGHTING, CLAIM, ASSESS, ABOUT, ASSESSES, ACTIVITY, ACTED_ON); default catalogue only.
6. `docs/staged/jsondu.md` older Current State bullets still read retrieval-first; `[OPEN]` whether to fold them.

## Warnings
- Du was started by the founder right after this wrap; the shadow flag is on and the new `record()` call runs live for the first time. If cat deeds or `activity_events` writes misbehave, set `activity_sighting_shadow` false in `data/life_flags.json` (hot flag).
- The shared tree holds other windows' uncommitted ledgers and docs. Commit explicit paths only; never git stash/reset/checkout--/restore/clean.
- Do any DB copy work only with Du down (check `nascence.log`). My scratch DB copies are deleted.
- All identity methods and truth rules here are Claude's, never the founder's. `native_sightings.py` writes `by: script`, status candidate.
- Subagent reports were checked for existence and ledger rows, not recomputed (J-5222, J-5207, J-5223 numbers are the agents' own).

## Pointers
- `docs/staged/jsondu.md`, `docs/staged/cat_observations.md`
- `scripts/dux1/native_sightings.py`, `scripts/dux1/carriers.py`, `scripts/dux1/tests/test_native_sightings.py`
- `core/activity_sighting.py`, `core/activity_memory.py`, `data/activity_sighting_shadow.jsonl`
- `docs/lab/dux1_native_cat_REPORT.md`, `docs/lab/J-5207_embedding_matrix_stale_REPORT.md`, `docs/lab/J-5222_moment_emb_cut_REPORT.md`, `docs/lab/J-5223_cat_identity_truth_REPORT.md`
