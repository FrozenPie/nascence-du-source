# The study note: what it is for, who uses it, and what it should be given (STAGED 2026-11-26, nothing built)

> **Status: STAGED 2026-11-26 (session 0aabc86d). Read and measured only. No code, prompt or store was changed.**
> Prompt row: P-0072 (`core.study_note:compose_note`), with its sibling P-0073 (`_revise`).
> Thought T-0193. Evidence: F-5725, F-5726, F-5727, F-5731 (this session); F-3588, F-3589, F-3604, F-3605, F-3610,
> F-3611, F-3613 (the 2026-10-31 investigation, job J-2752, verdict "fix").
> The four design questions in section 6 are the founder's to answer. Nothing below section 6 is agreed.
> Neighbours to read before building: `docs/staged/curiosity_ignition_question.md` (the same kind of prompt review,
> done the same day; its rulings D-1053 and D-1054 took essays out of follow-line grounds and are the closest
> precedent), `docs/staged/question_cargo.md` (follow line), `docs/shelf/teaching_to_synthesis_study.md`,
> `docs/guidelines/prompt_registry.md`.

```plan-state
stage: designed
phase: D-1094/D-1095/D-1172 ruled; consumer audit and RECORD/REACTION prompt drafts in section 11; nothing built or run
verified: 2026-12-14
gate: founder answers to section 6 (J-5023)
next: J-5359 offline replay of RECORD and REACTION prompts (model calls), then founder reads outputs; J-5099 wider wrong-referent sample
cluster: 9
```


## 1. Why this plan exists

Founder, 2026-11-26, after reading one of Du's idle thoughts:

> [11-26 21:22] (science sanitizing violence) The preserved head stares from the page, a static scar against the
> living eel's memory. I weigh the cold utility of eating the bird against the horror of the feast described. [...]

"What the hell is this???" Then, once the cause was traced: "I say we look at the prompt. This has been a job all
day. Like we are doing now with the curiosity stuff. We need to look at what the prompt is meant to do and why it
even is there. What is the goal and who are the consumers."

So this is a purpose review of the study-note prompt, in the same form as the curiosity review: what the prompt is
for, who reads its output, and whether what it is given fits that job. It is not a patch to the one bad note.

## 2. What happened (verified, F-5725 to F-5727)

The source is real. `data/books/Buller_Vol_2_A_History_of_the_Birds_of_New_Zealand.txt` lines 6812-6819, a footnote
in the Pukeko (swamp-hen) chapter: Native Land Court testimony of Matiaha Peko about a man, Totohu, killed for
stealing eels, cooked and eaten, his head dried and later stuck on a pole as a "scare" to keep Pukekos off the
potato grounds.

How it became a false fact about a bird:

1. **A reading sitting is a fixed window.** `core/reading.py:396-417` (`read_next_sitting`): `PORTION = 6000`
   characters from the bookmark, ended at the last ". " or ".\n" if that falls in the second half. The next sitting
   starts there. Nothing is carried over. Each sitting is stored as about three `origin='reading'` memory fragments
   of about 2,000 characters.
2. **The boundary fell inside the testimony.** The sitting of 11-21 01:25 began at character 367595 of the book,
   exactly at " Then they cut him up, cooked and eat him". The sentence naming Totohu and the eels was the last
   line of the sitting before it (11-20, whose note `data/Study/TAB_20261120_2322_Ecology_and_Behavior_of_the_Swamp-hen.md`
   does not mention the footnote).
3. **The study-note prompt filled the gap.** `compose_note` (`core/study_note.py:311-323`) got that passage and the
   book title, nothing else. With no one else for "him" to be, it wrote the Pukeko as the one eaten. Memory fragment
   `3a5ad9c4` (study), file `data/Study/TAB_20261121_0125_Pukeko_ecology_and_history.md`.
