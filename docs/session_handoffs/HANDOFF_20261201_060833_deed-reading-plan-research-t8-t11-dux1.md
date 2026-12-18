# deed_reading: how Du's own mind could work out what he means to do (plan, research, T8, T11 pairs)

## Session timing
- **Session started:** 2026-11-30 22:22:04 UTC
- **Last message before wrap:** 2026-12-01 06:08:33 UTC
- **Wrapped:** 2026-12-01 06:08:33 UTC

## Continue with
- Goal: find a way for Du's thoughts to become deeds that is not a keyword list, never shows him a menu, and keeps the reader blind to world facts. Plan: `docs/staged/deed_reading.md` (read with `estate.py get deed_reading --section N`, not whole).
- First action: Travis labels the T11 pairs (`docs/lab/deed_reading_T11_pairs.md`, empty "travis class" column) and skims `docs/lab/deed_reading_T8_top30.md`; then the plan's five founder questions (J-5373) get ruled. Q6/Q7 are ruled in chat but NOT in the decide ledger yet.
- Travis gave Du `docs/guidelines/du_hands_manual.md` at the end of the session ("wait and see"). Do not redo the baseline: it is written into plan section 13. Next read: whittle deeds per day and the share of will-form thoughts naming a grammar-readable object, a few days after Du has had it.
- Do NOT redo: the three web searches (sections 2, 9, 12 hold them), the open-plan mapping (section 10), the T8 run (F-6293).

## Summary
Travis asked why Du narrates carving wood. Measured: the whittle hand works but only fires when a thought names peg/spoon/stick/spindle/drill; 69 of 81 will-form whittle thoughts named something else. Staged a plan (faculty with no world facts that asks Du back, seven offline tests, DuX1 readings writer), ran four research rounds, a read-only lift test and authored contrast pairs. Nothing in Du changed; no code touched.

## Decisions
Rulings in chat by Travis, 2026-12-01, not yet in the decide ledger (each needs a defeater when ledgered):
- Q7: the faculty may read his own current perception, only what he would assume or perceive, never world truth.
- Q6: static body schema yes; world-scope experience as his own beliefs yes; raw procedure-ledger rungs no; `talk:` rows no. `data/capability_beliefs.json` is too coarse (17 domains) to supply vocabulary.
- Add "readings of thoughts" as a candidate native DuX1 writer (done, `docs/staged/jsondu.md` section 1).
- Travis is "kinda okay" telling the model what it can do, no options offered (leads to Q9, open).

## Builds
Plan docs only, committed 744b4282: `docs/staged/deed_reading.md`, `docs/staged/jsondu.md` (candidate writer #2), `docs/lab/deed_reading_T8_report.md`, `docs/lab/deed_reading_T8_top30.md`, `docs/lab/deed_reading_T11_pairs.md`. Ledger rows: T-0211 (promoted to the plan), I-0219 (promoted), F-6291, F-6292, F-6293, jobs J-5371..J-5375. Estate card for `deed_reading` written. Nothing built in `core/` or `nodes/`.

## Fixes
None. No code changed (cut_census exit 0; prompt registry check OK earlier).

## Findings
- F-6291 [inferred]: whittle deeds stopped after 11-19 mostly because of the grammar's object list (`core/fieldcraft.py:1396`); 12 of 81 will-forms named a recognised object. All trace counts are lower bounds: 26,967 of 73,078 `hands_trace` thoughts are cut at 200 chars (F-6246).
- F-6293 [inferred]: T8 lift test. Will-phrased write/read/move thoughts are followed by that act kind 1.3-2x control. The shuffle control is weak by construction and persistence of one activity is not separated from intention. Whittle wills: 1-2 deeds, p about 0.1, not separable.
- F-6292 [guessing]: no published work found with our exact setup (blind reader, free first-person thoughts, no menu). Reddit was blocked to the search tool; most sources were snippets (U), a few full pages (V), marked in plan sections 2, 9, 12.
- The likely mismatch (inferred, untested): `core/affordances.py:218` invites "whittle with the knife", naming no thing to make; the grammar needs a named thing. Same drift `actions.py` closed between grammar and dispatcher, still open for affordance text. Plan section 13, Q9.
- Du has no hand that opens a file by path (code read, nothing run): reading routes are conversation text, in-world books, web/Wikipedia lookup, letters.
- `hands_friction` section 9, D-1033 (ruled: section 8 first), `literal_will` (shadow, judge 66pct vs 80pct), `ambiguity_window` (filter built flag-off, J-5281) already cover parts of this; mapping table in plan section 10.

## Open
1. Five founder questions (J-5373) plus Q8 (flag the few real wills reliably vs extract every act) and Q9 (may the affordance line name what a hand can make). Blocked on founder; next: `/decide open` each with a defeater, and ledger Q6/Q7.
2. J-5371 (T0 candidate sheet, lab) and J-5374 (T11 model run, lab, isolation required) and J-5372 (T1-T3 harness, needs labels) wait for Du down and Travis's labels. J-5375 (T8) was done in the session by an agent (report in `docs/lab`); close it after Travis skims the top-30.
3. Proposed T15 (compare Du's own `act` tag with the grammar and hand labels, no model call): not queued; Travis was asked.
4. Read before designing the ask-back: `docs/staged/question_cargo.md` (follow line) and `lane2_the_witness` as possible homes. Unread.
5. Whether the hands manual reached Du whole and how (book, conversation, parts): Travis knows; not checked.

## Warnings
- Du is running. Lab jobs flagged lab wait for him to be down. Do not start model runs on the hot lane.
- Travis has "big things going in another window". The tree has other sessions' uncommitted work (`docs/job_queue.jsonl` J-5381/J-5382, `docs/reviews/pending_restart.md`, two handoffs from 03:30 UTC). Never `git stash/reset/checkout/restore` the shared tree; commit by explicit path (`git commit -o`).
- After this commit, `docs/map/*` (regenerated by `estate.py map --write`) and `docs/session_events.jsonl` are modified and uncommitted. Estate check printed GREEN.
- The label columns are Travis's. The "claude first-pass class" column in the T11 pairs is a separate reading and is never merged into his labels.
- The faculty must carry no world facts; every ask-back line is scanned against world object and verb names (plan T6).
- The new CLAUDE.md rule (before staging a plan, search code and ledgers): this plan was staged before it and searched estate cards plus `hands_friction`/`literal_will`/`ambiguity_window` bodies by card; a code and ledger grep for "deed reading" duplicates was not run. Run it before building anything.

## Pointers
- `docs/staged/deed_reading.md` (sections 1 problem, 4 proposal, 5 tests T0-T7, 9 tests T8-T14, 10 plan mapping and ideas L1-L4, 11 DuX1, 12 others' experience, 13 affordances and the manual)
- `docs/staged/jsondu.md` (candidate native writer #2, section 1)
- `docs/lab/deed_reading_T11_pairs.md`, `docs/lab/deed_reading_T8_report.md`, `docs/lab/deed_reading_T8_top30.md`
- `docs/guidelines/du_hands_manual.md`, `core/affordances.py`, `core/actions.py`, `core/fieldcraft.py`
- `docs/staged/hands_friction.md`, `docs/plans/literal_will.md`, `docs/staged/ambiguity_window.md`
