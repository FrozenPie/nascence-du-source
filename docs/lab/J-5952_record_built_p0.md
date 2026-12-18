# J-5952: record-built prompts P0 (night pair reading, two forms) and P0b (schema / grammar)

Date 2026-12-12. Lab only; nothing in `core/` or `nodes/` changed, no registered prompt changed, Du down.
Script `scripts/record_built_p0_j5952.py` (imports the J-5909 helpers and `scripts/dux1n`); data in `docs/lab/J-5952_data/`
(raw answers `raw_*.jsonl`, one DuX1 N1 lab volume per run `vol_*.dux1n`, `measures.json`, `p0b.json`, `hand_labels.json`).
Model: the hot-lane model on :11433 (llama-server already running, started by an earlier job; not started or stopped here).
Temperature 0.2, thinking off, both texts whole, no cuts.

## What was run
- **Pairs: 130.** The 115 of J-5909 (100 linked in three similarity bands, 15 random controls) plus 15 same-topic hard
  negatives (unlinked arrival and hypothesis pairs of three arrivals, picked by idf-weighted shared words, hypothesis
  not quoting the passage). The 15 are only "topically near"; 4 of them turned out to bear on the passage by hand read.
- **Hand labels: 35** = the 20 of J-5909 (`docs/lab/J-5909_data/founder_sheet.md`) + 15 hard negatives labelled by Claude
  (Sonnet) before any answer was seen: 11 does-not-bear, 2 supports, 2 partly. It is one model checking another, not a founder label.
- **Form F (free prose, J-5909 shape):** JSON with relation and `sure`; polarity wording corrected ("against" needs a conflict about the
  same thing; a different emphasis or the opposite side of another point is not against). 1110 system characters.
- **Form R (record-built):** the two texts are rendered whole from two records as A and B, the choice wording is generated from
  the `BEARS_ON/1` link type's vocabulary (for, against, partly, does_not_bear, unclear; `unreadable` only as a stored value), the
  answer is `verdict:` and a whole `why:`, no number. Each call writes: a `CALL/1` provenance block (prompt key, handle table, revisions,
  model, lane), the link, and one reading (rater `model:qwen3.5-9b@hot`, method `pair_read_R/1`), through the dux1n writer. 898 system characters.
- Two runs of each form (seeds 5909, 5910) for run-to-run noise. Labels compared in five coarse classes
  (S supports/for, A against, P partly/bears_other/follows_from, N does-not-bear, U unclear/unreadable).

## Results
| | F run1 | F run2 | R run1 | R run2 |
|---|---|---|---|---|
| answers parsed (of 130) | 130 | 130 | 130 | 130 |
| unreadable | 0 | 0 | 0 | 0 |
| exact label agreement with hand (of 35) | 30 | 30 | 27 | 29 |
| bears-or-not agreement (of 35) | 34 | 34 | 33 | 32 |
| does-not-bear on the 11 hand-N hard negatives | 11 | 11 | 11 | 11 |
| does-not-bear on all 15 hard negatives | 11 | 11 | 11 | 12 |
| does-not-bear on 15 controls | 15 | 15 | 15 | 15 |
| linked 100: N / S / A / P | 53/33/11/3 | 54/31/10/5 | 57/32/10/1 | 58/34/6/2 |
| mean seconds per call | 4.03 | 4.00 | 5.13 | 5.10 |
| mean prompt tokens (max) | 2417 (3198) | same | 2382 (3163) | same |

- Run-to-run: F label flips 3 of 130 (127 same); R flips 5 of 130; between forms 118 to 121 of 130 same.
- **Second pass, pair lookup (`pair_read(a, b, rater)`):** 130 of 130 pairs found already read in each of the four volumes, so a second night
  would make 0 calls; a different rater id found 0 of 20 (no false hit); the whole lookup of 130 pairs took about 40 ms including open.
- Disagreements with the hand labels are the same kinds in both forms: supports read as against (F 2, R 1 to 3), partly read as against, N or supports.
  The corrected wording did not remove false "against": 10 to 11 of 100 linked in F, 6 to 10 in R (13 in J-5909). The hand set has no real "against".
- "partly" is used less in R (1 to 2 of 100 linked) than in F (3 to 5); the hand set has 4 partly.
- R is slower per call (about 1.1 s) because it writes a longer why (no length hint); prompt size is the same within 2%.

## Kill line (plan record_built_prompts section 5)
1. "R agrees with hand labels less often than F by more than run-to-run noise": R 27 and 29 against F 30 and 30 (a gap of 1 to 3 of 35);
   R's own two runs differ by 2 of 35. **Not beyond noise, not clearly equal either**: 35 labels cannot separate a 3-label gap from noise.
   Bears-or-not: R 33 and 32 against F 34 and 34, same size of gap.
2. "More than 5% unreadable": 0 of 260 R answers. **Not hit.**
Result: **the kill line is not hit; the record-built form is not shown better or worse than free prose on this set** (leaning slightly lower on agreement,
about a label or two in 35). It parses every time, stores a whole why, drops the unusable confidence number, and the pair lookup works.

## P0b: does the llama-server build honour a schema or grammar (5 arms x 3 reps, same pair, same prompt)
| Lane | Arm | Honoured | tokens/s (server) |
|---|---|---|---|
| hot :11433 (build b1-6f767fe96) | none | n/a | 40.8 |
| | `response_format` json_object + schema (verdict enum) | yes, 3 of 3 parse, in enum | 40.8 |
| | `response_format` json_schema strict (OpenAI shape) | yes, 3 of 3 | 40.7 |
| | `grammar` GBNF (`verdict: <word>\nwhy: ...`) | yes, 3 of 3 match exactly | 40.7 |
| | schema with a one-word enum (unclear) | yes, forced `unclear` where unconstrained it said `for`, 3 of 3 | 40.2 |
| 26B :11442 (gemma-4-26B-A4B, build b9038-2ca1161bd, window 8192) | all arms, thinking on (default) | **not testable that way**: 600 tokens spent thinking, empty content in four arms | 10.4 |
| | rerun, `enable_thinking` false, 1 rep: none / schema / one-word enum | schema honoured, forced `unclear` honoured, free form also fine | 10.5 / 10.4 / 10.3 |
| | GBNF (thinking on) | honoured from the first token (it then ran the `why` to the 600 token limit) | 10.3 |

Cost: no measurable tokens-per-second cost on either lane (within 1%). Output length differs (a JSON wrapper costs about 75 extra tokens of 159 on
the hot lane because of the indentation it emits). So item 3.2.5 can use a schema generated from the registry on both lanes; with the 26B the
call must switch thinking off or give a token budget that covers it. The 26B is 4 times slower than the hot lane. Not tested: a grammar with
the whole `why` bounded in length, repeated runs of the 26B arms (1 rep only with thinking off), the judge lanes (judge2 :11440 answered no /props).

## Caveats
One model reading, one book (23 of 24 arrivals), 35 hand labels by a Claude model, not a founder label; run-to-run noise measured by two runs only;
the same-topic hard negatives were found by shared words and 4 of 15 turned out to bear. The J-5909 "quotes the passage" check was not applied to
the 100 linked pairs. The hot lane was shared with whatever started it; no other load was seen.
