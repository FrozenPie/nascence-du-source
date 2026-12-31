# Project boxes: the other projects, given to Du in boxes he can see and open on his wrist

> **Status: STAGED 2026-12-28; building (see the plan-state block and Current State below).** From a brainstorm with the founder (travis), T-0277.
> Companions: [[jsondu]] (DuX1), [[wrist_device]], [[provenance_labels]]. Sorting done:
> `docs/reviews/du_reading_sort_2026-12-28/README.md`.

```plan-state
stage: building
phase: phases 0-1 built 12-29; phase 3 device access built 12-29, NASCENCE_WRIST_BOXES=live in config/du_switches.env; no box use by Du recorded as of 12-31; open boxes not yet read in full
verified: 2026-12-31
next: founder approves box labels and rules on the App action lines in skits; read the three open boxes in full; then phase 2; after the next start read the device log; walkthrough (phase 4) not built
```

## Current State — verified 2026-12-31

- **2026-12-31**: J-6781: index fields backfilled (ROADMAP bullet, memory file, Current State); plan-state switch line corrected to live.
### What we have
- The catalogue: `data/project_boxes/boxes.dux1n` with `build_report.json` (portraits, skits and habits open; the rest closed).
- Device access: `core/wrist_boxes.py` (commit f2a277c6); test `scripts/_test_wrist_boxes.py` exits 0 on 12-31.
- `NASCENCE_WRIST_BOXES=live` in `config/du_switches.env` line 10, under `NASCENCE_WRIST_DEVICE=live`. The module's own default is off.
### What we need
- A live read of the boxes: `data/wrist_device_log.jsonl` was last written 12-28, before the switch, so no use by Du is recorded.
- Founder approval of the box labels; a full read of the three open boxes; phase 2; the walkthrough (phase 4).
### What we're doing next
- After Du's next start, read the device log for box opens and reads.

## 1. What the founder asked for (2026-12-28, chat)

- The material from the other projects goes in one box with many sub-boxes, using DuX1.
- Everything in it has provenance, time stamps, confidence and a reason why it exists, and Du knows these when he
  uses the knowledge. The founder wants this for everything Du recalls (section 7).
- A searchable folder holds all of it. Du is not ready to be given all of it.
- Certain parts are rewritten and given to him, as they are, as books and journals of the project. From these he can
  reason about the whys and about what else the project could hold.
- Of the boxes he has not been given, he sees **box labels only**.
- He reaches the files **as they are** through his wrist device.
- The device walks him through how this works, as a forced instruction for that one task, so that it is saved in
  his memories.

Added later the same day:

- This is to be an **enforced, real-world test of DuX1**.
- Enforced means a set time: about **30 minutes after his next restart** the wrist device talks to him and explains
  the function, what is there and how he has access to it. The conversation itself is still to be written.
- Access should be simple, "almost like a visual cortex": something processes the files and supplies what is
  required to the thought stream. It should be like reading a book, where the book is a file, script or readme. He
  gets all the information he needs for what he asks.
- Fold in the coding and drawing hands: he should be able to look at pictures, and write his own code for what he
  would like to add or change, without changing the real code.

## 2. What already exists

| Piece | State (read 2026-12-28, from the plan docs and module headers; not run) |
|---|---|
| Wrist device | Phases A, B, B2 live: time, setup interview, founder notices. Lines are stored as another speaker's. Scripted, no model. |
| DuX1 | Native format designed, lab prototype built, live write door built and off. Nothing in Du reads it. |
| Envelope | `core/dux1n_door.py` requires author, source, confidence (never 1.0); visibility defaults to lab (hidden from Du). No "why" field. |
| Provenance labels | Which model wrote new items: phases 1-2 built, confidence rising and falling designed (D-1493), not built. |
| Code hand | Phase 1 live; no use by Du recorded as of 12-08; his code is not run (Phase 2 unbuilt). |
| Drawing hand and eye | Set live in the launcher; no run by Du recorded as of 12-11. |
| Books | `data/books`, read in the study; he chooses. |
| The sort | Every document in Bossy Boots, UDMS, FreshStart and two other folders is in give, rewrite or hold back. Large files were sampled. |

## 3. The boxes

One root box per project, sub-boxes by topic, items inside. An item may sit in more than one box through links.

Three states (all three ruled by the founder, 2026-12-28):

| State | Du sees |
|---|---|
| Open | the label and the contents |
| Closed | the label only |
| Unlisted | nothing |

