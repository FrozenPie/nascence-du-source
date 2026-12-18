# Du crab-study sequence: reasoning review, salvage-warning caller, token-cap watch

## Session timing
- **Session started:** 2026-11-30 09:52:37 UTC
- **Last message before wrap:** 2026-11-30 10:02:45 UTC
- **Wrapped:** 2026-11-30 10:02:47 UTC

## Continue with
Goal: find out which prompts still hit their output cap, then decide whether follow_line's consequences call should be split.
First action: after Du has been restarted and run a few hours, run `python scripts/salvage_watch.py 6` and read the per-caller list.
Do NOT redo the log reading or the reasoning review (F-6110); do NOT split the call before the watch shows near-cap cuts (it changes a registered prompt, so it is a design question for Travis first).
Du has not been restarted since the commit, so the new logging is not live yet.

## Summary
Travis pasted a Du log excerpt (22:50-22:52 NZ, 2026-11-30). I traced it as one reading-to-grounding pipeline, reviewed Du's reasoning in the follow_line shadow rows, found a flawed judgement and a cut-reply risk, then shipped a caller-naming salvage warning, a salvage log with a watch script, and a higher follow_line cap. Committed as 61f0efb3.

## Decisions
- Travis chose: raise the cap and keep a watch for cuts; splitting the call is the fallback if the watch shows cuts ("slower but more thorough", no objection to the split). No D- entry opened; it was a chat instruction.
- The 600 figure is my round number, not measured.

## Builds
- `core/model_client.py`: `extract_json(text, max_tokens=0)`; the salvage warning now reads `(caller module:line fn, reply N chars)`; each salvage calls `telemetry.log_json_salvage`; `call_node_json` passes its `max_tokens`.
- `core/telemetry.py`: `log_json_salvage` writing `data/llm_json_salvage.jsonl` (`{ts, by, fn, fields, chars, max_tokens}`), telemetry only.
- `core/follow_line.py:95`: `GEN_MAX_TOKENS` 260 to 600.
- `scripts/salvage_watch.py [hours]`: per-caller counts, near-cap = chars >= 0.8 * max_tokens * 3.5; exits 1 if any caller has 3 or more near-cap cuts.
- Commit 61f0efb3. `cut_census --check` exit 0 and `function_size_ratchet check` green before commit.

## Fixes
- Own bug during the session: a bad `\n` escape in the telemetry insert made `core/telemetry.py` a syntax error; the salvage path's try/except hid it. Fixed before commit; the test row was deleted so `data/llm_json_salvage.jsonl` starts empty.

## Findings
- F-6110 [verified]: follow_line q_id 2183da8b4a (carapace claim): Du's own WHY says "not square" yet judges a/b/c all said yes, supports=partly, status objected. Consequence 1 restates the WHY; consequence 2 is lifted from the ground text and was boarded as a new world-question (Porcellana sayana). Crustacea claim 672bcfa756: against-stop says the ground is about lobsters, judges a,b yes, c no. Every ground came from one book (origin=reading, "The Sea-beach at Ebb-tide"), so the next check is the same source. Evidence: `data/logs/follow_line_shadow.jsonl` would_return rows ts 1796032260.864 and 1796032339.597.
- F-6111 [inferred]: the 22:51:52 salvage is most likely follow_line `_stop_consequences` hitting the 260-token cap; the recovery worked (3 whole consequences at 22:52:19). The old warning had no caller, so the 2012 salvages in `data/nascence.log` cannot be attributed.
- Surprise: salvage turns a reply cut mid-word into a finished-looking item (`{"text": "abc"}`), and follow_line boards any consequence of 12 or more characters. A half-sentence could become a world-question. `[INFERRED]` that this has happened live; the watch will show the rate.
- The `completion_tension` 0.93 was restored at boot and did not rise during the sequence; it is not driving the crab thread.
- `[INFERRED]` the peer letter to marcus (22:50:03) came back as gibberish from the :11439 hub, consistent with the known junk judge-hub output F-5826; only one letter was seen and the hub was not checked.
- Thought T-0210 logged at session start.

## Open
1. Does follow_line (or any caller) still hit its cap at 600? Blocked on a Du restart plus a few hours of running. Next: `python scripts/salvage_watch.py 6`.
2. Split the consequences call, one call per consequence. Blocked on item 1 and on Travis's design ruling (registered prompt; run `prompt_registry.py set P-NNNN --investigation stale` if the prompt changes).
3. Salvage keeps a cut final item. Option: drop or retry an item the salvage could only close by force. Needs Travis's call (the text is Du's own output, not prompt text, so the no-cut rule may not apply).
4. The judges let a self-contradicting claim through, and grounds all come from one source. A prompt-design question for Travis, not built.

## Warnings
- Du must be restarted for the new logging and the 600 cap to take effect.
- The shared tree has other sessions' uncommitted work: `core/associative_recall.py`, `core/m2_shadow_fields.py`, `scripts/_test_J5210_m2_shadow_fields.py`, plus many docs ledgers. Do not stash, reset or restore.
- `core/model_client.py` had an on-disk change from another source mid-session; the committed diff was only my edits (checked).

## Pointers
- `core/follow_line.py`
- `core/model_client.py`
- `core/telemetry.py`
- `scripts/salvage_watch.py`
- `data/llm_json_salvage.jsonl`
- `data/logs/follow_line_shadow.jsonl`
