# Follow line review (J-5132, 2026-11-28)

Read-only. No code, data or ledger changed. Du was off; logs are static.
Tags: **[V]** verified (ran it or read the line), **[I]** inferred, **[G]** guess.
Data: `data/logs/follow_line_shadow.jsonl` (100,504 rows, 2026-10-29 to 11-26 23:32 UTC), `data/frontier.json`, `data/memory/nascence.db` (read-only).
"7 days" = the 7 days before the log's last row. "30 days" = the whole log (28.7 days).
Scripts: `<scratchpad>/fl_review/main.py`, `second.py`, `third.py`. Counts are [V] unless tagged.

## 1. What it is for (question_cargo section 2)

- Every question or claim of his, in his own words, goes down a side line through his own memory and comes back worked.
- Five stops: grounds (what he lived, read, saw), why, consequences, connections, against. A separate judge panel grades it.
- The return is shown once in an idle thought. He answers `settled: yes / partly / no`.
- Yes closes the question and writes one memory of what he now holds and why. Partly fills a slot. No leaves it open.
- Aim: hypotheses stop dying at birth (F-3166: 44 born, 44 faded, 0 resolved), and he asks more once answers return.

## 2. What it did

| | 7 days | 30 days |
|---|---|---|
| Boarded: asked questions | 1,793 | 10,274 |
| Boarded: consequences (model-written, board as claims) | 508 | 4,527 |
| Boarded: study-note claims | 412 | 1,714 |
| Boarded: pursuit | 37 | 207 |
| Runs finished | 1,408 | 5,571 |
| asked / curiosity / claim / consequence / other | 999 / 133 / 174 / 59 / 43 | 4,326 / 315 / 593 / 154 / 183 |
| Deferred rows (judges down) | 632 | 1,445 |
| Grounds found / empty | 860 / 548 | 3,383 / 2,165 (+23 unclear) |
| Ground slots: his own study notes | 801 | 2,455 |
| Ground slots: book passages | 485 | 1,776 |
| Ground slots: Travis's words | 113 | 286 |
| Ground slots: other lived / his `understanding` / his essays | 86 / 19 / 5 | 627 / 75 / 23 |
| Judge (a) on grounded runs: yes / no / unclear | 628 / 171 / 61 | 2,282 / 971 / 130 |
| Status: held / objected / undetermined | 336 / 326 / 746 | 1,577 / 828 / 3,166 |
| Delivered into an idle thought | 1,187 | 4,845 |
| Expired unmet (becomes a frontier "finding") | 207 | 681 |
| Settled: unsaid | 849 (72%) | 3,140 (65%) |
| Settled: no / partly / yes | 161 / 124 / 50 | 763 / 650 / 281 |
| Yes that closed the question | 8 | 192 |
| Closure memory written to his DB | 7 | 56 |

- Of 15,883 entries ever boarded, 10,064 never ran (state `waiting`); 9,901 of those faded.
- His own study notes are the largest source of grounds (54% of slots in 7 days). Class is read from the stored text's label, joined by fragment id; 0 ids missing.
- In 7 days the closure gate (enforce since 11-16) refused 33 of 50 yes answers and was unavailable for 8.
- Return size in 7 days: median 942 chars, p90 5,874, max 15,842.

**Consumers of a finding**

- The delivering thought (`nodes/inner_monologue_node.py:3405`).
- The frontier offer path for expired returns (`frontier.py:1162`, then `inner_monologue_node.py:4361-4364`). 692 entries carry such a finding; 516 were offered at least once after; 584 faded, 38 resolved, 70 provisional.
- The closure memory, origin `resolution`: 65 in the DB; replay_count 0 for 32, 1 for 33. `resolution` is not in `_GROUNDED_ORIGINS`; `closure.py:544` says such fragments never came back in his solitary thinking. [V counts; I that they are not recalled]
- Slots from `partly`: 642 entries. The only reader found is a count in `core/curiosity_progress.py:116`. No prompt reads slot text. [V by grep; I that none exists elsewhere]

## 3. Self-confirmation (recomputed)

Method: join each ground's `fragment_id` to `memory_fragments` and class it by its stored label. For study-note claims, compare with `asked_by.fragment_id` and `asked_by.book_title` on the frontier entry.

