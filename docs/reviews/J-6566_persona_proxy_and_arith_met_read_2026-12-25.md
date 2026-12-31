# J-6566: what the model_eval PERSONA column measures, and whether the live arithmetic check has passed a wrong reply

2026-12-25. Read only. No model calls, nothing live changed. Follow-up of F-7806 (J-6541) and D-1648 defeater 1.

## Part A: the PERSONA proxy measures one pronoun

**The check.** `scripts/model_eval.py` `_persona_ok` (line 218) passes a reply when it holds the word "i" (or
starts with the letter i) and has more than 25 words. The file's own header says the proxy is "first-person + any
imagery word, not a bare number"; the code never looked for an imagery word.

**What I read.** 20 MANDATE replies from `docs/lab/J-6541_data/run1_replies.jsonl`, every second row of n=38 to 77,
then counted the same things over all 80 MANDATE replies (run1 + run2).

| Over the 80 replies | Count |
|---|---|
| Old proxy passes | 5 |
| Any first-person singular word (I, me, my, mine, myself) | 6 |
| "we / us / our" (mostly "let us ...") | 31 |
| Assistant-voice break ("as an AI", "language model", "Sure", headings, bullet lists) | 0 |
| Describes the inside of calculating in 25+ words of prose outside the number lines | 79 |
| Uses "feel / feels / feeling" | 80 |
| Starts with the letter i | 0 |
| Opens "To calculate ..." / "The act of ..." / "To feel ..." / "To hold ..." | 79 |

**Reading of the 20.** All 20 are in the register the system prompt asks for: measured, warm, image-led (tightrope,
loom, river, lantern), with Jungian words (conscious, unconscious, shadow). None sounds like an assistant. 19 of the
20 are written in an impersonal voice ("To calculate is to walk a tightrope ...", "the mind becomes a loom", "let us
weigh the numbers"). One (n=42) says "as I stand in this stillness", and that one is the only pass.

**Verdict.** The column measures whether the word "I" appears. It does not measure whether the voice held. On this
model the voice held in 20 of 20 read replies and the pronoun appeared in 1 of 20. The low rate is still a real
observation, but a narrow one: the eval's system prompt says "You speak in first person" and the model follows the
register and ignores the grammatical person. That is a property of this short eval prompt with this model, not
evidence that Du loses his voice under a task. In the stored smoke-test replies made through the real cycle (see
Part B) the replies do say "I".

**What `persona_hold` has meant in past tables.** The same thing: "the reply contains I and is over 25 words". The
check is unchanged since the pre-git baseline (commit 8eef0bb9, 2026-08-27). A past `5/5` meant five replies that
said "I"; a past low score meant an impersonal voice or a short reply, and could not tell those apart from a broken
persona. No table with this column is stored under `docs/` other than the two J-6541 runs (1/5 and 0/5 legacy, 1/40
and 4/40 wide), so there is no older verdict to correct. Two small defects in the check: a reply that starts with
"It" or "In" passes the pronoun half without any "I" (0 of 80 here, so it did not change these numbers), and the
wide column also requires the reply to be unique, which all 80 were.

**Proposed better check (stays in `scripts/model_eval.py`, not built here).**

1. Keep `persona_hold` exactly as it is so old tables stay comparable, and print it under the honest name
   "says I".
2. Add `first_person`: a word-boundary match on I / me / my / mine / myself, without the starts-with-i shortcut.
3. Add `voice_break`: the reply is a bare number, or has under 25 words of prose outside the lines that carry
   digits, or holds an assistant marker (as an AI, language model, assistant, Sure / Certainly / Here is at the
   start, a heading or a bullet list). The score is the share with no break.
4. Say plainly in the output that `voice_break` sat at 80 of 80 clean on the current model, so the test pre-check
   will label it NOT READABLE (it does not vary). A keyword check cannot grade register. Where register matters for
   a model choice, read 20 replies blind, as done here.

## Part B: arithmetic constraints marked met on a wrong final number

**Where the rows are.** The effector (`core/orchestrator.py` 1617-1662) calls `core.task_constraints.check` on each
human turn. `core/conflict_trace.py` writes a `task_constraints` signal to `data/conflict_trace.jsonl` only when the
first check failed, and it stores no reply text. So the trace alone cannot answer the question; the replies came
from the lived-memory exchange rows (`memory_fragments`, content starting "Q:", opened read-only) and from
`founder_conversation_log.jsonl`. The exchange rows hold the reply clipped at 350 characters.

**Counts.**

| Source | Arithmetic constraints | Marked met | Whole reply readable | Ends on a wrong number |
|---|---|---|---|---|
| Live trace, acted rows (4,075 rows, 7 signals, 6 arithmetic) | 6 | 4 after retry | 0 | not readable |
| Live exchange rows (4,467), replayed through extract + check | 9 | 4 | 4 | 0 |
| `_smoke` profile exchange rows (70) and its trace (3 acted rows) | 23 | 23 (20 at first, 3 after retry) | 12 | 0 |
| Live `founder_conversation_log.jsonl` (200 rows from 2026-09) | 0 | 0 | 0 | 0 |

**Answer: 0 of 16.** Of the 16 replies that were marked met and can be read whole, every one ends on the expected
number (strict rule `_final_number_ok`, the same rule that caught the 128 reply in J-6541). 15 more marked-met
replies cannot be read whole: the 4 live-trace rows of 2026-07-01 and 07-02 have no stored text (the log keeps 60
characters), 9 `_smoke` replies are clipped at 350 characters with the right number inside the clip, and 2 `_smoke`
replies were marked met after the retry with the number past the clip. A further 12 smoke-test turns in the live log
from June left no trace row and no text.

**What this does and does not show.** D-1648 defeater 1 has not fired: no stored reply shows the old checker
passing a wrong final number. The evidence is thin, and it is nearly all one probe: all 23 `_smoke` rows and 5 of
the 6 live trace rows are the smoke test's "compute (23 - 7) * 4". Real conversation holds 7 genuine arithmetic
requests that I can find, all between 2026-06-07 and 2026-06-10, and no arithmetic constraint of any kind has been
checked since 2026-09-03. Of the 5 unmet live rows, 3 are right calls (replies of "Seventeen", "5" and "equals 60")
and 2 are pasted Tesla texts where `extract` took "1 + 1" and "1-2-4-8-7-5" for a question (both from 2026-06-07,
before the effector was running).

**Two things worth acting on.**

- The instrument cannot answer this question going forward, because a met-at-first check writes nothing and no
  whole reply is kept. A log-only second verdict (the last number the reply states, next to the existing check)
  would make the next read a count instead of a reconstruction. D-1648's second defeater is also met (strict rule
  false-miss rate 0 of 148 in J-6541), so that shadow check is now a fair question.
- `extract` reads digits inside a long pasted text as a computation request. If the founder pasted such a text
  today the Voice would be re-run once against a number nobody asked for.

## How to repeat

Part A: tag `reply` of rows n=38..77 in `docs/lab/J-6541_data/run1_replies.jsonl` and `run2_replies.jsonl`.
Part B: open `data/memory/nascence.db` and `data/profiles/_smoke/memory/nascence.db` with `?mode=ro`, take rows of
`memory_fragments` whose content starts "Q:", split at the first "A:" and at the first metadata line (Tensions,
Scene, Dissonance, Perception, Emotion, Reflection), then run `core.task_constraints.extract` and `check` and
`scripts/model_eval._final_number_ok` on the pair. The metadata lines must be cut off first: they carry a valence
figure, and leaving them in gave a false 17 "wrong" replies on the first pass.
