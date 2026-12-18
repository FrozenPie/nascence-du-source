# DuX1 cat lab: two volumes for one recurring entity (2026-12-02)

Lab only. Nothing in Du reads this. Live data was read only (ledgers as bytes, memory db `mode=ro` with selective
filters). Plan: cat_dux1_subject sec 4 step 1, jsondu sec 3.4b.

## What was built

- `scripts/dux1/cat_sources.py`: read-only extract of the real cat sources into plain rows.
- `scripts/dux1/cat_volumes.py`: native writer, pure `build`, one run per writer. Du's volume is written before the
  cat's, so all 1,582 of his links were first "not yet written" and all resolved after (validator clean, 0 errors).
- `scripts/dux1/cat_door.py`: `CatDoor`, six named questions declared as QUESTION records in the schema volume.
- `tests/test_dux1_cat.py`: 12 tests on fixture rows. Output in `docs/lab/dux1_cat_data/`.

## Record counts

| volume | records | bytes | holds |
|---|---|---|---|
| cat_world | 3,025 | 1.49 MB | 1 identity, 2,875 state changes, 122 hunts, 2 harm, 19 call responses, 6 firsts |
| du_cat | 2,742 | 1.21 MB | 398 sightings, 84 looks, 127 goes, 19 calls, 78 reaches, 2 namings, 177 thoughts, 257 mentions, 12 early, 6 firsts noted; 1,160 ABOUT, 420 PERCEPT_OF, 2 NAMED links |
| cat_observer | 643 | 0.25 MB | 79 world checks (assess), 1 DISPUTED, 49 REFERS_BACK, 257 encounter brackets with members |
| schema | 64 | 16 KB | types, owners, relation types, questions |

The world's records are `by: world`, hidden, confidence 0.99. Each of Du's blocks is `by: du`, readable by him, with
a source and a confidence below 1. His record holds only what he was shown or did (the scene line, where he stood,
where he looked). Her place, hunger, whether she heard a call and why not are only in the world volume, behind a
hidden PERCEPT_OF link pinned at revision 1. State is recorded on change: 3,424 tick rows became 2,875 records.

## The six questions (reader lab unless said)

1. **When did he first see her?** First sighting on record: 2026-10-29 07:56:54Z, from the study, "the cat is on the
   doorstep pressed to the door...". His earliest record of any kind: a lived fragment of 2026-06-25 10:20:18Z. The
   world says she appeared 2026-06-24 08:03:12Z. The gap is the source: no sighting ledger exists before 10-29.
   Native (one door question; reader `du` gets the same two records).
2. **When and how did he name her?** 2026-11-26 07:37:58Z (20:37:58 NZDT, the handoff time, verified in two stores:
   the action fragment and the referent ledger row, garden): "I gave her a name today: Smoke-Root. I chose it, and it
   is hers." The door also returns an earlier deed of 2026-07-03 06:59:03Z naming her Ember, and the answer status
   is `inconsistent`. Native.
3. **Where did he last see her, where does the world have her?** His last sighting: 2026-12-01 18:50:19Z from the
   study; the world record it pins has her on the doorstep. The world's last state: garden (one move after his last
   sighting). Reader `du` gets his sighting only. Native.
4. **Which world events did he never perceive?** 2,702 of 3,024: 2,568 of 2,875 state changes, all 122 hunts, both
   harm records, 10 of 19 call responses. All 6 firsts were perceived. Native (an anti-join on the edge table inside
   the door). Lab only; reader `du` gets "not found".
5. **Do his records contradict each other, and is it kept?** Yes, once: the two naming deeds give two names. Both
   records are current and unchanged; the contradiction is a DISPUTED link in the observer volume, and a world check
   beside each deed says which matches the name the world holds now. The base `get` on either deed already answers
   `inconsistent`. Native. Reader `du` gets both deeds and no dispute.
6. **How many encounters, does a later one refer back?** 257 encounters (rule encounter_v1: an arriving sighting
   or a gap over one hour opens one). 49 of his later records speak of a naming; 8 of those sit inside an encounter,
   but the naming deed itself sits in no encounter (no sighting was logged near it), so the strict count of
   encounter to earlier encounter references is 0. The fixture test shows the strict case working. Native for the
   count and the comparison; the reference links themselves come from a keyword rule (candidate), not from Du.

## What the format cannot yet do for an entity

