# DuX1 trial on an offline CRM: build brief

Written 2026-12-02 for a Claude Code session on a separate work machine. That machine has no access to the
project DuX1 came from, so this file is the whole specification. Everything you need is here; where it is not,
ask the user rather than guess.

Paste this file into the session (or save it in an empty working folder and say "read DUX1_CRM_TRIAL_BRIEF.md
and start at section 2").

---

## 1. What this is and what the trial is for

**DuX1** is a record format from a personal research project. It was built to hold what a system knows together
with who said it, how sure anyone is, and how records relate, in a way that never overwrites and can always be
checked. So far it has only been used on that project's own data. This trial asks one question:

> Does DuX1 give something useful on ordinary business data (a CRM) that the CRM and plain SQL do not?

"Useful" here does **not** mean faster lookup. A CRM already does lookup. The claim to test is that DuX1 is a
good place for **new writers** to add things a CRM has no place for:

- **Knowledge with a source.** Every statement says who made it (the CRM, a staff member, a script, a model, the
  owner) and what it rests on.
- **Confidence that is stated, never assumed.** Nothing is a fact. A script's finding is a candidate until a
  person rules on it, and a rejected candidate is kept, not deleted.
- **Relationships as records.** "These two contacts are the same person", "this complaint led to this refund",
  "this quote replaced that one" are records in their own right, with evidence, a strength, and a history.

The trial ends with a short report the user can carry back (section 11). Be plain in it. "This added nothing
over SQL" is a valid and useful result.

**What you are building:** a small, standard-library-only Python package (journal, validator, projection, query
door, dump tool), a converter from the user's CRM export, two or three new writers, and a test set. Roughly
1,500 to 2,500 lines. No third-party packages are needed for the core.

---

## 2. Ground rules (read before touching anything)

1. **The CRM data is never modified.** Work from a copy or an export. Open source databases read-only
   (`sqlite3` URI `mode=ro`, or a copied file). Never write into the source folder.
2. **Everything stays on this machine.** No web calls, no uploads, no pasting customer rows into any online
   service. If a step seems to need the network, stop and ask the user.
3. **Customer details stay out of chat and out of the report.** In messages and in the final report use counts,
   record ids and field names. Show a real name, address, phone or note text only when the user asks to see a
   specific record.
4. **One working folder**, chosen with the user, laid out as in section 9. Tests run against temporary
   folders (`tempfile.mkdtemp()`), never against the real volumes. (The home project once had a test write two
   fake rows into live data; they were mistaken for real ones for months.)
5. **Search by named folder.** Do not run a recursive search from a drive root or a large data folder.
6. **Ask, do not assume, about the CRM.** Section 3 is a set of questions for the user. Do not start the
   converter until they are answered.
7. **Say how sure you are.** In anything you report, separate what you checked (ran it, counted it) from what
   you infer and what you are guessing.
8. **Text is never cut to fit.** When a record's text goes into a model prompt or into a record body, it goes
   in whole. If something is too large, raise it with the user.

---

## 3. First step: inventory the CRM with the user

Before any code, find out and write down (in `REPORT.md`, section "Source"):

- What the CRM is, and in what form the offline data exists (SQLite or Access file, SQL dump, CSV or Excel
  exports, JSON). How to open it read-only.
- The tables or sheets, row counts, and the key columns. Which columns are free text (notes, call logs, emails).
- Which records refer to which (contact to company, job to contact, invoice to job, note to anything).
- Whether rows carry "created by", "modified by", "modified at". This decides how much authorship is real.
- Whether there is any history (audit table, older exports) or only the current state.
- Which fields the user regards as sensitive (money, personal details, staff remarks about customers).
- **The user's own questions.** Ask for 10 to 20 things they wish they could ask their CRM and cannot, or can
  only answer by hand. Examples to prompt with: "which customers do we have twice?", "what happened with this
  customer, in order, across jobs, calls and invoices?", "which quotes went quiet after a complaint?", "what do
  we believe about this customer that nobody has confirmed?", "what changed since last month's export?". These
  become the test set in section 10. The trial is judged on them, so do not skip this.

Then propose the mapping (which table becomes which record type, section 8) and get a yes before converting.

---

## 4. The format

### 4.1 Files

- A **volume** is a text file `<name>.dux1`, UTF-8, one JSON object per line. Every line is valid JSON, so any
  JSON-lines tool can read it.
- A volume is **append-only**. Nothing is ever edited or removed in place.
- Line 1 is a header: `{"dux1":1,"volume":"<name>","schema":"crm-0","format_version":1,"requires":["canon_sorted"]}`.
  A reader refuses a volume whose `format_version` is higher than it knows, or whose `requires` lists a name it
  does not know.
- **One writer per volume.** Several volumes cooperate (section 7). Ids are global, so a record in one volume
  can point at a record in another.
- A folder of volumes has one `manifest.json` (section 4.7).
- **Indexes are never the authority.** A SQLite file (`projection.sqlite`) is built from the volumes and can
  be deleted and rebuilt at any time.

### 4.2 Record kinds (`k`)

| `k` | What it is |
|---|---|
| `block` | One piece of information with its own id, type, author, source and revision number |
| `rel` | A typed relation from one record to another. A record in its own right, with its own strength (`tier`) and evidence |
| `bracket` | A typed group: a timeline, a household, a job's whole paper trail, an episode. It never owns its members |
| `member` | An add or remove of records to a bracket, with a time. This lets groups overlap and change |
| `rev` | A new revision of a block or rel, naming the revision it replaces. The old one stays readable |
| `tombstone` | A record that a source row has disappeared, or that a record is withdrawn. Never an omission |
| `assess` | One assessment of one claim (usually a `rel` or a `member`): what was assessed, by what method, on what evidence, with what result. Many may sit on one claim. They are never averaged |
| `checkpoint` | A named point in a volume's sequence, for undo |
| `quarantine` | Marks a range of sequence numbers in a volume as set aside (a bad run). Readers skip the range. Nothing is deleted |

### 4.3 Fields on a record (the envelope)

Write known fields in this order, unknown fields after in sorted order, `sum` last.

| Field | On | Meaning |
|---|---|---|
| `k` | all | Record kind (4.2) |
| `seq` | all | Sequence number within this volume, starting at 1, rising by 1. There is no global clock: order across volumes is a set of (volume, seq) pairs |
| `id` | all | Global id, `prefix:local`, for example `contact:4417`, `rel:same:4417:9120`, `br:timeline:contact:4417`. Stable across runs: built from source keys, never from row position or a random number |
| `t` | block, rel, bracket, assess | Payload type with version: `CONTACT/1`, `SAME_AS/1`. A field is never given a new meaning; change the version instead |
| `rev` | block, rel, rev | Revision number, 1 for the first |
| `replaces`, `of_kind` | rev | The revision replaced, and the kind of the record revised |
| `of` | tombstone | The id that is gone |
| `by` | all defining kinds | **Who asserts this.** One of: `system` (the CRM as exported), `staff` (a person typed it into the CRM; name the person or user id in `src`), `script` (deterministic code), `agent` (a model that read and wrote), `owner` (the user's own ruling) |
| `via` | all defining kinds | The process and its version: `crm_convert/0.1`, `dedupe_names/0.2`, `note_reader/0.1` |
| `visibility` | all defining kinds | Who may read: `open` or `restricted` (section 6) |
| `status` | optional | `established` or `candidate`. Everything a script or agent proposes starts as `candidate` |
| `origin` | optional | How the content came to be: `recorded`, `measured`, `inferred`, `guessed`, `imported`, `generated` |
| `claim_status` | rel, assess | `proposed`, `supported`, `disputed`, `contradicted`, `withdrawn` |
| `tier` | rel | Strength of the claim: `observed` or `asserted` (weakest), `precedes`, `influences`, `causes` (strongest). Never raised silently: a higher tier is a new revision with its own evidence |
| `from`, `to` | rel | The two ends, by id |
| `to_rev` | rel, optional | Pins the link to one revision of its target ("as the record stood then"). Without it the link means the current revision |
| `to_vol` | rel, optional | The volume the target lives in, when it is another volume |
| `ord` | rel, optional | Whole number, the link's place among its siblings (for ordered sets) |
| `br`, `add`, `remove` | member | The bracket, and the ids added or removed |
| `times` | any | A map of typed times, ISO 8601 strings: `event` (when it happened), `recorded` (when the CRM stored it), `valid_from`, `valid_to`, `derived` (when a script worked it out), `revised`, `verified`. Use the ones that are true; do not invent one `ts` |
| `src` | any | Where it came from: `{"table":"contacts","pk":4417,"entered_by":"jsmith"}` |
| `evidence` | rel, assess, member | List of record ids this rests on |
| `null_why` | any | When a value is absent, which kind of absent: `unknown`, `not_recorded`, `not_applicable`, `withheld`. Absent is a state, not a blank |
| `volume`, `from_seq`, `to_seq`, `why` | quarantine | The range set aside and the reason |
| `note` | checkpoint | Free text |
| `body` | block, assess | The payload: the record's own fields, as an object |
| `sum` | all | Checksum (4.4) |

**Unknown fields are carried through, never dropped.** A reader that meets a field it does not know keeps it.

### 4.4 Checksum

`sum` is the first 16 hex digits of SHA-256 over the record without `sum`, serialised canonically:
`json.dumps(rec, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)` encoded as UTF-8.
To keep this stable across machines and languages, **do not put floats in records**: money as integer cents (or
a decimal string), times as ISO strings, everything else as strings, integers, booleans, null, lists, objects.

### 4.5 Example lines

```
{"dux1":1,"volume":"crm","schema":"crm-0","format_version":1,"requires":["canon_sorted"]}
{"k":"block","seq":1,"id":"contact:4417","t":"CONTACT/1","rev":1,"by":"system","via":"crm_convert/0.1","visibility":"open","status":"established","origin":"recorded","times":{"recorded":"2024-03-02T09:14:00"},"src":{"table":"contacts","pk":4417,"entered_by":"jsmith"},"body":{"name":"...","phone":"...","company_id":88},"sum":"..."}
{"k":"rel","seq":2,"id":"rel:works_at:4417:88","t":"WORKS_AT/1","rev":1,"by":"system","via":"crm_convert/0.1","visibility":"open","origin":"recorded","claim_status":"supported","tier":"asserted","from":"contact:4417","to":"company:88","src":{"table":"contacts","pk":4417,"column":"company_id"},"sum":"..."}
```
A script's finding, in the `findings` volume, with its assessment:
```
{"k":"rel","seq":1,"id":"rel:same:4417:9120","t":"SAME_AS/1","rev":1,"by":"script","via":"dedupe_names/0.2","visibility":"open","status":"candidate","origin":"inferred","claim_status":"proposed","tier":"asserted","from":"contact:4417","to":"contact:9120","to_vol":"crm","evidence":["contact:4417","contact:9120"],"sum":"..."}
{"k":"assess","seq":2,"id":"as:same:4417:9120:1","t":"MATCH_ASSESSMENT/1","by":"script","via":"dedupe_names/0.2","visibility":"open","status":"candidate","times":{"derived":"2026-12-03T10:00:00"},"evidence":["contact:4417","contact:9120"],"body":{"target":"rel:same:4417:9120","target_vol":"findings","dimension":"same person","method":"phone equal after normalising, surname equal, first name initial equal","result":{"phone_equal":true,"surname_equal":true,"first_name":"initial only"},"calibrated":false,"confidence":"likely"},"sum":"..."}
```
The owner's ruling, in the `review` volume (a new record, the candidate is not edited):
```
{"k":"assess","seq":1,"id":"as:owner:same:4417:9120","t":"RULING/1","by":"owner","via":"review_cli/0.1","visibility":"open","status":"established","times":{"verified":"2026-12-04T08:30:00"},"evidence":["rel:same:4417:9120"],"body":{"target":"rel:same:4417:9120","target_vol":"findings","dimension":"same person","method":"owner read both records","result":"rejected","confidence":"fairly sure","reason":"father and son, same phone"},"sum":"..."}
```

### 4.6 Rules the format carries

1. **Author on everything.** No record without `by` and `via`.
2. **Nothing is overwritten.** A change is a `rev`. A disappearance is a `tombstone`. A bad run is a `quarantine`.
3. **Nothing is a fact.** Confidence is stated in words (`body.confidence`: for example "guess", "possible",
   "likely", "fairly sure", "very likely"). It is never a bare number, and it never claims certainty: the
   validator refuses "certain", "sure" on its own, "definite", "proven", "100%". A number may appear only as a
   named measurement in `result` (a similarity of 0.91 is a measurement, not a probability), with `calibrated`
   saying whether anyone has checked it against known answers.
4. **Script and agent output starts as `candidate`.** Only a `RULING` by `owner` (or a rule the owner agreed
   in writing) makes it `supported`. Rejected candidates stay in the volume with their ruling: the next run
   must be able to see what was already tried.
5. **Tiers are never silently upgraded.** Two things happening in order is `precedes`. `influences` and
   `causes` need evidence that says so (a note that states it, the owner's ruling).
6. **Confidence does not travel along a chain.** A same-as B and B same-as C says nothing certain about A and C.
7. **Assessments are never averaged.** Three assessments of one claim are three records.
8. **A link lives in the volume of whoever asserts it.** The `crm` volume holds only what the CRM said.
9. **A link is never more visible than either end** (section 6).
10. **An answer says what is missing** (section 5.3).

### 4.7 Runs and the manifest

Each write session is a **run**: write `run.inprogress.json` at the start; at the end write `manifest.json`
atomically (write a temp file, flush, `os.replace`) and remove the marker. The manifest holds a list of runs;
each run has `run_id`, `writer_version`, `finished`, `completed: true`, `sources` (for each source file: path,
size, SHA-256, row counts per table), and for every volume: file name, `first_seq` and `last_seq` of this run,
total records, byte `end_offset`, and SHA-256 of the file up to that offset.

Lines after the last completed run's `end_offset` are uncommitted. Readers ignore them by default.

**A re-run converts only what changed.** For each source row compute its record; if its content (ignoring
`seq`, `rev`, `sum`) equals the current revision, write nothing; if it differs, write a `rev`; if a row that
existed before is gone, write a `tombstone`. Running the converter twice on the same export must add zero
records.

**Undo** is a `quarantine` record naming a run's sequence range, followed (if wanted) by a fresh run. It is
never "delete the lines".

---

## 5. The four layers to build

Standard library only (`json`, `hashlib`, `sqlite3`, `os`, `tempfile`, `unittest`, `csv`, `argparse`).

### 5.1 Journal (`dux1/journal.py`)
Header read and refusal, `VolumeWriter` (opens for append, continues the sequence, computes `sum`, fsyncs on
close), line encoder with the field order, `scan` (yields each line with its byte offset and length and reports
damaged lines instead of raising), run begin and complete, manifest read, `load_view` (current revision of every
record across volumes, honouring tombstones and quarantines), `quarantine_run`.

### 5.2 Validator (`dux1/validate.py`)
Returns a report listing every failure with rule number, volume, line, id and message. Rules:

| Rule | Refuses |
|---|---|
| V01 | Header missing or not naming this volume |
| V02 | A line that is not valid JSON, or not an object |
| V03 | Checksum does not match the line |
| V04 | Sequence number not exactly one more than the last |
| V05 | An id defined twice (in any volume) |
| V06 | A reference (`from`, `to`, `br`, `add`, `evidence`, `replaces`, `of`) to an id that does not exist; a `to_vol` that is wrong; a pinned `to_rev` that does not exist. Exception: a link **across** volumes to an id not yet written is allowed and listed as *unresolved*, because volumes are written at different times. Inside one volume it is an error |
| V07 | Unknown kind, missing required field, unknown author, visibility, tier or status; type not `NAME/version`; a `member` that adds and removes nothing |
| V08 | A volume the manifest expects is missing or empty, or a volume on disk is not in the manifest |
| V09 | A run started and never completed; no manifest; lines past the last completed run |
| V10 | File and manifest disagree (record count, end offset, digest) |
| V11 | Visibility breach: an `open` rel, member or assess that points at a `restricted` record |
| V12 | A payload type or version not registered in the schema volume, unless the record is a `candidate` |
| V13 | A tier above the ceiling the schema sets for that relation type (for example `FOLLOWED_BY` may not be `causes`) |
| V17 | A volume writing a record type it does not own (the schema volume says which volume owns each type) |
| V18 | An `assess` that does not name its `target`, `dimension`, `method`; or whose target does not exist |
| V19 | A confidence that is a bare number or claims certainty |

Required fields per kind: `block`: id, t, by, via, visibility, body. `rel`: id, t, by, via, visibility, from,
to, tier. `bracket`: id, t, by, via, visibility. `member`: id, br, by, via, visibility. `assess`: id, t, by,
via, visibility, body. `rev`: id, rev, replaces, of_kind. `tombstone`: id, of. `checkpoint`: id.
`quarantine`: id, volume, from_seq, to_seq, why.

### 5.3 Projection (`dux1/projection.py`)
Builds `projection.sqlite` from the committed journal, into a temp name, then renames. Refuses to build from
volumes that fail validation unless told `allow_damaged`, in which case it marks itself incomplete. Tables:

```
meta(key, value)                         -- run id built from, last_seq per volume, complete flag
rec(volume, seq, id, k, t, by, vis, status, ts, off, len, current)   -- off/len = byte range in the volume
edge(src, dst, rel_id, t, vis, status, by, tier, claim_status, to_rev, to_vol, ord)
member_ix(br, id, vis, added_seq, removed_seq)
body_ix(t, key, value, id, vis)          -- only body keys the schema marks as indexed for that type
rev_ix(id, rev, volume, seq, off, len, vis, state)
fts(id, text)                            -- SQLite FTS5 if available, else a plain table searched with LIKE
```
Bodies are not copied into SQLite: the door reads them from the volume by byte range. The door reports the
projection as **stale** when the manifest has a newer run than `meta` records.

### 5.4 Query door (`dux1/door.py`)
`Door(folder, reader)` where `reader` is `open` or `restricted`. **Named, bounded questions only**; no free SQL
from callers. Visibility is applied **before** anything is looked up or followed: for reader `open` every SQL
statement carries `vis='open'`, so a restricted record is never fetched, counted, ranked against or walked
through, and a restricted id and a nonexistent id give the same answer.

Every answer has this shape:
```
{"q": name, "args": {...}, "reader": "...", "status": "...", "items": [...],
 "truncated": false, "missing": [...], "projection": {"complete": true, "stale": false}}
```
`status` is one of: `unique` (one item), `multiple`, `partial` (something could not be read; `missing` names
it), `inconsistent` (returns the contradiction: for example a supported claim and a ruling that rejects it),
`insufficient` (nothing stored settles it). Never manufacture an answer.

Each question takes `depth`: `id`, `envelope` (everything but body, from the projection alone), `body`, `full`
(body plus revisions and assessments). Every question has hard limits on rows and hops.

First questions to build:

| Question | Returns |
|---|---|
| `get(id)` | One record, current revision |
| `history(id)` | Every revision and tombstone of a record, in order |
| `around(time, radius)` | Records whose `event` or `recorded` time falls in the window |
| `evidence_for(id, max_hops)` | Relations and assessments pointing at a record, with the records they rest on |
| `follow(rel_id)` | The target of a link, at its pinned revision if it has one |
| `in_order(id, rel_type)` | Walk an ordered relation from a record (quote, then revised quote, then invoice) |
| `members_of(bracket_id)` | Current members of a group, and what was removed |
| `brackets_of(id)` | Every group a record is in |
| `same_as(id)` | Records claimed to be the same entity, split by claim status (supported, proposed, rejected) |
| `claims_about(id, status)` | Everything any author asserts about a record, with author and confidence |
| `unconfirmed(type)` | Candidates with no owner ruling yet |
| `count_by(type, key)` | Counts over an indexed body key |
| `find_word(word)` | Text search |
| `what_changed(volume, since_seq)` | Revisions, tombstones and new records since a point |
| `stats(volume)` | Counts by kind, type, author, status |
| `chain(steps)` | Several questions in a row, each bounded, each applying visibility |

Add a question when one of the user's own questions needs it. Each new question is listed in the schema volume
as a `QUESTION/1` block saying what it needs.

### 5.5 Dump and CLI (`dux1/cli.py`)
`validate <folder>`, `build <folder>`, `ask <folder> <question> [args] --reader open|restricted`,
`dump <folder> <volume> [--id ID]` (pretty-prints records), `export-json <folder> <out>` (the whole thing as
plain JSON), `stats <folder>`.

---

## 6. Visibility

Two levels: `open` and `restricted`. Decide with the user which fields or tables are restricted (typically
money, personal notes about customers, staff remarks). Where a table mixes both, split the row: the open block
holds the ordinary fields, and a second block `…:private` with visibility `restricted` holds the rest, linked by
a `restricted` rel. The purpose in this trial is to test one property: a reader with `open` access can ask any
question, and nothing restricted can be detected, counted or reached through a link. Write that as a test
(section 10, T7).

---

## 7. Volumes for the trial

| Volume | Writer | Holds |
|---|---|---|
| `schema` | `script` | The registry: every payload type and its versions (`PAYLOAD_TYPE/1`), every relation type with its tier ceiling (`REL_TYPE/1`), which volume owns each type, which body keys are indexed, the questions the door answers (`QUESTION/1`), and the mapping from source columns to body keys (`MAPPING/1`) |
| `crm` | the converter (`by: system` or `staff`) | Exactly what the CRM export says, nothing more: one block per source row, rels for foreign keys, tombstones for vanished rows |
| `findings` | scripts (`by: script`) | Candidates: duplicate claims, timelines, ordered chains, anything computed |
| `reading` | a model (`by: agent`) | Claims drawn from free-text notes, each naming the note it came from in `evidence`. Optional; only with the user's go-ahead (section 8.4) |
| `review` | the user (`by: owner`) | Rulings on candidates |

---

## 8. The work, in phases

Stop at the end of each phase, show the user the numbers, and get a go-ahead.

### Phase 0: inventory (section 3). No code.

### Phase 1: the core, on made-up data
Build 5.1 to 5.5 and the tests T1 to T8 (section 10) against a small synthetic CRM you invent (30 contacts, 10
companies, 40 jobs, 60 notes, with planted duplicates, a planted vanished row and a planted changed row). No
real data yet. Done when all tests pass and `dump` output reads sensibly.

### Phase 2: convert the real export
Write `convert/crm_convert.py` from the agreed mapping. One block per row; type per table (`CONTACT/1`,
`COMPANY/1`, `JOB/1`, `QUOTE/1`, `INVOICE/1`, `NOTE/1`, `CALL/1`, or whatever the CRM actually has: **add a type
only when real rows exist for it**). Foreign keys become rels (`WORKS_AT`, `FOR_CONTACT`, `ABOUT`, `BILLED_TO`).
`by` is `staff` when the row says who entered it, else `system`. `times` from the row's own date columns, typed
honestly. Empty values get `null_why`.

Done when: the validator passes; **round trip** holds (export every converted row back to its source shape and
compare to the source: zero differences, and report the count compared); a second run on the same export adds
zero records; and row counts per table match the source.

### Phase 3: the first new writers (this is the point of the trial)
Build these in order; each writes only candidates to `findings`.

**3a. Same-entity claims.** Find contacts and companies that may be the same: normalised phone, normalised
email, name similarity (`difflib.SequenceMatcher` is enough), same address. Each pair is a `SAME_AS/1` rel with
an assessment that states the method, the raw measurements and a worded confidence. Then give the user a
simple review loop (`review_cli`: show two records side by side, accept, reject or skip, with a reason) that
writes `RULING/1` records to `review`. After 30 to 50 rulings, report how many candidates at each confidence
word were accepted. That table is the first real result: it says whether the script's "likely" means anything.

**3b. Timelines.** For each contact or company, a `TIMELINE/1` bracket whose members are every job, quote,
invoice, call and note that refers to it (through supported `SAME_AS` claims too, and say when a member arrived
that way), ordered by event time. Adjacent business steps get `FOLLOWED_BY/1` rels at tier `precedes`. Nothing
here may claim `influences` or `causes`.

**3c. Change between exports** (only if the user has two exports from different dates). Convert the older one
first, then the newer one as a second run. `what_changed` then answers "what happened in the CRM between these
dates" from revisions and tombstones. This is something the CRM itself usually cannot do.

**3d. Reading the notes** (optional, ask first). A model reads each free-text note whole and writes claims to
the `reading` volume: for example `COMPLAINT_ABOUT/1`, `PROMISED/1`, `PREFERS/1`, `REFERRED_BY/1`. Every claim is
a `candidate`, `by: agent`, `via` naming the model and prompt version, with the note's id in `evidence` and a
worded confidence. This is only allowed if the model runs on this machine or the user states that their work
setup permits sending this text to it. Start with 50 notes and have the user rule on every claim before
running more.

### Phase 4: the question set and the report
Run the test set (section 10, part B) and write `REPORT.md` (section 11).

---

## 9. Folder layout

```
<work>/
  DUX1_CRM_TRIAL_BRIEF.md      this file
  dux1/                        journal.py validate.py projection.py door.py cli.py schema.py
  convert/                     crm_convert.py
  writers/                     dedupe.py timelines.py review_cli.py (note_reader.py)
  tests/                       test_*.py, synthetic CRM builder
  source/                      read-only COPY of the CRM export (never the original)
  volumes/                     schema.dux1 crm.dux1 findings.dux1 reading.dux1 review.dux1
                               manifest.json projection.sqlite
  REPORT.md
```

---

## 10. Tests

### Part A: the format (all on temporary folders, synthetic data)

| Test | Passes when |
|---|---|
| T1 Round trip | Every source row rebuilt from the volume equals the source row. Proves nothing was lost |
| T2 Idempotent | A second conversion of the same source appends zero records |
| T3 Change | A changed source row produces one `rev`; a deleted row one `tombstone`; `history` shows both; the old revision is still readable |
| T4 Damage | Cut the last line in half, repeat a line, flip one character in a body. The validator names each (V02, V04/V05, V03), the loader sets the damaged line aside and reads the rest, and nothing is read as blank |
| T5 Crash | Kill a run before the manifest is written. The next reader ignores the uncommitted lines; the next run recovers cleanly |
| T6 Undo | Quarantine a run. Its records vanish from every door answer; a re-run restores them; no line was deleted from the file |
| T7 Visibility | With reader `open`: a restricted id and a made-up id give identical answers to every question; counts exclude restricted records; no chain of links reaches one. The validator refuses an `open` rel pointing at a `restricted` record |
| T8 Meaning | A planted story (one customer entered twice, a quote, a revised quote, an invoice, a complaint note) is joined by explicit relations and membership, and `in_order`, `members_of`, `same_as` and `evidence_for` return it. Round trip proves nothing was lost; this proves the links mean something |
| T9 Pinned link | A link with `to_rev` returns the old revision after the target is revised |
| T10 Refusals | The validator refuses: a certain confidence (V19), an unregistered type that is not a candidate (V12), a tier above its ceiling (V13), a volume writing a type it does not own (V17), an assessment with no method (V18) |

### Part B: is it useful (real data)

For each of the user's own questions from section 3, record:

1. Can the CRM's own screens or reports answer it? (ask the user)
2. Can one SQL query over the raw export answer it? Write the query if so and run it.
3. Can a door question (or a short chain) answer it? Run it.
4. Where both 2 and 3 answer, do they agree? If not, which is right and why?
5. What did the DuX1 answer carry that the SQL answer did not (who said it, how sure, what it rests on, what is
   missing, how it changed), and did the user say that mattered for this question?

Also time each door answer and each SQL answer, and record sizes (source, volumes, projection). Speed is not the
claim, but a door that takes seconds on a small CRM is a finding.

Fix the question list **before** building Phase 3, and do not tune the writers to it afterwards without saying
so in the report.

---

## 11. The report to carry back

`REPORT.md`, with **no customer data in it** (counts, ids, field names, type names only), so it can leave the
machine. Sections:

1. **Source**: what the CRM is, tables, row counts, what was restricted. No contents.
2. **What was built**: files, line counts, what was left out and why.
3. **Part A results**: each test, pass or fail, with the numbers.
4. **Conversion**: records per type, relations per type, round-trip count, anything that would not map and what
   was done with it.
5. **Writers**: candidates produced per writer; rulings made; acceptance by confidence word; examples described
   in general terms.
6. **Part B table**: one row per question with the five answers above.
7. **Where DuX1 helped, where it added nothing, where it got in the way.** Plain. Include anything in this
   brief that turned out wrong, unclear or missing, and every field or rule you had to add.
8. **How sure**: for each headline claim, whether it was checked, inferred or guessed.
9. **Suggested next step**, or "stop here".

---

## 12. Lessons from the home project that apply here

- **Labels are labels.** Category fields (status, region, type) support equality and counting. Do not build
  "distance" between categories and call it similarity; that was tested at home and did not hold.
- **Text closeness is the one similarity measure that held up**, and only for proposing near-duplicates to a
  person. If no embedding model is available offline, `difflib` and normalised keys are fine for a CRM.
- **Proposed sameness is often wrong.** In one home test 9 of 17 "same thing" claims looked wrong on review.
  That is why 3a ends in a ruling loop, and why accepted and rejected claims are both kept.
- **Mining structured data mostly rediscovers the rules that made it.** A "pattern" that is just the CRM's own
  workflow (every invoice follows a quote) is not a finding. Say what a result would look like by chance or by
  workflow before counting it.
- **Built and switched off is not done.** If a writer exists but was never run on the real data, the report
  says so.
- **Search for what exists before building.** If the CRM already has a merge-duplicates feature, an audit
  table or a timeline view, say so in section 1 of the report and compare against it.
