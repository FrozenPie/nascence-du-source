# dux1_live_essay_box - could DuX1 hold the chaptered essay live

```plan-state
stage: staged
verified: 2026-12-09
next: Founder answers the questions below. Nothing in DuX1 is built for this.
```

> **Status: ⚪ DESIGNED (2026-12-09) — design note only; nothing in DuX1 is built for the chaptered essay, three founder questions open.**

Design note only. Format: [jsondu](jsondu.md), spec `docs/reviews/jsondu_format_spec.md` 3.2, 3.3, 3.4b.

## What is built today (SQLite, switch `essay_chapters`)

`core/essay_chapters.store`: one memory per chapter (whole), one box memory (title and contents), and `memory_edges`
rows, each with a source (`provenance`) and a confidence below 1 (`weight`).

## How it converts

| Today | DuX1 record |
|---|---|
| chapter memory | `block` |
| box memory | `bracket` (`ESSAY/1`); its contents text stays a `block` so it can still be recalled |
| `part_of` rows | one `member` record, `add: [chapter ids in order]`; a bracket does not own its members, so a chapter can sit in others |
| `about` -> subject name | `rel` to a subject `block`. Today the subject is only a lower-cased string: the same words join, different words for one thing do not |
| `transformed_into` -> note | `rel` to the note `block`. `file:` note-file ids need their own block |
| weight | DuX1 states uncertainty as a state, not a number: keep the number in the rel body and set status `candidate` |

Nothing in the shape blocks conversion. The one gap is earlier-reading notes, which have no id and so no link.

## To hold it live

1. A writer in core appending to a journal (`scripts/dux1/` is lab code, nothing in core imports it).
2. A rebuilt-on-start read projection, and a query that recall can call.
3. A rule for which store is true. Writing both invites drift; the cheaper first step is a converter that reads SQLite
   and writes lab volumes (jsondu Phase 1).
4. Revisions: a rewritten chapter becomes a `rev`, which SQLite today cannot express without overwriting.

## What it gains, honestly

- Gains: ordered membership, one passage in many boxes, links on a part of a text, revisions, who asserted what, and
  links that point at a link.
- Does not gain: room in a prompt. SQLite holds a 45k text without trouble; the limit is the model's window. Splitting
  into chapters is what helps, and that is done without DuX1.
- Not needed yet: parent, subject and source links all fit in `memory_edges`.

## Linking a passage to its notes (not built, no model call)

A paragraph is a stable unit (chapter id plus paragraph number). The chapter grader already judges each sentence
against that chapter's notes (`core/essay_grade_groups`); keeping which note group supported it would give
paragraph-to-notes links at no extra call. It narrows to a group of notes, not to one note.

## Questions for the founder

1. Is the next step the converter (lab volumes from the live rows), or a live DuX1 writer for essays?
2. Should two chapters count as the same subject only when the words match, as now?
3. Do you want the paragraph links from the grader kept? They would be a judge's reading, so should they stay out of
   what Du reads?

## Current State — verified 2026-12-12

### What we have
- The SQLite side is built: `core/essay_chapters.py` (switch `essay_chapters`) holds one memory per chapter, one box memory and `memory_edges` rows with provenance and weight.
- The conversion table above maps every piece to a DuX1 record kind; the only gap named is earlier-reading notes, which have no id.
- DuX1 itself exists as lab code only (`scripts/dux1/`, plan `jsondu`); nothing in core imports it.

### What we need
- Founder answers to the three questions above (converter versus live writer; subject matching; keeping grader paragraph links).

### What we're doing next
- Nothing until the founder answers. If the answer is "converter", it is a lab job that reads SQLite and writes lab volumes (jsondu Phase 1), with no live writes.
