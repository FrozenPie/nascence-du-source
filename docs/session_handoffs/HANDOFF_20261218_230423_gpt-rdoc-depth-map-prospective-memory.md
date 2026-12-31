# GPT's RDoC review of Du checked against the code; prospective memory researched and measured

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-18 23:04:23 UTC

(First ledger event of the session: 2026-12-18 19:55 UTC, T-0249.)

## Continue with
Goal: use GPT's eight-area psychiatric-style review as a research frame to find where Du's systems lack depth (goal types, memory types, knowledge types), one area at a time, research before design. First action: ask Travis which area is next; the order suggested was typed recall (I-0254), then schema formation (I-0255), then needs and other minds, and the three questions in section 5 of `docs/reviews/prospective_memory_research_2026-12-19.md` are still unanswered. Do not redo the eight-area code survey, the prospective memory literature pass, or the three J-6404 reads; they are written up and recorded. Nothing was built and no design exists yet.

## Summary
Travis pasted GPT's RDoC-style investigation of Du and asked for it to be taken seriously as a research frame. The eight areas were checked against the live code, then prospective memory was researched (human literature, sourced from abstracts) and measured on four months of Du's own logs. No code or flag was changed.

## Builds
- `docs/reviews/gpt_rdoc_depth_map_2026-12-19.md`: where GPT is right, stale or wrong, the eight areas, the Smoke-Root chain step by step, the types Travis named. F-7591 (inferred).
- `docs/reviews/prospective_memory_research_2026-12-19.md`: human research and Du's intention code side by side. F-7594 (verified).
- `docs/reviews/prospective_memory_reads_J-6404_2026-12-19.md`: three read-only reads. F-7599 (verified). J-6404 done.
- `scripts/_lab_J-6404_r1_opportunity.py`, `_lab_J-6404_r2_exposure.py`, `_lab_J-6404_r3_census.py`: the read scripts, copied from the scratchpad. The third still writes its sample file to the old scratchpad path.
- Ledger: T-0249; ideas I-0252 (opportunity-cued intentions), I-0253 (held working set), I-0254 (typed recall), I-0255 (schema formation); all carded.

## Findings
- GPT read the 2026-11-20 public snapshot. Stale: goal offers are live at 25% of idle anchor moments though the register is still shadow. Wrong: mood acting below text is lab only, and the somatic system drives almost nothing (jitter off, energy floor only logs, tension unread).
- The Smoke-Root chain breaks at social model, stored rule, motivation, prospective memory and learning from outcome. Action selection (the parser) is one link of eight.
- Types: six goal shapes in separate stores with no shared lifecycle and need excluded (D-0764); memory `kind` is stamped and gates nothing; `source_model.SourceType` and DuX1 source/confidence exist only off the live path.
- Intentions: `core/intentions.py` `pending_text(location)` never uses the location; reminders are clock only (20 minutes, twice, lapse at 8 hours). An intention exists only when an immediate deed failed; weak-intent clauses are dropped; wrong-place acts found by the sentence reader are skipped, not staged (`core/dispatch.py:498-505`).
- Log, 08-22 to 12-18: wrong-place intentions 408 staged, 20% done, 72% lapsed; busy 391 staged, 66% done. 249 of 340 completions are `move`.
- J-6404 read 1: of 255 lapsed wrong-place intentions with location data, 94% had Du in an allowed place while open (median 4 visits, 102 cycles, first visit at 30 minutes). Completions come a median 112 minutes after arrival. So the opportunity is not what is missing; retrieval at the cue is.
- J-6404 read 2 (thin: 34 item-showings, 12-13 and 12-18 only): after a reminder, 12% done within 30 minutes, 74% nothing; the next thought named the deed in 9%. The reminder sits in the system prompt, not the seed. A cue that only adds a prompt line may be ignored the same way, so prospective memory and attention should be researched together.
- J-6404 read 3: deferred phrasing in 0.9 per 1,000 thoughts; 0 of 60 sampled were if-then with a cue (labels by Claude). About 6 thoughts a day are dropped as weak intent, roughly 1.5 a day of them concrete wishes [INFERRED, sample of 30].
- 46.9% of 15,009 dispatch verdicts in `data/hands_trace.jsonl` are hand-declined. Reasons are in the trace and were not read.
- Human research worth keeping: phases fail separately and storage is rarely the failing one; if-then plans help (d about .65) but roughly double repeats of finished acts; Shallice and Burgess 1991 patients (intact intelligence, failed errands, uncued intentions not reactivated) are the closest human picture.

## Open
1. Next research area. Blocked on founder input. Next action: ask Travis; suggested typed recall (I-0254).
2. Three founder questions on prospective memory (may Du form an intention on purpose; may his own perception of a place bring back his own want; should the sentence reader stage wrong-place acts). Blocked on founder input. Not filed as decisions.
3. Why hands decline 46.9% of deeds. Not filed as a job. Next action: a read-only count of decline reasons in `data/hands_trace.jsonl`, if Travis wants it.
4. [OPEN] Whether the cat has been starving since 11-23 awaiting a ruling: taken from the cat_overhaul card by a subagent, not checked. Resolve with `estate.py get cat_overhaul`.
5. [OPEN] Whether D-0764's exclusion of need pull covers a body need measured by the world. Resolve by reading the ruling.

## Warnings
- J-6404's close note says "F-7596-ish"; the real finding is F-7599.
- Nothing from this session is committed. The new files are the three review docs and three scripts above, plus ledger and card rows.
- Another window owns the sentence reader files (`core/dispatch.py`, `core/hands.py`, `core/flow_switch.py`, `core/sentence_reader_*.py`); this session only read them.
- Human findings were verified from abstracts only; items marked unconfirmed in the research doc stay unconfirmed.
- Docs are dated 2026-12-19 (local date); ledger timestamps are 2026-12-18 UTC.

## Pointers
- `docs/reviews/gpt_rdoc_depth_map_2026-12-19.md`
- `docs/reviews/prospective_memory_research_2026-12-19.md`
- `docs/reviews/prospective_memory_reads_J-6404_2026-12-19.md`
- `core/intentions.py`
- `scripts/_lab_J-6404_r1_opportunity.py`