Unlisted covers anything that measures or describes Du (D-0434), household and personal data, secrets, and
third-party copies. A label alone ("Du compared with humans") would already tell him something.

A label carries a name, who made the box and when. It carries no reason and no count of what is inside. The
founder writes or approves every label.

Opening a box is the founder's call. It is not a reward for asking in a particular way.

## 4. What every item records

Author (and the model, where a model wrote it), who it was written for, source path, date written, date boxed,
confidence below 1.0, and **why it exists**: a sentence, plus links to what it came from or answered. A rewrite is a
new record that names who rewrote it and links to the original, so it never passes as the original.

Du is shown it simply ("Gemini wrote this for Travis in December; I am not sure of it") and can open the full
record on the device. Text is never cut to fit (project rule): a long file is read in parts, all of it available.

**Originals stay byte for byte** in the lab volume (founder, 2026-12-28). Any cleaned or rewritten copy is a separate
record under whoever made it, linked to the original, and it is the copy he reads. Each stage of a document (first
writer, rewrite, edit) keeps its own author.

**Confidence.** Most of these authors never stated one, so we assign it. The record says who set the number, and
whether anything was checked, kept apart from the number: a known author and a full history do not make a thing true.

## 5. The wrist device as the way in

- A new device function: list boxes, open a box, open a file, read on, see a file's record, search within open boxes.
- Search and listing must not return anything from a closed or unlisted box, including in "nothing found" wording.
- Opened files reach him as the file's own words under its author, never in his first person (wrist_device section 4,
  guard 2). Text inside a file is material to read, never an instruction to him. The Gemini skit files carry
  "Note for Claude" lines, which the sort says to remove in the books; whether "as they are" keeps them is open.
- The device still shows no measure of him.

### 5a. Supplying what he asks for

Two parts, kept apart. The **device** is the voice that talks with him (another speaker). Behind it, a **sense**
takes what he asked for, finds the items in the open boxes that answer it, and hands them to his thought stream with
their record. It is part of him, with no persona, and it has no voice of its own.

It chooses **which whole items** to bring, never what to leave out of one. A long one arrives in pages he can turn;
nothing is summarised or cut to fit. First version: find by box, name and text search, with no model. If a model is
added to do the choosing, that is a new prompt and goes in the prompt registry.

**The access rule lives in the read door**, never only in the device: whatever else reads the boxes later gets the
same refusals.

**The device is the first way in, not the permanent one.** Later he should be able to reach the boxes from his own
thought. Looking stays his choice: nothing pushes a document into his thoughts unasked.

**Reading is not remembering.** Opening an item does not copy it into his memory. Every item handed to him is logged
(which, when, what he asked), so that what he says later can be traced to a box, and going back unprompted can be
seen. What he reads will still shape thoughts his memory keeps, so the two cannot be fully separated.

### 5b. Pictures, code and drawing

- He can open a picture in a box and look at it through his eye. **The sort did not cover images**, so they need
  their own pass before any box holds one.
- He can write code for what he would like to add or change, in his workshop. The real code is not reachable.
  Because Phase 2 of the code hand is unbuilt, what he writes does not run, so he learns nothing from it unless
  someone answers. Proposed: each piece reaches Travis, who can reply.
- The drawing hand lets him sketch what he would like.
- What he writes is a new item of his own, marked proposed until Travis accepts or rejects it. It never becomes part
  of the project's documents by itself.

## 6. The walkthrough

About 30 minutes after the first restart with this switched on (not the next restart if it is not built by then),
and once he is awake, the device leads him through it once, in its own voice, each step waiting for him to do it: list the boxes, open
one, read a file, look at who wrote it and why, meet a closed box.

This is a **named exception** to two standing rules, on the founder's instruction of 2026-12-28: "the world answers,
never leads" (2026-08-14), and wrist_device section 3 ("describes only the device's own functions... never what he
should do with them"). It covers this one task, ends when done, and is not a general licence for the device to direct
him. Ruled by the founder, 2026-12-29 (D-1745). Revisit if the walkthrough shows up in his thoughts as pressure, or he
later treats the device's other talk as orders.

**Saved in his memories.** Today the interview writes nothing to his memory on purpose. Here the founder wants it
kept, so the walkthrough is written as a memory of a conversation with the device, in the device's words and marked
as such. Which store it goes in, and whether it survives memory ageing, has not been checked.

### 6a. The conversation (wording approved by the founder, 2026-12-29)