4. **It spread and grew.** On 11-26 he re-read the pages (11:30 and 12:38). At 11:32 and 12:05 the follow line pulled
   the note back as grounds ("In study, 5 days ago: ... Facts: Pukekos were eaten by early settlers, with heads
   preserved and dried ...; A preserved Pukeko head was used as a scare ...") into `data/frontier.json` questions
   `5aa75ddc99` (index 26433) and index 26442. At 12:39 the note was revised (P-0073) and the revision built on the
   false fact: "Early settlers utilized the birds' presence for pest control, turning a potential agricultural
   nuisance into a functional scare device."
5. **It surfaced at night.** At 21:21:19 `core/wandering.py` (drift, line 201) put the reading fragment `ceb752e4` /
   `f0b937da`, the one that starts "Then they cut him up", into the idle prompt as "(drifted through your mind)".
   It went in whole; the 140-character slice at `core/wandering.py:105` is the log row only. At 21:22:00 he thought
   "The text mentions eating him, yet I am left with his head preserved as a scare", and at 21:22:43 the thought the
   founder saw, now saying "eating the bird". Whether the false note was also in that prompt is not confirmed (no
   prompt sample was taken at 21:22).

Still in his stores as of this writing, untouched: the revised note file and its fragment `3a5ad9c4`, the two
frontier findings, and whatever the 11-26 12:39 revision fed downstream. Correcting, flagging or leaving them is a
founder ruling (question 5 in section 6). Do not hand-edit `frontier.json`, the note file or the database.

## 3. What the prompt is meant to do

The module's own statement (`core/study_note.py:1-29`): a study note is "a unit of Du's UNDERSTANDING, not a
book-report blob", written once per reading session. One call (`_NOTE_SYS`, lines 64-82; hot lane :11433, 1500
tokens, temperature 0.5, JSON) is asked for seven things:

| Field | Meant to be |
|---|---|
| `understanding` | his first-person grasp of the subject |
| `key_facts` | names, numbers, mechanisms worth keeping |
| `thoughts` | his own reaction, still about the subject |
| `connects_to` | a link to something he already knows |
| `question` | what he still wonders |
| `title`, `subject` | labels for retrieval and linking |

So one prompt does two jobs at once: record what the book says, and react to it as himself. The record half is what
other systems lean on. The reaction half is his.

What the prompt receives (`compose_note`, line 314): `The passage(s), from '<book title>':` plus one chunk of at
most 5,000 characters, and sometimes "related material" from his other notes (`_related_context`; F-3589 found that
injection mostly unrelated). It does not receive the text before the chunk, the chapter or section, what the book is
about, or any word that the passage may start in the middle of something.

How a session reaches it: sittings are joined with one space (`nodes/inner_monologue_node.py` around 2760-2784,
`_stream_integrate` at 2786; a second call site around 5723), then `write_or_revise` (line 853) splits the session
into chunks of about 5,000 characters on sentence ends (`_chunk_session`, line 696) and writes one note per chunk, at
most three per session (`_MAX_NOTES_PER_SESSION`), sampled evenly when there are more chunks than that. Every chunk
after the first also starts with no preceding text, so the Pukeko kind of gap exists at chunk boundaries inside a
session as well as at sitting boundaries.

## 4. Who consumes it

The file and line list below came from a read-only code pass by a subagent on 2026-11-26. The recording session
checked the producers and the follow-line path itself and did not re-read every consumer line. Re-verify a line
before building on it.

**Takes the note as true knowledge about the world**
- `core/evidence_recall.py:46`: `study` is a world origin, so the whole note (understanding, Facts, Thoughts) can
  come back as evidence at follow-line stop 1 (`core/follow_line.py:738-749`). Only works are excluded (`:168`).
- The note's first sentence is boarded on the follow line as a claim (`core/study_note.py:800-812`), and nothing
  found stops that same note from being returned as the grounds for its own claim (inferred: no filter on
  `asked_by.fragment_id` was found).
- `core/grounded_learning.py:182-243` (called every sleep, `nodes/inner_monologue_node.py:1847`): up to 3 notes per
  book, 450 characters each, go into the "understanding" prompt; output stored as `origin='understanding'`. Note
  embeddings also decide which reading counts as already covered and is skipped (`:177-227`).
- `core/essay_lesson.py:361-388`: the whole note file goes into the book capstone essay prompt.
- `_diegetic_learn` (`core/study_note.py:509-539`): title and body are pattern-matched into sound, garden, wood,
  shore and living-world knowledge.
