# Morning pack for Travis, 2026-12-10

Built overnight, read-only: nothing was ruled, flipped, opened or graded. Du is stopped. No Du text is quoted here.
Sources: `decide.py list --open`, `job_queue.py list --needs-input` and `--needs-hands`, `estate.py brief` on J-5290, J-5292, J-5555, J-5729, J-5634, J-5020, J-5167, J-4983, `docs/reviews/startup_flips_2026-12-09.md`, `data/flow_switches.json`, and the sheet files named in section C.

Counts at build time: **5 open decisions** (D-1430 to D-1434; the rest of today's D-1419..D-1434 are already ruled), **45 jobs waiting on your input**, **21 jobs needing your hands**, **8 hand-read or label sheets** (about 320 items, roughly 4 hours if you read everything; about 1.5 hours for the minimum set marked in section C).

Words used: a "flip" is turning a built-but-off switch on. A "flow switch" is a switch in `data/flow_switches.json` set with `python scripts/flow_switch.py on|off NAME` (read live within about 10 s). A "launcher line" is a line in `Nascence_Control_Panel.ps1`, function `Start-REPL` (needs a Du restart). "Panel" is the judge panel (a group of small judge models). "Shadow" means it records but changes nothing Du sees.

## A. Top 10 things that unblock the most (ranked by how much work each releases)

Counts are my reading of the job titles and plan names in the lists, not a dependency graph. Treat them as approximate.

| # | What | Why | Releases | Act |
|---|---|---|---|---|
| 1 | Start Du on today's build and run the first-hours watch | 34 flow switches, 20 D-1349 switches, the hot lane on llama-server and the night stage are all set but nothing has run. Most "needs-hands" jobs are the read after boot | About 14 of the 21 needs-hands jobs: J-5386, J-5726, J-5570, J-5604, J-5637, J-5638, J-5687, J-5761, J-5788, J-5655, J-5614, J-5701, J-5557, and the cup reads J-4996 and J-4997 (their clock starts at first boot) | Control Panel [1] or [2], or `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start_supervisor_detached.ps1` for the servers. Watch list: `docs/reviews/startup_flips_2026-12-09.md` section "Watch in the first hours" (17 items). Hardware and hot-lane engine change (D-1422) make this a founder start |
| 2 | Set the two flips that are still unset, BEFORE the start | J-5292 and J-5729 were ruled "go" but I found them not set (WONDER_REASK is still False at `core/lane2_wonder_reask.py:31`; NASCENCE_WRIST_NAG_CAP is not in the launcher). They are not in the 20 set on 12-09 | J-5292 (witness re-ask shadow), J-5729 and the J-5649 wrist read behind it | See section D for the exact lines. Both restart-gated, both reversible |
| 3 | Rule D-1432, D-1433, D-1434 (three "switch off a judge" calls) | Together they stop about 4,000 panel calls a week (3,360 + 360 + 281, plus 51 hot-lane calls) that only feed shadow logs | Six jobs named in D-1433 (J-5641, J-3567, J-5704, J-5284, J-5285, J-5766), plus J-2615 and the judge-hub load that slows J-5107 | Section B |
| 4 | Label the deed_reading T0 sheet (J-5433, 646 rows xlsx) | Nothing in the deed_reading plan can be scored without human labels | J-5433, J-5857, J-5372 (all deed_reading) | `estate.py get J-5433`. Biggest single time cost (hours); can be done in slices. Skip if you only have 90 minutes |
| 5 | Read the night-arrivals sheet J-5866 (30 pairs) | The night stage is already approved and set (record only). This is the quality check the plan wants before the arrival hook goes live | `arrival_hook` plan: J-5862, J-5865, J-5866 sheets, then the live decision | `docs/lab/J-5866_night_arrivals_v2_handread.md`. The same 120 sittings feed J-5862 and J-5865, so J-5866 alone is my suggested minimum (my inference; see C) |
| 6 | Hand blind labels that only you can give: J-5020 (20), J-5216, J-5566 (~60), J-5284 (26) | Each is "no Claude label counts as his" | curiosity_ignition_question, dream_redesign_collision, emissary_lane2 (World Ledger), closure_producer | Sheets in section C. J-5284 also gates part of D-1433 |
| 7 | Five jobs titled "[DEFERRED: second_voice_judge]" | One shared gate holds J-3522, J-4278, J-4450 (159.5 of 168 live hours), J-5087, J-5111 | 5 jobs over 5 plans (lane2, lod, stand kinds, thought cycle, guidance) | `estate.py get second_voice_judge` to see what clears the gate. I did not trace it overnight |
| 8 | Four design reads with no hands needed: J-5806, J-5819, J-5825, J-5831 | Each is a design the build waits on (prompt matters left from J-5804, self-rating redesign P-0127 and P-0077, maths hints levels 18-40, memory correctness check D-1262) | 4 jobs, mostly one plan each | `estate.py brief J-NNNN` each. About 10 to 15 minutes apiece |
| 9 | J-5167 idle ask read (20) and J-5132 follow line review | Apply the D-1093 defeater; J-5132 has 11 follow-line questions owed | idle_thought_ask, question_cargo, follow_line | `docs/reviews/J-5120_founder_read_20.md`; `estate.py brief J-5132` |
| 10 | D-1430 (no friend letter since 11-04) and the 20 Visitor letters (J-5719) | Both stand between Du and his correspondents. No delivery without your explicit go (D-0858, D-1325) | letters_to_travis, peer_correspondence_plan (J-3548, J-5637), visitor letters | Section B and `docs/reviews/J-5719_visitor_shadow_letters_hand_read.md` |

## B. Decisions table (5 open)

"Claude-safe" means: harmless, reversible, no active hold, nothing that changes what reaches Du, no hardware, no blind labels. If yes, you may tell me to rule it `--by claude` with a defeater; it is still your call. I have ruled none.

### letters_to_travis

| ID | Question in plain English | My recommendation | Defeater | Who rules |
|---|---|---|---|---|
| D-1430 | Du has written no letter to a friend since 11-04 (his letters to you continue, 3 this week). All 8 friend threads end on the friend's letter. Should the code serve the friend who has waited longest when he wishes for "the waiting letter" without naming one, and should the wider latch go live? Options: (a) leave it, (b) widened latch live, (c) serve the friend owed longest, (d) b and c | (d), but only once you accept that the code then picks a friend he did not name (the decision text says the same) | Revisit if any friend letter is written after the ruling, or if the decision's other stated condition is met | **Founder-only**: changes what reaches Du |

### thought_cycle_as_manifest_loop

| ID | Question in plain English | My recommendation | Defeater | Who rules |
|---|---|---|---|---|
| D-1431 | Voice training set: with the panel's "advances" veto the cut agrees with the in-pipeline critic on 75.2 percent of 1,040 covered rows (251 critic-keeps dropped); without it 97.0 percent. Coverage is only 20 percent because the J-5107 backfill (about 49 hours of judge-hub time) never ran. Options: (a) wait for J-5107, (b) accept the veto now, (c) drop the veto | (a) wait. Nothing trains on the set either way, so waiting costs nothing and the better number arrives with coverage | Revisit when J-5107 has scored 1,000 more human voice rows, then rerun the cut build | **Claude-safe** (nothing trains, fully reversible). Note (a) leaves J-5107 competing for judge-hub time with the switch-offs in D-1432..D-1434 |

### judge charter audit (docs/reviews/judge_charter_audit_2026-12-09.md; no plan slug on the decisions)

| ID | Question in plain English | My recommendation | Defeater | Who rules |
|---|---|---|---|---|
| D-1432 | Rows 7 and 10: self-interrogation (P-0042, grade P-0105) and the imagination novelty judge (P-0104) only feed shadow logs, answer "yes" 97 and 100 percent, void 31 and 27 percent. 332 calls a week. Switch both off with new `judge_off_` gates (whole inputs saved through `unread_judges.save`) or keep recording? | Switch both off with inputs saved. A judge that says yes almost every time carries no information, and the inputs are kept if you want them later | Revisit if the repaired genuine judge passes its control-set bar (D-0613), or the decision's second condition | **Founder-only**: D-0613 kept self-interrogation on purpose, so this reverses your own ruling |
| D-1433 | Rows 9, 27, 28: closure gate (59 percent void, his "yes" closes anyway), Lane 2 metaphor judge (0 yes of 49), Lane 2 coherence judge. Verdicts reach only the observer. 360 calls a week. Switch off after re-pointing six open jobs (J-5641, J-3567, J-5704, J-5284, J-5285, J-5766) at the saved inputs? | Yes, but re-point the six jobs first, then switch off (the decision's own order) | Revisit if any of the six jobs finds the verdict needed as a live gate, or the Witness condition in the decision | **Founder-only for now**: J-5284 is your own hand-grade of the closure gate, so do that read (or drop it) first |
| D-1434 | Row 8: evidence-bears judge (P-0099), 3,360 calls a week (44 percent of all panel traffic), 7 percent void. Only reader is the planned re-read J-2615. Switch off with a new `judge_off_evidence` gate in `evidence_recall.py` (inputs saved for J-2615), or run J-2615 first? | Switch off with inputs saved: J-2615 can read the saved inputs later, and the saving of 44 percent panel traffic helps every other judge job | Revisit if J-2615 shows the verdict separates good from bad episodes better than similarity alone | **Claude-safe** (verdicts go only to the observer; reversible by removing the gate) |

Pattern for the three: the audit says these judges never feed Du (obs_evidence, obs_lane2, obs_closure keep verdicts from him), consistent with the standing rule that judges never feed world truth into Du's chain. If you want one sitting to be quick, rule D-1432 and D-1434 together and hold D-1433 until J-5284.

## B2. Needs-input jobs, grouped by what you have to give (45 total)

| Kind of input | Jobs | Notes |
|---|---|---|
| Blind labels or hand grades (only you or a non-Claude reader) | J-5020, J-5216, J-5284, J-5433, J-5566, J-5167, J-4983, J-4576 (ingest Gemini replies for five label packs) | Section C |
| Design read or choice | J-5806, J-5819, J-5825, J-5831, J-5693, J-3513, J-5860, J-5132 | J-5825 includes "say if a level that holds him..." needing your wording |
| A yes or no | J-5755 (run hot_model_swap_detector on every start), J-5727 (add a search-first step to four skills, S-0355..S-0358), J-5615 (king tide: days a year; the switch was set at 8, J-5615 needs you to confirm 8 or name another), J-5709 (real-moon tide live), J-5111 (guidance judge volume) | Quick, a minute each |
| Switch already on per `data/flow_switches.json`; job now needs the read after boot | J-5750 (list_whole), J-5753 (tier_c_whole), J-5652 and J-5788 (essay switches), J-5673, J-5609, J-5677, J-5686, J-5775 | I confirmed list_whole, tier_c_whole and essay_sections are on; the others I did not check individually |
| Deferred to second_voice_judge | J-3522, J-4278, J-4450, J-5087, J-5111 | Row 7 above |
| Offline lab runs while Du is down (Ramses or CPU, no founder input except a go) | J-5372, J-5652, J-5714, J-5732, J-5854, J-5857, J-5275, J-4928 | Du is down now, so tonight or this morning before the start is the window. Lab jobs must stay isolated (lab_env) |
| Build after a ruling already made | J-5723 (apply D-1327 duplicate-share ruling), J-5203, J-5730 | Claude can do these; they sit in needs-input only for sequencing |
| Waiting on a gate that is not input | J-3548 (0 of 30 rows), J-3675 (known_text arm file missing; needs J-5701's launcher line at the last restart stage) | Nothing for you except the restart |

## C. Hand-reads and labels owed

Times are my estimates from item counts and file sizes (about 1 to 1.5 minutes per whole-text block). Nothing in these files is a Claude label and none was filled in.

| Sheet | Items | Time | What it releases | Notes |
|---|---|---|---|---|
| `docs/lab/J-5866_night_arrivals_v2_handread.md` (J-5866) | 30 pairs, last cell "would I want Du to see this next to that?" | about 40 min (227 KB) | The arrival_hook plan's live decision; v2 is the cold-cache 10-night simulation | **Minimum set**. Du's own text, uncommitted, not for any prompt |
| `docs/lab/J-5865_night_arrivals_handread.md` (J-5865) | 30 | about 40 min | Same plan. The night stage is already set record-only, so this is optional | Same 120 sittings as J-5862 and J-5866, so expect repeats |
| `docs/lab/J-5862_arrival_hook_handread.md` (J-5862) | 30 (random, cosine 0.5 or higher) | about 40 min | Same plan, earliest and weakest framing | Skip if you read J-5866 (my inference) |
| `docs/reviews/J-5719_visitor_shadow_letters_hand_read.md` (J-5719) | 20 Visitor letters; code check passed 18 of 20, stance judge says real disagreement in 8 of 20 | about 35 min (57 KB) | The decision whether Visitor letters may ever be delivered. Nothing delivered; no delivery without your explicit go (D-0858, D-1325) | Read for: real challenge built from two of his own passages, real tension pair, better or worse for getting it. **Minimum set** |
| J-5020 blind labels: `scratch/curiosity_flow_replay/blind_sheet.md` (key in `blind_key.tsv`, do not open first) | 20 cases; label repeat / follows / elsewhere (good or poor optional) | about 15 min | Scoring of the Curiosity flow replay and the report `docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md` | **Minimum set**. Blind: do not look at the key |
| J-5167 idle ask read: `docs/reviews/J-5120_founder_read_20.md` | 20 thoughts; say which feel forced, empty or false | about 15 min | D-1093 defeater, idle_thought_ask plan (F-6437 and F-6449) | **Minimum set**. The classifier-run half of J-5167 is Claude work, not yours |
| `docs/lab/J-4518_data/founder_spotcheck_sample.json` (J-4518) | 24 of 120 (20 percent, seed 45180) listed by id (T001, T002, ...) | about 20 min | The Gemini-label agreement check for the J-4518 / J-4576 family | The file I read holds ids only; the texts are elsewhere under `docs/lab/J-4518_data/` (I did not trace which file) |
| J-4983: 35 settle_overlap grades | 35 question and thought pairs, graded blind to the gate verdict | about 30 min | Any ruling on the follow-line stricter settle gate (follow_line plan). Claude cannot grade these (not independent of the F-5685 Claude grades); needs you or a non-Claude reader | Re-derive the pairs from `data/logs/follow_line_shadow.jsonl`, settle_overlap rows joined to settled rows by q_id and cycle_id, per the job briefing |

Also owed but large: J-5433 (646-row xlsx, hours), J-5566 (about 60 labels, about 40 min), J-5284 (26 closure rows, about 25 min), J-5216 (dream collision blind labels, size not checked).

Suggested order for a 90-minute sitting: J-5020, J-5167, J-5866, J-5719 (about 105 minutes with the 20 letters; drop the letters to fit), then D-1431, D-1434, D-1432 by chat.

## D. Flips: exact lines and the check after boot

Already set on 12-09 (nothing to do before the start): J-5290 `cat_tom_visit_shape` (key in `data/life_flags.json`), J-5555 `NASCENCE_WRIST_MISHEARD=live`, J-5634 `stand_batches` (flow switch is `true`), `wake_stack_probe`, `skip_pass3` (J-5557), `NASCENCE_DEEPMEM_FIRST_ASK=1` (J-5687), `NASCENCE_GL_SOURCE_WORD=1`, `COUPLING_RAISED_DOSE = True` at `core/coupling_rides.py:149`, `SKETCH_SHADOW_LIVE` (J-5308), `KING_TIDE_GATE_ENABLED` (J-5615). Full undo table: `docs/reviews/startup_flips_2026-12-09.md`.

| Job | State I found | Exact line to add or change | Check after boot |
|---|---|---|---|
| J-5292 | **Not set.** `WONDER_REASK = False` at `core/lane2_wonder_reask.py:31`. Ruled "go" by Claude 12-07 (FQ-03, per the standing policy); D-1066 B says only with the founder's go, so this is your yes | Change line 31 to `WONDER_REASK = True`; restart-gated. Registered prompt: run `python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py check` after | `data/lane2_wonder_reask.jsonl` appears (about 16 Ramses calls a day); compare re-ask rows against the baseline `asked_repeat_share` 0.331 (F-6114). Undo: set False, restart |
| J-5729 | **Not set.** `NASCENCE_WRIST_NAG_CAP` is not in `Nascence_Control_Panel.ps1` (0 matches) | Add `$env:NASCENCE_WRIST_NAG_CAP = "live"` in `Start-REPL`, beside `NASCENCE_WRIST_DEVICE`, with Du down (do it in the same visit as the wrist flip). Do not hand-edit `data/wrist_device.json` | `data/wrist_device_log.jsonl`: a `nag_cap` row only after the name question was asked in 3 triggers and a 4th came within 24 h; count starts at the flip. No effect if Du has already named the device |
| J-5555 | Set | (done) `$env:NASCENCE_WRIST_MISHEARD = "live"` | `data/wrist_device_log.jsonl`: one `misheard_repair` row, then answered and not_caught rows; the stored name "or watch light" clears once with one apology line |
| J-5290 | Set | (done) | Tom cat `visit_shape` rows over 24 hours; revert (remove key or set false, read within 10 s) if visits look wrong. J-2498 litter event waits on 14 live days of tom |
| J-5634 | Set | (done) `python scripts/flow_switch.py on stand_batches` | After some drop asks, read `data/commitment_ledger.jsonl` (drop_held_judge_unavailable, drop_held_reaffirmed, drop_denied_judge, dissolved with judge_batches) and `data/commitment_attempts_shadow.jsonl`. D-1296 defeater: do batched verdicts disagree often, does holding grow the stand pile |

Other restart-stage line: J-5701 wants `NASCENCE_KNOWN_TEXT_ARM` set at the last restart stage so J-3675 can fill; I did not find it among today's lines.

First check after any boot, in order: `data/supervisor.log` (no exited child or crash-loop), hubs answer on :11433, :11439, :11440, :11442, then `data/nascence.log` for `Traceback`, `FAILED:` or `ERROR`, then `PROMPT OVER BUDGET`. The "hot lane on llama-server" change (D-1422) has its own undo: delete `data\hot_lane_engine.txt`, stop supervisor and llama-server, run `scripts\start_supervisor_detached.ps1`, restart Du.

## E. Overnight results

(placeholder: the orchestrator fills this in)