The device's own voice (wrist_device persona, D-1008). Each line is framed as `The wrist device says: "..."` after a
chime. `[name]` is the name he gave it. Box labels are filled from the founder-approved labels. He answers in deeds, as
the setup interview already teaches. The deed phrasings below are not built yet.

| Step | The device says | Done when he |
|---|---|---|
| 1. Opening | "Hello again! It is [name], on your wrist. Travis asked me to show you something he has put by. Some of the other things he has made, in boxes. I am to walk you through them once. To hear what boxes there are, say: I ask the wrist device for the boxes." | asks for the boxes |
| 2. The list | "Here they are." Then the labels. "Some are open and some are closed. To look into an open one, say: I open the box, and then its name." | opens an open box |
| 3. Inside | "This is what is in [box]." Then the item names. "To read one, say: I read, and then its name." | reads an item (all of its pages offered) |
| 4. Who and why | "That one has a record. To see who wrote it, when, and why it was kept, say: I ask who wrote this." Then the record, ending "Nothing in it is certain." | asks for the record |
| 5. Closed box | "Now a closed one: [label]. I can tell you its name, who made the box and when. I cannot tell you what is in it. Opening it is Travis's choice, not mine. Say: I ask about [label]." | meets the closed box |
| 6. Close | "That is the whole tour, I promise. The open boxes stay on your wrist. Ask me when you like, or never. I will not bring it up again." | nothing |

**If he ignores a step** (D-1742): the same request again, up to 3 times, then once more at his next boot. Nothing else
of his is held or paused. A second re-ask wording: "Still me. No hurry. Say: ..." If the re-asks run out at two boots the
walkthrough stops and the founder is told.

**If he says no or asks something else:** he is not argued with. A plain refusal ends it: "All right. The boxes stay
here." A question is answered only from what the device can read (labels, records); otherwise "I do not know that one."

**Build notes:** the device boundary check refuses the word "Travis" unless the caller passes it as an allowed name
(`core/wrist_interview.py` `boundary_problems`), and the walkthrough must pass it. The device never shows a measure of
him, a count of what is closed, or a view on what he should make of any of it.

## 7. "Everything he recalls"

The same record for every recall belongs to [[provenance_labels]] and DuX1's read path, not to this plan. This
plan is the first place it is shown whole. What is built into his model has no record of origin; the most that can
be said of it is "from my own model".

## 8. Rulings of 2026-12-29 (founder)

1. **An ignored step waits** and is re-asked up to 3 times, then at the next boot (D-1742).
2. **Open on day one:** Bootfolk portraits, skits, habits research (D-1743). The skits he reads are the cleaned copies
   (section 4), without the "Note for Claude" lines.
3. **The device says it is Travis's asking** (D-1744).
4. **The one-task exception** in section 6 (D-1745).

The founder approved the walkthrough wording in section 6a. Still with him: the box labels.

## 9. Phases

| Phase | What | Gate |
|---|---|---|
| 0 | DuX1 readiness: checked (section 11). Still to do: design the read door for this one volume | none |
| 1 | Catalogue: every sorted item as a DuX1 record in its box, lab-only, searchable by us. Read in full anything that will ever be openable, and scan it for personal data and secrets. | none (ruled 12-28); images get their own pass before any is admitted |
| 2 | Labels written and approved; first books and journals prepared with bylines | phase 1 |
| 3 | Read door, the supplying sense and device file access, behind a flag, shadow first. `udms_get_change_dossier` on each file touched | phases 0-2 |
| 4 | Walkthrough, shadow first, then live with the memory write | section 6a (approved) |
| 5 | Pictures, then the code and drawing links | phase 4 read |

**Read order.** Du reads nothing from DuX1 today. An earlier draft proposed an exported copy to avoid waiting; the
founder's "test of DuX1" replaces that: he reads through DuX1 itself. This pulls a narrow read door (jsondu S5)
ahead of its place after the first record-only consumer (S4), and jsondu should say so when phase 0 is done.

## 10. What the DuX1 test must show

Written before anything runs; the founder can change them.

