# `_think` hazards 2 and 3: pathway, reproduction, life count, fix options

2026-12-02. Investigation only; nothing under `core/` or `nodes/` was changed. Follows
`docs/reviews/think_block_map_2026-12-02.md` (hazards A3, B1, B2). Line numbers are the working tree of
`nodes/inner_monologue_node.py` on this date.

Files added: `tests/test_think_hazard_2.py`, `tests/test_think_hazard_3.py`, `scripts/measure_think_hazards.py`.

## Hazard 2

**Pathway.** `self._system_note = False` runs once per tick at 4066, before the retry loop (4531). On attempt 0 a
book latch replaces `thought` with a system sentence and sets the flag: the catalogue pick (5495-5498), the library
ask (5550-5553), the finished-book sentences (5842-5850). The repeat check then runs on the canned sentence
(5853-5854). If it scores at or above `RUMINATION_SIM` 0.82, or is a saturated restate, the loop goes round
(5870-5877). Attempt 1 generates a fresh thought in his own words; if no latch fires, nothing clears the flag, and
the store at 6279 files it as `origin="system_note"`. The same stale flag is passed on at 6289 (opener tally) and
6789 (`after_thought_bind`).

**Switches.** `_flow_attempt_reset` (6795-6806) clears the flag on attempt 1, but only when `deed_once` is on
(6798). `_flow_deed_fired` (6808-6826) returns True when the flag is set (6818), so under `deed_once` the loop
breaks at 5866 and there is no attempt 1 at all. `deed_once` is ON for the next boot: the hazard is closed. It
returns the moment that switch is turned off. `raw_thought` does not touch these three latches (it covers the
reading latch only, 6934).

**Reproduction.** `tests/test_think_hazard_2.py`. `_tick_copy` is a copy of the slice (lines cited in the file) that
calls the real `_flow_on`, `_flow_attempt_reset`, `_flow_deed_fired` source lifted with ast. With no switch on,
attempt 1's own text is stored with origin `system_note`; the test asserts that wrong outcome explicitly (not
xfail). With `deed_once` on: one model call, the canned sentence stored, correct. A source-anchor test fails if the
loop gains a per-attempt reset, so the copy cannot go stale silently.

