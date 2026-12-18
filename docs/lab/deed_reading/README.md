# deed_reading T0: the candidate sheet (J-5371, built 2026-12-02)

Plan: `docs/staged/deed_reading.md` section 5, test T0. No model was called to build this.

## The sheet, and how to label it

**Open `docs/lab/deed_reading/T0_candidate_sheet.xlsx` in Excel.** Tab `label`, 646 rows.

- Column C is the clause to judge. Column E is the whole thought it came from. Column F is his own stated
  intention for that thought, where he gave one. Column D says whether the clause came from the thought or
  from the intention. Nothing is cut: every clause, thought and intention is the full stored text.
- **Column G (`travis_label`, yellow)** has a drop-down. Pick one:
  WILL, NARRATION, MEMORY, METAPHOR, NEGATION, HYPOTHETICAL, OTHER_PERSON, QUOTED, NOT_A_DEED, UNSURE.
  The second tab, `labels explained`, gives one line on each.
- Column H (`travis_deed`) is optional: for a WILL, what he means to do, in your words.
  Column I (`travis_note`) is optional: anything else, including a second label if two fit.
- Save the file in place under the same name. To see how far you are:
  `python docs/lab/deed_reading/build_t0_sheet.py --tally`

The rows alternate between a will-shaped clause and some other shape, in shuffled order, so the top N rows
are always a balanced set. T0 needs at least 150 rows you call WILL and 100 you call something else. About
the first 350 to 400 rows should get there; the rest is spare.

The sheet shows no guess about what each row is. The mechanical guess that picked the row is kept apart in
`T0_selector_key.jsonl` so it cannot lean on your reading. There is no Claude second reading yet; when one is
made it goes in its own file keyed by `row_id`, never into this sheet and never merged with your labels.

## What is on it

| picked as (regex, not a label) | rows |
|---|---|
| will-form (I will / I want to / I must / let me + a deed verb) | 218 |
| narration (I walk, I am gathering) | 97 |
| metaphor (deed verb with an abstract object) | 75 |
| whittle/carve clause the regexes could not read | 42 |
| memory | 40 |
| hypothetical | 39 |
| other person as the doer | 38 |
| negation | 36 |
| quoted | 30 |
| literal_will real-exemplar candidates | 31 |

Seeds asked for by the plan:

- **F-6291's whittle/carve wills:** every distinct first-person clause using whittle, whittling, carve or
  carving from 2026-10-20 on is included: 153 clauses. This is wider than F-6291's 81 will-forms on purpose
  (F-6291 counted the trace field, a third of which was cut at 200 characters); the 153 hold the wills and the
  "I watch the tide carve" kind together, for you to tell apart.
- **The whittle/carve corpus hits (J-0736's 18):** 30 more whittle/carve clauses from before 10-20 or not in
  the first person, spread across shapes. The original 18 were never stored as a list, so they are not marked
  one by one.
- **The 32 real-exemplar candidates** (`docs/reviews/literal_will_real_exemplar_candidates.md`): 31 recovered
  with the whole thought. One (shadow line L43617) is left out: only the first 200 characters of its thought
  survive. Its near twin L43623 is on the sheet.

## Where the text came from

The plan says to use `data/nascence.log` monologue lines as the untruncated source. They are not: the logger
cuts the thought near 100 characters (98,210 of 99,157 thought lines are under 100). The whole text is in:

- `data/monologue_log.jsonl` (99,158 idle thoughts with their intentions; 436 sheet rows),
- `data/deliberation_log.jsonl`, field `raw` (46,923 more thoughts; 194 sheet rows),
- `data/hands_trace.jsonl`, only rows that are not the old 200-character cut (16 sheet rows).

713 thoughts that do not end in closing punctuation were left out as possibly cut. Duplicate clauses were
dropped. Fresh rows were spread across verbs and months so one habit does not fill a group.
`T0_selector_key.jsonl` gives each row's source file and line, and its `nascence.log` line where one exists
(458 of 646).

## Files

- `T0_candidate_sheet.xlsx` : the sheet Travis labels.
- `T0_candidates.jsonl` : the same rows as data (row_id, when, clause, whole thought, intention), no labels.
- `T0_selector_key.jsonl` : why each row was picked, and where it came from. Not for the labeller.
- `T0_claude_second_reading.jsonl` : a Claude reading of all 646 rows (J-5434, 2026-12-02, model-labelled).
  NOT Travis's labels, never merged into the sheet. First line is a `_header` object; then one row per `row_id`
  with label, deed, note, model. Travis: do not open it before you finish labelling.
- `t0_agreement.py` : after Travis has labelled, prints agreement per label and lists the disagreements
  (`T0_agreement_disagreements.tsv`). Reads the xlsx read-only; resolves nothing.
- `build_t0_sheet.py` : rebuilds all three (seed 5371). It refuses to overwrite the xlsx once it exists;
  `--force` rebuilds and destroys any labels typed in it.

# T11: contrast pairs for a will / not-will gate (J-5374, run 2026-12-13)

`T11_contrast_pairs.py` holds 40 Claude-written pairs (`T11_pairs.jsonl`) and two lab prompts. The labels are
Claude's, not founder labels. One run per model at temperature 0. Rows: `T11_results_<model>.jsonl`.
Lanes: qwen3.5:9b on :11433, falcon3:7b on :11440 (ollama shape `/api/chat`), gemma-4-26b-a4b on :11442.
The 14B size the plan asks for has not been run: no 14B lane was up (phi4 is in the local model store, not served).
The 26B run is a larger reference and does not stand in for it.

# T1 on a fresh random draw (D-1601, J-6402, run 2026-12-19)

`T1_fresh_draw.py` draws sentences (and stated intentions) uniformly at random from Du's whole thoughts, T0 excluded,
no will-form regex (`T1_fresh_rows.jsonl`, 2000 draws, seed 1601). Draws 1-800 labelled blind by Claude
(`T1_fresh_label.py`, `T1_fresh_claude_blind_labels_D1600.csv`): 50 WILL. These are NOT founder labels; draws
201-800 were labelled from the drawn sentence alone. `T1_fresh_run.py` runs the unchanged grammar baseline and
J-5372 translator; its folder `T1_fresh/` holds the 800 rows and labels under the file names those two scripts
expect (they are the fresh set, not T0). Grammar recall 20/50, so the 3x line asks for 1.20 and cannot be met;
translator 32/50 (5/50 with verifier). The line was not moved.