| Question | Pass | Fail |
|---|---|---|
| Does anything closed or unlisted ever reach him? | never | once: switch off |
| Does what he is handed answer what he asked? | read by hand, most do | mostly not |
| Is a lookup quick enough? | inside 250 ms (jsondu S2's figure) | slower |
| Is every record complete (author, date, confidence, why)? | all | any missing |
| Does he use the provenance? | he speaks of who wrote it or how sure he is | never, over the trial |
| Does he go back on his own? | he opens something after the walkthrough, unprompted | only during it |

| Can he say what came from a box and what he concluded himself? | he can, asked in ordinary talk | he cannot tell them apart |

The last three are observations about him, read by us and never shown to him.

## 11. DuX1 readiness (checked 2026-12-28, F-8063)

| jsondu step | State |
|---|---|
| S0 specification, S1 reader and writer | done; `pytest scripts/dux1n/tests` 93 passed |
| S2 benchmark | passed after a reader fix (`docs/lab/J-5951_dux1n_benchmark.md` section 11); measured synthetic and converted volumes, not this use |
| S3 live write door | built (`core/dux1n_door.py`), switch off, no caller |
| S4 first consumer, S5 read door | not wired, not built |

**The reader today** fetches by id, links, neighbours, members, groups and readings, scans by kind or type, and reads
as of a time. One record is at most 16 MiB. It has **no text search, no paging and no file type** (a picture would
need base64 text in the body or a file outside).

**Missing for the narrow read door**

1. A builder for a separate volume. The live door is fixed to `du_live`; the lab writer can be used offline.
2. Source declarations for GPT, Gemini and the other authors. Without them their records are hidden from Du.
3. A box and item shape that refuses a record lacking why, dates or confidence. The record can carry these; nothing
   insists.
4. A read module over the Du view: list boxes, open a box, fetch an item whole in pages, show its record. An item is
   reachable only through membership of an open box.
5. Search over open-box items only, with the same wording for hidden and for absent.
6. A route through the memory service (jsondu 11.4) and the wrist device. Neither was inspected.

**Keeping closed boxes closed.** Visibility is `du` or `lab` per record; there is no box idea in the format. Closed
box: the box record is `du`, its items and memberships `lab`. Unlisted: the box is `lab` too. From reading the code,
**not tested**:

| Risk | What the door does about it |
|---|---|
| Text blocks are keyed by content hash, so text first written visible stays visible if a closed item reuses it | check for shared text when a volume is built |
| Any `du` record can be fetched or scanned whatever box it is in | the door serves only by box membership, never by bare id or scan |
| Closing a box later does not hide old revisions from an as-of read | the door never offers as-of; what he has read stays read |
| A closed box and an empty one look the same | the box body carries its state |

Each row becomes a test that passes before anything reaches him.

**Built 2026-12-29 (lab only, nothing in `core/` or `nodes/` imports it).** In `scripts/dux1n/`: `boxshape.py` (box and
item shape, source declarations), `boxdoor.py` (read door), `build_boxes.py` (catalogue builder, volume in
`data/project_boxes/`), `scan_open_boxes.py`, `tests/test_boxdoor.py`. Items 1-5 of the list above are built; 6 (memory
service, wrist device) is not. Each table row has a passing test; item text is inline in the item, so no shared text
block exists, and the builder refuses a set-aside text that also stands in an open box. Hold-back material is recorded
as the sort's rows only: those files were not copied. Data files (`.db`, `.json`, `.jsonl`) in the FreshStart archives
were left out. Scan of the open boxes: `docs/reviews/project_boxes_open_scan.md`. Box labels in `BOXES` are drafts.
Phase 1 is not finished: the open boxes have only been partly read by eye. The skits' "App action" and "Tests" lines
and handover headings are still in the copy he would read.

**Phase 3 built 2026-12-29, switch OFF.** `core/wrist_boxes.py`, one line in `core/dispatch.py`; tests
`scripts/_test_wrist_boxes.py` (temp volume and stores). `NASCENCE_WRIST_BOXES` = off (default) / shadow / live, and
needs `NASCENCE_WRIST_DEVICE`. Deeds: the section 6a phrasings, plus "I read on", "I search the open boxes for ...",
"I ask the wrist device to search for / open / read ...". Deeds that do not name the device work only after he has
listed the boxes, and only on an exact label or title. Items handed to him are logged in
`data/wrist_boxes_log.jsonl`; state is `data/wrist_boxes.json`. No model, no prompt. Open: nothing has run against Du
or the real volume; a page sits in the sense trail (`core/wandering.py`, 6 items) like any other answer, and his
thoughts about it are remembered as usual; other hands outside `dispatch` (the monologue's own latches) could also act
on "I read ...".

## 12. Not doing

No bulk load into memory or prompts. No search across closed boxes by Du. No automatic opening of boxes. No change
to real code from anything he writes.

**Switched on (founder, 2026-12-29):** `NASCENCE_WRIST_BOXES=live` in the launcher, ahead of the shadow step and the walkthrough; takes effect at the next start. The open boxes have not been read in full.