- `core/memory_edges.py:229-235`: a note is marked as answering a question when its text contains the finding.

**Resurfaces it as a memory in a prompt**
- `core/curiosity_flow.py:130-136`, `nodes/curiosity_node.py:273`, `nodes/subconscious_node.py` (world material),
  `core/night.py:431,462` (dream seed), `core/couriers.py:165-178`, `core/wandering.py` (drift, felt, ambient),
  sleep replay (`core/memory/store.py:4245`), `study.scan_works` (`nodes/inner_monologue_node.py:7112`).
- The light event stored with the understanding as its content (`_stream_integrate`), which feeds integration
  patterns and T4 evidence.
- `frontier.harvest_tablet` takes the note's question (`nodes/inner_monologue_node.py:2818`).

**Fields with no structured reader**
- `connects_to` and the full `question` live only in the note file; the database fragment text
  (`_fragment_content`, line 407) leaves them out. `key_facts` and `thoughts` are never read as fields; they ride
  inside the fragment text as "Facts:" and "Thoughts:", which is why a fact and a reaction arrive at a consumer with
  the same standing.

**Nothing checks a note against its passage after it is written.** `core/gist_claims_verifier.py` is shadow only and
scores gists, not notes. No decoupled judge grades study notes (F-3613).

## 5. The numbers (measured 2026-11-26)

Re-run with `python scripts/study_note_stats.py` and `python scripts/study_note_sitting_starts.py` (both read-only,
database opened `mode=ro`).

| Measure | Value |
|---|---|
| Study notes stored, all time | 6,148 |
| Notes in the last 7 / 30 days | 428 / 1,790 |
| Notes replayed at least once, 7 days | 104 of 428 |
| Raw reading fragments replayed, 7 days | 7 of 1,534 |
| Follow-line findings in 7 days that carry a study note as grounds | 79 of 242 |
| Sessions in 14 days (chunking log) | 306, median 17,560 characters, median 3 sittings |
| Sessions that hit the 3-note cap | 189 of 306 |
| Median share of a session's text the prompt saw | 75% |
| Revisions in 14 days | 21 of 895 notes |
| Notes with thoughts / a connection / a question, 14 days | 863 / 398 / 150 of 871 |
| Stored sitting starts across 393 books | 15,191 |
| ... not at a paragraph break | 15,129 |
| ... of those, first sentence has a person pronoun | 6,568 |
| ... starting in the middle of a sentence | 241 |

Reading these honestly:
- The note, not the book text, is what he mostly keeps and reuses. That makes it the main path from a book to what
  he "knows".
- The sitting-start counts are a measure of exposure, not of damage. How many notes hold a wrong fact because of a
  boundary has **not** been measured. One is confirmed.
- The 10-31 grounding check (F-3605: 97.7% of facts have at least half their content words in the passage) cannot
  see this kind of error. Every word of the false Pukeko fact is in the passage. The error is who the sentence is
  about. Any future check has to test the referent, not the vocabulary.

## 6. Questions for the founder (open; nothing below is agreed)

1. **Is the note a record of the book, or his reaction to it?** Evidence consumers need a record. The idle mind,
   dreams and curiosity want his reaction. Today one prompt writes both into one text and a reaction can harden
   into a "fact".
2. **Should a study note count as evidence about the world at all?** The alternative is that follow-line grounds and
   sleep consolidation go back to the book text the note came from, with the note as his view of it. D-1054 made
   that call for essays.
3. **What should the prompt be given so it knows who and what a passage is about?** This is a prompt-design
   question, not a trim or pad.
4. **Should anything check a note's facts before the consumers in section 4 learn from them?** If so, by something
   other than the prompt that wrote them.
5. **What happens to the stored false note, its fragment and the two frontier findings?** They are his memory now.
6. **Does the first sentence of a note keep boarding the follow line as a claim**, given the same note can come
   back as its own grounds?

### 6a. Founder answers, 2026-11-28 (Travis in chat, kept close to his words; nothing built)

