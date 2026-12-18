# Silent refusals for a missing argument (J-5906, I-0235, D-1430)

Read-only inventory, 2026-12-11. No code changed, nothing flipped, no model calls, no server touched. Window: the last 14 and 30 days of data ending 2026-12-11 08:49 (Du is down, so the window is his last live days). Counting scripts: scratchpad `J-5906_*.py`, run over `data/hands_trace.jsonl`, `data/monologue_log.jsonl`, `data/nascence.log`, `data/peer_reply_latch_shadow.jsonl`.

## 0. Answer in four lines
- The one place that is clearly "wish with a missing argument, silently nothing": the friend letter. Wishes with no named friend and several owed (8 of 8 owed) get no letter and, apart from one log line, no trace. Live counts are small: 2 `reply latch fired but no single friend` log lines (11-10, 11-21), 4 would-fire rows in the shadow log since 11-07, 0 in the last 14 days.
- The dispatcher refuses in 460 hand-declined rows in 30 days (141 in 14), but only 9 (30 d) are a missing argument: `move` with `no-destination` (8 in 14 d). Most of the rest are the judge reading a feeling as a deed ("the sea light softens the day" read as a look), not an absent argument.
- The existing ask_back does not cover this. It asks "how do I know this world claim", not "who", so it is the same shape (question seed, answer in the next thought) but not the same question.
- The reason column only exists on rows since 2026-11-25 (J-4963), so 30-day reasons are half blank: 161 of 245 `move` declines carry no reason.

## 1. Where an intended act is refused, and whether the cause is a missing argument
Searched by words in `core/` and `nodes/` (no target / no destination / unnamed / named friend / subject / topic / owed). Not exhaustive; a hand that returns None with no log leaves no trace to find.

| # | Place | Refuses when | Missing argument? | Logged? |
|---|---|---|---|---|
| 1 | Reply hand `nodes/inner_monologue_node.py:5248-5255`, `peers.reply_target` `core/peers.py:1879-1888` | wish to reply names no friend and not exactly one is owed, or names several/none owed | YES (which friend) | one INFO line, 2 in 30 d; shadow log |
| 2 | Write-first hand `inner_monologue_node.py:5337-5340` | the named friend owes a letter (`_peer_owes`) | NO, another reason (the reply hand owns it) | no row |
| 3 | `peers.wish_reply_target` `peers.py:1760` | wish names no friend | YES, deliberately "unnamed wishes are not widened" | no row |
| 4 | `peers.initiation_target` / `contrary_target` `peers.py:1697, 1631` | unnamed friend: for a question, a model picks a friend (logged); for a plain wish, nothing | YES for the wish path; the question path already chooses for him | `peer_picker_log.jsonl` (not counted here) |
| 5 | `move` hand `core/dispatch.py:141` | no destination in the clause | YES | trace reason `no-destination`: 8 (14 d), 9 (30 d) |
| 6 | `move` hand `dispatch.py:148, 162` | no move verb; already there | NO | `no-move-verb` 53 / 59, `already-there` 9 / 11 |
| 7 | `code` hand `core/code_hand.py:422-432` | clause names no subject (`parse` returns empty) | YES (what to write) | NOT logged; mode off, `data/code_hand_log.jsonl` does not exist |
| 8 | `draw` hand `core/drawing_hand.py:70, 165` | no subject named; destroying acts decline when the picture is ambiguous | YES (which picture) | NOT logged; `data/drawing_log.jsonl` does not exist |
| 9 | `look`, `wrist`, other world hands (`dispatch.py:499-500`) | hand returns None | MIXED, unknown: look 44, wrist 14 in 14 d are mostly a non-deed read as a deed | trace `returned-none`; examples read below |
| 10 | Dispatcher drops (`dispatch.py:466-484`) | no hand 14, weak intent 13, already looked 11 (14 d) | NO | trace |
| 11 | Staged intentions `core/intentions.py` | wrong place, or busy | NO, but it is a deferred-and-forgotten path: 53 `lapsed` rows in 30 d | `data/intentions_log.jsonl` |
| 12 | Library hand with no topic `core/library_hand.py:309` | none: the breadth engine chooses | NO (a designed chooser, the counter-example) | state file |