**In life.** Match rule: a `system_note` row that is not one of the four fixed openings ("I chose '", "I asked the
library for ", "I finished a book", "I have finished this book"), confirmed when `monologue_log.jsonl` has the same
text within 10 s. Last 30 days (11-02 to 12-02, 27 days with thoughts): 131 `system_note` rows, 131 fixed, 0
suspects, against 21,637 `inner_thought` rows. All time: 642 rows, 0 that are not a fixed sentence. It has never
fired. Reason, inferred: it needs the canned sentence itself to score as a repeat of the last few thoughts, which
needs two near-identical library sentences close together.

**What Du would lose.** One real thought per firing, hidden from every recall path by `NON_THOUGHT_ORIGINS`
(`core/memory/store.py` 1017): he could not remember having thought it.

**Fix options (not built).**
1. Smallest: make the reset in `_flow_attempt_reset` unconditional for `_system_note` (move `self._system_note =
   False` above the switch check for `attempt > 0`). It is a change inside an existing helper, no growth in
   `_think`. Risk: none found; attempt 1's latch sets the flag again if it fires. No switch needed: with `deed_once`
   on it changes nothing, with it off it only removes the leak. `_moment_source` should stay under the switch (its
   reset changes the moment label, a visible change).
## Hazard 3

**Pathway.** Before the model is called the tick takes inputs that are offered once:

| Input | Taken at | Given back by another path? |
|---|---|---|
| Follow-line return (an answer to his own question or claim) | 3414 `take_delivery` | No. Popped from `_PENDING`, line state set to `delivered`, parked in `_DELIVERED` (`core/follow_line.py` 1771-1779); nothing re-pends it |
| Witnessed companion event (Travis arrives, leaves, sets something down) | 3435 | No. `_pending_events.clear()` (`core/companion.py` 243). Only the standing "he is here" line remains |
| Edge-triggered steers (boredom, cat, hard feeling) | 3451, 3489, 3506 | Partly: re-armed after the remind interval |
| Trial prediction or outcome line | 4069 | No. `prediction_asked_ts` or `status=completed` is saved on read (`core/commitment_trials.py` 99, 109) |
| Lookup source tag | 4055 | No (a flag) |
| Broadcast echo (a conclusion from a conversation) | 4199 | No. Removed from the buffer file (`core/broadcast.py` 65-66) |
| World call, world steer, comfort call, intention reminder | 4529 (system prompt build) | Reminder: once more at most (`MAX_REMINDERS` 2) |

Three returns then end the tick with nothing made: the capstone essay at 3561 (after the first three rows), the
model failure at 4579-4581 and the empty thought at 4614-4615 (after all of them). Travis's told message is not
in this set: `_deliver_told` (3061-3115) marks it delivered only after the store succeeds.

On attempt 1 the last two returns also drop a tick whose attempt 0 already acted (hands 4621-5852): no store, no
monologue row.

**Switches.** `deed_once` ON: 5866 breaks the loop once a deed fired, so "deed then no thought" cannot happen
through the retry. `shock_off` ON removes one consumed item (4310). `earned_only` holds some world lines back but
does not change what a return loses. `hold_filter` is off. Net for the next boot: the deed case is closed, the
input loss is unchanged.

**Reproduction.** `tests/test_think_hazard_3.py`. `_tick_copy` copies the order of events (lines cited) and calls
the real `follow_line.take_delivery`, `companion.consume_witnessed_event` and `broadcast.consume` on temp or
in-memory state with ledger writers stubbed. Model failure and empty thought: all three inputs gone, nothing kept,
the next tick is offered none. Capstone: the return and the event gone, the echo survives. Retry failure after a
deed with `deed_once` off: deed recorded, nothing kept; with it on: the acting thought is kept. The wrong outcomes
are asserted explicitly (not xfail); a source-anchor test checks the order in the real file.

**In life** (`python scripts/measure_think_hazards.py`; rules in its docstring). A tick is rebuilt from
`prompt_budget_shadow.jsonl` (one row per idle model call; a call after a "thought too similar" line is the retry).
30 days: 21,797 ticks, 1,775 with a retry. 19 ticks logged no thought:

- 5 while Du kept running, all `[monologue] LLM call failed` (hot lane exhausted), all on attempt 0. 2 of the 5 had
  just taken a follow-line return (11-09 16:51, 12-01 11:39). No witnessed event, echo or trial line was in those
  prompts. No deed row inside any of them.
- 0 empty-thought returns. That return writes no log line (the missing line is one at 4615), so this is read from
  the residue: every unexplained lost tick turned out to be a process stop. Upper bound 0.
- 14 where the process ended mid-tick (9 shutdowns, 5 crashes or kills). 5 of these had taken a follow-line return.
  `_PENDING` is in memory, so a stop loses the whole cup anyway; a different defect, not this one.
- Deed then no thought through the retry: 0.
- Capstone: 19 essays. A follow-line return was delivered in the 240 s before 2 of them (upper bound; no log line
  marks the 3561 return itself, so the join is by time).

**What Du loses.** On 11-09 he asked himself whether he had ever documented an invasive species; the answer was
worked out (47 s of recall and judging), handed to a prompt that died, and the line now reads `delivered`. He never
met it and never said yes, partly or no. That is the whole measured cost: about 2 answers a month, plus up to 2
more at capstones. The larger exposure is structural: a model outage of several minutes would eat one queued
return per tick until the cup is empty.

**Fix options (not built).**
1. Smallest, covers the measured loss: a helper `nodes/idle_thought/attempt_give_back.py` with
   `attempt_give_back(delivered)` that puts `self._fl_delivered` back into `follow_line._PENDING` under its old
   timestamp and sets the line state back to `pending` (needs a small `follow_line.return_delivery(q_id)`; that is
   a `core/` change). Called by one line before each of the three returns. Cost: three lines in `_think`, recorded
   with `function_size_ratchet.py accept`. Risk: a return that is given back on every tick during a long outage is
   harmless (TTL still expires it). Behind a flow switch (it changes what he is shown).
2. Same helper also re-queues the witnessed event and the broadcast echo. More stores touched; the echo is worded
   as "from earlier" and the event as "right now", so a late event needs rewording. Not measured as lost in life.
3. Move the capstone check above line 3414 so nothing is taken before it. That is moving an existing block, which
   the freeze rule parks under D-0877.
4. Add a log line at the empty-thought return so it can be counted. One line; no behaviour change.

## Open items for the founder (not opened)

- Job: hazard 2 fix option 1 (unconditional `_system_note` reset in `_flow_attempt_reset`).
  DONE 2026-12-02 (J-5396, F-6359): the reset now runs on every retry, before the `deed_once` read. `tests/test_think_hazard_2.py`
  asserts the right outcome with the switch off. The origin hint (`_moment_source`) is still restored only under `deed_once`.
- Job: hazard 3 fix option 1 plus option 4, behind a new flow switch.
  BUILT 2026-12-02 (J-5397), switch `give_back`, OFF by default. `nodes/idle_thought/attempt_give_back.py` is called
  through `InnerMonologueNode._flow_give_back(why)` on one line before each of the three returns (`_think` +3 lines).
  With the switch on, `follow_line.return_delivery(q_id, why)` puts the return back under its old timestamp and sets
  the line state back to `pending`. The empty-thought return now logs `[monologue] empty thought from the model: tick
  dropped, nothing stored` whatever the switch says. Only the follow-line return is given back; the witnessed event and
  the broadcast echo are still lost on these returns (option 2, not built).
- Decision: whether the capstone tick should give its follow-line return back or be reordered (touches D-0877).
  Under `give_back` the capstone tick gives it back. Reordering is still parked.
- Job: `follow_line._PENDING` does not survive a restart (5 returns lost at process stops in 30 days).
  BUILT 2026-12-02 (J-5397), same switch. With `give_back` on, the waiting list and the return in hand are written to
  `data/follow_line_pending.json` on every change and read back once at the first tick after a boot. A return that was
  in hand when the process stopped goes back on the list. Each record keeps its timestamp, so the 6-hour TTL counts
  the time the process was down. A return that was settled is not offered again.
- Not covered (found while building): a tick CANCELLED mid-flight (a human message interrupts the idle thought) also
  ends without a thought after the return was taken. No give-back call sits on that path. Not counted in life yet.
- Turn it on: `python scripts/flow_switch.py on give_back` (hot file, read within 10 s, no restart needed).
  Tests: `tests/test_think_hazard_3.py` (21).