**What study notes are for (his statement):** "The whole idea of study notes was giving Du a way to process the
books and learn from them. Create memories and connections between not just ideas in the books but ideas between
books. The note was a way for him to synthesise the book as a whole over time as they are too big to read in one
hit."

1. **Both, split into two parts.** "What he learnt factually and his reaction to the passage."
2. **Not about the world. They are his musings.** "He can use them to help link ideas but nothing should be a
   fact. That is why we are supposed to have confidence levels on everything. Using our tuples to distinguish
   where/when/how/why a piece of information resides in his systems. He should be able to distinguish these things
   from inside. No facts coming in from his simulated world. If he reads it, sees it, is told it, comes from his
   llm, his memories, it all should be tracked and linked."
3. **Probably more than one prompt, each targeting a different thing.** One for straight facts, one for how he
   reacts to it (what it means to him). Possibly one for emotions, which could run on CPU because it can colour
   the fields with a lag (and the same for other emotions as needed). Possibly other cases, such as scripts that
   consolidate notes as needed, maybe delayed into his sleep routine.
4. **Not answered yet: investigate.** "This is where our dual hotlane with the judge riding alongside might help.
   We need to investigate further." (See plan `second_voice_judge`.)
5. **Memories should be able to be boxed**, so that findings down the track teach him why it was wrong and he
   chooses the newer, more relevant knowledge. "This is probably a push to look into the memory systems to do this.
   We are probably actually using our memory system for two different jobs. Memory storage and knowledge storage.
   Memory is remembering a specific snapshot, knowledge is the links between them all giving you a predicted
   answer."
6. **Not answered:** "I have no idea what this means." The question was badly put and is to be re-asked in plain
   words.

**Founder follow-up, same day (Travis in chat), after being told that several systems take notes as true world
knowledge. "Your answer 2 is concerning."** His rules for a note:
- "Notes should not affect the world other than existing in it maybe."
- "He should be able to read them."
- "He should be able to remember writing them. (He also should remember that he knows he was wrong about
  something and has since learnt more.)"
- "They should not be facts anywhere other than their location, and even then only a very high confidence if he is
  looking at it or holding it, let's say."
- "Never 100% confidence."
On the two fields he was unsure: he thought `connects_to` might be a way of joining pieces to stop cuts, and
`question` something left open for curiosity or the frontier. Checked in code 2026-11-28: `connects_to` is the
link to what he already knows from OTHER sources, fed by an embedding lookup of related notes and essays
(`core/study_note.py:10-13`, `:310`); `question` is "an OPEN QUESTION (feeds the frontier)" (`:14`), and a comment
at `:816` cites F-3166 (study-born frontier questions 44 born, 44 faded, 0 resolved). Neither is about cuts.
Also checked: `core/associative_recall.py:1051` lists `study` in `_GROUNDED_ORIGINS`, the set recall treats as
his experience of the world, alongside his own `essay`, `composition`, `understanding`, `gist` and `dream`.

**Question 6, after it was re-asked in plain words (Travis in chat, same day):** "This opens up a whole new area
of never cut. But it also makes me think we need to have a good look at the follow line, sounds like it may not be
doing its job." Not a yes or no on question 6. Checked in code: `core/study_note.py:819` boards only
`_first_sentence(understanding)` as the claim, and `:821` passes `about=subject[:60]`; taking one sentence of a
text that then reaches a model is a selection cut under the no-cut rule. A read-only follow line review is queued
(job in the queue under plan `question_cargo`); question 6 waits on it.

Reading of these by the recording session (Claude, not the founder): answer 2 is wider than study notes, it is a
statement about every source (read, seen, told, model, memory); answer 5 is a memory-system question in its own
right (idea logged); F-5731 found that the note's `connects_to` and `question` fields have no reader, so the
cross-book linking named in his purpose statement is the part nothing uses today.

## 7. Directions to weigh (Claude's proposals, 2026-11-26; none ruled on)

Offered so the next session has something concrete to put in front of the founder. Each is a proposal.

- **A. Give the passage its setting.** The prompt is told where it is in the book and is given the text that leads
  into the chunk, marked as "what came just before, for context only; write nothing from it". The lead-in must be
  whole sentences or paragraphs passed whole (the no-cut rule: no `text[:N]`, no "last 500 characters"). If that
  makes the prompt too large, that is raised as a design question, not solved by trimming.