- **No generic entity questions.** The base door has no "earliest by time over a link type", no anti-join ("world
  records with no percept"), no comparison of the brackets at two ends of a link. Each needed SQL inside a new door
  module. The caller writes no join, but a new entity kind would need its own module again.
- **A link has `to_vol` but no `from_vol`.** The observer's DISPUTED and REFERS_BACK join two records of another
  volume; only the target's volume can be stated.
- **Du cannot read his own confidence as an assessment.** `assess` records must be hidden, so his confidence sits
  in the body as one number from the writer's rule (cat_conf_v1). No source holds a confidence of his own.
- **"Is a percept" is not a property he can see.** The PERCEPT_OF link is hidden, so for reader `du` the door falls
  back to record type and an indexed body key.
- **No entity key.** The entity is its volume. The first cat and a second cat in one world volume could not be told
  apart by the door without a link from every world record to its entity.
- **Field-level perception is not expressible.** A sighting pins a whole world record; which fields he perceived
  is by omission in his own record, not stated.
- **The world record he pinned is the nearest earlier state change**, an inference by time, not a stored fact.

## What the sources cannot give (not format gaps)

- The world keeps no name history: the Ember naming survives only in Du's memory, not in any cat file.
- Sightings before 2026-10-29 were never logged. Mentions from the referent ledger are cut at source (flagged).
- 9,523 of 9,866 referent rows do not say which cat and were left out.

## Tests

`pytest tests/test_dux1_cat.py`: 12 passed. `run_phase0_tests.py`: 118 tests, 118 passed, 0 failed.
`tests/test_dux1_streams.py`: 18 passed. No existing file was changed. Finding F-6322.

## Founder correction, 2026-12-02

The founder read answer 5 and said: the Ember naming of 2026-07-03 was contamination from a Claude lab or test, not
Du's act. Cinder was the founder's own name for the other cat, which was created to prove a point to Du. So the one
"contradiction" in his records is a leaked test row beside a real act. The volumes above still hold it as a DISPUTED
pair. That is itself a test for the format: a record must be markable as "not his, written by a test" (withdrawn, or
an assessment by the founder) without deleting it, and the other cat needs its own entity record. Not yet done.

## Entity rulings applied, 2026-12-02 (J-5404; D-1236..D-1241, D-1244)

Lab only. Nothing in Du reads this. The folder was updated IN PLACE as generation 2: no line was removed, a changed
record is a new revision and revision 1 stays in the journal. Validator clean, 0 unresolved, 0 tombstones.
Live files were read only (the tom ledger, the tom state file, the referent ledger). No model call.

| volume | records before | after | what changed |
|---|---|---|---|
| cat_world | 3,025 | 6,579 | +1 identity `cat:tom`, +192 TOM_EVENT, +3,361 OF_ENTITY links; no existing record revised |
| du_cat | 2,742 | 3,647 | +33 tom sightings, +403 rows where he said tom, their links; 1,582 revisions (see below) |
| cat_observer | 643 | 646 | +NOT_HIS (Ember), +NAME_CLAIM (Cinder), +WRITER_RULE; 50 links revised (`from_vol`, the dispute) |
| schema | 64 | 73 | new types, `refers_to` indexed on his record types |

What each ruling became:

- **D-1244 B, the Ember row (lab side).** `naming:ember` is kept and marked: revision 2 has status `rejected`,
  visibility lab, `by: script`, and the withdrawal in its body (decision, finding, why). A NOT_HIS assessment by the
  founder sits beside it. Its ABOUT and NAMED links and the DISPUTED link are rejected. Door: `naming()` now answers
  `unique`, Smoke-Root, with `withdrawn_count: 1`; `contradictions()` answers "no dispute recorded"; reader lab gets
  the leaked row with the finding by `naming(withdrawn=True)`; reader `du` gets Smoke-Root only and "not found" for
  the Ember record. Revision 1 (as his, readable by him) is still in the journal and in the revision index.
- **D-1237 A, the entity key.** An entity is a record. Every world event carries an OF_ENTITY link to the cat it is
  an event of: 0 world events without one, 145 with two (62 of her states that name the tom, 83 tom ledger rows that
  involve her). The tom is `cat:tom` in the same world volume. The world holds no name for him; "Cinder" is a
  NAME_CLAIM assessment by the founder, hidden from Du, in no world record.
- **Cross-attachment check.** No record of his is attached to both cats (0). 1,159 are about her, 436 about the tom
  (33 times the tom was shown to him, 403 rows where his own words say tom). The 17 tom rows the ledger read from a
  look are left out, as the 7 grey ones already were.
- **D-1238 A, `from_vol`.** Optional on a link, validated like `to_vol`, carried into the projection. The observer's
  DISPUTED and REFERS_BACK links now state both volumes.
- **D-1236 A, base door questions.** `earliest_by`, `without_link` (the anti-join) and `across_brackets` are base
  door questions. The cat door now runs on them, so the same six questions answer for `cat:tom` with no new SQL
  module. For the tom: first shown to him 2026-10-29 07:58:43Z, last 2026-11-24 12:32:21Z, 13 tom events after that;
  208 of 254 events of his were never perceived. For her: 2,785 of 3,107 (the old 2,702 of 3,024 plus the 83 tom
  ledger rows that involve her).
- **D-1240 B, the pin.** Every PERCEPT_OF link says how its pin was made: 411 `inferred` (405 by nearest earlier
  state, 6 by the name of a first), 42 `stored` (his record and the world's are one ledger row). `last_seen` reports it.
- **D-1239 A, his own confidence.** OWN_CONFIDENCE is the one assessment kind reader `du` may read. The validator
  requires Du as writer and rater, a named act of his it came from, a target that is his own record, and a
  confidence in words that does not claim certainty. No source holds a confidence of his, so none was written.
  The script's number (rule cat_conf_v1) was taken out of all 1,160 of his records and is now one WRITER_RULE record
  on the observer side: 0 records he can read carry a `confidence` key.

Found on the way:

- 5 later records of his speak of naming after the Ember row and before Smoke-Root (REFERS_BACK, keyword rule, a
  candidate). They are kept and the link now says the earlier record was not his act. They may be the leaked row
  echoing in his thought; nobody has read them.
- One row where his words say tom (`mention:1`, 2026-10-29 06:33:39Z) is 74 minutes before the tom's first ledger row.
- A sighting of hers taken while she faced the tom is a percept of a record of both cats. The door counts it as a
  sighting of the cat his record is about, not of both (`earliest_by(..., also="ABOUT")`).

Not done:

- **The two rows in Du's live memory (28847, 28848) are untouched.** The store's own "cold" can be revived by deep
  recall, so cold alone may not stop the deed coming back as his own; the store has a `hidden` tier that every
  recall path skips (J-3191). Which one, and where the provenance mark lives, is a founder call (see the decision).
- `refers_to` on his records is the source ledger's label for which cat he meant: the writer's reading of his
  words, readable by him. It is the only way reader `du` can tell his records of the two cats apart, because the
  link to the entity is hidden from him. Not ruled.
- The cat tuple lab volumes (`dux1_cat_tuple_data`) still carry the script's 0.6 in his rows; that folder is not
  rewritten (rerunning its script undoes the tom withdrawal).
- A fresh rebuild (`main(fresh=True)`) writes the corrected form as revision 1 and loses the history. Default is
  append.

Tests: `tests/test_dux1_entities_j5404.py`, 23 tests (fixture rows only). `tests/test_dux1_cat.py`: 12 pass, one
rewritten for D-1239. Code: `scripts/dux1/journal.py`, `validate.py` (V20, V21, `from_vol`), `projection.py`,
`door.py`, `cat_volumes.py`, `cat_door.py`, `cat_sources.py`.

### Live memory mark applied, 2026-12-02 (J-5410; D-1244 B, D-1248 A)

The founder ruled cold plus hidden. With Du down, `scripts/apply_J-5410_mark_ember_rows.py --apply` set `cold=1`,
`temp='hidden'` on memory_fragments rowid 28847 and 28848 (fragment_id and content checked first). Content and
origin are unchanged; a second run changed 0 rows; `--undo` restores the old values from
`docs/reviews/ember_mark_undo_2026-12-02.json`, which also holds the provenance. The genuine conversation rows
(28841, 28843, 84123, 84124) are untouched. This supersedes the first "Not done" item above.

Two other rows hold the word Ember and were NOT touched: his own inner thought of 2026-11-24 (rowid 211542, warm:
"The name 'Ember' settles like ash...") and a dream scene of 2026-09-04 (rowid 88503, cold). Both are his own
writing, not test rows. Not tested: a live recall after restart; the check was that the recall code paths filter
`temp != 'hidden'` (store.retrieve, memory_levels.deep_recall, associative_recall, evidence_recall).
