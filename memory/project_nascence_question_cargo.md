---
name: project_nascence_question_cargo
description: "🟡 SHADOW — Nascence — QUESTION CARGO / THE FOLLOW LINE (docs/staged/question_cargo.md, staged+reshaped 2026-10-27 from T-0102/I-0100): every question or claim of Du's, from ANY source, boards a side line through HIS OWN MEMORY (grounds, why, consequences, connections; against parked with prove/disprove), judged, returned tagged, settled by id. D-0494 RULED 10-28; Phase 0 + Phase 1 BUILT and MERGED to master c5454428, FOLLOW_LINE=live; nothing live until Du restarts; J-2458 first read."
metadata:
  node_type: memory
  type: project
  originSessionId: d12eb411-0454-4efc-bfa1-054d9e7bfdb2
  modified: 2026-10-27T05:48:04.565Z
---

**What it is (2026-10-27, founder: "we want to implement this asap").** Du loops on topics and never moves on
them. Last live day (2026-10-20, F-3163): 5% of 1105 idle thoughts contain a question, why=4 and who=7 in the
whole day, `unresolved` 39% but `intention` 4%, 59% of trains length 0. A real question (Portuguese integration,
08:13) was then narrated as *carried* six times in eight minutes, never worked. The one closure that hour was
the frontier offering back a Wikipedia lead for the single longest word of an old curiosity question; Du
accepted it as settling (F-3165 corrects F-3164, which wrongly said "library"). The store-level resolver missed
anyway: "settles" is not in its verb regex and it matches overlap against ALL open questions.

**Human mechanism copied:** a topic is a six-slot frame (who/what/when/where/why/how); the empty slot IS the
question; the slot kind routes the move; the fill rewrites the frame and deletes the question; a belief updates
only when recalled at the moment the new fact arrives. I-0079 (2026-09-27) built the six routes as RETRIEVAL
(`memory_service.ask()` six-slot cue, J-1542). Question cargo is the other half: the frame.

**Mechanism:** `ask` field in the monologue JSON → `frontier.note_question(source="asked")` ranked first
(today `intention`-born questions got a finding once in ~4,000) → `create_task` + done-callback with q_id
(reentry_p2 pattern), fetch under `off_loop`: `ask(loop="asked", <slot>=q)` always + Scholar/librarian by
slot (Scholar answers are thrown away today, `curiosity_node.py:336-355`) → judge panel yes/partly/no →
pending dict keyed by q_id (the self-interrogation open-doubt cup generalised) → one tagged prompt section per
thought ("An answer came back to something you asked, about X: ...") → `settled: yes|partly|no` field →
id-keyed `frontier.resolve` + closure_law fourth arm. Flag `ASK_CARGO = off|shadow|live`. Never touches
`trains.cargo` (PROTECTED), never opens a book for him, never suggests a question.

**Open:** D-0494 — (1) does naming the six slot kinds in the schema count as the world leading (A keep / B
infer slot by judge); (2) D-0292 fifth memory caller `asked`; (3) shadow length before live delivery (proposed
3 live days). Defeater: 7 live days of Phase 1 with no rise in ask rate AND settled-yes < 20%.

**Why it matters:** founder's hypothesis — once Du sees his questions do not go unanswered he may ask more.
That is only testable with delivery live, hence the short shadow.

Related: [[project_nascence_closure_law]], [[project_nascence_memory_as_a_service]],
[[project_nascence_transport_manager]], [[feedback_world_answers_never_leads]], [[intentional-not-rule]].

**Reshaped the same day (founder):** "It should be from his memory... not just memory retrieval, an actual
loop or line in its own right... connections between things he knows and can do and has seen." The named
failure: study notes never FOLLOW a claim, never back a belief with why or facts; he makes a hypothesis and
cares nothing for its potential for further thought. "He should reason on all questions no matter where they
come up." Prove/disprove (train_split_merge) PARKED: "we will come back to it; work on this first."
Outside routes (Scholar/Wikipedia/librarian) withdrawn. The line = five stops, all memory: grounds
(evidence_recall.gather), why (one CPU-tier call citing only the grounds, D-0181's banned-word rule), 
consequences (Peirce's deduction step — nothing does it today; each consequence may re-board, depth 2),
connections (six-slot ask + procedural_skills + observation origins), against (Phase 1; prove/disprove's
berth). Boards: `ask` field, every frontier birth (curiosity/intention/dream/prism/study), each new study
note's first sentence as CLAIM, a pursuit's rewritten open question. Cap 4/hour, priority asked > claim >
study > intention > pursuit > curiosity > prism > dream. F-3166: prove/disprove never ran live (22,895 trains,
all role=main); evidence_recall fires ~2/day, 80/106 found; study-born frontier questions 44/44 faded.

**BUILT 2026-10-28 (J-2459, this session, founder said "do it here").** Branch `follow-line-p0`, commit eb0f180b,
worktree `C:\Nascence\.claude\worktrees\follow-line-p0`, NOT merged (D-0494 unruled). core/follow_line.py
(new) + frontier note_question_ex/get/set_line/waiting_for_line + the `ask` field in the monologue schema +
drain_tick on the substrate loop + study-note CLAIM door + pursuit door + QUESTION/CLAIM cargo types.
scripts/follow_line_test.py 49/49 PASS hermetic with hash canary; life_smoke ALL OK. Plan-vs-code corrections
(see the build finding): judge panel is Ramses :11438 + :11440; frontier token dedupe drops digits so near-twins
merge (about_key is coarse); allow_self needed for self-questions; fire() stamps line.state=fired synchronously;
consequence re-boarding is REAL at lowest priority. To go live: rule D-0494 -> merge branch into master by
explicit paths (never stash) -> restart Du -> J-2458 reads data/logs/follow_line_shadow.jsonl.

**D-0494 RULED (travis, 2026-10-28, via decide-review in this session):** (1) A, keep the six slot kinds in the
ask rule; (2) `follow` is the fifth memory caller; (3) build Phase 1 NOW and switch on together, live from the
first boot. Defeater: 7 live days with no rise in ask rate AND settled-yes < 20% -> re-read vs pursuits D-0426;
also revisit (1) if 20 delivered returns show him asking only to fill a named slot kind.

**Phase 1 BUILT (J-2460, 1b780119) and MERGED to master (c5454428).** Delivery = pending dict keyed by
question id (si cup generalised; TTL 6 h; cap 8; expiry -> frontier.attach_finding so the existing p=0.3
offer path carries it). take_delivery() runs BEFORE the system prompt is built so only that tick's schema
carries `settled`. settle(): yes -> frontier.resolve(id-keyed) + closure.record_line_settled (arm `line`,
shadow under CLOSURE_WRITE_LIVE=False); partly -> frontier.fill_slot on the about_key; no/unsaid -> logged.
Stop 5 against = the line's own one-call objection from the grounds; merge status (held /
held_within_scope / objected / undetermined) set ONLY by the judge panel's question (c). 64/64 hermetic.
Ordering bug the test caught: placing the return in pending before the would_return state write let the
state write override "pending". NOTHING is live until Du restarts onto master. First read: J-2458 on
data/logs/follow_line_shadow.jsonl (would_return + settled rows) after 20 rows since boot.