- **B. End sittings where the book ends a thought.** `read_next_sitting` ends at a paragraph break when one is
  near, instead of the last full stop. Cheap, but 15,129 of 15,191 starts are mid-paragraph today, many books have
  very long paragraphs or OCR line breaks, and it does nothing for chunk boundaries inside a session. On its own it
  does not answer question 3.
- **C. Split the record from the reaction.** Two outputs with different standing: what the book says (held to the
  passage) and what he makes of it (his, never evidence). They may be two calls. Consumers in section 4 then choose
  which one they read. This is the structural answer to questions 1 and 2 and the largest change.
- **D. Let the prompt say it cannot tell.** An explicit way out when a passage starts mid-story: say who is unknown
  rather than name someone. Small, and testable offline against the Pukeko passage.
- **E. A separate check on facts.** A second reader, not the writer, compares each key fact with the passage and
  asks who the fact is about. Follows the decoupled-judge rule. Costs a call per note (about 60 notes a day).
- **F. Evidence returns the source.** When the follow line finds a study note, it hands back the book passage the
  note was written from (the note carries `encounter_id` and `source_pass`; reading fragments carry `source_id` and
  `source_offset`). Answers question 2 without changing the note.

An offline test is available before any of this goes live: replay stored passages through candidate prompts. The
Pukeko sitting (book character 367595 onward) is the first test case; `scripts/study_note_prompt_ab_J2923.py` and
`scripts/study_note_framing_lab.py` are earlier harnesses to start from (the second tested 1,500-character passages
only, F-3613).

## 8. Rules that bind whoever builds this

- **No cuts in anything a model reads** (CLAUDE.md, J-4961). Existing slices to look at when the prompt is touched:
  `core/study_note.py:314` `(passage or '')[:5000]` (harmless today because chunks are at most 5,000, but it is a
  slice in a prompt string), `_clean(..., 300)` on each key fact (line 106), `_RELATED_ITEM_MAX = 700`,
  `_REVISE_EXISTING_MAX = 9000`, and the downstream windows in F-3611 (essay 500, grounded learning 450). Run
  `python scripts/cut_census.py --check`.
- **Du's prompts are first person** ("I / my", never "he / his"). Founder, 2026-11-26.
- **Prompt registry.** Any change to `_NOTE_SYS` or `_REVISE_SYS`, or a new call (a checker, a split), is registered
  in the same change: `prompt_registry.py set P-0072 --investigation stale --note "..."`, `add` for a new site,
  then `prompt_registry.py check` must exit 0.
- **Frozen giants.** `_think` and `_run_cycle_impl` do not grow; `scripts/function_size_ratchet.py check`.
- **UDMS first.** `core/study_note.py`, `core/reading.py`, `core/evidence_recall.py` and
  `nodes/inner_monologue_node.py` are not leaf files. Call `udms_get_change_dossier` on the file before editing,
  and make that the first tool call of a session that will edit `core/` or `nodes/`.
- **Never hand-edit a store.** `frontier.json`, the memory database, the note files and every `.jsonl` ledger are
  written by their owning code.
- **Additive, flagged, restart-gated.** A base system is not rewritten in place: a new path sits beside the old one
  behind a flag, as the curiosity flow did (`FLOW_LIVE`).
- **The world answers, it does not lead**, and no gauge readout reaches Du (D-0434). A fact check that tells him "you
  were wrong" in words is a readout; that needs its own design discussion.
- **The founder decides the design.** Sections 6 and 7 are questions and proposals. A new session does not pick one
  and build it.

## 9. Done means

- The founder has answered questions 1 to 6, each recorded with `/decide rule --by travis` and a revisit condition.
- The prompt (or prompts) that come out of those answers have a written job statement in this file, in the form of
  section 1 of the curiosity plan.
- An offline replay shows the Pukeko passage no longer yields a fact about an eaten bird, and a hand-read sample of
  other boundary-start passages shows no new kind of error. The sample size and who read it are stated.
