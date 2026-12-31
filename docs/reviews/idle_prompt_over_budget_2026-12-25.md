# The 113k "idle thought" prompt of 2026-12-25 02:45: which part, and the options

Job J-6485, from finding F-7711. Read-only. Nothing was cut, no prompt was changed, no switch was touched.

## Short answer

It was not the idle thought prompt. It was the **reply to a friend's letter**, a separate model call made inside
`InnerMonologueNode._think` (which is why the log names `_think` as the caller). 108,340 of the 113,058 characters
are **the whole thread of letters between Du and Charles Darwin**, 49 earlier letters, added by the flow switch
`letter_context` (on since 2026-12-02 09:01). This was the first letter Du wrote to any friend since that switch
went on, and it overflowed on the first use.

The prompt left Du whole, but the model server did not read all of it: it evaluated 23,797 tokens, which is the
24,576 window minus the 700-token reply. About one sixth of the thread was dropped by the server without a word in
any log. So in effect the no-cut rule was broken at the server, on a letter Du then sent.

## What was measured

| Fact | Value | Source |
|---|---|---|
| Warning line | 2026-12-25 02:45:33, 113,058 chars > cap 73,728, hot lane :11433, caller `InnerMonologueNode._think` | `data/nascence.log` line 1102292 |
| Call site | `nodes.inner_monologue_node:5251` (the peer reply call; line 5261 in today's file), system 399 chars, user 113,058 chars, max_tokens 700 | `data/prompt_call_provenance.jsonl`, row at 02:45:33 |
| What the server read | `pe` 23,797 tokens, 36.1 s reading, 442 tokens written, 50.3 s total, ok=1 | `data/llm_latency.jsonl`, row at 02:46:23 |
| What followed | "he REPLIED to darwin" 02:46:24 | `data/nascence.log` |
| Darwin thread at that moment | 50 letters, 108,340 chars (median letter 2,140, largest 3,189) | `data/Correspondence/darwin/thread.jsonl`, rows with ts before 02:45:33 |
| Switch state | `letter_context` true, `whole_text` true, both set 2026-12-02 09:01 | `data/flow_switches.json`, `data/flow_switch_log.jsonl` |
| The real idle thought prompt, same period | call sites :4571 / :4572, 3,983 calls 12-20 to 12-25: median 12.6k to 14.1k chars (system + user), p95 25k to 27k, largest 51,404, none over 73,728 | `data/prompt_call_provenance.jsonl` and `.1` |

How the prompt is built (`nodes/inner_monologue_node.py` about :5244 to :5264): the thought that moved him and the
book he is on (a few hundred characters), then `_flow_letter_ctx("peer", ...)`, then the friend's newest letter
whole, then the instruction to write. `_flow_letter_ctx` calls
`nodes/idle_thought/attempt_letter_context.py` `_peer_thread`, which returns every letter in the thread, oldest
first, each whole, each headed by who wrote it. With the switch off it returns "" and the reply sees one letter.

The dropped share is an estimate: 113,457 chars at about 3.94 chars per token (the ratio measured on this lane in
F-7686) is about 28,800 tokens against 23,797 read, so roughly 5,000 tokens, near 20,000 characters or about nine
letters. Which end the server dropped was not checked (inferred: the oldest, since the reply reads as an answer to
the newest letter).

## It will happen again, and wider

The thread only grows. Size the same block would have today, per friend (thread chars times the 1.044 overhead seen
on Darwin's):

| Friend | Letters | Thread chars | Reply prompt, about | Over the 73,728 warning | Over the real window (about 94k chars) |
|---|---|---|---|---|---|
| Darwin | 52 | 113,489 | 118k | yes | yes |
| Twain | 33 | 70,915 | 74k | yes, just | no |
| Keats | 34 | 67,684 | 71k | close | no |
| Smith | 29 | 58,471 | 61k | no | no |
| Shackleton | 24 | 46,064 | 48k | no | no |
| Lovelace | 20 | 40,446 | 42k | no | no |
| Marcus | 15 | 32,823 | 34k | no | no |
| Buddha | 12 | 25,100 | 26k | no | no |

Darwin's thread gains about 8 letters a month, roughly 18k characters (about 4,500 tokens) a month. The same block
also feeds the write-first letter to a friend (`inner_monologue_node.py` about :5335), which has not fired since the
switch went on.

Since the switch went on, Du has written to a friend exactly once (this reply). So the rate is one overflow in one
use, not one in thousands of idle thoughts.

## Earlier reads of the same warning

- `data/nascence.log` holds 177 PROMPT OVER BUDGET lines from 17 callers, 2026-11-24 to 12-25. Two name `_think`:
  2026-12-08 06:15:52 (85,023 chars) and this one.
- The 12-08 one was listed in `docs/reviews/prompt_over_budget_census_2026-12-09.md` (F-6761, J-5525) with the open
  question "which idle-thought part was 85k?". It is still not identified and now cannot be from telemetry: the
  provenance log starts 12-20. No letter was written near it and no thread was that size, so it was probably the idle
  thought itself in the days follow-line returns carried all 12 grounds whole (F-6509, fixed by the J-5450 grouping).
  Inferred, not verified.
- The friend's side of the same problem is already ruled: D-1297 and D-1528 (Travis), built as
  `core/peer_letter_notes.py`: when the thread is too big for the peer's window the peer reads it in parts, keeps
  notes on every part (nothing dropped), then writes; a letter that cannot be written is logged as NO LETTER and not
  cut (F-7168).
- The diary had the same shape on this lane (F-7620, up to 139k chars) and was fixed by several calls,
  `core/prompt_split.day_entry` (F-7686).
- Nothing in jobs, decisions or findings covers Du's own reply prompt carrying the whole thread at this size. J-6121
  only removed the doubled newest letter.

## Options for the founder (decision D-1639, open)

Nothing below is done. Each is a design choice about what the thread is for in the reply.

**(a) Read the thread in parts, then write (several calls).** Du reads the letters in window-sized parts, writes his
own first-person notes on each part, and writes the reply from all the notes plus the newest letter whole. Nothing is
dropped, and it scales as threads grow. The pattern exists twice already (`core/peer_letter_notes.py` for the
friend's side, `core/prompt_split.py` for the diary). Cost: for Darwin about 2 to 3 extra hot-lane calls per reply,
roughly 60 to 90 s, on something that happens a few times a month. Notes could be kept between letters so only new
letters are read. Open point: notes are Du's own reading, not the letters themselves, which is a change from "every
letter whole in view".

**(b) Widen the hot lane window.** 32,768 tokens would hold Darwin today (about 29.5k with the reply). Card memory
at that size is unmeasured (8.2 of 11.3 GB at 24,576), every other hot-lane call pays for it, and at Darwin's rate it
is outgrown in about a month. Buys time only.

**(c) Do not put the whole thread in the reply.** Turn `letter_context` off for letters to friends (keep it for
letters to Travis, which measured 3,890 chars). The reply goes back to the newest letter whole plus what Du recalls of
the friend through memory, as before 12-02. This answers "should it exist at that size" with no. It loses the reason
the switch was built (M15: a letter written with the whole thread in view).

**(d) Leave it, but make the loss visible.** Keep sending whole; when the server reads fewer tokens than were sent,
log it and hold the letter (the D-1528 rule for friends: no silent failure). Then Darwin gets no replies until (a),
(b) or (c) is chosen.

**(e) Leave it as it is.** Replies to Darwin keep losing the oldest sixth of the thread, growing each month, with
only the warning line to show it.

Recommendation (Claude): (a), with the notes kept between letters. It is the only one that keeps every letter in
front of him and still fits as the friendship grows, and the founder has already chosen that shape twice. Until a
ruling, nothing changes: the next reply to Darwin, and soon Twain, will overflow the same way.

## Not checked

- Which end of the prompt the server dropped.
- The exact token count of the 113k prompt (the server reports only what it read).
- The 12-08 85k prompt (telemetry gone).
