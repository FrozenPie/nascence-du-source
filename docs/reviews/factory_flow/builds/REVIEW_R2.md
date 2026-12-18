# REVIEW_R2: adversarial review of the factory flow build (reviewer 2, 2026-12-02)

Read-only review of `git diff HEAD` for 46 changed files (2,069 added lines) plus the new files
`nodes/dream_episode/after_dream_flow.py`, `nodes/idle_thought/attempt_letter_context.py`, and the three helpers they
lean on (`core/flow_switch.py`, `core/provenance.py`, `core/observer_sink.py`). `core/letter_store.py` is tracked and
unchanged. No modified `.py` under core/ or nodes/ fell outside both reviewers' lists.

Method: every hunk read; two AST passes over all 50 files (syntax, duplicate helper names, names never defined);
targeted reads of the surrounding code where a hunk was not self-evident. Nothing was imported or run against `data/`.

**Result: no S1 and no S2 found in these files.** With every switch off I could not find a hunk whose strings, call
order, stored rows, return shape or exceptions differ from HEAD. The defects below are on-path (S3) and rule
breaches (S4).

## Defects

| # | Sev | Where | What is wrong | How I know | Minimal fix |
|---|---|---|---|---|---|
| 1 | S3 | `core/composition.py:409-419`, `core/nature_study.py:~152-163` | With `obs_grades` on, the judge's score still drives the lesson. `run()` calls `_record(...)` with the real score BEFORE it withholds it; `_record` only skips the competence write. The score and the feedback go into the state history, and the rung is stepped from it. The rung picks the task he is given, so the grade still reaches his chain. | `_record(kind, task, piece, score, feedback, ...)` then `if _flow_on("obs_grades"): ... score, feedback = None, ""` (composition.py:380-388). In `_record`: `d["history"].append({... "score": ... round(score, 2), "feedback": feedback[:120]` and `d["rung"] = _step(_state_rung(d), d["history"])`. | In `run()`, when the switch is on, send to the observer first and call `_record(..., score=None, feedback="", graded=False)`. Decide with the founder what steps the rung when no grade is consulted. |
| 2 | S3 | `core/memory_levels.py:1079-1092` (commit at :1087) | With `obs_gist` on every gist is stored as an `origin='gist'` level-1 row, including one the checker flagged as a genuine invention (`_genuine_invention`). `gist` is in `_GROUNDED_ORIGINS`, so an invented gist surfaces in his grounded recall. The build note says "every gist is stored", so this is as designed, but it removes the only guard on invented content, and that guard is a code check (`verify_invention_claims`), not a judge. | `_eligible = False` then `if PHASE1_ENABLED: _held_gid = _commit_gist(gist, kind, crows, None, demote=False, derived=True)` with no reference to `_genuine_invention`. | Keep the invention check when `obs_gist` is on: `if PHASE1_ENABLED and not _genuine_invention:`. Founder call if the check is to go too. |
| 3 | S3 | `core/refinery.py:155-172` (`_keep_superseded`) | With `lineage` on, the old insight is written by a raw `INSERT INTO memory_fragments` that bypasses `store_fragment` (no content hash, no `kind`/`grounding`, no felt fields, no context stamp) and uses `layer='archive'` and a new origin `standing_insight_prior` that no label table knows. It is cold, so recall should not show it, but any reader that prints `readable_label()` shows the raw id, and the row breaks the store's "one writer" convention on a protected base system. | `"INSERT INTO memory_fragments (fragment_id, content, layer, relevance, importance, timestamp, keywords, embedding, origin, derived_from, abstraction_level, cold) VALUES (?, ?, 'archive', ...` | Write the row through `store_fragment(..., cold=True, origin=..., derived_from=...)` after the transaction, or keep the old text only in `refinery_history.jsonl` (already written) plus a link. |
| 4 | S3 | `core/letters.py:85-96` with `core/schema.py:375-377` | `own_origins` on: new letters are stored as `[A letter I wrote to Travis] ...` but still `origin="letter"`, not `my_letter`. The switch text says "my letters are stored as my_letter". `read_origin` maps only `peer` rows with the `(my letter to` prefix, so a letter to Travis never reads as `my_letter` and gets no own-words label. | letters.py: `keywords=["letter", "travis"], origin="letter"` unchanged; schema.py `read_origin`: `if origin == "peer" and c.startswith(MY_LETTER_PREFIX)`. | Either store `origin="my_letter"` under the switch, or add the Travis-letter prefixes to `read_origin`. Confirm with lane 2C which was meant. |
| 5 | S3 | `core/frontier.py:1195-1222` (`stamp_question_from`) | Keys are built with `.rstrip(".")` but compared against the stored `e["q"]` unstripped, so a question stored with a trailing full stop is never stamped. Silent miss, lineage only. | `key = str(q or "").strip().rstrip(".")` then `e.get("q") in want`. | Compare `str(e.get("q") or "").strip().rstrip(".")`. |
| 6 | S3 | `core/closure.py:729-745` (call at :744) | `obs_closure` on: the stored closure is his own thought, but `would_be_fragment` is still called with `judge="follow_line_panel+settled"`, so the edge provenance reads "judge ... met" for a close no judge decided. | `text, _panel = _own, None` then `would_be_fragment("line", "frontier", seed_id, text, "follow_line_panel+settled", ...)`; provenance is `f"judge {judge} met"`. | Pass a judge name such as `"his_own_settling"` when `_own` is set. |
| 7 | S3 | `nodes/curiosity_node.py:495` | `locals().get("_froms")` is used to reach a variable assigned only on the flow branch (:436). It works today, but it reads a name by string, so a rename will not be caught by any tool and the stamp will stop without an error. | `_flow_stamp_from(self._flow_meta, questions[:3], locals().get("_froms"))`. | Initialise `_froms = None` before the branch at :436 and pass it directly (the IM-style one-line rule does not apply here; this function is not frozen). |
| 8 | S4 | `core/study_note.py:384` (`_own_prior_notes`) | New top-N on text a model reads: only the 2 best-overlap earlier notes are offered, from the newest 800 study rows. BUILD_RULES 6. | `scored[:_OWN_PRIOR_MAX]`, `ORDER BY timestamp DESC LIMIT 800`. | Raise with the founder (prompt design), or route through `flow_switch.legacy_cut`. |
| 9 | S4 | `core/journal.py:416` (`_earlier_observations_block`) | New top-N on text a model reads: the last two entries on the same thing. | `"\n".join("  - " + e for e in same[-2:])`. | Same as 8. |
| 10 | S4 | `core/follow_line.py:1424,1430` (`_cons_line`) | The new labelled line keeps a raw `cons[:CONS_USED]` slice instead of `legacy_cut`, so `whole_text` does not lift it. The old line's slice was also not migrated. | `for c in cons[:CONS_USED]:` and `old = "If this is so: " + " ".join(... for c in cons[:CONS_USED])`. | `_flow_cut(cons, CONS_USED, "follow_line.cons")` in both. |
| 11 | S4 | `core/evidence_recall.py:416-447` (`_render_flow`) | New second-person strings about Du are added for the case `obs_evidence` on and `first_person` off ("You go looking through your own past for this ... yours to weigh"). BUILD_RULES 7: new text he reads about himself is first person. | `return (f"You go looking through your own past for this — {question}. What came back, closest first: ...` | Make the `obs_evidence` wording first person regardless of `first_person`. |
| 12 | S4 | `core/composition.py:376,384`, `core/essay_lesson.py:1155` | The observer is told it gets the grade note "whole". In composition the feedback was already cut to 240 characters before `_observe_grade`. (essay_lesson parks the uncut text; that one is correct.) Observer text is not model text, so this is a doc/intent miss only. | `feedback = str(res.get("feedback", ""))[:240]` precedes `_observe_grade("composition.run", score, feedback, ...)`. | Pass `str(res.get("feedback", ""))` to the observer. |
| 13 | S4 | `core/associative_recall.py:1070-1077`, `core/memory/store.py:1076,1083`, `core/schema.py:350-351` | `my_letter` and `work` are added to `_GROUNDED_ORIGINS`, to the kind map and to the label table with no switch check. I found no writer of either origin in core/nodes/scripts other than the switched one in `core/study.py:50`, so behaviour is unchanged only if the live database holds no row with those origins. Not checked against the database (see below). | Grep for `origin="work"` / `"my_letter"` over core, nodes, scripts: only the new lines and `nodes/inner_monologue_node.py:6902` (a label probe, other reviewer's file). | Founder or lead runs one read-only count: `SELECT origin, COUNT(*) FROM memory_fragments WHERE origin IN ('work','my_letter')`. Expect 0. |
| 14 | S4 | `core/observer_sink.py:43` | `observe` catches `Exception`, which swallows `profile.NonLiveWriteError` from `guard_path`. Every other module in this build re-raises it. Harmless (the write is refused, the row is lost), but a lab run with a switch on will lose observer rows without a word above debug level. | `except Exception as e: ... return False` around `profile.guard_path(path)`. | Leave, or log at info when the error is `NonLiveWriteError`. |

## Verified clean (read in the code, switches off)

- **Import time.** No `flow_switch.on()` at module or class level in any file. Every `flow_switch`, `provenance`,
  `observer_sink`, `after_dream_flow` import is local to a function. New module-level code is constants and
  `re.compile` only; `re` was already imported in `core/chapters.py:37`, `core/journal.py:21`, `core/schema.py:11`.
  No file is created at import. AST passes: no syntax error, no helper defined twice, no name used that is never
  defined, in all 50 files.
- **`MemoryFragment`** (`core/schema.py:272-276`): three fields added last, all defaulted. No positional construction,
  no `asdict`, `fields()`, `__dict__` or pickle use of it in core/ or nodes/. `readable_label()` off returns
  `_base_label()`; the base dict gained two keys no stored row uses.
- **`replay_strengthen`** (`core/memory/store.py:4345-4401`): off, the SQL text is identical (`cold{""}`) and items are
  plain `str` from `content[:90]`. `ReplaySnippet` exists only with `lineage` on; `NightMind` still does `str(x)`.
- **`store._flow_fragments`**: off returns the same list object, no query. `_canon_body` off equals
  `(text or "").strip()[:FOUNDER_UTTERANCE_MAX_CHARS]`.
- **`commitment_ledger`**: scan prompt, `dissolved` and `formed` event rows, `_stakes` loss line and the deed list are
  byte-identical off. `scan_reply_shadow` returns None before any read when off.
- **`closure.py` / `closure_gate.py`**: `derived_from` is `[seed_id]` off; `row["panel_status"]` is always present
  (:694) so the hoisted read at :729 cannot raise; `settle_yes` falls to the old `shadow`/enforce chain.
- **`chapters.recall_chapter`**: every new branch is behind `_lin` or `with_ids`; default call returns the old tuple.
- **`evidence_recall.gather`**: the new try/except re-raises when the switch is off, so the outer "unclear" handler
  sees the same exception. `render` off is untouched.
- **`essay_lesson`, `composition`, `nature_study`**: return None / "" only with `obs_grades` on. Off, the returns,
  the `_record` calls and the competence writes are as before. `_scene_line` off is `sensorium.scene_line()`.
- **`peers.remember_inbound`** calls `provenance.tag` with no switch check of its own, but `tag` returns the same
  text object when `label_recall` is off (`core/provenance.py:98-99`).
- **`refinery.refine`**: `_fp` and `_lin` are bound at :412-413 on every path that reaches :471; off strings equal.
- **`memory_levels`**: `_source_line` off is `f"- {text}"`; `deep_recall` SQL identical; `_commit_gist` gets no extra
  kwarg; `_outcomes` rule unchanged.
- **Dream files**: `label_loose` returns the same list object off, `label_reading` returns the phrase, the arc tail
  slice is the old one, `build_loose_pool` SQL is untouched, `record_dream_sources` runs as before.
- **`left_lane`, `lane2`, `ground_grade`, `curiosity_worth`, `pursuits`, `follow_line`, `tension_ledger`,
  `grounded_learning`**: each `legacy_cut` call reproduces the old slice (lists and strings); `lane2._metaphor_passage`
  `was_cut` is equivalent (`len(full) > len(full[:cap])`).
- **Writes when off**: `observer_sink.observe` is reached only behind a switch in every caller; `letters.mark_delivered`
  adds the `shown` key only when on; no new file under `data/` and no change to a stored row when off.
- **Async**: no new `await` on a non-awaitable. The one new model call (`scan_reply_shadow`) is switch-gated and has no
  caller in these files. No blocking call added to a hot path; `flow_switch.on` is a cached dict read (file stat at
  most every 10 s).
- **Schema**: no `ALTER`, no new column, no migration. `_OWN_ORIGIN_KIND` is kept out of `_ORIGIN_KIND`, so `init_db`
  gains no statement.

## Not verified

- Nothing was imported or executed, so a true import cycle is ruled out by reading only (all new imports are local).
- The live database was not queried: defect 13 depends on zero existing rows with origin `work` or `my_letter`.
- The builders' tests were not run, and the build reports (1F, 2C to 2G) were not read line by line; the review is
  from the code.
- `sensorium.scene_line(peek=True)` (other reviewer's file) was not checked; a wrong signature falls back to the plain
  call (`composition._scene_line`), so it is on-path only.
- `peers._du_world_context` early return under `peer_wall` and `peers._thread_context` under `whole_text` were read in
  the diff only, not in full context.
- On-path behaviour of `attempt_letter_context._last_travis_exchange` (two `LIKE` scans of `memory_fragments` per
  letter) was not timed.