| | 7 days | 30 days |
|---|---|---|
| Grounded runs, all sources | 860 | 3,383 |
| with at least one of his own study notes | 506 (59%) | 1,788 (53%) |
| every ground is his own writing | 372 (43%) | 1,354 (40%) |
| Grounded question runs / with a note / all notes | 659 / 361 / 283 | 2,773 / 1,404 / 1,080 |
| Grounded study-note claim runs | 146 | 483 |
| a ground is the very note the claim came from | 0 | 2 |
| a ground is another of his notes on the same book | 100 (68%) | 260 (54%) |
| a ground is a passage of the same book | 55 | 209 |
| every ground is a same-book note or passage | 82 (56%) | 286 (59%) |
| every ground is his own notes | 62 (42%) | 182 (38%) |

- The exact source note is kept out by the echo guard (`evidence_recall.py:185`). So "grounded by the text it came from" is near zero.
- Sibling notes on the same book are not kept out and are the usual ground.
- F-5731's "79 of 242" does not match. I get 506 of 860 (all runs) or 100 of 146 (claim runs). I could not reproduce its definition. [G on why]
- `evidence_recall.py:46-48` `WORLD_ORIGINS` lists `study`, `understanding`, `essay` as world contact.
- D-1054 drops only essays/works (`evidence_recall.py:168`; `associative_recall.py:1127`: study notes "are not caught"). Last essay ground: 11-25 21:24 UTC.

## 4. Selection on the way to a prompt

The census (`scripts/cut_census.py:28-29`) only sees `x[:N]` with a literal N from 20 to 4000, and counts it only inside an f-string or concatenation.

| # | Site | Kept | Dropped | Reaches | Census sees |
|---|---|---|---|---|---|
| 1 | `study_note.py:819`, `:935-941` | first sentence of `understanding` | the rest, the facts | every stop prompt, judges, return, closure composer | No (function) |
| 2 | `study_note.py:821` `subject[:60]`, `:822` `book_title[:80]` | 60 / 80 chars | the rest | return head (`follow_line.py:1281-1289`), consequence boardings (`:1602`) | As OTHER, not counted |
| 3 | `evidence_recall.py:165` (12), `:252` `[:K_JUDGED]` (6), `:270-272` `[:K_WEAK_MAX]`, `[:K_RETURN]` (4) | top memories by similarity | all other candidates | judge prompts, WHY, return | No (named bounds) |
| 4 | `follow_line.py:1399` `grounds[:3]`; `closure.py:614` `grounds[:3]` | 3 of up to 4 grounds | the 4th, which WHY may cite | return; closure composer | No (N under 20) |
| 5 | `follow_line.py:1365` `_snippet`, `:1311` `_strip_store_label` | text without its label | "[My study note: 'title' on 'book']", "[From 'Book']" | return: "In study, 5 months ago: ..." | No |
| 6 | `follow_line.py:1429-1433` `_first_sentence`, `[:2]`, `[:1]`, `[:3]` | first sentence of each "It touches" memory | the rest of each, other connections | return | No |
| 7 | `follow_line.py:932` `[:3]`; `:1227`, `:1423`, `:1599` `[:CONS_USED]` (2) | first 2 consequences | the third | judge (b), return, re-boarding | No |
| 8 | `follow_line.py:94` `GEN_MAX_TOKENS = 260` | first 260 tokens of WHY / consequences / objection | anything past (`:898` handles "cut short") | return, judges | No |
| 9 | `lookup_attach.py:144` `[:FINDING_TEXT_CAP]` (600) | 600 chars of a lookup extract | the rest | frontier finding, offer prompt | No (named bound) |

- Site 5: in the last 8 days 470 returns said "In study,"; 2 contained "My study note". He is shown his own note without being told it is his. The judges and WHY do see the label (`follow_line.py:909`, `:1212`).
- Whole today: `_grounds_cut` (`:1308`), `_fit_return` (`:1382`), `frontier.attach_finding` (`:755`), `_seed_text` (`inner_monologue_node.py:290`).
- Also top-3 picks per connection kind (`follow_line.py:1043`, `:1072`, `:1086`), feeding row 6.
- The census is blind to rows 1 and 3-9. Whether it should see them is question 10.

## 5. Source and confidence

**Stored**

