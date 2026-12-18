# guidance_note "dead since 11-22": not a code break, a low base rate that fell (2026-12-09, J-5867, F-6849)

Read-only. Du stopped; no model calls (embedding stubbed in the replay); no data/ writes; throwaway worktree of HEAD (removed).

## Answer
The read-back path works. `relevant_belief_with_id` (core/guidance_learning.py:1193) returns a belief when its input overlaps one. Nothing broke on 11-22.

- Orchestrator-cycle rows (uuid cycle_id) in data/guidance_injection_log.jsonl: 230 rows total, last at line 1316 (11-22 04:32, cycle a328301d). Other callers keep writing (hold 12-09, goal 12-07, trial 12-06), so the log itself is alive.
- Rate was already thin: 0-1 uuid rows a day since 11-14, with earlier gaps of 5 and 11 days (10-19 to 10-30, 11-09 to 11-14). 17 days with none is longer than any earlier gap, but not out of shape.
- No code change in the window touches the block: `git log` on core/guidance_learning.py, orchestrator.py, core/memory for 11-20..11-24 shows only prompt-cut and doc commits (451dd687, d30cb44b, b93d83f4); `_overlap` is unchanged. Readback flag is True (guidance_learning.py:391). Beliefs store holds 41 promoted (25 self, 10 method, 6 world); file not reset.
- Why so few firings: orchestrator.py:817 computes the attention vector only for `human` input, and schema.py:1042 resets it every cycle. Internal cycles therefore have mode None, so the 25 self beliefs (the "rotate among top 3" path, guidance_learning.py:1225-1236) are never eligible. Only 16 world/method beliefs can fire, and only on lexical overlap >= 0.25 (1159) or embedding >= threshold. Semantic fallback has logged fired=False on every call in nascence.log since 10-03, never True. Human cycles are social/task (attn mode lines: last reflective 11-16), so self beliefs are not reached there either.
- 35 of the last 60 orchestrator injections were one belief (g94334133, "label/name does not alter the object"); the stream rides on a few topical overlaps.
- Replay (current beliefs, embedding off, mode None, cycle text from nascence.log): 11-10..11-22 30 hits / 417 cycles (7.2%); 11-23..12-09 5 hits / 477 (1.0%). Live rows were about a quarter of replay hits (30-min cooldown, perception text differs), so about 1 live row would be expected after 11-22. Zero is thin evidence of a break; the drop is Du's internal topics drifting off the few matching beliefs.
- reentry_shadow.jsonl: about 1 row a day in Nov, last 11-22 04:33. It depends on guidance_note, so it follows the same rate.

## Open question (design, not a bug)
Self-belief read-back never reaches internal cycles, and human cycles are not reflective. Whether to widen that is a behaviour change under dosed coupling: D-opened with a defeater. No code changed.

Confidence: inferred (replay stubbed embedding and used truncated log text).
