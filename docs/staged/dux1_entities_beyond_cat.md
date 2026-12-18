# dux1_entities_beyond_cat - penpals, the Visitor/teacher, books

```plan-state
stage: deferred
verified: 2026-12-12
next: Lab only, after the finishing push. First step if reopened is books (two copies), with PEC-1 Phase 0 (J-5398).
```

> **Status: PARKED (2026-12-09).** Design only; nothing built.

J-5515, I-0230. Extends the entity key of J-5404 / D-1237. Parent: [cat_dux1_subject](cat_dux1_subject.md). Design only,
no live store writes. **Not needed to finish anything now.**

## The key is already generic

An entity is a record; other records carry an `OF_ENTITY` link to it (`scripts/dux1/journal.py`, `door.py`, D-1236).
No new link type and no format change is needed.

| Kind | The entity is | World's account | Du's account |
|---|---|---|---|
| Penpal | the correspondent | letters sent and received, dates | what he wrote and thought of them |
| Visitor / teacher | the speaker as met | turns heard; any grade, labelled and fallible (D-1194) | his own records of them |
| Book | the copy he holds | title, text of that copy | his readings and notes |

## Rules

- Sameness is a claim, never a merge: `MAY_BE_SAME` in a named respect (same work, same person). Both records and their
  differing contents stay readable. Du judging two books one is his own act, recorded as his.
- An entity record is made from an observed source, never from a name match alone.
- Penpal and teacher facts carry source and confidence; nothing is certain.

## If reopened

Build two lab copies of one book with a few differing lines, link each, add one `MAY_BE_SAME` claim, and test that a door
question returns both texts apart. Penpals and the Visitor follow only if that holds.