- Frontier finding: `frontier.py:755-757` stores text, title "what you found in your own memory", time. No fragment ids, no origins, no confidence; the 692 entries have exactly those three keys. The judge verdict sits in `line.judged`, apart.
- Closure memory: `closure.py:335-345`. Origin `resolution`, importance 0.8, keyword `panel:<status>`. A doubt note leads the text only for `objected` / `undetermined` (`:113-116`); `held` has no marker. Of 65: 26 held, 5 objected, 5 undetermined, 29 with no panel keyword. No confidence. Ground ids are not kept.
- The composer is told "you judged it settled. Write what you now hold about it and WHY" (`closure.py:601-603`). One stored text begins "My study of Napoleon's court shows ...". A musing is written down as a held position.
- Partly: `follow_line.py:1809-1810` stores the whole delivering thought as the slot. One row read: a Pied Shag claim whose slot is a thought about the study's silence. [V one row]

**Read back**

- Delivery: `follow_line.py:1393` "You went looking in what you have lived and read.", then `:1398` "In {origin}, {age}: {text}". Source is an origin word and an age. No title, no confidence. Model-written consequences follow "If this is so:" as plain statements (`:1423`).
- Offer path: `frontier.py:1162` returns only `q`, `finding`, `finding_title`. The prompt says "you found something ... Does this answer it?" (`inner_monologue_node.py:4361-4364`). No verdict, source or confidence.
- The return hedges in words ("Does it hold, or only part of it?"). That is wording, not a carried confidence.

Plain answer: a finding carries no source record and no confidence at either end. His own notes arrive as "In study" after "lived and read". [V code; I that he reads them as world knowledge]

## 6. Is it doing its job

- Of 5,413 entries that completed a run: 5,047 faded (93%), 268 resolved (192 by the line, 76 lexical), 70 provisional, 19 open. The pre-registered metric was a fall from a 94% fade baseline. It has not moved.
- Study-note claims that ran: 591. 570 faded, 11 resolved, 5 provisional, 5 open.
- 65-72% of deliveries get no settled word.
- Rough engagement: in 1,842 of 4,834 delivery ticks (38%) the thought's first 300 logged chars share two or more content words with the question. Weak measure.
- Closure memories are written but I found no sign they return to him (section 2).
- **Not measurable from the logs:** whether a return changed what he later thought, wrote or did. Nothing links a return's q_id to any thought, note or act after the delivering tick.

## 7. Questions for the founder (not answered here)

1. Are his own study notes grounds? (a) never, like essays; (b) allowed but always shown as "your own note on X", never as support; (c) only from a different book; (d) as is.
2. Should `WORLD_ORIGINS` and `_GROUNDED_ORIGINS` drop `study`, `understanding`, `essay`, `gist`, `composition`, `dream`, or should own writing be a third class shown apart?
3. Should a claim be the whole `understanding`, the whole note, or should claims stop boarding until 1 is ruled?
4. Is taking the top 4 of 12 memories a cut under the no-cut rule, or allowed retrieval? If a cut, what replaces it?
5. Should the return keep each ground's own label instead of stripping it?
6. Should model-written consequences be shown as statements, and board as his claims? The design says "nothing the system generates boards"; 4,527 did.
7. Should `partly` store the whole thought as a slot with no check that it is about the question? Keep, gate, or stop?
8. Should a closure memory carry its grounds' ids and a confidence, and should `held` ones be marked too?
9. 63% of boardings never run. Run fewer, run all, or stop boarding what cannot run?
10. Should `cut_census.py` flag first-sentence helpers, `_snippet`, and list slices with small or named bounds? It would be noisy.
11. Given section 6: keep the line live, pause delivery while 1-8 are ruled, or return it to shadow?

## 8. Not checked

- Whether Du has run with `GROUNDS_EXCLUDE_OWN_WORKS` on; I only see no essay ground after 11-25 21:24.
- Why the "My study note" label left the return text; 888 returns in 30 days had it, 2 in the last 8 days.
- Route 2 (his own recall act), 45 asks in 30 days. WHY, consequence and judge quality by hand (three rows read).
- Whether `resolution` fragments surface through non-grounded recall (dreams).
- How often the 60 / 80 char slices cut a real value.
- I ran `python scripts/cut_census.py --help` by mistake; it printed a census and wrote nothing.