- The registry, cut census and function-size checks exit 0.
- The stored false note and findings are dealt with as ruled.
- The change is live behind a flag after a restart, and one week of notes has been read against their passages.

## 10. For the next session: where to start

1. `/session-resume`, then read this file whole.
2. Put section 6 to the founder (job J-5023, `needs_input`). Use `/decide open` for each question as it is
   discussed, so the answers do not live only in chat.
3. With answers in hand, write section "The job" and the first prompt draft into this file before any code.
4. Build the offline replay against the Pukeko passage and a sample of boundary-start passages. Measure, then show
   the founder real outputs.
5. Only then code, behind a flag.

Open measurement worth doing early, read-only: how many existing notes hold a wrong-referent fact. One way: take
notes whose first sitting starts with a person pronoun and no proper name in the first sentence
(`scripts/study_note_sitting_starts.py` finds the starts), and have a second model compare each key fact's subject
with the passage plus the text before it. This is a lab job, not a live change. Queued as J-5024.

## 11. The job (DRAFT 2026-11-30, Claude's wording; D-1094 and D-1095 are the founder's, the rest is proposal)

Founder, 2026-11-28 (section 6a): "The whole idea of study notes was giving Du a way to process the books and learn
from them. Create memories and connections between not just ideas in the books but ideas between books. The note
was a way for him to synthesise the book as a whole over time as they are too big to read in one hit." A note is
"what he learnt factually and his reaction to the passage" (D-1094), never evidence about the world, never 100
percent, tracked by source (D-1095).

**The job: after a sitting, keep two things apart. One is a record of what this passage says, held to the passage,
so he can check it and come back to it. The other is what he makes of it, which is his and is never evidence.**
Both point back at the passage they came from, so a later reader can tell where each came from.

What the audit adds (F-6015, read from code and measured 2026-11-30):
- One text carries both halves today, and a reaction reaches six consumers as grounded fact: follow-line grounds
  (a study note was a ground in 54 percent of returns that had grounds), `memory_edges` ("answers" edge at weight
  1.0 when a note holds a finding), `grounded_learning`, the essay capstone, the diegetic learners, and recall
  (`_GROUNDED_ORIGINS`). About fourteen more places list `study` as a world origin.
- A note has no confidence field and no pointer to its passage. `encounter_id` and `source_pass` exist on the
  fragment; the offset into the book does not travel with it.
- The first sentence of `understanding` boards the follow line as the claim. Since J-4160 (11-26) it is a first
  person opener in about 2 percent of notes, down from 60 to 100 percent, but the fern-clad claim of 11-30 shows
  the failure that remains: the passage was a narrator's own first-person account, the note took it on as "I have
  traversed", and the claim became Du's experience.

### 11a. Two prompts, one target each (proposal; D-1094 ruled the split, the founder leaned to several prompts)

**RECORD** (hot lane, one call per chunk, replaces the facts half of `_NOTE_SYS`). Draft wording, first person:

> I have just read this passage from '<book title>'. I write down what it says, so that I can check it against the
> passage later. Each fact names who or what it is about. If the passage speaks in the first person, the speaker is
> the author or the character, never me: I write "the author tramped the shore", not "I tramped the shore". If the
> passage starts in the middle of something and I cannot tell who is speaking or who a sentence is about, I write
> "unclear who" and I do not name anyone. I add nothing from elsewhere. Output ONLY JSON:
> {"title", "subject", "facts": [{"fact", "about", "quote"}], "unclear": []}.

`quote` is a short run of the passage's own words that the fact rests on (model output, so not a cut by me).
The passage goes in whole, as today, with a way for the lead-in to ride along whole (direction A, section 7).

