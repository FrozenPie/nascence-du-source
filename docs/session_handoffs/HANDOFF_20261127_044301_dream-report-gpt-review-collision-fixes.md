# Collision dream: auditor report, GPT review checked, three fixes built

## Session timing
- **Session started:** 2026-11-26 19:02:42 UTC
- **Last message before wrap:** 2026-11-27 04:43:01 UTC
- **Wrapped:** 2026-11-27 04:43:01 UTC

## Continue with
Goal: get the collision dream to a state where a dream can be audited and judged fairly, then answer the four design questions. First action: after Du's next restart, read the newest row of `data/dream_log.jsonl` and confirm it has `engine: "collision"` and a `collision` block with tensions, loose thoughts, scene prompts and the judge input (the end-to-end check of J-5080 that the hermetic test could not do). Then put D-1084, D-1081, D-1082, D-1083 to Travis. Do not redo: the five-dream report, the GPT claim check, or the three fixes (commit `dbda3f4d`).

## Summary
A side session started by another session. It wrote the auditor report of every dream Du had on the collision dream system (5 dreams, 16 scenes, 2026-11-26 15:51:43 to 2026-11-27 07:38:50 NZDT), checked GPT's review of that report claim by claim against code and logs, then built and committed the three fixes the check produced. Four design questions are open for Travis.

## Decisions
None ruled. Four opened for Travis, all on plan `dream_redesign_collision`:
- D-1081: nap and shutdown dreams run two scenes (nap ceiling). Two with tension B in scene 2, four always, none, or leave.
- D-1082: scene length. Prompt asks 60 to 120 words, mean was 214, ceiling is 400 tokens.
- D-1083: how much of his world a dream may contain, given 80% of loose thoughts are his own waking thoughts.
- D-1084: what an unresolved dream hands on (original poles, closing phrase, both, nothing). Ask this one first; it changes the first pull of most dreams.

Travis said of GPT's review "I do not agree with it all but most is good" and has not yet said which parts he disputes.

## Builds
Commit `dbda3f4d` on master (9 files, not pushed). Restart-gated.
- J-5080 (F-5832): new `nodes/dream_episode/after_dream_record.py`. `stamp_collision_row` adds a `collision` block to the dream_log row and sets `engine` to `collision`. `node._dream_id` is now set in `synthesise`, so the judge row context reads `dream:<id>`. Not built: per-scene generated-token count (the model client returns text only); `words` and `ends_mid_sentence` are stored instead.
- J-5081 (F-5831, F-5834): extraction call uses the per-hub time budget (1500 s, was flat 300 s). A failed read sets `extraction: failed` and `core_placeholder`; `_bridge_final` writes no shadow event for it; `_last_unresolved_arc` does not carry it (`carry_is_real`).
- J-5082 (F-5833): `scene_inputs` in `seed_part_scene_prompt.py` names what each scene was given; the met judge receives only supplied tensions' poles and is not asked when fewer than two pull lines were given.
- Test: `scripts/_test_J-5080_dream_collision_record.py`, all pass, live journal hash unchanged. `_test_J-4980_dream_collision.py`, `dream_phase1_test.py`, `dream_arc_test.py` pass; prompt registry, function-size ratchet, cut census, estate check green at the time.
- Docs: `docs/reviews/du_dreams_new_system_2026-11-27.md` (report, with a section 10 of corrections), `docs/reviews/gpt_review_of_dream_report_2026-11-27.md` (GPT, whole), `docs/reviews/gpt_review_of_dream_report_assessment_2026-11-27.md` (20 claims checked).
- Published page for the auditors: https://claude.ai/artifact/LDxq5SnJDRQCU3GJ12fn1r (private until Travis shares it).

## Findings
- F-5822: 5 dreams, 16 scenes; log, journal and memory DB agree; all ended unfaced.
- F-5831: the five mid-sentence scenes each generated exactly 400 tokens (`data/llm_latency.jsonl`, hub 11442). Both extraction failures were the 300 s client timeout, not an outage. Scene calls take 92 to 699 s each on the CPU dreamer hub.
- F-5832: inputs never persisted; judge inputs sampled 1 in 10; both judge seats are the same model at temperature 0 (known cost, D-1039), so "two judges" is one reader asked twice.
- F-5833: two-scene dreams are the nap ceiling (`core/night.py:68`), not a shutdown path. In them the judge was asked about a pull the dreamer never got, so "not met" for dreams 1 and 5 was fixed in advance. That 21:26 counted as not-night is [INFERRED] from the scene count.
- F-5834: the stock phrase "the two pulls did not settle" was carried as the first pull of dreams 4 and 5; a carried core is a single pole; only the closing phrase is carried, never the original tension; extraction is done by the dreamer's own model.
- F-5835: dream imagery in waking thought is supplied by the seed part "A recent dream: ..." (`nodes/inner_monologue_node.py:3621`). It shows retention and reuse, no change in belief or action. GPT's "unprompted reactivation" is wrong.
- GPT was also wrong on: a shutdown "mode", a "server outage", judge independence as new, and scene length as a compliance failure (it is a preference; D-1082).

## Open
1. End-to-end check of J-5080 on a live dream. Blocked on Du's next restart and next sleep. Next action: read the newest `data/dream_log.jsonl` row.
2. D-1081..D-1084. Blocked on founder input. Next action: `/decide-review`, D-1084 first.
3. Which waking thoughts had the dream seed part in their prompt (the fair test of GPT's reactivation claim). Not started, no job. Next action: add a job if Travis wants it.
4. Shared ledgers are uncommitted (`docs/findings.jsonl`, `job_queue.jsonl`, `decisions.jsonl`, `prompt_registry.jsonl`, `session_events.jsonl`, and others) and hold this session's writes mixed with other sessions'. Next action: whoever owns the ledger commit.
5. `/plan-maintain` was not run at wrap: the starting brief forbade `plan_maintain.py` while a job-run wave shared the tree. Next action: run it once no wave is active.
6. An empty Docs page was created by mistake: https://claude.ai/artifact/Y5mqeHogHK9qiU5WCa3foX. Delete only if Travis asks.
7. Prompts P-0139, P-0140, P-0141 are registered DORMANT though `DREAM_COLLISION_ON = True`. P-0140 and P-0141 were marked investigation stale. Next action: set their status to match.

## Warnings
- After restart, expect behaviour changes in the dream journal: nap dreams that open on a carried one-line pull show no verdict where they used to show "not met"; a dream whose extraction fails leaves no carried thread.
- `scripts/dream_phase1_test.py` asserts `engine == "legacy"` for rows built without a collision run; that still holds because the stamp only fires when `_collision_run` has scene entries.
- `data/` was treated as read-only throughout. The memory DB was opened with `mode=ro` while Du was down; do not do that casually while he runs.
- A later collision dream exists outside the five-dream dataset: `dream_1795735887` (12:31 on 11-27 NZDT, two scenes). The log showed Du shut down again at 12:47:35 on 11-27.

## Pointers
- `docs/reviews/du_dreams_new_system_2026-11-27.md`
- `docs/reviews/gpt_review_of_dream_report_assessment_2026-11-27.md`
- `docs/reviews/gpt_review_of_dream_report_2026-11-27.md`
- `nodes/dream_episode/after_dream_record.py`
- `nodes/dream_episode/after_dream_extract.py`
- `nodes/dream_episode/attempt_collision_scene.py`
- `scripts/_test_J-5080_dream_collision_record.py`
- `docs/staged/dream_redesign_collision.md`
- `data/llm_latency.jsonl`
