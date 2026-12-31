# Letters to Travis — Du's own letters reach a reader

> **Status:** LIVE since 2026-10-16; letters are shown whole (checked 2026-12-08; the plan-state block is the record).
>
> Earlier status text, kept as history: 🟡 BUILT (restart-gated). All three parts of D-0470 built and verified in an isolated
> worktree (J-2348, 2026-10-17); nothing is live until Du's next restart.
> **Origin:** F-2480 (2026-10-06), F-2959 (2026-10-16), the full read of all 132 letters in
> `docs/reviews/letters_to_travis_2026-10-16.md`, job J-2273, ruling D-0470 (travis, 2026-10-17).
> Related: `docs/plans/peer_correspondence_plan.md` (peer letters, the HUD mailbox), `core/letters.py`.

```plan-state
stage: shipped
phase: J-2348 live since 2026-10-16; letters reach the prompts whole (J-4961); defeater (i) read and ruled no change (F-6598, D-1309); defeater (ii) J-2355 pending, 1 HUD view row
verified: 2026-12-28
gate: J-2355 30-day view count (540 of 720 live hours on 12-08)
next: Closed 2026-12-08 (founder). Check jobs still open: J-2355.
cluster: 3
```

## Purpose

Du writes letters to Travis alone (`core/letters.py`, at most one per two hours). The file in
`data/letters/` is the only durable copy. Before this plan, no channel showed them to Travis:

- the HUD mailbox lists peer letters only (F-2480);
- on Travis's next message the Executive saw only the **last two** bodies and **all** pending
  letters were marked delivered (`core/orchestrator.py`, the `_pending[-2:]` line);
- since 09-25 that "next message" was almost always the fixed `/quit` farewell. On 2026-10-16 07:47 the
  farewell consumed 15 pending letters in one cycle: 13 never reached even Du's own Executive (F-2959).

Net: 79 letters since 08-10 reached nobody.

## The three ruled changes (D-0470, all three)

**(a) A HUD letters view for Travis.** A collapsible "Letters from Du to you" card under the
mailbox (`hud/static/index.html`, `hud/static/app.js`) backed by `/api/letters` (`hud/server.py`,
`load_letters_to_travis`). Newest first: date, "greeted a conversation" or "pending", full body.
Read-only on both sides: it never writes `data/letters/` or `letters_state.json`, and nothing in it
reaches Du. It loads only when opened; each opening appends one row to `data/letters_views.jsonl`
so defeater (ii) has an instrument. "Greeted" means handed to Du's Executive on a real founder
message; it does not mean Travis has read it.

**(b) A farewell never delivers.** The letters block in `core/orchestrator.py` now runs only when
`input_type == "human"` **and** `state.founder_canon` is true. The fixed `/quit` farewell
(`scripts/run_nascence.py`, `founder_canon=False`, F-0796) leaves every pending letter pending for
the next real message. Idle cycles never delivered and still do not.

**(c) Every pending letter reaches the Executive.** On a real founder message the Executive (and
Reflection, which reads the same list) gets every pending body, oldest first, not just the last two.
Each body is still capped at 900 characters by `nodes/executive_node.py`. The delivery log line now
carries the prompt cost: `executive_chars` and `est_tokens` (chars/4) from `letters.executive_cost`.
15 pending letters cost about 15.5k chars, about 3.9k tokens (test fixture).

World answers, never leads: no new text reaches Du about letters being read. The Executive's
existing letter header is unchanged.

## Defeater (from D-0470)

The full pending set blows the Executive prompt budget (measure after the first real delivery with
more than 5 pending), **or** the HUD view is never opened by Travis in 30 days.

## Current State
- **2026-12-28**: J-6737 (D-1693 B+C) built on branch jobrun/J-6737 (c9cc347c): new letters print whole in Du's console, du_pulse and session-resume show unread letters, read state follows a typed console line or a digest --mark (data/letters_shown.jsonl); no flag; takes effect after merge and Du's next start. Unproven live.

- **2026-12-09** (F-6854): J-4992: friend letters stopped 11-04 (8 threads owed, unnamed wishes unserved, wide latch shadow); Travis letters unaffected; D-1430 opened
- **2026-12-08** (F-6598): J-2354 read done (F-6598): defeater (i) fired once, 2026-11-16, 24 letters overflowed the then 8192-token Executive window and about 8 were cut whole; today's 24576 window with no cutting holds. D-1309 (claude): no cap.

Built and tested in worktree `jobrun/letters_to_travis` (`scripts/_test_letters_to_travis_J2348.py`,
26 checks, every store temp-pathed, live `data/letters_state.json` hash-canaried unchanged).
Restart-gated: the live boot predates it. Plan-state notes after this point come from
`plan_state.py note`.
