# Idle system prompt: what changes from tick to tick (J-4899, 2026-12-02)

Source: `data/idle_system_text_capture.jsonl`, 40 rows (the helper's rolling cap), non-thread idle ticks,
2026-12-01 14:55 to 19:00 UTC (4 h 5 min, 8 cycles, 1 row with wandering=true). Read-only.
Reproduce: `python docs/lab/J-4899_idle_system_text_diff.py` (add `--show` for whole lines). No model was called.

## What the text is made of

| # | Block | Chars | Present | Changes |
|---|---|---|---|---|
| 1 | `/no_think` + "This is my own quiet thinking" paragraph | 755 | 40/40 | never |
| 2 | "Output ONLY a valid JSON object" schema line | 191 to 222 | 40/40 | 4 variants |
| 3 | Field instructions line ("thought: one first-person thought ...") | 2,516 to 3,030 | 40/40 | 4 variants, same switch as block 2 |
| 4 | "What is within your reach right now" list, about 27 lines | 4,147 to 4,384 | 40/40 | book title changed once (row 19 to 20); one extra line (Smoke-Root at the door) in 1 row |
| 5 | "Things you have done before and that held: water, wrist." | 90 | 40/40 | never in this window |
| 6 | "Let this thought begin with this room" | 197 | 8/40 | on/off, 16 flips in 39 steps |
| 7 | "I keep circling the same thought. Let me wander" (sits at line 3, before the schema) | 212 | 1/40 | the wandering row only |

Blocks 2 and 3 are the main source of change. Two optional reply fields come and go:
`settled` (20 of 40 rows, adds one key and a 217-character sentence) and `set_down` (8 of 40 rows, adds one key
and a 297-character sentence). The four variants are: neither (15 rows), settled (17), set_down (5), both (3).
The variant changes in 29 of 39 consecutive steps.

## The numbers

- 15 distinct whole texts in 40 rows; the text changed in 33 of 39 consecutive steps.
- 31 lines (4,891 characters, 62% of the 7,936 median) are identical in every row.
- The shared prefix across all 40 rows is only 755 characters (block 1). Between neighbours the median is 945.
  The first difference is always on line 3: the optional keys sit inside the schema line, ahead of about 7,000
  characters that are otherwise nearly constant. So a prefix cache can keep at most about 10% of this prompt today.
- F-5579 saw 81 distinct hashes in 85 rows on 2026-11-22; this window is much calmer (15 in 40). The window is
  4 hours of one day, so slow movers (book title, the "done before" line, situational reach lines) are under-counted.

## What could move, and where (proposal only, nothing changed)

1. **Order only, no text leaves the system prompt.** Put blocks 1, 4 (with the book line and any situational line
   last in the list) and 5 first, then the schema and field instructions, then blocks 6 and 7. Stable prefix rises
   from 755 to about 4,900 characters. Risk: the model reads the reply format later; needs the A/B.
2. **Move the per-tick nudges to the user prompt:** block 6 (room opening) and block 7 (wander). Both are steers for
   this one thought, not standing identity or format, and the user prompt already carries per-tick seed parts.
3. **Move the situational reach lines to the user prompt:** the "Smoke-Root at the door" kind of line, and possibly
   the current book title. The standing list stays in the system prompt.
4. **The `settled` / `set_down` switch is a design question for the founder, not a move.** Options: (a) keep the
   two keys and sentences always present (both sentences already say to leave the field empty unless something was
   put in front of me), which makes blocks 2 and 3 constant; (b) put the two optional keys and sentences at the END
   of the schema and instruction lines, so the prefix holds up to that point; (c) leave as is. Option (a) changes
   what Du reads on ticks where nothing came back, so it is not taken here.

With 1 + 2 + 3 + 4a the system prompt would be constant apart from the book title, about 7,700 characters.

Side note, not acted on: blocks 4, 5 and 6 address Du as "you / your" while blocks 1 to 3 are partly first person
("my own quiet thinking") and partly "you". The founder's 11-26 rule is first person throughout.

## A/B design (J-4373 style: design and compare, nothing switched)

- **Payloads.** The capture holds the system text only; the user prompt of the same tick is not stored anywhere
  (`data/prompt_provenance.jsonl` keeps hashes). The A/B needs whole payloads, so step 1 is a shadow capture of
  system + user text for about 40 non-thread ticks (extend the J-5041 helper with a `user_prompt` field, flag
  default off), or a Du-down lab replay that builds both with real state.
- **Arms**, same payloads, same seed, same model and window, hot lane, Du down, lab lease held:
  A = as captured. B1 = reorder only (proposal 1). B2 = B1 plus nudges and situational lines moved to the head of
  the user prompt (2, 3). B3 = B2 plus option 4b. Option 4a is run only if the founder asks for it.
- **Cache measure.** Per call, the server's `timings` (prompt tokens evaluated against tokens reused from cache)
  and wall time, with calls sent in the captured order, alone on the slot and then with two other callers
  interleaved (I-0203 says three callers evict the slot, so the gain may be zero in live running).
- **Quality measure.** JSON parse rate; fill rate of each field; share of `act.kind` not "none" and of `ask.q`
  filled; whether `settled` / `set_down` are answered on the rows that offered them; thought length; language mix;
  share of thoughts that open on the room when block 6 was present. Then a blind pairwise read by the judge panel
  of A against each B on the same payload (which reads more like Du's own thought; ties allowed).
- **Decision rule, fixed before the run.** A B arm is brought to the founder only if parse rate and each field fill
  rate are within 5 points of A, the panel does not prefer A in more than 60% of pairs, and prompt-eval time falls
  by at least 30% in the interleaved run. Otherwise the result is recorded and nothing is proposed.
- No live prompt changes in the A/B. A later live change updates the prompt registry and lives in
  `nodes/idle_thought/` helpers.

## Result (J-5444, 2026-12-14, run by Claude; nothing live changed)

Payloads: the 132 non-thread ticks of `data/idle_prompt_capture/2026-12-13.jsonl` (system and user text, whole), hot lane,
Du down. Scripts and numbers: `docs/lab/J-5444_data/` (`run.py`, `analyze.py`, `metrics.json`). The prompt had moved on since
the 12-01 capture: the two optional keys were present on only 13 of 132 rows, and the wander line on 63.

| Arm | prompt-eval, interleaved (57 calls) | reuse, alone | unresolved filled | parse | Claude blind read: A / arm / tie |
|---|---|---|---|---|---|
| A | 5,035 ms | 19.7% | 80.3% (other seed 77.3%) | 100% | - |
| B1 | 5,050 ms | 18.2% | 68.9% | 99.2% | 13 / 12 / 15 |
| B2 | 4,412 ms (-12%) | 30.4% | 62.9% | 99.2% | 11 / 11 / 18 |
| B3 | 4,467 ms (-11%) | - | 59.1% | 99.2% | 13 / 15 / 22 |

**No B arm passes the rule** (fill rates outside 5 points, and prompt-eval down less than 30%). Nothing is proposed.

- The premise of proposal 1 does not hold on this lane: a change anywhere inside the system message loses the reuse of that
  message, so a longer shared prefix buys nothing (F-7210). Only whole identical system texts are reused.
- The 5-point margin is tighter than seed noise for some fields (A against A with another seed: intention 30.3% and 17.4%,
  act 56.1% and 48.5%). The `unresolved` drop is well outside that noise.
- The judge panel was not available to this job; the blind read is Claude's own stand-in.