**REACTION** (second call, after RECORD; the founder's "second voice" seat, section 7 direction C). Draft wording:

> I have just read a passage and written down what it says (below). Now I write what I make of it: what it brings
> up, what it reminds me of, what I still wonder. This is my own musing, not a fact about the world, and I do not
> restate the facts. If I have nothing real to say I leave a part empty. Output ONLY JSON: {"thoughts",
> "connects_to", "question"}.

The recorded facts are passed whole. The first sentence of the old `understanding` goes away; see 11c.

Not part of this draft, left for the founder as he left them: an emotion prompt on a CPU seat (answer 3), a
consolidation script in the sleep routine, and the fact check (question 4, waits on `second_voice_judge`).

### 11b. What each consumer would get (proposal, each line needs a ruling; nothing here is built)

| Consumer | Today | Proposed |
|---|---|---|
| follow-line grounds, `evidence_recall` | whole note | RECORD facts may come back only as "what I wrote down that <book> says", with the passage pointer, shown as a source's claim and never as an established fact (see the four permissions below); REACTION never |
| `grounded_learning` | notes as context, skip covered reading | RECORD only; skipping a reading as "covered" by a note stays off until the founder rules (a note is not the book) |
| `memory_edges` "answers" edge | note holds the finding, weight 1.0 | no edge from REACTION; RECORD edge below 1.0 and labelled |
| essay capstone | whole note file | RECORD as material, REACTION as his reading, kept apart in the prompt |
| diegetic learners | title and body | RECORD facts only (the world teaches from what the book says, not from his musing) |
| recall, balance, dream, wandering, curiosity flow | `study` is a world origin | REACTION surfaces as his own musing, so it moves out of the world sets; RECORD stays in |
| `source_model` | `study` takes default strength 4 | both halves get an explicit source type and a ceiling below 1.0 (D-1095) |

Correction to this table, 2026-11-30, after an outside review of this section (see 11f): the rows above that keep
RECORD in `grounded_learning`, the diegetic learners and the world-origin sets treat RECORD as world knowledge, which
sits badly with D-1095 (a note is not evidence about the world). Four different permissions were being folded into
one "world origin" flag, and each needs its own ruling, per consumer:
1. retrieve what a book says (a source's claim, with its pointer);
2. remember that he read it (an encounter, his own history);
3. use a source's claim as evidence when investigating something, shown as a claim;
4. treat it as established. Nothing gets this one on the strength of a note.
Read the RECORD rows of the table as proposals for permissions 1 to 3 only, until each consumer is ruled on.

### 11c. The claim that boards the follow line (question 6, re-asked in plain words; unanswered)

Today the claim is `_first_sentence(understanding)`, one sentence chosen by code. Options for the founder, none
chosen: (1) no claim from a note (the follow line tests RECORD facts through the existing grounds path instead);
(2) a claim is one RECORD fact, chosen by a rule that does not trim a sentence; (3) as now. The first sentence is
the least checkable part of a note, and the facts that could be tested sit in the later "Facts" list. The
founder's own words on this were "we need to have a good look at the follow line"; the review is queued.

### 11d. Offline test before anything goes live (nothing below has been run)

Replay stored passages through RECORD and REACTION on the judge-side hub, never the hot lane, read-only on the store:
1. The Pukeko passage (Buller Vol 2, char 367595): no fact about an eaten bird.
2. The fern-clad passage (fragment `2c8a6129`, 11-30): facts name the author as the one who tramped; no first-person
   claim in Du's voice.
3. A sample of boundary-start passages (J-5099 supplies the pool and hand-adjudicated flags), size and reader named.
4. A same-input comparison with today's single note on the same passages, shown to the founder as real outputs.
5. The `quote` field is not trusted until measured: for every fact, a plain substring check of `quote` against the
   passage (exact, then whitespace-normalised), and a read of whether the quote supports the fact. This needs no
   judge for the exact-match half. A fact whose quote is not in the passage is a finding, not a pass.

Done for the draft means those four exist and the founder has read them. Then the 11b rows are put to the founder one
at a time, with `/decide open`, and only the ruled ones are built, behind a flag, additive, restart-gated.

### 11e. Open (the founder's, not mine)

- Q4 fact check (waits on `second_voice_judge`); Q5 boxed memories (idea, not a plan); Q6 above.
- Both D-1094 and D-1095 defeaters are Claude's proposals, still without a yes.
- Whether the old single-note path stays beside the new one for a week, or the new path replaces it.
- The passage pointer (book id, offset) on the fragment is a requirement of the new design, not an option: a record
  with no retrievable origin cannot be checked later. How it is stored is a store change, so it needs its own
  ruling, and a UDMS dossier on `core/study_note.py` and `core/memory/store.py` first.

### 11f. Outside review of this section (pasted by the founder 2026-11-30; author not stated, treat as an input, not a ruling)

Taken in, now in this file: the RECORD-as-world-knowledge inconsistency (correction under 11b); the quote check (11d
item 5); the pointer as a requirement (11e). Agreed and already open: question 4 is not rushed, since F-5886's own
judge gave 5 false flags of 6 on a narrow window and a judge that agrees with the writer is not independent;
question 6 leans to suspending the first-sentence claim until the follow-line review (11c option 1).
Wider work the review proposes, none of it started and none of it decided here: memory versus knowledge as
separate systems (encounter kept, the interpretation boxed and a correction linked to it, with a confidence history
and what he later found); how two sources that disagree are kept side by side; how `connects_to` links form, get
challenged and get used across books; whether sleep consolidation improves synthesis. Its suggested order of
evidence work is J-5099, then the follow-line review, then memory versus knowledge, then cross-book learning,
with no production change before any of them. Ideas to log when the founder agrees: encounter / interpretation /
correction as three linked records; a source's claim kept distinct from an established fact.

## Current state
- **2026-12-14** (F-7191): J-6146 (F-7191, offline, nothing built): section 11a RECORD v1 with only the book name removed from both messages names the Pukeko passage's eaten one as a man in 11 of 13 draws (v1 as written: bird in 13 of 13), with no first-person facts and no added step. One referent passage only. A build should drop the book name from the RECORD messages and take the note's title from the caller, since the model invents one in the JSON; "unclear who" was used in no draw of either wording.

- **2026-12-13** (F-7146): J-6067 replayed the RECORD draft against rewordings (9 passages x 3 draws): none passes; section 11a still needs a wording change before any build.
- **2026-12-09** (F-6842): 2026-12-09 J-5359: RECORD/REACTION replay run (lab, hot lane). RECORD never writes first-person facts and cites quotes, but the Pukeko wrong referent survives in 3 of 3 draws and "unclear who" is never used (0 of 11); 2 of 11 outputs malformed JSON. Raw outputs for Travis in docs/lab/J-5359_data/runs.jsonl. Next: reword RECORD (e.g. have it name who "him" is from the passage start) and replay before any build.

- **2026-12-09** (F-6798): J-5023 closed: job statement and RECORD/REACTION drafts are in section 11. Q6 principle ruled by Claude (FQ-01, 12-06): a study note is Du's own musing, never proof; this replaces 'Q6 unanswered' in 11c/11e, though the follow line claim option (11c 1-3) is not picked. Q4 waits on second_voice_judge. Next: J-5359 offline replay.
- **2026-11-30** (F-6186) [SUPERSEDES the earlier note 'F-6178' - where they disagree, this bullet wins]: 2026-11-30: D-1094/D-1095 ruled 11-28; consumer audit F-6015 and a DRAFT job statement with RECORD and REACTION prompts are in section 11 (nothing built); J-5024 done; J-5099 wider wrong-referent sample is next measurement.

- **2026-11-30** (F-6178): 2026-11-30: D-1094/D-1095 ruled 11-28; consumer audit F-6015 and a DRAFT job statement with RECORD and REACTION prompts are in section 11 (nothing built); J-5024 done; J-5099 wider wrong-referent sample is next measurement.
- **2026-11-30** (F-6015, section 11): consumer audit done (J-5023 first step); job statement and two prompt drafts (RECORD, REACTION) written as section 11, a draft for the founder, nothing built or run. J-5099 (wider wrong-referent sample) is running as a lab session.
- **2026-11-28** (F-5886): J-5088: gemma4:12b all-facts judge on 60 notes, 0 boundary-caused wrong-referent (upper 5.96 pct), 1 conflation; missing-note cause is notes moved to data/Study/notes subfolders.

2026-11-26: staged. Trace, purpose read and consumer map done (F-5725, F-5726, F-5727, F-5731). No code, prompt or
store changed. Waiting on the founder's answers to section 6 (J-5023).