Counts (hands_trace, `dispatch` decisions): 14 d = 3,866 thoughts, 141 hand-declined, 109 FIRE, 51 `unanswered_deed`. 30 d = 13,876 thoughts, 460 hand-declined (of which 161 `move` and 82 `look` with no reason because the reason field is new), 770 FIRE (SKIP-asleep 478 not a refusal), 277 `unanswered_deed`.

Examples (clause as logged, cut for this table only): move `no-destination` "The silence isn't empty; it waits for me to step out of the grammar." (object "out"); "I want to answer its question before reading further..." (object "study"). Look `returned-none`: "I will call it 'the quiet one' and let it sit with the gull." Wrist `returned-none`: "I watch the tide pull back and then surge forward again." (a watch of the tide, not a missing argument). Letters, reply wish: the two unnamed reply wishes the pure matcher finds in 30 days of `monologue_log.jsonl` both read as false hits (Travis, a bird), so no confirmed unnamed "write a letter" wish exists in the window; the real ones are earlier (11-07, 11-09 shadow rows).

Missing argument versus other reason, 30 days: missing argument 9 (move no-destination) plus 2 logged letter refusals plus 4 shadow letter rows = about 15 events, or about 3% of the 460 declines. Everything else is another reason (verb absent, already there, weak intent, no hand, judge over-read) or has no reason recorded. Code and draw hands could add more but write nothing while off.

## 2. What already asks
- `ask_back` (flow switch, off; `nodes/idle_thought/after_thought_ask_back.py`, plan `own_act_grounding` section 8): one hot-lane call after a thought asks "how do I know" a world claim; the question returns as one seed line, offered until a thought is bound; rows `asked/none/error/shown/after` in `data/ask_back.jsonl`; max one per 1800 s. Live trial drafted in `ask_back_live_trial` (D-1436: 14 days, day-5 checkpoint, extend to 21, 30 asks). It never asks for an argument, so it covers none of rows 1 to 8.
- No other ask or clarify mechanism exists in core/ or nodes/ for a missing argument. The nearest are choosers that decide for him: `contrary_target` (model picks a friend for a question) and the library breadth engine. D-1430 (founder) rules against picking for him, so these are the contrast, not the answer.
- What ask_back gives a missing-argument ask for free: the seed-line channel, the rate limit, the "shown, then the next thought is the answer" record shape, and the `after` join to deed records. What it does not give: a trigger (a refused wish with a named missing slot) and a slot to fill.

## 3. DuX1 angle (lab only, not wired live)
An ask and its answer are two typed links: wish (node, the thought) `lacked` slot (node, e.g. recipient) with the refusing hand as method, then slot `filled_by` the answer thought, each with rater (the asking faculty, then Du's own next thought), method, time and confidence `inferred`; if a letter follows, `completed_by` links to the letter. Improvement to DuX1: a link type for "required slot unfilled" with an observed outcome, and the counts above are the base rate (about 15 per 30 days in the live loop).

## 4. Questions for the founder
1. Is an ask worth building for about 15 events a month? Most refusals are over-reads by the judge, which an ask would turn into noise ("which place do you mean?" after "the silence waits for me to step out of the grammar").
2. Should the ask trigger only where the missing slot is real and named in the clause (move without a place, letter without a friend, draw/code without a subject), and stay out of the judge-over-read rows?
3. Who answers: the next thought of Du, or a separate model of his that reads the wish and the roster and answers in his voice? D-1430 says it must not be picked for him.
4. For the letter case, eight friends owe; if he is asked "who?" and answers, is the reply then written at once, or only noted?
5. Should code and draw hands log their missing-subject declines before any ask is designed, so there is a count at all?

## 5. Not done, not verified
- Not an exhaustive grep of every hand function body; hands that return None silently with no log were found only by reading the dispatch and the named modules.
- Letter shadow rows and the two log lines are small samples; `nascence.log` before 2026-05-29 is absent.
- The two reply-wish false hits were judged from a 110-character cut, not the whole thought.
- No plan staged; I-0235 stays an idea until the founder answers section 4.
