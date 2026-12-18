# DuX1: can Du use it live? (2026-12-09)

Read-only assessment. Nothing built, no model calls, Du stopped. "Checked" = read in code, data or a ledger today.
"Inferred" = my reading.

## Short answer

Nearly, for a copy written beside SQLite and read by nothing. Not yet for Du writing to it as he runs, or reading
from it while he thinks. The format and the converter are well tested. The live parts do not exist.

## Built and tested

- 122 Python files in `scripts/dux1/` (many are one-off experiments). The core ones: journal, validator, rebuildable SQLite index, query door with a `du`
  reader that hides lab and world-only records, cross-volume links, revisions, alias claims, entity key.
  `core/` does not mention DuX1 at all (checked by Grep).
- Full conversion of a copy of the real database: 206,860 fragments, 224,480 tuples, 1.7 million records,
  0 validator errors, 0 round-trip mismatches (J-5774, `docs/lab/J-5774_data/result.json`). About 14 minutes with checks.
- Phase 0 tests 121 of 123 today (F-6788); the two failures are a stale path and an undeclared type (J-5833).
- Cat: two linked volumes from real data (world 3,025 records, Du 2,742, 1,582 cross links); six questions answered
  with no hand-written join (F-6322). It keeps both names, Ember and Smoke-Root, as a disputed link.
- Factory-flow streams as 5,488 records with five door questions (F-6304).

## Missing for live use (checked in `scripts/dux1/journal.py` unless noted)

| Need | State |
|---|---|
| Writer | Built for batch runs. Records are invisible until `complete_run` writes the manifest (lines 487-499), and each commit re-hashes every whole volume (line 413). Too heavy to do per thought. |
| Concurrency | No lock in the journal. The rule "one writer per volume" is written in the plan (6b), not enforced. Du runs several processes. |
| Crash safety | Fault-injection tests exist; 12 hard kills tore 0 records (F-6047). A damaged line makes the writer refuse to append until repaired (lines 295-298); no automatic repair at boot. Power loss and OS crash untested. |
| Backup | `scripts/backup_memory.py` does not mention DuX1. Lab volumes are gitignored. Fine for a copy, not for a source of truth. |
| Speed | Sample of 20,664 records: warm p99 at most about 12 ms, worst 231 ms with a cold process (F-5304), inside 250 ms. Query and index-rebuild time at full size: not found in the J-5774 results. |
| Memory use | The loader holds every current record in memory. At 1.7 million records this is a concern (inferred, not measured). |
| Size | Full conversion volumes total about 2.2 GB against a 1.6 GB database. |
| Validation | Good: validator, checksums, quarantine, round trip. It runs as a batch, not on each write. |
| Query door | Good for lab questions. No live caller, no timeout or fallback if a volume is missing at runtime. |
| Rulings | A live reader (Phase 3) and DuX1 as the source (Phase 4) each need the founder. New record kinds stay lab-only until a live reader exists (D-0981). |

## Better than SQLite, or not

- **Retrieval: not better.** Held-out tests found no link type that passes the pre-set rule (F-6076); graph routes did
  not beat word match on word-answerable questions (F-6025). This is not what DuX1 is for (founder, 11-30).
- **Holding things SQLite does not hold today: yes, shown in the lab.** Revisions without overwrite, who said it,
  several ratings per record, disputed claims kept side by side, links across two accounts, links on links.
- SQLite tables could be made to do each of these (inferred). DuX1 gives one set of rules instead of a new table per case.
  No test has yet compared the two on entity handling: that is PEC-1 Phase 1, not run.
- The work CRM result is real evidence for the idea, but I have not seen it; whether it carries over is not established.

## Staged path

1. **Mirror.** A script builds the cat volumes into `data/dux1/` when Du stops (or on sleep), then validates.
   Read by nothing in Du. No change to any cognitive code. A failed run changes nothing Du uses.
2. **Our reader.** We ask the door about the cat and check answers against the raw files for a week or two.
3. **One new writer.** Something with no home today (identity claims: "is this the same cat?", with who and how sure)
   written to its own volume. Needs a lock, per-write commit and boot repair first.
4. **One Du reader.** One recall-shaped question through the memory service, `du` reader only. Founder ruling (Phase 3).
5. DuX1 as source of truth. Founder ruling (Phase 4). Not close.

## First use I would pick: the cat

- It exercises the purpose: two accounts, disagreement, links between them, and no merge.
- Small, already built on real data, and the founder named it the first subject.
- Not the essay box first: the switch is on but there are **0** chapter edges in the live database today (checked), and
  parent, subject and source links fit in `memory_edges` (`docs/staged/dux1_live_essay_box.md`). Good second use.
- Not all of memory: size, load cost and drift, with no retrieval gain to pay for it.
- Open point: cat sighting identity is still untested live (F-6440, J-5457). The mirror would hold that doubt, not settle it.

## Effort (estimates)

- Step 1: one session. Mostly a runner, an output folder and a check. I did not check whether `cat_volumes.py`
  rebuilds cleanly on a second run; that is the first thing to test.
- Step 2: no building beyond a few questions.
- Step 3: two or three sessions (lock, commit per write, repair at boot, backup, tests).
- Step 4: one or two sessions after the ruling.

J-5203 (cold-tier move guard), J-5219 and J-5406 (lab measurements) do not block steps 1 to 3.

## Founder questions

1. Start with the cat mirror (step 1), run when Du stops?
2. At work, what does your version do that you want Du to have first: history, who-said-what, or linking?
3. For step 3, is "is this the same cat?" the first thing Du's side should write, or something else?
4. Should Du ever read a DuX1 answer before PEC-1 has compared it with a plain SQLite version?
