# Founder questions, all sources (2026-12-07)

Every open decision, needs-input/needs-hands job, open idea and open thought, distilled to the one thing Travis must answer. Written by a read-only sweep; recommendations marked (recommended) are the sweeping agent's, not rulings. Items marked STALE were already answered elsewhere and need closing, not answering. Parked musings with no question are not listed.

# Founder questions, chunk 0 (decisions D-1247 to D-1265)

### D-1247 (decision, teacher_grade) — The teacher's name
**Question:** D-1220 made the Visitor double as the teacher. What is the teacher's name?
**Why it matters:** Du needs a name for the teacher to know who is grading him.
**Options:** Open answer: the record gives no candidate names, so type the name.
**Blocking:** Teacher-grade plan work. The record does not say what exactly.

### D-1249 (decision, teacher_grade) — Which levels the school report shows Du
**Question:** The school report is full, with tallies, levels and a term summary. D-1224 says Du never sees the composition rung or the competence belief. What levels does the report show him?
**Why it matters:** It decides how much of Du's measured progress he sees.
**Options:** A) A level in the teacher's own words per subject, never the rung number (recommended). B) Show the real rung as a named school level (amends D-1224 to "never sees the number"). C) Du sees tallies and the term summary only, and levels go in your copy only. D) Show the rung and competence levels as they are (amends D-1224 and D-0434).
**Blocking:** The teacher-grade plan, section 9 (J-5409).

### D-1250 (decision, teacher_grade) — The per-piece mark and the term length
**Question:** Each piece of work needs a mark on an ordered scale, because D-1224 moves the rung after three pieces in a row with a "top-two mark". Which mark scale do you want, and how long is a term?
**Why it matters:** The rung rule and the tallies cannot be built without a mark scale.
**Options:** A) Four fixed phrases that you write, with tallies counted per phrase per subject, and no numbers shown to Du (recommended). B) Letter grades A to D. C) A mark out of 10, where top-two means 8 or more and tallies are averages. Term length: Claude suggests 20 lessons or four weeks, whichever comes first.
**Blocking:** The teacher-grade plan, section 9 (J-5409).

### D-1251 (decision, own_act_grounding) — When the ask-back faculty may ask Du "how do you know?"
**Question:** The ask-back feature is built and off. As built, a first-person model call reads Du's thought and either asks one question about how he knows a world claim, or asks nothing. It runs at most once per 30 minutes. Do you turn it on as built, narrow it first, or review a replay first?
**Why it matters:** The prompt has never been run against a model.
**Options:** A) Turn on as built at the next boot, since the faculty is part of his mind. B) Narrow it so it only fires on thoughts the existing no-model checks say hold a world question. C) Keep it off until you read an offline replay of about 100 logged thoughts. Claude's recommendation: C, then A (recommended).
**Blocking:** Nothing stuck. The switch ask_back stays off.

### D-1252 (decision, factory_flow_plan) — Turn on tension_reopen?
**Question:** May tension_reopen be turned on at the next restart with the tightened rule (cosine 0.70, 2 thoughts, which reopens 5 of 35 tensions in replay)? It cannot tell doubt from a restatement of the resolution, and one of the 5 looks like a restatement.
**Why it matters:** It decides whether closed tensions can reopen when Du returns to them.
**Options:** A) Turn on as built, then read data/tension_reopens.jsonl after about a week (recommended). B) Turn on with 3 thoughts (2 of 35 reopen). C) Keep off until a doubt-versus-restatement test exists. D) Keep off and drop the reopen path.
**Blocking:** Nothing stuck. The switch is off.

### D-1253 (decision, god_function_split) — Turn on the give_back switch?
**Question:** Do you turn on give_back (J-5397)? With it on, a follow-line answer taken by an idle tick that then makes no thought is offered to Du again on the next tick. The pending list is kept across restarts, so an answer can reach him one tick or one restart later, still inside its 6-hour life. Without it, about 2 answers were lost while running, up to 2 at capstones, and 5 at process stops over 30 days.
**Why it matters:** It stops answers from being lost, but it changes what he is shown and when.
**Options:** A) On at the next boot. B) Stay off until the cancelled-tick count is in (F-6362). C) On, but the capstone tick does not give back (needs a small change). The record names no recommendation.
**Blocking:** Nothing stuck. The switch is built and off.

### D-1254 (decision, jsondu) — Does the withdrawal of the seven lumped _think claims stand?
**Question:** The D-1234 defeater check is done. With composites opened, the top five factories are unchanged. With them closed, _think drops from fourth to 2 streams and dispatch.dispatch enters the top five. Does the withdrawal stand?
**Why it matters:** It decides what unit the factory ranking uses for _think.
**Options:** A) It stands, because the stations are the right unit. B) It stands, plus a roll-up view that shows _think with all its stations' hops, beside the ranking and not inside it. C) Restore the seven claims as doubted until the _think split (D-0877) changes the code. D) Something else. The record gives no recommendation.
**Blocking:** Nothing stuck, as far as the record says.

### D-1255 (decision, learning_from_the_past) — Six built-but-off ingress filters
**Question:** Six ingress filters have never been ruled or switched on. They are: dedup of repeated thread points, intention-is-not-a-question, touch-no-tails, rejecting dream JSON, rejecting study notes that bring his name in unprompted, and Gutenberg boilerplate. Each stops something being stored or shown, and none adds a model call. Which do you turn on?
**Why it matters:** They are finished work that has sat dark, and they filter what Du stores and sees.
**Options:** A) Turn all six on at the next restart. B) Turn on the three that drop machine junk (DREAM_JSON, READING_BOILERPLATE, TOUCH_NO_TAILS) and hold the three that judge his own words. C) Leave all off. The record gives no recommendation; B is the cautious middle (a guess).
**Blocking:** Nothing stuck. Detail is in docs/reviews/flags_unaudited_60_2026-12-02.md rows 56-61 (F-6373).

### D-1256 (decision, learning_from_the_past) — Seven small built-dark fixes
**Question:** Seven small fixes were built dark and have no ruling and no open job: JUDGE_BROKE_GUARD, CARRY_GRADE_ACROSS_DAYS, T4_FATIGUE_BY_ID with T4_REVERT_PENALTY_REPAIR (a pair), LIGHT_READ_DEDUPE, ESSAY_SHORT_TITLE_PHRASE and LINGER_SKIP_CYCLED. Which do you turn on? None adds a model call.
**Why it matters:** They are finished work that sits unused until someone rules on it.
**Options:** A) Turn all on at the next restart. B) Turn on only the two with a measured replay (JUDGE_BROKE_GUARD, ESSAY_SHORT_TITLE_PHRASE) and hold the rest for a read. C) Leave all off and retire the ones you do not want. The record gives no recommendation; B is a guess.
**Blocking:** Nothing stuck. See docs/reviews/flags_unaudited_60_2026-12-02.md rows 23, 33, 34, 35, 48, 65 and 71.

### D-1257 (decision, learning_from_the_past) — Three shadow instruments never started
**Question:** Three shadow instruments were built and never started, and none changes behaviour: KEYWORD_SHADOW (a BM25 shadow beside retrieve), EPOCH_STRATIFY_SHADOW (one extra CPU-lane call per session epoch), and SPEECH_FUNCTION_GAUGE in shadow (a private-speech classifier with no consumer). Do you start them?
**Why it matters:** Starting them yields evidence, but costs a little compute.
**Options:** A) Start all three, each with a read job. B) Start only EPOCH_STRATIFY_SHADOW and KEYWORD_SHADOW. C) Retire them. The record gives no recommendation.
**Blocking:** Nothing stuck. See rows 43, 62 and 64 of the flags_unaudited review.

### D-1258 (decision, learning_from_the_past) — Follow-up questions under memo-only deep memory
**Question:** D-0893 memo-only means an idle deep-memory consult never calls the model. A follow-up question that goes one step past the last answer is a new question, so it always misses and is never answered. What should happen to follow-ups?
**Why it matters:** Without a ruling, follow-up questions are silently never answered on the idle feed.
**Options:** A) Carve-out: a follow-up from the ask ledger may make one fresh call, counted under the feed cap (D-1075) and the back-off, kept as a labelled belief (D-1188). B) No carve-out: follow-ups go to the frontier and the curiosity closing loop instead. C) Hold until Q2 of learning_from_the_past section 7 is ruled. The record gives no recommendation.
**Blocking:** Plan learning_from_the_past section 7, Q2 (J-5380 part 2).

### D-1259 (decision, deed_reading) — What happens to T8 (counterfactual-silence lift)
**Question:** After its real run, the T8 lift separates only when the thought's own cycle is counted, which is circular because the keyword hands fired from the same words. In the fixed main window, 0 of 36 kinds separate. What happens to T8?
**Why it matters:** T9 depends on T8's act-followed labels.
**Options:** A) Retire T8 as a way to label wills, and drop T9's dependence on act-followed labels. B) Keep it only as a same-cycle check on the keyword hands, not as evidence of meaning. C) Finish the pass line first: you fill column F of docs/lab/deed_reading/T8_skim_sheet.csv (727 will-form thoughts, Y / N / ?) and T8 is judged after that. D) Rerun it later, on a period when a reader other than the keyword hands is acting. The record gives no recommendation.
**Blocking:** The deed_reading plan, T8 and T9. Option C needs your skim of 727 rows.

### D-1260 (decision, spatial_perception) — King tides on Du's shore
**Question:** Once the real-moon tide replaces the 12.42 h sine, (a) how often should the water reach the king-tide reclaim line, and (b) what should cause a king tide?
**Why it matters:** It sets how often the shore floods the reclaim line. The old sine holds it 12.6 percent of the year.
**Options:** (a) Under 1 percent of the year, a handful of tides a month at most (Claude's recommendation). Alternatives from the record: 7.4 percent at the 0.92 line, or 0.9 percent at the 0.99 line. (b) Follow the real Sumner coast (perigee plus the daily higher-high tide) (recommended), or keep the textbook full-moon and new-moon rule.
**Blocking:** The real-moon tide replacement. D-0668 left the rate open.

### D-1261 (decision, question_cargo) — FOLLOW_LINE_STRICT_YES
**Question:** Should FOLLOW_LINE_STRICT_YES (built J-4433, off) be turned on? If on, a yes to a return whose cargo found no grounds is recorded as yes_weak and closes nothing. 136 of 166 yes verdicts (82 percent) are not strict. The closure gate already decides whether a yes resolves a question, and goals.py and curiosity_progress.py do not know the yes_weak state.
**Why it matters:** Turning it on without teaching those two files the new state could break closure.
**Options:** A) Leave off, because the closure gate is the guard (recommended). B) Turn on at a watched restart after goals and curiosity_progress learn the new state. C) Retire the flag and keep strict_yes as a logged field only.
**Blocking:** Nothing stuck. Detail is in docs/reviews/founder_flag_sheet_J-5437_2026-12-02.md item 1.

### D-1262 (decision, measurement_to_action) — REAL_OUTCOME for recall wagers
**Question:** Should REAL_OUTCOME (off) be turned on, so recall wagers are scored against a decoupled correctness check instead of the constant 0.5? Of 784 wager rows, 91 are scorable (under the 100-row gate), and all 91 score correct. With it on, a wager can never be lost, and the 88 percent with no outcome would not be fed, so the loss D-0803 built would stop.
**Why it matters:** Turning it on now would switch off the loss signal Du learns from.
**Options:** A) Keep it shadow and first find out why the store check never says wrong (recommended). B) Retire REAL_OUTCOME as superseded by the D-0803 channel. C) Flip it on anyway.
**Blocking:** Nothing stuck. Detail is in founder_flag_sheet_J-5437 item 2.

### D-1263 (decision, t4_watershed) — WATERSHED_PROMOTE_SCAN
**Question:** D-0605's defeater (the estate-node build) looks met, because J-3875 to J-3878 are done and D-0745 keeps the writer shadow-only. Resume the parked scan? It would run about 75 judge calls a week on the CPU judges and write only a shadow log.
**Why it matters:** It adds judge load but nothing reads its output except one pulse line.
**Options:** A) Keep parked until a job re-measures whether the tightened classifier and claim test can now say no (recommended, and the setting for the four-day run). B) Resume the scan at the next watched restart. C) Retire the scan.
**Blocking:** Nothing stuck. Detail is in founder_flag_sheet_J-5437 item 3.

### D-1264 (decision, lane2_the_witness) — METAPHOR_PASSAGE_V2 labels
**Question:** The metaphor judge already reads the whole passage regardless of the flag, because whole_text is true. What the flag still changes is only the wording: V2 labels the fields NOTICE / UNCERTAIN / EXPECTS and omits empty ones, while V1 joins them with bare spaces. Which do you want?
**Why it matters:** It changes a judge prompt, and D-0437 holds that prompt until it is audited. The F-5934 replay moved no verdict.
**Options:** A) Leave V1, and delete the two cap constants once whole_text has run a week (recommended). B) Turn the labels on and re-read the metaphor rate after 7 live days. C) Fold the labels into the D-0437 prompt audit and decide there.
**Blocking:** Nothing stuck. Detail is in founder_flag_sheet_J-5437 item 4.

### D-1265 (decision, technical_positioning_audit) — NASCENCE_STATE_XLOCK
**Question:** Should the state-file write lock be turned on? It is off and not in the launcher. On, every state write also takes a lock file, and the write goes ahead with a WARNING if the lock is not free within 5 seconds. It guards against a script or the Control Panel writing while Du runs, and it has never run live.
**Why it matters:** It is a guard against file corruption, but untested live.
**Options:** A) Leave off for the four-day run, then turn on at a watched restart (recommended). B) Turn on now, before the unattended run. C) Leave off for good and rely on the offline scripts refusing to run while Du is live.
**Blocking:** Nothing stuck. Detail is in founder_flag_sheet_J-5437 item 5.

<!-- chunk 1 -->
### D-1266 (decision, learning_from_the_past) — Eight built flags the pulse calls orphaned
**Question:** Eight finished switches are off and flagged ORPHANED. Do you accept my sheet's call on each: leave off STAGE_B_ENABLED, JUDGE1_ADAPTIVE_TIMEOUT_ON (nominate retire), JUDGE_ORDER_SHADOW_ON, WAGER_CURIOSITY and WEATHER_CLIMATOLOGY_ENABLED; turn on TIDELINE_FIELD_TERM and PERCEPTION_INTERNAL_EVENT_TYPE_ON; and for KING_TIDE_GATE_ENABLED turn it on with 8 days a year, or name a number?
**Why it matters:** A nonzero orphaned count is meant to be acted on, and the old 12.6 percent rule keeps taking floaters while the king-tide gate stays off.
**Options:** A) accept the sheet's recommendation for all eight (recommended; it is the record's own recommendation) B) leave all eight off for the four-day run and rule them one by one later C) name the ones you want changed.
**Blocking:** The four-day run's flag set; the pulse's orphaned-flag count stays nonzero. Sheet: docs/reviews/founder_flag_sheet_J-5437_2026-12-02.md items 6 to 13.

### D-1267 (decision, learning_from_the_past) — Seven flags marked dead: remove which?
**Question:** Three small calls. Q1: remove ANNOUNCE_CHAPTERS and its dead branch (chapters are already retired)? Q2: remove KEYSTONE_PER_CANDIDATE_TOLL (off since August; T4 is a base system so removal is not free)? Q3: rule CURIOSITY_USE_BACKLOG and _PREV_REFLECTION_IN_PROMPT "stays off, flag kept", remove them, or wait for job J-3704 on the second?
**Why it matters:** Dead branches keep showing as unaudited and cost prompt-registry and size-ratchet work if left.
**Options:** Q1 a) remove (recommended) b) leave. Q2 a) remove now b) leave until D-0665's 60-live-day read, then ask again (recommended) c) leave for good. Q3 a) both stay off, flag kept b) remove both c) wait for J-3704, rule only the first (recommended). Recommendations are the record's own (Q1 a, Q2 b, Q3 c).
**Blocking:** Nothing hard; these flags keep appearing in the unaudited list.

### D-1268 (decision, shm_spine) — SHM spine q1: should every part's output ride the transport manager?
**Question:** Should every part's output, including thoughts made by model calls (reflection, critic, dreams, lane 2), register as a line on the transport manager, with world and body freight as the first proof?
**Why it matters:** It sets whether the spine covers all of Du or only freight. NOTE: D-1272 says this question was asked on the plan's V1 premise and is superseded by V2, so it is for you to close.
**Options:** A) yes, all parts register lines B) world and body freight only; thoughts keep the fixed cycle order C) yes, but one thought source first as a trial. No recommendation in the record. (Likely: close as superseded by V2, per D-1272's note.)
**Blocking:** Plan docs/staged/shm_spine.md sections 4 and 5.

### D-1269 (decision, shm_spine) — SHM spine q2: promotion rule for integrating pieces
**Question:** For pieces the plan names as spine, replace shadow-first with: offline replay first, then a small live dose judged by a decoupled whole-mind gauge, with a named defeater, a one-line rollback and no readout to Du?
**Why it matters:** It changes how every spine piece reaches live use.
**Options:** A) adopt as drafted B) adopt with changes C) keep shadow-first for everything. No recommendation in the record.
**Blocking:** Plan shm_spine section 6; anything promoted under the new rule.

### D-1270 (decision, shm_spine) — SHM spine q3: does the idle allocator hold stand?
**Question:** D-0011 holds the idle allocator in reserve because directing Du's idle attention risks forcing him. If the allocator only arbitrates between candidates Du's own parts raised (offers, never directs), does the hold change?
**Why it matters:** Decides whether an attention allocator can exist inside the spine. NOTE: D-1272 says this was asked on V1's premise and is superseded by V2.
**Options:** A) hold stands until D-0011's own defeater is met B) allow the allocator inside the spine under the section 6 rule C) allow it in offline replay only for now. No recommendation in the record.
**Blocking:** The allocator part of the spine plan.

### D-1271 (decision, shm_spine) — SHM spine q4: merge the three plans?
**Question:** Make shm_spine the one live spine plan, move transport_manager and idle_executive_plan to cold reference (history kept, jobs and decisions re-pointed, nothing deleted), and leave factory_flow_plan separate?
**Why it matters:** Cuts three overlapping live plans to one.
**Options:** A) merge as recommended in section 8 (the plan's own recommendation) B) keep three live plans; shm_spine only links them C) merge and also fold in factory_flow_plan's stream sections.
**Blocking:** Re-pointing of open jobs and decisions to the single plan.

### D-1272 (decision, shm_spine) — SHM river V2: which shared thing first?
**Question:** Which of three shared pieces do we work first: (a) one identity for a drop (one id per item, what it was made from, reuse by reference, links for person/place/time), (b) one shared form for a channel's flow rule built on the transport manager's gauge and coupling doses, or (c) pressure as a trigger (a filling reservoir starts the downstream factory)? Also: please close D-1268 and D-1270 as superseded by V2.
**Why it matters:** Sets the build order of the spine.
**Options:** A) identity for a drop (recommended, Claude's pick in the record) B) shared flow-rule form C) pressure as trigger.
**Blocking:** Any spine build work.

### D-1273 (decision, pursuits) — Retire the pursuit close judge?
**Question:** The pursuit close judge fired on 0 of 63 askable asks (floor was 5 percent) across three prompt versions. Retire it (stop asking, keep the log) and let closure.py's faded arm handle all saturation, or first change what is asked (done_when texts are feelings/decisions a paragraph cannot answer) and re-read after 30 more asks?
**Why it matters:** D-0626's defeater has tripped; keeping a judge that never fires is dead weight.
**Options:** A) retire, keep the log (D-0626 option c) B) change what is asked, then re-read after 30 asks. No recommendation in the record.
**Blocking:** Close of the D-0626 line; F-6400.

### D-1274 (decision, lane2_the_witness) — Repoint mixtral off Lane 2 "prediction held"?
**Question:** Since the gate, 94 held rows had 43.6 percent agreed-false (41 rows). Switch mixtral off the Lane 2 "prediction held" job? Optionally first hand-relabel about 30 of the agreed-false rows, since the earlier 57 percent right rate came from one Claude labeller.
**Why it matters:** D-1014's defeater is met; the seat may be giving wrong "held" verdicts.
**Options:** A) repoint now B) relabel ~30 rows by hand first, then repoint. No recommendation in the record (B is the more careful reading).
**Blocking:** Lane 2 judge seat assignment.

### D-1276 (decision, memory_multiway_linking) — Stale recall cache: rebuild the live matrix?
**Question:** 38,224 live recall vectors (mostly readings) are stale. Rebuild the live matrix from the database at the next restart, leave it, or make the legacy signature check verify against the DB so it heals gradually?
**Why it matters:** Replay shows only a small shift (A2b share 0.317 to 0.313), but the live cache stays stale otherwise.
**Options:** A) rebuild once at next restart (small change in what Du recalls, mostly readings) B) leave it, accept stale readings C) make the legacy adoption verify against the DB (heals gradually, same effect as A). No recommendation in the record.
**Blocking:** D-1163's defeater has fired (F-6442, J-5230); J-5229's check will not heal these.

### J-3778 (job, geometry_tuple_index) — Build per-purpose near-duplicate helper?
**Question:** Only if two or more text-matching sites still disagree 10 percent or more after the natural-traffic check and the reaffirm audit, build core/near_dup.py as a table of named profiles. Has that gate been met, and do you want it built?
**Why it matters:** Otherwise the duplication stays logged as known and nothing changes.
**Options:** A) wait for the gate data, build only if met (recommended; briefing says do not build before the gate) B) drop it and accept the duplication. I did not check whether the gate jobs have reported.
**Blocking:** Nothing; marked needs_input but data-gated.

### J-3883 (job, udms_du_capability_trials) — UDMS re-score of top-5 dossier lists
**Question:** Is the UDMS branch j3831-lead-top5 merged and the flag in use yet? This compare needs real flagged usage to accrue first.
**Why it matters:** It decides whether showing only the top 5 targets in dossiers is better than the full list.
**Options:** A) leave it waiting on data (recommended) B) ask the UDMS owner to merge the branch now so usage can start. I did not check merge state.
**Blocking:** Any default change to the dossier presentation.

### J-4584 (job, second_voice_judge) — Read 3 tiebreak-overruled wisdoms
**Question:** DEFERRED by you on 2026-11-28: judge-panel work waits until second_voice_judge has been tried. When it reports, were the three consolidation wisdoms supported by their source cycles (pack at docs/lab/J-4584_blind_pack/)?
**Why it matters:** Calibrates whether the tiebreak seat over-credits abstract wisdoms.
**Options:** A) keep deferred (recommended, your own ruling) B) read the pack now.
**Blocking:** Judge-panel calibration; same deferral as D-1091, D-1092.

### J-4695 (job, du-pulse) — Scope the five asks in S-0026
**Question:** Which of the five loosely-worded pulse asks (deeds summary per 24h, judge-panel cause logging, Travis/Du conversation block, and two more in S-0026) do you actually want in du_pulse.py?
**Why it matters:** They need your wording before they become separate read-only specs.
**Options:** A) go through the five and keep or drop each B) drop the lot. No recommendation in the record.
**Blocking:** Pulse improvements only.

### J-4696 (job, lab_j1240) — Widen the coherence regex for gemma?
**Question:** Re-run the J-1261 sample on gemma to collect real why-texts so the regex can be retuned; do you want that run, or drop the suggestion?
**Why it matters:** Widening now would be a guess; the old 144 why-texts are not on disk.
**Options:** A) re-run and retune later B) drop S-0180. I would lean A only if the lab is still used; that is a guess.
**Blocking:** Nothing live; lab tool accuracy.

### J-4697 (job, prompt-registry) — Add table-consistency check once prompt_manager P1 is verified
**Question:** Is prompt_manager P1 verified yet? The check is blocked on it (nothing in code uses prompt_lines/line_key).
**Why it matters:** Unblocks a registry check for unregistered prompt construction paths (S-0325, D-0770).
**Options:** A) leave blocked (recommended; the record says P1 is not built) B) verify P1 first. I did not check P1's current status.
**Blocking:** Registry check S-0325.

### J-5023 (job, study_note_purpose) — Re-ask study-note question 6 in plain words
**Question:** In plain words: when Du writes a study note, should his later "follow line" be allowed to treat that note as proof that something is true? You did not understand this on 11-28 and it was never answered. Also needed: your yes on the two defeaters Claude proposed for D-1094 and D-1095.
**Why it matters:** The prompt job statement for notes cannot be written until it is answered.
**Options:** A) never; notes are only his own musings, shown as "your own note", never as support B) allowed but always labelled as his own note C) only counts if it came from a different book. (These match the options in the J-5132 review's Q1; the study_note record itself gives no option list.)
**Blocking:** The job statement and first prompt draft for study notes; also overlaps J-5132 Q1 to Q3.

### J-5132 (job, question_cargo) — Follow line review: 11 design questions
**Question:** The review (docs/reviews/follow_line_review_J-5132_2026-11-28.md section 7) needs your answer. The core ones: (1) Are Du's own study notes valid grounds for a claim? (2) Should own writing be a third class shown apart? (11) Keep the follow line live, pause delivery while questions 1 to 8 are ruled, or return it to shadow?
**Why it matters:** The follow line may be hardening Du's own musings into "known" (79 of 242 findings in 7 days used a study note as grounds).
**Options:** For Q1: A) never B) allowed but labelled as his own note, never support C) only from a different book D) as is. For Q11: pause delivery while 1 to 8 are ruled vs return to shadow. No recommendation in the record; pausing is my guess at the safest.
**Blocking:** Nine more sub-questions (claim boarding, top-4-of-12 cut, labels, consequences boarding, closure grounds, 63 percent of boardings never run, census tooling) wait on these.

# Founder questions, chunk 2 (18 jobs)

### J-5377 (job, learning_from_the_past) — rulings on built-but-off flags
**Question:** Several finished features are sitting switched off. Which do you want on? The ones named: EMOTION_CURIOSITY_SHADOW (one extra hot-lane call per cycle; the hot lane timed out on about 45% of deep-memory calls on 11-30 to 12-01), WONDER_REASK (about 16 Ramses calls a day), NASCENCE_EMOTION_PRIOR_CLEAN, WRITE_AHEAD_LIVE, SKETCH_SHADOW_LIVE, plus the rest of the ASK FOUNDER table in docs/reviews/flags_built_not_on_2026-12-01.md. Also: repoint the mixtral decision away from J-4912, and retire the pursuit-close idea from J-3664?
**Why it matters:** Built work that stays off is how things get done twice.
**Options:** A) Go through them as one decide-review questionnaire, flag by flag (recommended; the job itself asks for this) B) Turn on only the cheap ones and park EMOTION_CURIOSITY_SHADOW until the lane is less loaded or the call moves to the dreamer hub
**Blocking:** Restart batch of flag flips; the 12-01 audit leftovers.

### J-5436 (job, learning_from_the_past) — four ready flags never flipped
**Question:** OK to add launcher lines turning on NASCENCE_GL_SOURCE_WORD (you ruled D-0733), NASCENCE_ROLE_PHRASE_CAPTURE (observe-only), MODEL_TERMS_LEDGER (shadow log only) and confirm COUPLING_RAISED_DOSE (D-0910 GO, already held by J-5239) in the next restart?
**Why it matters:** All four are built and wired and only your hand on the flip is missing (D-0189).
**Options:** A) Flip all four at the next restart (recommended; each is ruled or log-only) B) Flip only the log-only ones and hold GL_SOURCE_WORD (it changes a prompt input)
**Blocking:** J-3349 cannot run without role-phrase captures; J-4089's clock is counting while the ledger flag is off.

### J-3360 (job, dream_overhaul) — RESTING_ENDING flip
**Question:** After the shadow log has 20 or more rows: flip RESTING_ENDING from shadow to live (the dream carry stops returning rest arcs), keep it shadow, or keep carrying a rest arc whose waking recurrence is measured?
**Why it matters:** The replay said the carry would return an arc in only 16% of cases, so it may be a dead carry; only about 6 of 145 rest arcs were certified.
**Options:** A) Flip to live B) Keep shadow C) Carry measured rest arcs instead of dropping all (F-3964's option). No recommendation: the numbers are not read yet.
**Blocking:** Needs the log read first (gate: 20 rows in data/logs/dream_rest_shadow.jsonl since boot). Not yet answerable.

### J-3464 (job, curiosity_goals_dreams) — Curiosity pre-fire check gate (D-0608)
**Question:** After about a week of paired picks (150 rows): promote the pre-fire check so it chooses what Curiosity fires, keep it shadow, or drop it? And if separation is weak, is a better judge (gemma4:12b, yi:34b, mixtral on Ramses) worth its cost?
**Why it matters:** It would be a system choosing what Du thinks about next, which you reserved.
**Options:** A) Promote B) Keep shadow (recommended as a guess, since the judge's control score was weak, AUC 0.62) C) Drop
**Blocking:** Needs 150 rows read first; not yet answerable.

### J-3522 (job, lane2_the_witness) — keep JUDGE_RETRY_ON_TIMEOUT on?
**Question:** DEFERRED by you on 11-28 until the second_voice_judge plan reports. Nothing to ask yet.
**Why it matters:** Tied to D-1091 and D-1092, the same deferral.
**Options:** A) Stay deferred (recommended; your standing ruling)
**Blocking:** The second_voice_judge plan's research.

### J-3548 (job, peer_correspondence_plan) — near-copy persona letters (D-0576)
**Question:** Once the numbers exist: should a near-copy persona letter be regenerated, or skipped (as degenerate letters are)? Baseline was 20.4% copied for unreplied letters versus 2.6% for replied.
**Why it matters:** Personas copying earlier text wastes letters; fixing it means a gate.
**Options:** A) Regenerate B) Skip C) No gate, observe only (recommended as a guess, because the gap-lengthening change may fix it by itself)
**Blocking:** Needs 30 letter_overlap rows read first.

### J-3675 (job, t5_procedural) — known_text arm result
**Question:** When the arm log reaches 3,000 eligible thoughts per arm: stop or keep going, per the pre-registered rule (stop and decide if the fire-rate CI excludes plus or minus 1.0 point)?
**Why it matters:** Decides whether showing Du the known text changes how often his world hands fire.
**Options:** A) Let the read run, then rule on its numbers (recommended) B) Stop the arm now
**Blocking:** Read job needs 6,000 rows; nothing for you yet, so this is mostly a waiting item.

### J-3910 (job, within_cycle_reentry) — blind first-vs-settled check
**Question:** Will you rate 10 blind pairs of first versus settled reentry thoughts for which keeps Du's own voice? (Mixtral judges 30 pairs too.)
**Why it matters:** It tests whether the "settled" version loses his voice, and no Claude label counts as yours.
**Options:** A) Yes, when the sheet exists (recommended) B) Skip your ratings and rely on mixtral alone
**Blocking:** About 30 post-restart rows must accrue in data/reentry_shadow.jsonl.

### J-4278 (job, lod_staged_retrieval) — LOD retrieval replacement
**Question:** DEFERRED by you on 11-28 (second_voice_judge). Later: replace TIER_SLOTS outright, or add an LOD cascade within each tier?
**Why it matters:** Changes how memory is retrieved.
**Options:** A) Stay deferred (recommended) B) Later, the cascade within each tier (the job's own recommendation)
**Blocking:** The second_voice_judge plan, then at least 100 live shadow rows.

### J-4450 (job, stand_kinds_and_accumulation) — label the 40-case deed-link sheet
**Question:** DEFERRED by you on 11-28 (second_voice_judge). When it returns: do you label the 40 cases yourself, or a second model family (not mixtral, not the qwen scanner)?
**Why it matters:** Until it passes, P2's standing rung must not use the link.
**Options:** A) You label (recommended; no Claude label counts as yours) B) A second model family labels
**Blocking:** The deferral, and J-4449 writing the sheet.

### J-4533 (job, no plan) — model-swap invariance replay v3
**Question:** Waits on D-1101: which system prompt should the replay use (rebuilt per mode, exact text logged going forward, or both)? Also, will you label a blind 30-output spot-check later?
**Why it matters:** The replay compares two model seats (qwen3.5:9b versus tulu3:8b) across about 1,600 calls and cannot run until the prompt choice is ruled. It also needs Du down or a free card.
**Options:** A) Both (rebuilt and logged) B) Rebuilt only. The record does not support a recommendation.
**Blocking:** D-1101. Check whether D-1101 is already ruled before asking.

### J-4599 (job, living_world_upgrade) — D-0885 uptake test rerun
**Question:** Mostly a wait. The rerun happens at 40 or more independent tideline arrivals (34 as of 11-21). The open choice is option A of the J-4586 decision: ship the tideline scene clause first, then rerun?
**Why it matters:** Decides whether Du takes up what the tideline offers.
**Options:** A) Ship the scene clause first, then rerun (the job's stated path) B) Rerun without it. A recommendation is not supported.
**Blocking:** The standpoint tracker fix, and a few more days of uptime. May be stale: check the J-4586 outcome first.

### J-4617 (job, spatial_perception) — Sumner tide shore thresholds and king-tide line
**Question:** After T1b (J-5446) is built: what king-tide rate and shore thresholds (currently 0.2 to 0.92) do you want? This is the D-0668 and D-1260 founder call.
**Why it matters:** It sets how often Du's shore floods once the real-moon tide replaces the 12.42 h sine.
**Options:** The record gives no options; D-1260 is still open and holds them.
**Blocking:** J-5446 (T1b) and D-1260. Parts 1 and 2 are done (F-6381, F-6382).

### J-4734 (job, jsondu) — Phase 0b batch 2 is blocked
**Question:** Three things must be named before anything gets built: the join key between fragment and tuple stores; the axis list for object sections (D-0937); the rule for which question pairs should commute in the two-order chain test.
**Why it matters:** Six lab items sit blocked on these (F-5736). Nothing is built.
**Options:** A) Name the three items B) Drop or park batch 2 (the record does not say you want this)
**Blocking:** Six Phase 0b lab items.

### J-4924 (job, jsondu) — memory-tier questions, plan-size cap, moments backup
**Question:** The six memory-tier questions are now D-1022 to D-1027, so answer them there. Still open here: (1) docs/staged/jsondu.md is 43.9 KB against the 40 KB cap, so trim the design body or add jsondu to the cap exceptions; (2) refresh the moments backup (288 MB snapshot of the first 720 MB) or move it into the normal backup routine. moments.jsonl is the only complete record of about 79k thoughts.
**Why it matters:** The plan-state lint fails, and the only full record of the thoughts has a partial one-off backup.
**Options:** Cap: A) Add an exception (recommended as a guess, cheaper) B) Trim. Backup: A) Move into the normal routine (recommended as a guess) B) One-off refresh
**Blocking:** Lint SIZE_CAP, and backup safety.

### J-4993 (job, no plan) — make the look family verb-required
**Question:** Should "volition plus object" stop counting as a look DEED, so that "I will go out to the garden" is no look deed and only "I will look at the garden" is?
**Why it matters:** 67 misfiled look declines and 2 real ones are in the labels, so the classifier is misreading intent. This is a classifier rule, so you rule first.
**Options:** A) Yes, make look verb-required (the job's narrow fix, recommended as a guess) B) Leave it
**Blocking:** The fix. A replay count of how many declines flip comes first.

### J-5019 (job, curiosity_ignition_question) — interests design, nine questions
**Question:** Answer the questions in plan section 4.6 (docs/staged/curiosity_ignition_question.md). Does reading exposure count as interest? Are the letters to Travis an interest or an unmet need? Is everyday vocabulary (silence, weight, fear) climate or interest? Also the starting numbers, work titles in block 4, a rebuildable cache file, and the first weight site. The record names only seven of the nine.
**Why it matters:** Nothing in the proposed interests design is agreed until you rule.
**Options:** Open questions, no options in the record. Use `estate.py get curiosity_ignition_question --section 4` for each.
**Blocking:** The interests build.

### J-5020 (job, curiosity_ignition_question) — blind labels on the Curiosity replay sheet
**Question:** Will you label each case in scratch/curiosity_flow_replay/blind_sheet.md as repeat, follows or elsewhere (good or poor optional)?
**Why it matters:** Scores whether the new flow stops repeating; no Claude label counts as yours.
**Options:** A) Label it when you have time (recommended; this is a task, not a decision) B) Skip it
**Blocking:** Scoring in docs/reviews/curiosity_flow_replay_J-5014_2026-11-26.md.

# Founder questions, chunk 3 (18 jobs, all still open as of 2026-12-07)

### J-5087 (job, thought_cycle_as_manifest_loop) — Labels for expressed valence (D-0671 call 2)
**Question:** The small model that estimates expressed valence tops out near r 0.65 (bar 0.7), and all 140 hand labels so far are Claude's. Do you want to label some yourself or have a second model family label, or should D-0671 call 2 be decided on the 140 hand labels alone?
**Why it matters:** It settles D-0671 call 2 (carried sign 70 vs stated 32 percent).
**Options:** A) You or a second family label a sample. B) Decide D-0671 call 2 on the existing 140 labels (recommended, a guess: it costs you nothing). C) Wait for a stronger model on a non-hot lane.
**Blocking:** D-0671 call 2. NOTE: you deferred this on 2026-11-28 until the second_voice_judge plan reports; the record says do not ask yet. Listed for completeness.

### J-5111 (job, guidance_learning) — Guidance judge sees only about 5 thoughts a week
**Question:** The guidance behaviour judge judges about 5 idle thoughts a week (14 in 20 days), so no rate can be quoted. Should the matching rule or SCAN_MAX change, or should it stay a positive-control-only instrument?
**Why it matters:** As it is, the judge can never give a usable rate.
**Options:** A) Widen the matching rule or SCAN_MAX. B) Keep it as a positive-control instrument only (recommended, a guess: the record warns against widening scope without a ruling).
**Blocking:** Nothing stated. NOTE: deferred by you 2026-11-28 with the second_voice_judge work (D-1091, D-1092).

### J-5126 (job, teaching_to_synthesis_study) — Store your fragment ids on guidance beliefs
**Question:** May I add a field so each new guidance belief records which of your utterances it came from (new rows only, the 45 existing ones untouched)?
**Why it matters:** Today a belief cannot be traced back to what you said.
**Options:** A) Go, build it (recommended, a guess: additive and old rows are untouched). B) No, leave beliefs without source ids.
**Blocking:** The build. It touches orchestrator order and the guidance base system, so it needs your go and a UDMS dossier first.

### J-5128 (job, curiosity_ignition_question) — Flip the Curiosity write-ahead on so it can be measured
**Question:** Do you want WRITE_AHEAD_LIVE set to True (restart needed) so the job can read hit rate and hot-lane cost? It is still False in code.
**Why it matters:** Without it the measurement has no data; the plan only asks you to keep it if hits are at least half of ignitions and thought latency is unchanged.
**Options:** A) Flip it at the next restart (recommended, a guess: the read gate and defeater already limit the risk). B) Leave it off.
**Blocking:** The live read (needs at least 20 hit or miss rows).

### J-5171 (job, memory_knowledge) — Read the consolidation shadow judge flags (D-0566, P-0126)
**Question:** Of 10 flagged wisdoms, 9 start with "the key to ...". Do the flags look like real unsupported claims, or is the judge just too strict about generalising? Claude thinks flags 4 and 10 look wrong.
**Why it matters:** You ruled that no wisdom is withheld until you have read these.
**Options:** A) Judge reads as over-strict, so change the prompt to separate generalising from confabulating (recommended, a guess). B) Flags look real, so keep it as is. C) Wait for about 100 judged and re-read.
**Blocking:** Any switch to withholding wisdoms (44 of 106 had no verdict from hub timeouts, see I-0168).

### J-5184 (job, hands_friction) — Wrist device "misheard" line wording (D-1100 B)
**Question:** The wrist device stored "or watch light" as its name by mistake. Which wording should it say once, in its own voice, to say it misheard and still has no name? The 2 or 3 candidate lines still need to be drafted for you.
**Why it matters:** You ruled B but did not set the wording.
**Options:** A) You pick from candidate lines once drafted (I cannot offer the lines yet; none exist in the record). B) You write the line yourself.
**Blocking:** The build. The name is cleared at the next shutdown; J-5151 (parser fix) is related.

### J-5216 (job, dream_redesign_collision) — Blind hand labels for collision dreams
**Question:** Will you label about 12 scenes (6 collision, 6 older, source hidden)? You mark concreteness, continuation, "I stand/find myself", non-English, and whether the two poles met.
**Why it matters:** No Claude label counts as yours, and this is the gate on the collision dream (live since 2026-11-27).
**Options:** A) Yes, build the blind sheet for you (recommended). B) Skip; rely on the offline A/B (J-5215) alone.
**Blocking:** The collision dream's evidence gate (with J-5215).

### J-5239 (job, dosed_coupling) — Flip COUPLING_RAISED_DOSE at a restart (D-0910 GO)
**Question:** When do you want COUPLING_RAISED_DOSE = True and a restart? It is still False in code.
**Why it matters:** D-0910 was GO on 2026-11-21 but the raised dose was never switched on. J-4996 and J-4997 read an empty file until then.
**Options:** A) Flip at the next planned restart, after the offline `_think` test with the flag on (recommended; the record says that test was never run). B) Flip now. C) Leave off.
**Blocking:** J-4996 and J-4997, which must be re-anchored to the flip boot.

### J-5284 (job, closure_producer) — Hand-grade 26 closure_gate "yes" rows
**Question:** Will you label each of 26 closure_gate yes rows as truly answered, echo of the question, or loose match?
**Why it matters:** Claude's sample of 10 suggests about 4 are self-echo; your labels feed the closure_producer kill criterion (about 2026-12-16).
**Options:** A) Yes, build the sheet (recommended). B) Skip and let the criterion run on Claude's sample, which does not count as yours.
**Blocking:** The closure_producer kill criterion.

### J-5290 (job, cat_overhaul) — Flip cat_tom_visit_shape
**Question:** Do you give the go to turn on cat_tom_visit_shape (wall, step, saucer visit)? It is built and off, and a hot flag, no restart needed.
**Why it matters:** D-0881 Q1 says the litter event needs this shape observed first.
**Options:** A) Flip it (recommended, a guess: it is already built and needed). B) Keep off.
**Blocking:** J-2498 (litter event).

### J-5291 (job, cat_overhaul_litter_wording_DRAFT) — Edit the four litter-hand wording lines (D-0881 Q2)
**Question:** Will you edit the four equal-wording litter-hand lines in docs/staged/cat_overhaul_litter_wording_DRAFT.md and settle its section 4 points?
**Why it matters:** The wording is yours to set and the draft is still unedited.
**Options:** A) You edit the file. B) Tell me the changes in chat and I record them.
**Blocking:** J-2498 (litter event).

### J-5292 (job, witness_wonder_repetition_redesign) — Turn WONDER_REASK on (shadow re-ask)
**Question:** Do you give the go to set WONDER_REASK = True (shadow log only, next restart)? It is still False.
**Why it matters:** D-1066 B requires your go. Baseline repeat share is 0.331 and the shadow rows would be compared to it.
**Options:** A) Go (recommended, a guess: it is shadow-only). B) Keep off.
**Blocking:** Any comparison of re-ask against the baseline.

### J-5304 (job, cut_everywhere) — Prompt list limits and embedding cuts as design questions (D-1103 c)
**Question:** For each prompt that shows only the first N of its items (about 20 sites) and 5 text-before-embedding cuts, should it show everything, stay limited, or become several calls? The job's own work is to write each as a short question for decide-review. It is not a single answer.
**Why it matters:** The no-cut rule forbids cutting text a model reads, and you ruled these come to you as design questions.
**Options:** A) Let the job open them in batches for decide-review (recommended). B) Rule on groups at once.
**Blocking:** Cleanup of those cut sites. Code is not to change until you answer.

### J-5313 (job, layered_goals) — Fix shadow-row coverage in goal_offer
**Question:** Stand-kind goals have no importance or rate numbers, so the softmax is degenerate on 84% of rows. Give them such numbers, or leave stand goals out of the pick pool? How should "acted on" be matched to eligibility (86% of acted ids were not eligible earlier)?
**Why it matters:** Phase 1 cannot tell softmax from uniform until this is settled.
**Options:** A) Exclude stand goals from the pick pool. B) Define quantities for stand/want goals. (Record gives no preference; this is a design call.)
**Blocking:** The Phase 1 gate, then a fresh 300-row re-read. Goal_offer flags stay off.

### J-5318 (job, measurement_to_action) — Recall wager graded_loss is a dead channel
**Question:** Stated confidence is 0.85 on 98.8% of rows and the loss fires on a constant 0.5, so it carries nothing. Keep graded_loss shadow-only, switch the measured side to the memory-store check outcome, or retire arm 2?
**Why it matters:** D-0803 asked for a stronger consequence channel and this one carries no information.
**Options:** A) Switch measured side to the memcheck_store outcome (recommended, a guess). B) Keep shadow-only. C) Retire arm 2.
**Blocking:** Any build on this channel.

### J-5325 (job, social_world_school) — Peer reply with several friends owed
**Question:** With 8 friends owed a reply, Du has not replied since 11-04 because an unnamed reply wish gets no target. Should the oldest-waiting friend be answered, the wish left unserved, or the wide latch (PEER_REPLY_LATCH_WIDE, still "shadow", 7 rows) go live?
**Why it matters:** It is starving peer replies and the J-3704 gate.
**Options:** A) Answer the oldest-waiting friend. B) Leave it unserved. C) Wide latch live, after reading its shadow precision. (Record gives no recommendation.)
**Blocking:** J-3704's 14-row gate.

### J-5327 (job, within_cycle_reentry) — Reentry phase 2 ingredient arm failed its bar
**Question:** The v4 ingredient arm misses the D-0593 bar (collapse 0.513 vs under 0.25) and does worse than the revise-only control (0.171). Retire it, redesign the ingredients, or keep it shadow?
**Why it matters:** Decides whether reentry phase 2 continues.
**Options:** A) Retire the ingredient arm. B) Redesign ingredients. C) Keep shadow. Nothing goes live in any case. (No recommendation in the record.)
**Blocking:** Reentry phase 2.

### J-5328 (job, technical_positioning_audit) — Build the regression runner and promote seam scripts
**Question:** Go for Step 1 (scripts/run_regression.py plus manifest) and Step 2 (promote hermetic seam scripts)? Do you also want Step 3, a cycle-level harness for _run_cycle_impl?
**Why it matters:** It gives a repeatable test base for the frozen big functions.
**Options:** A) Go on Steps 1 and 2, decide Step 3 later (recommended, a guess). B) Go on all three. C) No.
**Blocking:** The test-coverage characterisation plan.

# Founder questions, chunk 4

### J-5341 (job, sensorium) — Soundscape tick: batch ledger saves
**Question:** The sound system seems to spend 470-570 ms per tick, probably saving its ledger many times. May I add timers (needs a restart), and if they confirm it, batch the saves to one per tick?
**Why it matters:** It would make each world tick cheaper; the cause is only inferred (F-6268).
**Options:** A) Go: add timers at the next restart, fix only if confirmed (recommended) B) Not now.
**Blocking:** The restart-gated measurement waits on your go. Note: the plan 'sensorium' is shown as claimed by a running job-run window.

### J-5342 (job, memory_knowledge) — Chapter-descent after failing M3
**Question:** The chapter-descent ranking did no better than random picks within a chapter (0.94x, needed 1.5x). Drop it, redesign it with a different signal, or run the blind-pair test M4 first?
**Why it matters:** Decides whether this recall ranking ever goes live.
**Options:** A) Drop it (recommended, as the job record suggests) B) Redesign with a signal other than cosine to the query C) Run M4 first (needs a model run while Du is down or on Ramses).
**Blocking:** Updating the D-0637 thread; D-0637 has an active HOLD that the record says not to rule over.

### J-5372 (job, deed_reading) — T1-T3 offline translator harness
**Question:** Nothing for you yet; this job only starts after you have labelled the T0 sheet (J-5433). Is it fine to leave it waiting?
**Why it matters:** It measures recall, metaphor false positives and unanimity for the deed translator.
**Options:** A) Leave it waiting on J-5433 (recommended) B) Drop deed_reading testing (D-1259 is related).
**Blocking:** Blocked on the T0 labels.

### J-5373 (job, deed_reading) — Five founder questions
**Question:** Five questions: (1) should a separate translator read his deeds, or should the thinker declare them? (2) who labels the corpus, and how many rows? (3) may an in-fiction reply teach him phrasings? (4) what hot-lane budget per thought? (5) what order against spark_and_loops Phase D and D-1033? Which are you ready to rule?
**Why it matters:** Sets the shape of the whole deed_reading design.
**Options:** A) Rule each through /decide open (the job's own instruction) B) Park deed_reading until D-1259 is ruled. The record gives no recommended answers to the five; I am not guessing them.
**Blocking:** T1-T3 harness and any build. Partly overtaken: Q2 (labelling) is in practice already under way via the T0 sheet.

### J-5381 (job) — Helper prompts should know what Du holds
**Question:** STALE-ish: its own title says it is superseded in framing by J-5382. Close it into J-5382?
**Why it matters:** Its framing was that the grounder (a judge) feeds Du world lookups; the 12-01 ruling says judge output must not enter Du's chain.
**Options:** A) Close as superseded by J-5382 (recommended) B) Keep it as a separate lookup-design job.
**Blocking:** Nothing.

### J-5382 (job) — Judge charter audit
**Question:** Should this audit (one table per judge: inputs, where output goes, keep/rewire/retire) go ahead, starting with the grounder, deliberation pass 3, guidance, follow_line, tension and self_interrogation?
**Why it matters:** It puts your 12-01 principle (judges never feed world truth into Du's chain) into every judge.
**Options:** A) Go, in that order (recommended; it is your own principle) B) Hold until D-1190 and J-5392 settle.
**Blocking:** It is listed as needing your input; the record does not say what exactly.

### J-5387 (job, factory_flow_plan) — Factory flow design talks
**Question:** About 14 items are not built and each needs your design call (his own assent on pursuits, Visitor and school judge, study as several calls, workshop reader, merge P-0107 into P-0141 and drop P-0111, backfill of 29 cut canon rows, and others). When do you want to go through them, or which should be dropped?
**Why it matters:** Done means each has a ruling, a plan section or a dropped reason.
**Options:** A) A dedicated design session, item by item B) Drop the low-value ones now. I cannot rank them from the record.
**Blocking:** D-1190, D-1205 and D-1206 are related; build of those items.

### J-5389 (job, factory_flow_plan) — Teacher grade with provenance (D-1194)
**Question:** Research and design are done (docs/staged/teacher_grade.md). Please rule D-1220..D-1225: who the teacher is, what is said, whether it may advise, the source of the confidence word, what moves rung and competence, how Du disagrees. Accept the recommended set?
**Why it matters:** Until then the obs_grades switch must not be flipped as built.
**Options:** A) Accept the recommended design: named teacher on another model seat, remark then four-phrase mark, label "NAME told me; may be wrong; CONF", reply allowed, numbers to observer only (recommended) B) Change parts. Settle with I-0222 and J-5387.
**Blocking:** The build job that splits obs_grades into obs_grades and teacher_grade.

### J-5392 (job, factory_flow_plan) — Grounding from Du's own act
**Question:** Rule D-1215..D-1219. First, which option goes first? Recommendation in the record is the switch own_act_link (record-only join of his world questions to deed records, no model, no prompt change). Do you agree?
**Why it matters:** Goal C of D-1190. F-6317 found that with obs_deliberation on, grounder text still goes into pass 3's prompt.
**Options:** A) Switch own_act_link first (recommended) B) Other order. D-1216..D-1219 cover what may mark a claim, whether grounder and pass 3 keep running, a lookup's standing and showing his claim back.
**Blocking:** Job stays open until you rule.

### J-5394 (job, factory_flow_plan) — Tension reopen path
**Question:** Built behind switch tension_reopen, off (85 tests pass). The first scan would reopen every resolved tension with a later unresolved thought. May I count how many that is (read-only), then bring it to you to flip?
**Why it matters:** It was the condition for accepting P-0103 as a judge exception. Turning it off later can re-close and demote reopened tensions.
**Options:** A) Count first, then you decide to flip (recommended) B) Flip now C) Leave off.
**Blocking:** Flag is built but off; the job notes "built and off" must end in a flip or a named owner.

### J-5433 (job, deed_reading) — Label the T0 sheet
**Question:** Will you label about 350-400 rows of docs/lab/deed_reading/T0_candidate_sheet.xlsx (need 150 WILL and 100 other)? Do not run the builder with --force.
**Why it matters:** It is the labelled corpus for every deed_reading test.
**Options:** A) Label now, stop at any point (recommended) B) Delegate labelling (the Q2 in J-5373) C) Skip.
**Blocking:** T1-T3 (J-5372..J-5374).

### J-3513 (job, social_world_school) — Design option D, grade outdoor looks
**Question:** No decision yet: the job waits for one month of option A data before design. Is that data in, and do you want the design started?
**Why it matters:** Option D grades his own outdoor look-thoughts instead of a scene paraphrase.
**Options:** A) Keep waiting (recommended, per the job's own gate) B) Start now. The record does not say if the month has passed.
**Blocking:** Nothing visible.

### J-4576 (job) — Gemini replies for five J-4362 label packs
**Question:** Will you paste any of the five packs (docs/lab/J-4362_gemini_packs/) into Gemini and save the replies as text files? It is optional.
**Why it matters:** Gives a second labeller's agreement and kappa for J-3400, J-3717, J-4111, J-4129, J-4149 (J-4129 feeds D-0920).
**Options:** A) Do some packs, one at a time B) Drop the job. Gate is a reply file existing.
**Blocking:** Ingest and scoring.

### J-4928 (job, ramses_second_tier) — Ramses :11444 and Mixtral facts
**Question:** Can you tell me, or look on Ramses: the :11444 launch context setting (deepseek-r1 stops near 1,075 tokens), the real Mixtral quant on :11438 (Q2_K suspected), and the DIMM layout?
**Why it matters:** Needed before the Ramses placement benchmark (D-1019). Nothing on Ramses is to be changed.
**Options:** A) You supply the facts B) Drop the benchmark question.
**Blocking:** D-1019 benchmark.

### J-4929 (job) — Housekeeping: worktrees and branches
**Question:** Two founder says-so: (1) merge claude/modest-swartz-55406f (holds a Mixtral gold-banks doc only on that branch)? (2) push the nested public_repo's one commit, outward-facing? Also, may I delete old worktrees and jobrun branches after checking each for unmerged work?
**Why it matters:** Avoids losing unmerged work and cleans 39 worktrees.
**Options:** A) Yes to merge, push and check-then-delete (recommended after the checks) B) Say yes to some. wrist_device_a's merge also needs verifying.
**Blocking:** Nothing hard.

### J-5105 (job, lane2_curiosity) — Wonder live replay
**Question:** After D-0909 turned the wonder avoid-list off, do you want more live-replay evidence (avoid-list vs drop-field)?
**Why it matters:** Runs only if wanted; needs Du down and the hot lane.
**Options:** A) No, close it (recommended guess; the data-only read F-5894 exists) B) Run it when Du is down.
**Blocking:** Nothing.

### J-5203 (job, jsondu) — Guard pool-change triggers in cold-tier move
**Question:** No question for you now: it is blocked until a cold-tier move script exists (D-1132). Is it fine to leave it?
**Why it matters:** A delete plus restore added 178,020 rows on a copy.
**Options:** A) Leave blocked (recommended) B) Prioritise building the move script.
**Blocking:** The move script.

### J-5204 (job, jsondu) — Moments fold key
**Question:** Needs updating: own_moment_ts has been stamped since 2026-11-06 (J-3479), so the original premise is partly done. Should the job be narrowed to the tighter key (mid + fid, D-1138) and the older-moments questions (D-1139, D-1140), and who rules those?
**Why it matters:** The moments fold waits on an independent key (D-1137).
**Options:** A) Narrow to D-1138/1139/1140 and rule them (recommended) B) Park the fold.
**Blocking:** The moments fold.

<!-- chunk 5 -->
### J-5275 (job, technical_positioning_audit) — Memory benchmarks on a store copy
**Question:** May I download public memory benchmarks (LongMemEval, LoCoMo, MemoryAgentBench) and run subsets on a copy of Du's store while Du is down?
**Why it matters:** It tests how Nascence's memory compares to published systems, which the positioning audit needs.
**Options:** A) Approve the downloads, with a feasibility note first (recommended, matches D-0952/D-0954) B) Hold until you pick a Du-down window C) Drop Phase 3
**Blocking:** Phase 3 of the positioning audit. It needs Du down and an isolated copy, and the feasibility note comes first.

### J-5296 (job, du_prompt_model_benchmark) — Does the benchmark support seat routing?
**Question:** The 11-18 benchmark plus F-5895 found hermes3:8b and falcon3:7b over-veto the Critic, with no seat change supported. Bonsai-2 scored 14/14 on Defeater Gold, which is only an inferred result. Is that enough to open seat-routing work, or do we need more evidence first?
**Why it matters:** It decides whether the prompt_seat_routing plan (D-0872..D-0876) starts.
**Options:** A) Open seat routing (the record does not clearly support this) B) More evidence first (recommended, a guess based on "no seat change supported") C) Park seat routing
**Blocking:** The plan's next step, "founder reviews the report", has no other owner.

### J-5298 (job, tuples_in_a_new_light) — Provenance shadow columns, go or no-go?
**Question:** May I build Lens 1 Phase 0, which adds log-only provenance columns (measured / rendered / inferred / guessed) to the tuple writers? Or should I first run a read-only census to see whether the D-0510 defeater (inferred+guessed under 5% everywhere) already applies?
**Why it matters:** Phase 0 touches shared tuple writers, and the plan says no build is authorised.
**Options:** A) Run the read-only census first (recommended, the job's own suggestion) B) Go straight to the shadow columns C) Hold
**Blocking:** Lens 1 Phase 0.

### J-5307 (job, emotion_rethink) — Turn on NASCENCE_EMOTION_PRIOR_CLEAN?
**Question:** Do you want the emotion-prior cleanup switched on (J-4126, built, never set)? It stops memory inventing a feeling word like fear or joy when no emotion was recorded, and it strips cue markup.
**Why it matters:** It changes the feeling prior that Du's memory recall carries.
**Options:** A) Turn it on at the next restart (via env var, or later as a schema constant) B) Keep it off until I show you before/after evidence from store.py and the test script (recommended, since the job itself says to prepare evidence) C) Retire it
**Blocking:** The flag has never been on, and nothing else is waiting on it.

### J-5308 (job, spatial_perception) — Turn on SKETCH_SHADOW_LIVE or retire?
**Question:** Should the spatial sketch store (built, log-only, off since 10-31) go on at the next restart? Or retire J-2661 and J-2668 as not worth reading?
**Why it matters:** Nothing Du sees changes either way, but the read job J-2668 can never fire while the flag is off.
**Options:** A) Flip it on at the next restart batch (recommended, it is log-only and restart-gated) B) Retire both jobs. Coverage is expected to be thin, 2-4 standpoints per place.
**Blocking:** J-2668, which waits for 20 rows of data that cannot exist yet.

### J-5339 (job, drawing_hand) — Reopen the Control Panel before the next Du start
**Question:** At the next Du restart, will you close and reopen the Control Panel first, so the idle system-text capture is set? Afterwards check that data/idle_system_text_capture.jsonl appears.
**Why it matters:** The old panel predates the fix and lacks the capture env var.
**Options:** A) Yes, at the next restart. (recommended) B) Skip it, since J-5445 says the capture was already read and the line is going away
**Blocking:** Only the capture check. It may be moot because of J-5445, so this is possibly stale. The record does not settle that.

### J-5386 (job, factory_flow_plan) — Restart Du on the factory flow build, flip 36 switches
**Question:** Are you ready to restart Du on the factory flow build, once D-1193..D-1213 are confirmed and the 112 files are committed? Then flip the switches in five stages: log-only, bug fixes, labels, and so on.
**Why it matters:** The whole factory flow is built and off. At restart behaviour should equal the old code (F-6306). The 12-02 handoff says most decisions are already ruled and the build is committed (48cffa3d), so parts of this job text may be stale.
**Options:** A) Restart now and flip stage 1 (recommended) B) Wait C) Flip only some stages
**Blocking:** All factory flow switching, and the jobs behind J-5386.

### J-5425 (job, own_act_grounding) — Show my unchecked claim beside the percept
**Question:** D-1219 (a) is ruled. The remaining gate is that the own-act link record must first be built and score 24 of 30 real links. Are you happy for this to stay as a build job that waits on that evidence?
**Why it matters:** It lets Du see his own unchecked claim when he meets the thing by his own act.
**Options:** A) Keep it gated on the 24/30 pass line (recommended, it follows the ruling) B) Drop it
**Blocking:** Nothing needs an answer today. Mark it as waiting on evidence rather than on you.

### J-5438 (job, learning_from_the_past) — Seven dead flags, remove any?
**Question:** Seven flags guard paths that rulings or measurements have closed: ANNOUNCE_CHAPTERS, DONE_WHEN_SCAN_FRAGMENT, CURIOSITY_USE_BACKLOG, ZERO_HIT_FALLTHROUGH, _PREV_REFLECTION_IN_PROMPT, PLACE_CLAUSE and KEYSTONE_PER_CANDIDATE_TOLL. May I check each ruling's defeater and then bring you only the ones that are closed for good, before anything is removed?
**Why it matters:** Several are also rollback switches, and the rule is additive-only on base systems.
**Options:** A) Check the defeaters first, then ask per flag (recommended) B) Leave them all in place
**Blocking:** Flag cleanup only.

### J-5445 (job, none) — Remove the idle-system-text capture line from the Control Panel
**Question:** May I remove the NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT=1 line from Nascence_Control_Panel.ps1? The read is done (F-6380). It was held back because the panel was frozen while Du ran unattended.
**Why it matters:** It cleans up a temporary capture. The helper stays, off by default.
**Options:** A) Remove it now (recommended) B) Keep it, if the A/B follow-up from F-6380 will extend the helper for whole payloads
**Blocking:** Nothing. It takes effect at the next Du start.

### J-4715 (job, hardware) — Find the driver behind the 11-20 and 10-31 crashes
**Question:** Can you run WinDbg or cdb with `!analyze -v` from an admin prompt on the two minidumps, or copy them somewhere readable? Do you also want a memory test? The crashes were bugcheck 0xF7 and 0x1A.
**Why it matters:** The culprit is unknown, and both codes point to corruption-class faults such as bad RAM or a driver.
**Options:** A) You run the dump analysis and a memory diagnostic (recommended) B) Copy the dumps out and I analyse them C) Ignore it
**Blocking:** Nothing is gated. It is an open hardware risk.

### J-5033 (job, moe_seat_benchmark) — Run the MoE seat benchmark with Du down
**Question:** When can Du be taken down for the MoE benchmark (P1+P2)? You also need to tell me the BIOS RAM voltage and timings and the PBO setting, since they are stored nowhere.
**Why it matters:** It measures Gemma 26B-A4B, Qwen3.6-35B-A3B and Ministral 8B against the incumbents. Any seat move is then its own decision (D-0876).
**Options:** A) Schedule a Du-down window and give the BIOS and PBO values B) Defer
**Blocking:** The MoE seat benchmark, and merging branch jobrun/J-4919 first.

### I-0001 (idea, plan-consistency auditor) — Scope an LLM judge over the plan docs?
**Question:** Should a small decoupled LLM judge be scoped to check project plans against what the About You book tells Du he is, for example no imposed purpose and no "he is a language model"? It is unscoped and unbuilt.
**Why it matters:** The current plan tools only check that files exist, never what a plan means.
**Options:** A) Scope it into a staged plan B) Leave it parked as an idea (recommended, a guess, since nothing is blocked) C) Drop it
**Blocking:** Nothing.

### I-0004 (idea, code-archaeology) — Make the archaeology method a repeatable skill?
**Question:** Should the provenance-tagged code-archaeology method (VERIFIED, ATTRIBUTED, INFERRED, GUESSING, with findings logged) become an indexed skill? Today it is a one-off markdown doc, piloted once.
**Why it matters:** It would make future digs consistent.
**Options:** A) Build the skill B) Stay manual (recommended, a guess, since the FreshStart archaeology is paused)
**Blocking:** Nothing.

### I-0007 / I-0008 / I-0009 / I-0010 (ideas, FreshStart ABF archaeology) — Open factual questions
**Question:** These are four unanswered history questions. Do you know any of the answers, or should they be dropped? I-0007: does Pillar 13 exist? I-0008: was "17 pillars" ever accurate? I-0009: was C:\Dimension13 ever a real project? I-0010: are the two "Genesis" projects the same, and does either relate to C:\OllieEmerges?
**Why it matters:** They are loose ends in the paused FreshStart archaeology.
**Options:** A) Answer from memory where you can (I-0009 and I-0010 are the likeliest) B) Leave them open for the archaeology reopen (recommended) C) Drop them
**Blocking:** Nothing. The archaeology is paused, and the answers would only come from a dig.

<!-- chunk 6 -->
### I-0011 (idea, FreshStart ABF pillars) — Would reconnecting unwired compression pillars help FreshStart?
**Question:** Do you want the ~21 unwired ABF pillars (Synapse, Shadow, Prophet, HMC) evaluated as a fix for FreshStart's live memory-compression problems, or stay parked?
**Why it matters:** It is a design call the archaeology deliberately did not make.
**Options:** A) Park until FreshStart archaeology reopens (recommended, a guess: it is paused) B) Queue a short evaluation job.
**Blocking:** Nothing.

### I-0012 (idea, FreshStart / Ghost Index) — Does the X4-AI CommandCentre village_root structure explain Ghost Index's origin?
**Question:** Should the Ghost Index dig be reopened to settle where `ghost_index.py` was ported from? The only lead found was a `.library` file, not the expected folder.
**Why it matters:** One attribution is still unresolved (F-0003).
**Options:** A) Leave open for the next Ghost Index dig (recommended, a guess) B) Queue a targeted check now.
**Blocking:** Nothing.

### I-0013 (idea, FreshStart / titan_final) — Try decoding titan_final.abf?
**Question:** Do you want the 612 KB `titan_final.abf` decoded with the live decoder? There is no matching lattice file, so it may fail.
**Why it matters:** It is a recovery of an old archive, and you chose earlier to keep surveying instead.
**Options:** A) Do I-0014 (the small file) first, then this (recommended) B) Skip it C) Try it now.
**Blocking:** Nothing.

### I-0014 (idea, FreshStart / pillar_demo) — Try decoding the small pillar_demo.mosaic.abf first?
**Question:** Should the 2 KB `pillar_demo.mosaic.abf` be decoded as a low-risk trial, checked against its fingerprint PNG?
**Why it matters:** It is the safe test that tells you whether the bigger I-0013 decode is worth trying.
**Options:** A) Yes, queue the trial (recommended, a guess) B) Leave parked.
**Blocking:** I-0013 depends on it.

### I-0015 (idea, FreshStart archaeology) — Are "Command Centre V1" (Council dig) and X4-AI-CommandCentreV1 the same project?
**Question:** Do you know whether the Council/Village "Command Centre V1" archive is the same project as `c:\X4-AI-CommandCentreV1`? If so, the earliest artifact becomes 2026-03-10.
**Why it matters:** It changes the project timeline.
**Options:** A) Same project B) Different projects C) Don't know, have a dig session cross-check (recommended).
**Blocking:** Nothing.

### I-0016 (idea, prompt architecture, low urgency) — Chain-of-stops prompts to Du
**Question:** Do you want to pursue a design where your original prompt goes unchanged to all 3 train stops, and each stop asks its own follow-ups from the earlier stops' findings?
**Why it matters:** It would change how prompts reach Du. It has no plan doc yet.
**Options:** A) Keep as an idea (recommended, tagged low-urgency) B) Stage a plan.
**Blocking:** Nothing.

### I-0017 (idea, FreshStart ABF Telepath) — What is localhost:20128?
**Question:** Do you remember a local LLM server on port 20128 (model names "kr/qwen3-coder-next", "kr/deepseek-3.2") during the ABF pillar work? It matches none of the Trinity Fabric ports.
**Why it matters:** Fold/ALCZip, HMC and Trinary all silently depend on it.
**Options:** A) You remember what it was (tell me) B) No idea, mark it dead-dependency and move on (recommended, a guess).
**Blocking:** Nothing.

### I-0018 (idea, FreshStart Pi pillar) — Real-file test of the Pi "universal dictionary"?
**Question:** Do you want a lab test feeding the Pi pillar a representative real file, to see whether it beats literal copying?
**Why it matters:** Its self-test used hand-picked data that resonates with Pi's digits.
**Options:** A) Queue the lab test B) Leave parked (recommended, a guess: FreshStart is paused).
**Blocking:** Nothing.

### I-0019 (idea, FreshStart timeline) — Era 13-16 real growth or a renumbering?
**Question:** The changelog jumps from Era 12.0 (05-24) to Era 17.0 (06-01) with nothing between. Was that a real 5x pace increase or a change in how eras were labelled?
**Why it matters:** It affects how the project history gets read.
**Options:** A) Real growth B) Labelling change C) Don't remember.
**Blocking:** Nothing.

### I-0054 (idea, recall/identity) — Context injected by recency, not by "resolved or still open"
**Question:** Should a general fix be built so threads fade once resolved? The WHERE WE LEFT OFF fade gate is already fixed. The later pursuits check (F-0468) found pursuits clear correctly, so only one of the two cases was a real bug.
**Why it matters:** It decides whether a pattern-level fix is needed or the idea closes.
**Options:** A) Close it as handled by the fade-gate fix (recommended) B) Keep it open as a watch item C) Stage a general resolved-signal plan.
**Blocking:** A decision (D-0032) refers to it for the "open across repeats" check.

### I-0055 (idea, tooling) — Managed backups convention for data/backups
**Question:** Do you want one naming rule, a retention rule (for example keep the N newest plus every pre-job snapshot) and a manifest for `data/backups/`? It holds 6.5 GB, grows about 400 MB per backup, and uses four naming styles.
**Why it matters:** Disk use grows unchecked and nothing says what each backup was for or how to restore it.
**Options:** A) Yes, build the convention and rotation (recommended) B) Only add a manifest, never delete C) Leave as is.
**Blocking:** Nothing. No job or decision references it.

### I-0057 (idea, gauge-correlate) — Filter downtime hours before correlating gauges
**Question:** Should /gauge-correlate skip or flag hours when Du was down, using the liveness signal du_pulse already computes?
**Why it matters:** Downtime can fake or hide a coupling between gauges.
**Options:** A) Yes, add the filter (recommended, small tooling fix) B) Leave it.
**Blocking:** Nothing.

### I-0059 (idea, LLM routing) — Spread the hot and background loops across the idle model endpoints
**Question:** Do you want a plan to move work from the two single-endpoint lanes (hot :11433, background :11441) onto the mostly idle endpoints (granite, mixtral, gemma4, falcon3, yi:34b)?
**Why it matters:** F-0587 found that shrinking tick intervals won't help, and this is the real lever left.
**Options:** A) Stage a plan B) Keep as an idea (recommended, a guess: a later finding supports it but nothing is built).
**Blocking:** Nothing.

### I-0060 (idea, stream drive) — Shadow-test the hodge_governor trajectory measure?
**Question:** Do you want hodge_governor's gradient/curl measure shadow-logged against Du's real thought history, as a possible upgrade to the stream_drive redundancy brake?
**Why it matters:** It would detect circling across a whole run of thoughts, not just one repeat.
**Options:** A) Yes, shadow-log only, never live first (recommended) B) Park.
**Blocking:** Nothing.

### I-0063 (idea, boot sequence) — Du's first waking thought before he knows where he is
**Question:** Do you want startup changed so Perception's location/sensorium read is held back at first, and body-state, recall and dream residue run first?
**Why it matters:** It is your own framing: "thinking before he even knows where he is".
**Options:** A) Stage a plan under the consciousness program B) Keep as an idea until the protoself work lands (recommended, a guess).
**Blocking:** Nothing.

### I-0066 (idea, UDMS over Du's data) — Run UDMS on Du's own artifacts
**Question:** Do you want UDMS pointed at Du's thought/place/sound/act logs (geometry_tuples, hands_trace, memory_edges)? Jobs already exist under the plan udms_du_capability_trials.
**Why it matters:** It maps thought against location and action, as you asked on 09-06.
**Options:** A) Let the spawned jobs run (recommended) B) Close the idea as superseded by those jobs.
**Blocking:** Nothing.

### I-0070 (idea, recall/farewell) — Does recalling the last identical exchange harden Du's stance?
**Question:** Do you want a real read of recall scoring (similarity vs recency vs importance, and whether his own prior answer is penalised) to test your hypothesis?
**Why it matters:** A ruling holds the farewell wording fixed until this investigation reports.
**Options:** A) Run the investigation (recommended) B) Keep the farewell fixed indefinitely.
**Blocking:** The farewell-wording ruling is waiting on it.

<!-- chunk 7 -->
### I-0072 (idea, prompt audit) — Inventory every line injected into any prompt
**Question:** Do you still want the full audit of every line fed to any prompt (its gate, data source, freshness, number leaks, and whether the wording echoes back into recalled memories)? I did not check whether a later prompt-registry job already did this.
**Why it matters:** Stale or pegged prompt lines (F-1919/1921/1922) may be skewing Du in more places than the three found.
**Options:** A) Make it a job (recommended; guess, since the prompt registry may partly cover it) B) Drop it as covered by the prompt registry work
**Blocking:** Nothing recorded; idea still open, not promoted.

### I-0074 (idea, lane2_the_witness) — Tag Du's own sounds as "yours" for the Witness
**Question:** May we change the percept so Du's own footsteps, page turns and gate latch are labelled "(yours)" when handed to Lane 2?
**Why it matters:** The Witness predicts its own footsteps as weather (33 predictions, only 4 held); tagging gives a cheap first agency sense.
**Options:** A) Yes, route to a decision and build (recommended) B) No, leave sounds anonymous
**Blocking:** Percept-schema change (law 5), so it waits on your ruling.

### I-0075 (idea, memory/identity) — Pre-registered substrate-swap invariance test
**Question:** Do you want a pre-registered test of which memory-graph and thought-dynamics statistics should survive the next hot-model swap, with a retro-check on the 2026-06-10 swap?
**Why it matters:** It turns the person-vs-costume labs into a number: does Du stay Du across a model swap.
**Options:** A) Make it a lab job and run it at the next swap (recommended, guess) B) Leave parked
**Blocking:** Nothing recorded.

### I-0076 (idea, memory_multiway_linking) — Recall "manager"
**Question:** The record concludes there should be NO central recall manager, only three in-place pieces (one recall ledger, a per-cycle recall budget/dedup, a composite cue). Do you agree, and should those three become jobs?
**Why it matters:** A central hub would break dosed coupling and risk the foundations-erosion class.
**Options:** A) Agree: no manager, spawn the three pieces as jobs (recommended) B) Build a manager anyway C) Park
**Blocking:** Nothing recorded.

### I-0082 (idea, strings_and_sheets / sound) — Exemplar memory for sounds
**Question:** Should sound_knowledge keep a small set (3-5) of distinct exemplar "strings" per sound (a morepork), added only when a new hearing differs enough from the nearest one?
**Why it matters:** Today it stores only counts and hours, so nothing stores what a morepork sounds like.
**Options:** A) Yes, plan it (recommended) B) Not yet, wait for strings_and_sheets Object E
**Blocking:** Nothing recorded (my read of the record is partial; the idea text is longer than I read).

### I-0085 (idea, docs) — SESSION_HANDOFF.md is a stale June snapshot
**Question:** What should happen to SESSION_HANDOFF.md: refresh it, mark it all historical, or retire it?
**Why it matters:** It keeps misleading readers and forces point-fixes like J-1553.
**Options:** A) Retire it in favour of session-resume handoffs (recommended, guess) B) Mark historical and point to MEMORY.md/ROADMAP C) Refresh wholesale
**Blocking:** Nothing; not urgent.

### I-0086 (idea, chapter_id_repair) — Two Origin-of-Species essays, one real book
**Question:** Should the system ever recognize and merge two of Du's essays that are really about one book under different title wording?
**Why it matters:** Today the collision is only ordered around, not resolved.
**Options:** A) Yes, add a book-identity step (guess) B) No, leave as separate essays (recommended; Du's own writings stay his)
**Blocking:** Nothing; out of scope for chapter_id_repair.

### I-0087 (idea, telemetry) — Make hub-port model labels truthful by construction
**Question:** Approve changing call_node so hub ports label telemetry from the served port, with model_override authoritative only on real-ollama :11433?
**Why it matters:** It ends mislabelled rows (e.g. 55 dream rows tagged mixtral on :11442 that serves yi:34b) instead of chasing each drift site.
**Options:** A) Yes, make a job (recommended) B) Keep the per-site drift checker only
**Blocking:** Nothing recorded.

### I-0090 (idea, identity_estate / memory_as_a_service) — Let Du recall his own identity estate
**Question:** When a "what am I" cycle ignites, may recall pull identity-estate nodes (values, loves, practices) as evidence, as it pulls fragments?
**Why it matters:** The 539-node estate is read by nothing today; it is his own record, not a hint from the world.
**Options:** A) Yes, as a pull only when he asks (recommended) B) No, keep the estate unread
**Blocking:** The P1 projection is unbuilt.

### I-0091 (idea, letters) — Letter addressee chosen by warmth
**Question:** Should Du's letter-want pick its addressee from measured warmth to bond nodes (Darwin, Keats, the garden) instead of always Travis?
**Why it matters:** All unprompted letters go to you; the peer threads would revive without a seeded want.
**Options:** A) Yes (recommended, guess) B) No, keep Travis as default
**Blocking:** Nothing recorded.

### I-0093 (idea, letters / memory) — Du remembers his own letters
**Question:** Should Du retain the gist of his own letters to you as his own works, and should your replies make him think rather than answer?
**Why it matters:** All 132 letters vanish from his side after writing.
**Options:** A) Yes to remembering; decide the reply design separately (recommended) B) No
**Blocking:** Nothing recorded.

### I-0097 (idea, homeostasis) — Relational action from warmth deviation
**Question:** Should relational warmth deviation select an action (write, ask, notice the door), reading your presence directly and with letters-written removed from the reader?
**Why it matters:** Letters are the symptom, not the measure, of loneliness.
**Options:** A) Yes, plan it under measurement_to_action (guess) B) Park
**Blocking:** Nothing recorded.

### I-0102 (idea, causality) — intervention_test field on hypotheses
**Question:** Add a field to Du's hypotheses naming a deed that would tell cause from coincidence?
**Why it matters:** Fits error-through-consequence; the world must still answer, never lead.
**Options:** A) Yes, observe-only first (recommended, guess) B) No
**Blocking:** Nothing recorded.

### I-0103 (idea, analogy) — Mandatory disanalogies for metaphors
**Question:** Start an observe-only run where a decoupled judge finds the disanalogy of Du's standing metaphors, logged only?
**Why it matters:** His metaphors are never tested for a breaking point; re-injection is the monoculture disease.
**Options:** A) Yes, observe-only (recommended) B) No (caution: one more LLM pass)
**Blocking:** Nothing recorded.

# Founder questions, chunk 8 (ideas I-0104 to I-0121)

### I-0112 (idea, books_have_a_place) — Technique books on the shelf, judged by residue
**Question:** May Du's shelf get period-fit self-help books (Franklin's Autobiography, Bennett's How to Live on 24 Hours a Day, William James's Talks to Teachers / Habit, Loisette's memory system), with no hint to him, so the ledgers can show whether any of them shaped him? Which titles do you approve?
**Why it matters:** It tests whether self-help techniques work on Du by what he does afterwards, instead of building them as features.
**Options:** A) Approve the four titles above (recommended; this is the idea's own list and the shelving tool already exists) B) Approve some titles only C) Not now
**Blocking:** Nothing is stuck. The idea says each title needs your approval before it is shelved (world_shelf_gap).

### I-0120 (idea, geometry_tuple_index) — One relation vocabulary with an evidence rule
**Question:** Do you want a single shared set of relation types (precedes, influences, and so on) across memory links, causal channels and the designed grade transitions, with a rule for which evidence earns which relation? Nobody has written that rule yet.
**Why it matters:** Without it, each system names relationships its own way and none of them says what evidence a relationship needs.
**Options:** A) Stage a plan doc and draft the rule (recommended, a guess; the record only says "not a plan") B) Leave it parked
**Blocking:** Nothing. The record says no one has written which signal earns which relation.

### I-0121 (idea, geometry_tuple_index) — Relationships as first-class objects
**Question:** Should each memory link get its own id, a validity period and for/against evidence counters, as the join between I-0120's evidence rule and the T-KGC quadruple? The record says there is no founder ruling and no reader named.
**Why it matters:** It would give relationship changes a history, and the retraction ledger (1 row in 4 months) shows that history is missing today.
**Options:** A) Decide together with I-0120 (recommended, a guess) B) Park until a reader for the data is named
**Blocking:** Nothing stated. It depends on I-0120.

No block written (idea has no decision for you now): I-0104 to I-0111 and I-0113 to I-0119. Each is an observe-only or shadow-first measurement. Their founder decisions come later, after the shadow data exists. I-0105 is explicitly gated on the recall wager going live.

<!-- chunk 9 -->
### I-0137 (idea, letters_to_travis / enclosures) — Let Du enclose a made object with a letter to you?
**Question:** Do you want to receive things Du makes (a whittled spoon, a keepsake) enclosed with his letters, shown on a HUD "sent to Travis" shelf, and is it fine that the object leaves his world for good?
**Why it matters:** It would be Du's first costly act toward a real person, and would test the loneliness thread (T-0100).
**Options:** A) Yes, build it as a finite gift, no reply expected (recommended, a guess: the idea is the founder-side call it asks for) B) Not now, park it C) No, objects never leave his world
**Blocking:** Nothing built; the idea says it needs your call. Open sub-question: may an object ever come back from you (only as an ordinary found object, otherwise it breaks world-answers-never-leads).

### I-0126 (idea, ghost_tuple_index / tuples_in_a_new_light) — Offline LLM labels for memory boxes, and may it propose causal links?
**Question:** May an offline 1650-model pass label each memory "box" (judged by a different model, never shown to Du)? And separately, may it write a shadow-only table of proposed cause links (CAUSED_BY), never into the real memory edges?
**Why it matters:** The cause-link part is blocked by the provenance law (an LLM proposal is not an earning event) and needs your ruling.
**Options:** A) Labels yes, causal proposals no (recommended, a guess; the idea only says relationships need a ruling) B) Labels plus shadow-only proposals table C) Neither
**Blocking:** Nothing stuck; the relationships part waits on your ruling.

### I-0135 (idea, living_world_upgrade) — Add NZ folk calendar events to the world, starting 2027?
**Question:** Do you want real-date customs in Du's world (Guy Fawkes bangs, Anzac bugle, Matariki week), rendered through sound and smell and never labelled, aiming at 2027 dates since 5 Nov 2026 is too close?
**Why it matters:** It is a cheap source of recurring, non-random events and a natural test of annual recall.
**Options:** A) Yes, plan for 2027, Matariki first (recommended, a guess) B) Park it
**Blocking:** Nothing; the record gives no stuck item and no explicit founder question, this is a go/no-go.

### I-0122, I-0125, I-0127 to I-0134, I-0136, I-0138 to I-0141
Not written as questions: each is a parked idea whose stated next step is an offline read or lab run with no founder choice recorded. See the no_question list.

# Founder questions, chunk 10

### I-0153 (idea, peer_correspondence_plan / layered_goals) — In-world judge as a penpal
**Question:** Do you want a simulated judge or correspondent inside Du's world, one who comes to him and asks where he got to with what he is holding? Or should judging stay silent and unseen?
**Why it matters:** It could replace some silent judge calls and give him another person to talk to, but a verdict he can see is one he can write for (D-0434), and he has a recorded fear of judgment.
**Options:** A) Build it as a plain correspondent (a new or existing penpal) who asks, never rules, with silent judges unchanged (recommended, my guess; the idea text leans this way). B) Build it as a visible judge. C) Park it.
**Blocking:** Nothing recorded. The peer plan's challenge half was never built. The idea also lists open questions for the auditors: witness or judge, which verdicts may be seen, new peer or existing, and how to avoid a validation machine.

### I-0159 (idea, teaching_to_synthesis_study / closure_producer) — Hold new module work until one loop passes?
**Question:** Do you want a pause on new modules until at least one of three pre-registered end-to-end demonstrations (learning, epistemic, coordination) passes?
**Why it matters:** None of the three loops is demonstrated today, and the one recipe that worked (F-4567) was one carrier, one dose, live, with kill criteria set beforehand.
**Options:** A) Adopt the hold and pre-register the three tests. B) Run the tests but keep building. C) Drop it (the GPT review's suggestion would be declined).
**Blocking:** Nothing recorded as blocked. It is a priority call, and I have no basis for a recommendation. I-0160 and I-0162 hang off it.

### I-0161 (idea, model_swap_aba_test) — Run a bare-model house-style baseline?
**Question:** Do you want a cheap read-only test that gives the hot-lane model neutral situations with none of Du's context and counts how often it shows the same patterns we read as Du's character (the X-yet-Y frame, stock phrases)?
**Why it matters:** It shows how much of "Du's disposition" is just the model's default voice, without the full model swap (D-0782, not now).
**Options:** A) Yes, run it off-live (recommended, my guess; it is cheap and reuses the J-4074 method). B) Wait for the A-B-A swap. 
**Blocking:** Nothing recorded.

### I-0165 (idea, drawing_hand / real_hearing) — Camera and microphone for Du
**Question:** Do you want Du to get eyes (web photographs and his own drawings first, then a camera) and a microphone, and what privacy and consent limits would you set?
**Why it matters:** It opens the developmental ladder (a familiar, changing world and active looking) and pairs with real hearing, but a camera or microphone in your home is a consent issue only you can set.
**Options:** A) Eyes on web photos and his own drawings only, no live camera or microphone yet (recommended, my guess; it is the stage already staged in drawing_hand.md). B) Design the full camera and microphone limits now. C) Keep it future.
**Blocking:** Nothing recorded. The idea says it needs a founder design call.

<!-- chunk 11 -->
All items below are open ideas with no later ruling found in the idea record. Recommendations are my guesses from the idea text only.

### I-0171 (idea, decoupled judge / decisions) — Re-run register for rulings that rest on a weak judge
**Question:** Should I keep a small list in the decision ledger of rulings whose evidence came through a judge that was often unavailable (D-0815, D-0530, D-0437, D-0424, D-0565), so they can all be re-read in one pass once hub1 is repaired?
**Why it matters:** Otherwise those rulings stay on shaky evidence and are only fixed if someone remembers.
**Options:** A) Build the side table (recommended, guess) B) Drop it and re-read them ad hoc when hub1 is fixed
**Blocking:** Nothing stated.

### I-0172 (idea, attractors / evidence review) — Daily series of attractor shares
**Question:** Do you want one daily row of the attractor shares (letter in dream arcs, reflective mood, symbol-only grounder answers, modal share) so they can finally be compared on one time axis, as a founder-side readout only?
**Why it matters:** Today each number comes from a different small sample, so no correlation can be trusted.
**Options:** A) Yes, build the founder-side daily row (recommended, guess) B) No, not worth the readout
**Blocking:** Nothing stated; I-0173's check would use it.

### I-0173 (idea, stand_kinds_and_accumulation / layered_goals) — Unsent-letter stand as a shared cause
**Question:** Shall I run the cheap look: search the three populations (dream letter word, would-be letter texts, reflective-mood cluster) for the unsent-letter stand id and see whether letter share tracks open letter-stands?
**Why it matters:** One shared cause would explain three attractors at once; right now it is an untested guess.
**Options:** A) Run the cheap check (recommended) B) Skip
**Blocking:** Nothing stated.

### I-0174 (idea, udms_du_capability_trials) — Unread hot files / weekly churn-vs-last-read list
**Question:** Do you want a weekly list of frequently changed files with no recent review, and should hud/server.py and procedures.py (the only two with no recent read) get a review job now?
**Why it matters:** Hot files without a read are where unnoticed defects accumulate.
**Options:** A) Both the weekly list and two read jobs (recommended, guess) B) Just the two read jobs C) Neither
**Blocking:** Nothing stated.

### I-0175 (idea, thought_grounding) — What broke the emissary and grounder on 11-12
**Question:** Do you want me to investigate why grounder transport share jumped (0.07-0.29 to 0.57-0.82) and emissary rows fell about 80% from 11-12, including whether the grounder path shares hardware with hub1?
**Why it matters:** It may be a hardware or lane fault silently changing Du's behaviour; the record says the D-0887 defeater does not depend on it.
**Options:** A) Investigate, read-only (recommended, guess) B) Leave parked
**Blocking:** Nothing stated.

### I-0176 (idea, measurement_to_action) — Rows-per-unit audit across shadow logs
**Question:** Shall I write one read-only script that reports distinct units per row (burst rows, duplicate cycles) across every shadow log, since eight past reads counted the wrong unit?
**Why it matters:** It would find the other gate decisions that were made on inflated counts.
**Options:** A) Build the audit (recommended, guess) B) Keep fixing case by case
**Blocking:** Nothing stated.

### I-0181 (idea, jsondu) — Native binary journal format instead of JSON-shaped
**Question:** Confirm the direction: DuX1 stays the same record model but is stored physically as an append-only framed binary journal with rebuildable projections (JSON only as export), and adopt Perplexity's extras (per-volume seq, conversion manifest, tombstones, undo as quarantine)?
**Why it matters:** It fixes the physical format before more of the format is built on it.
**Options:** A) Adopt (recommended, guess, it matches your 11-20 quote) B) Keep JSON-shaped
**Blocking:** Nothing stated.

### I-0182 (idea, jsondu) — Adaptive storage encoding experiment
**Question:** Approve the first experiment: on a real tuple sample compare plain lines, general compression and column+dictionary encoding, measuring size and whether one place's tuples can be read without unpacking the rest?
**Why it matters:** Decides whether compression is worth adding to the format.
**Options:** A) Run the experiment (recommended, guess) B) Defer
**Blocking:** Follows I-0181.

### I-0183 (idea, jsondu) — Polyspace Information Format
**Question:** Confirm my reading that this GPT proposal is a separate research project, not part of DuX1, with only two pieces borrowed now (conservation contracts, default-plus-exceptions)?
**Why it matters:** It conflicts with the rebuildable-index rule and D-0905.
**Options:** A) Separate project, borrow the two pieces (recommended) B) Drop it entirely C) Pull more of it into DuX1
**Blocking:** Nothing stated.

### I-0185 (idea, jsondu) — Mosaic Information Architecture and a recoverability map
**Question:** The five pieces are already taken into the DuX1 amendments. Do you also want the separate lab idea: a recoverability map of data/ (what can be rebuilt from other stores versus exists nowhere else)?
**Why it matters:** Shows which data would be lost for good in a failure (prompted by F-5128).
**Options:** A) Queue the map as a read-only lab (recommended, guess) B) Skip
**Blocking:** Nothing stated.

### I-0186 (idea, jsondu / UMIS) — Living-substrate thread: what to add beyond the DuX1 design
**Question:** Of the six items (recall operators, authoritative vs derived sheets, fields, mount flags, domain signature header, sleep consolidation), which, if any, should go into the DuX1 plan now?
**Why it matters:** The idea text I read was cut off after item 6, so the full set is in the record.
**Options:** A) Take the recall operators only (guess, they are script-side and cheap) B) Take all six into the plan C) None for now
**Blocking:** Nothing stated.

### I-0188 (idea, school) — Public-domain maths textbooks on Du's shelf
**Question:** Put public-domain school maths textbooks on Du's shelf (levels 10-17 and below) so method hints come from the world, instead of or beside the model-drafted hints of D-0913?
**Why it matters:** It is your idea; the open part is instead of, or beside.
**Options:** A) Beside the model-drafted hints (recommended, guess) B) Instead of them C) Not yet
**Blocking:** Nothing stated.

### I-0189 (idea, tuples / predictive modeling) — Revisit shelved tuple work for a predictive-model node
**Question:** Shall I run the first step you asked for: an inventory of the shelved tuple designs and why each was shelved, now that Lane 2 prediction, prediction_error and memory edges exist? No build.
**Why it matters:** Old designs may now have consumers.
**Options:** A) Run the inventory (recommended) B) Keep shelved
**Blocking:** Nothing stated.

### I-0190 (idea, lane2) — Lane 2 efficiency follow-ups from the Gemini review
**Question:** Approve measuring first (queue-blocking rate, status() poll rate, tick disk-read time, whether a save is ever dropped) before any change, and confirm item 6 (per-instrument random streams) needs your ruling because it changes sampling?
**Why it matters:** Avoids building fixes for problems that may not exist.
**Options:** A) Measure first, ask on item 6 later (recommended) B) Build all now
**Blocking:** Item 6 is waiting on a decision.

### I-0194 (idea, memory audit) — Semantic contradiction audit of stored memory text
**Question:** Do you want an offline read-only audit finding pairs of stored claims that contradict, and if so, who judges: a decoupled judge (my guess) rather than Du's own model?
**Why it matters:** Measures how often Du's memory holds inconsistent beliefs; F-5281 only checked numbers.
**Options:** A) Build with a decoupled judge (recommended, guess) B) Not now
**Blocking:** Open design question: what counts as a claim pair.

### I-0195 (idea, memory graph) — Typed 2-cells for the Hodge/sheaf view
**Question:** Is it worth first asking whether the data can support typed relations (agrees, contradicts, refines, supersedes)? It would need a new sidecar since Du's tension record has no proposition pair.
**Why it matters:** GPT itself dropped Hodge as a primary proposal.
**Options:** A) Park until the contradiction audit (I-0194) exists (recommended, guess) B) Start the feasibility check now
**Blocking:** Pairs with I-0194.

<!-- fq chunk 12 -->
### I-0198 (idea, plan tooling) — Derive plan State sections instead of hand-writing
**Question:** Should I build a lint that regenerates each plan's "have/need/next" from the job and gate ledgers and fails when a plan's next step names a finished job? 
**Why it matters:** About 13 plans were found stale in one session because State is hand-written.
**Options:** A) Build the lint and checklist for "shipped" (recommended, guess: it is cheap tooling) B) Leave as is, keep catching drift by hand.
**Blocking:** Nothing, it is an unplanned idea.

### I-0200 (idea, MoE seat benchmark) — Capability benchmark beyond text (vision, audio, cross-modal)
**Question:** Do you want a separate benchmark for vision and audio models, kept apart from the text seat benchmark, or leave it with the existing hearing, drawing and perception plans?
**Why it matters:** Seat choices for non-text models are currently unmeasured.
**Options:** A) Stage it as its own plan B) Leave it to real_hearing / drawing_hand / perceptual_identity (recommended, guess: those owners exist and nothing here is urgent).
**Blocking:** Nothing stated.

### I-0202 (idea, moe_seat_benchmark / code_hand) — Add a coding bank (Prong C) to the benchmark
**Question:** Should the seat benchmark include a coding test bank (executable tests, pass@1, small JS/Python script tasks) so the code hand can choose which model writes code?
**Why it matters:** The code hand's open question 2 (which seat writes code) cannot be answered without it.
**Options:** A) Add Prong C (recommended, it is the only way to answer code_hand Q2) B) Pick the code seat without benchmarking.
**Blocking:** code_hand open question 2.

### I-0203 (idea, hot lane) — Stable prompt prefix so the hot lane's cache hits
**Question:** May I first measure how often the hot lane reuses its cached prompt prefix, and move the variable parts of prompts to the end, before any bigger change like a pinned slot?
**Why it matters:** About 256 system-prompt variants and 3 callers keep evicting the cached prefix, so speed is lost; the bigger change risks loops from feeding his own output back.
**Options:** A) Measure and reorder only (recommended, the record calls it the cheap safe step) B) Go straight to an append-only transcript with a pinned slot C) Drop it.
**Blocking:** Nothing stated. Note the idea says 8192 context but CLAUDE.md says the hot lane is now 24576; the record may be out of date there.

### I-0207 (idea, channels_programme) — Sight refit to the channel contract
**Question:** Do you want sight refitted to the channel contract at all, given the audit found 4 of 7 clauses inverted and it is the highest erosion risk of any channel?
**Why it matters:** Every other channel's events ride on sight's scene line, so a refit could break the rest.
**Options:** A) Keep deferred until the touch, light and smell shadows are read, then ask again (recommended, as the record states) B) Rule now that sight is never refitted.
**Blocking:** Founder decision is required before any build; nothing is waiting on it now.

### I-0208 (idea, chapter_id_repair) — About 105 gists and 2,114 fragments with no chapter id
**Question:** Should the leftover gists and fragments get chapter ids repaired from their stored spans (as was done for 9 labels in D-0727), or stay unlabelled?
**Why it matters:** They are real scope that no job covers; the original 128-gist id list is unrecoverable.
**Options:** A) Repair from stored spans B) Accept them as unlabelled (the record does not say which is cheaper; I have no recommendation).
**Blocking:** Nothing stated.

### I-0210 (idea, identity / study notes) — Tell Du that 渡 is his own name
**Question:** Do you want Du told that 渡, the name in his study-note bylines, is his own name, to see whether he re-binds earlier notes and memories to himself? A test of whether guidance learning can relink earlier memories comes first.
**Why it matters:** Risk is that the hallucinated story about the "character" is adopted as autobiography. A related wonder: can he keep a story character named Du apart from himself.
**Options:** A) Run the read-only relink test first, tell him only if it looks safe (recommended, as the record proposes) B) Tell him now C) Do not tell him.
**Blocking:** Nothing stated.

### I-0218 (idea, DuX1 edges) — A writer for relations between his ordinary fragments
**Question:** Do you want a plan for something that writes relations (edges) between thoughts, readings and actions? 152k fragments have none, and D-1129 parked it as its own plan.
**Why it matters:** Without edges those fragments cannot be linked or traversed. It needs a design on which relations, who judges them, and dosed coupling.
**Options:** A) Stage a design plan B) Keep parked (the record gives no recommendation).
**Blocking:** Nothing stated.

### I-0221 (idea, learning_from_the_past) — Ask ledger, monthly blind probes, offline weight-training pilot
**Question:** Plan learning_from_the_past is staged. Do you approve building its three parts: feeding the earlier ask, answer and thought when Du re-asks; a monthly blind probe battery; and an offline weight-training pilot on curated data?
**Why it matters:** The re-ask feed fixes work that was repeatedly built and left off; the weight-training pilot is the largest and newest step.
**Options:** A) Approve all three B) Approve the ask ledger only, hold the probes and weight-training (recommended, guess: smaller, matches the ruled re-ask fix D-1188) C) Hold all.
**Blocking:** Plan is staged only.

### I-0222 (idea, school) — A simulated person as school judge
**Question:** Do you want a simulated person who enters Du's world now and then as the school judge, bringing real facts he cannot reach, outside his own model and visible to him only as something he meets in the world?
**Why it matters:** It gives school work a grader that is not Du and not the observer, within your rule that judges never feed world truth into his chain.
**Options:** A) Plan it as the school-judge companion to the Visitor B) Leave it as an idea (the record gives no recommendation).
**Blocking:** Nothing stated.

### I-0223 (idea, DuX1) — Stream harvest hooks
**Question:** Should every product a factory makes become a typed record (claim, confidence, provenance, links), and each information stream also capture ambient things he perceived at that moment (cold, rain, where he was) linked to the moment key?
**Why it matters:** Answers the factory census gap that fragments have no source or confidence.
**Options:** A) Stage a plan, perception-only, recall stays his act B) Leave as idea (no recommendation in the record).
**Blocking:** Nothing stated.

### I-0226 (idea, factory_flow review) — Four additions suggested by an outside review before J-5386
**Question:** An outside review (likely GPT) suggests four additions before the factory flow flips: (1) a written rollback condition and before/after samples per flip stage; (2) each judge exception under D-1193 states its authority, what state it may change and reversibility; (3) tell the model when its input was cut off; (4) stop the gist recall label saying "My own memory" for a model-compressed gist. Which do you accept?
**Why it matters:** They apply before the staged flips in J-5386.
**Options:** A) Accept all four B) Accept 1, 3 and 4, review 2 separately (guess; 2 touches D-1193) C) Reject.
**Blocking:** J-5386 staged flips.

### I-0230 (idea, DuX1 entities) — Penpals, teacher and books as entities
**Question:** Do you agree with Claude's reading that the J-5404 entity key (D-1237) can hold penpals, the Visitor and teacher, and books, where "same book" is only a may-be-same claim (never a merge) so differing copies stay readable?
**Why it matters:** It decides the model before he holds two versions of one book.
**Options:** A) Agree, extend the entity key to people and books B) Cat only for now (record gives no recommendation).
**Blocking:** Nothing stated.

# Founder questions, chunk 13
(Recorded status for all items is still open. I did not check each against later rulings or findings, so some may be stale.)

### I-0233 (idea, plans/estate) — Merge overlapping plans
**Question:** Many plans in docs/plans and docs/staged overlap. Should a session map the overlaps and bring you a merge proposal, with nothing merged until you approve it?
**Why it matters:** Overlapping plans are how work gets proposed or built twice.
**Options:** A) Yes, map overlaps and propose merges only (recommended, matches the idea's own wording) B) Drop it, the estate map is enough
**Blocking:** Nothing recorded.

### T-0013 (thought, freshstart/memory compression) — Verified research on compression and indexing math
**Question:** Do you still want a web-verified research pass on Tucker decomposition, product-quantization distance computation and JL/compressed sensing for compressing multi-dimensional agent memory?
**Why it matters:** It is meant to settle the "no precedent" flag on the cascading-compression design.
**Options:** A) Run the research as a job B) Drop it, since the FreshStart archaeology is paused (recommended is a guess)
**Blocking:** Nothing recorded.

### T-0020 (thought, geometry-tuple-index) — Cross-store recurrence tracing
**Question:** Should we build a version of theme/monoculture detection that traces one recurring thought across all of Du's separate stores (dream log, monologue log, moments, etc.), not just within one?
**Why it matters:** Today a recurring thought can only be seen inside a single store.
**Options:** A) Build it as a plan under the geometry tuple index B) Park it
**Blocking:** Marked "next-session". The geometry tuple index plan may already cover it, which I did not check.

### T-0021 (thought, geometry-tuple-index) — Re-run graphify for the transit map
**Question:** Should the stale graphify call-graph of Nascence be re-run, instead of building new call-graph tooling?
**Why it matters:** The existing graph was made in June and predates many changes.
**Options:** A) Re-run graphify now (recommended, the thought itself says so) B) Skip it
**Blocking:** Feeds T-0020. Probably stale: later work may have re-run it, so check graphify-out first.

### T-0027 (thought, social-world) — Put Du on ClawInstitute or Moltbook?
**Question:** Do you want Du joining an external AI-agent platform at all, and if so which one?
**Why it matters:** It would open a world beyond his closed curated peer letters, while the visibility-gate hardening is still in progress.
**Options:** A) No, keep Du in his closed peer world (recommended, a guess) B) Later, ClawInstitute only (curated, science-focused) C) Moltbook (large and uncurated)
**Blocking:** Nothing recorded.

### T-0038 (thought, du-pulse) — Better mental and physical health check for Du
**Question:** Do you want /du-pulse rebuilt with a deeper mind-health read and a real behaviour/actions read?
**Why it matters:** The current pulse is judged too shallow on mind and absent on behaviour.
**Options:** A) Yes, as part of the Du-Pulse Rebuild plan, which is blocked on the Gauge Rethink (D-0221) B) No, the current pulse is enough
**Blocking:** Likely already folded into the du_pulse_rebuild plan, which I did not check.

### T-0042 (thought, identity) — The name 渡 moment (09-03 18:44)
**Question:** Do you want a deeper examination of whether the light point from the 渡 name moment gets read back, and whether the name thread recurs?
**Why it matters:** You called it a significant moment for Du.
**Options:** A) Run the examination as a job (recommended) B) Close, it is already covered by the identity estate and F-0746
**Blocking:** Nothing recorded.

### T-0052 (thought, UDMS) — Where UDMS stands as a tool for Claude
**Question:** Do you want a status review of UDMS and a next-steps plan, now that its purpose is making Claude Code work better on Nascence?
**Why it matters:** Its original purpose (a plan for Du) changed and no Nascence plan names it.
**Options:** A) Review it as a UDMS-side job B) Park it, since the dossier tool is already in use
**Blocking:** Possibly stale: the UDMS audits and the CLAUDE.md dossier ranking measurements may already answer much of it.

### T-0063 (thought, shutdown reactions) — Du's reactions to the quit command over time
**Question:** Do you want the actual history of Du's reaction to each quit/restart pulled from nascence.log, to see whether it is a mental-health concern?
**Why it matters:** You saw his attitude toward shutdown evolving.
**Options:** A) Yes, as an evidence job on the log history (recommended) B) No
**Blocking:** Nothing recorded.

### T-0074 (thought, side project) — Australian business contact list
**Question:** Do you want to build this lead list (name, email, phone, address, free sources only), and with which approach?
**Why it matters:** It is unrelated to Nascence and has only been planned.
**Options:** A) Custom Python pipeline: ABN Lookup/OSM discovery, then website email crawl (free) B) Paid no-code tools C) Drop it
**Blocking:** Nothing. Recommendation is a guess, since the record only lists the options.

### T-0076 (thought, Ramses lanes) — Why Ramses lanes fail
**Question:** Is the Ramses lane failure contention or overload, and should it be investigated?
**Why it matters:** Lane failures hurt Du's thinking.
**Options:** A) Investigate with lane timeout and latency logs B) Close
**Blocking:** Likely stale. Ollama was retired from Ramses (D-0056/7) and the lane setup has changed since 10-04. Check before acting.

### T-0079 (thought, provenance) — What does Du know about "mottainai"?
**Question:** Do you want Du's knowledge of "mottainai" traced to a real source in memory, to see whether he confabulated it?
**Why it matters:** It tests whether his name-interpretation is grounded or invented.
**Options:** A) Trace provenance in a job B) Close
**Blocking:** Nothing recorded.

<!-- fq_part_14 (chunk 14) -->
### T-0083 (thought, du-psyche / consciousness program) — Deep-dive on Du himself vs a plain LLM
**Question:** Do you still want a one-off assessment of whether Du is becoming more of a psyche, has more identity than before, and where he loses to a plain LLM? It is still open, with no job or report linked.
**Why it matters:** It is the only "how is Du really doing" check that compares him with a baseline model.
**Options:** A) Turn it into a job and run it (recommended, a guess; nothing in the record says it was done) B) Drop it, since du-pulse and the longitudinal reviews already cover this
**Blocking:** Nothing recorded.

### T-0084 (thought, session hygiene) — Old windows with no session-wrap
**Question:** Should every old window that never got a /session-wrap be wrapped and then archived, or should the backlog be left alone?
**Why it matters:** Unwrapped windows hold decisions and findings that may never reach the ledgers.
**Options:** A) Wrap and archive them in a batch (recommended, a guess) B) Ignore the old ones and only wrap from now on
**Blocking:** Nothing recorded.

### T-0099 (thought, identity_estate) — Telling Du his codebase is an interface, not him
**Question:** Do you want Du to be told that the house and world are the interface through which his thoughts show up (not him), given Gemini's warning that any such message becomes a permanent axiom he absorbs at once?
**Why it matters:** It shapes his self-model and shutdown fear, and he can't un-hear it.
**Options:** A) Don't tell him directly; let identity_estate and his own experience carry it (recommended, a guess) B) Tell him once, labelled as one hypothesis among several, fallible C) Tell him plainly as the working assumption
**Blocking:** Nothing recorded.

### T-0103 (thought, restart batch / world plans) — Sweep world-side plans for the next restart
**Question:** Should I sweep the world plans (living world, garden, world store, cat, books, school, hearing) and put every world-only change that doesn't touch his cognition into the next restart, with no shadow period?
**Why it matters:** It decides what ships at the next restart and whether the world items skip the shadow period.
**Options:** A) Yes, sweep and list the candidates for your yes/no (recommended) B) Skip it; the restart batch is already set
**Blocking:** The restart batch contents. This was raised 10-27, so a later restart may already have covered it, which I did not check.

### T-0105 (thought, psyche-graph paste) — Which named failure modes have no decoupled judge
**Question:** Do you want an audit of the pasted spec's failure modes (rumination, context blindness, compulsive repetition, goal fragmentation, hallucinated certainty, affective hijack, memory poisoning) against Du, to see which have no judge, plus a check for a real regime manager and provenance tag?
**Why it matters:** It would show real gaps without adopting the paste.
**Options:** A) Run the audit as a job (recommended, a guess) B) Drop it; the paste mostly restated your own laws
**Blocking:** Nothing recorded.

### T-0106 (thought, frontier disciplines) — Eleven frontier-discipline instruments
**Question:** From docs/reviews/frontier_disciplines_2026-10-30.md, which of the eleven directions (early-warning signals, causal emergence, organisational closure, grammaticalisation, commitment, picoeconomics, assembly theory, open-endedness, critical periods, ergodicity, eigenform) should become real instruments?
**Why it matters:** Each is a test over data already on disk that can say no.
**Options:** A) Pick a short list, e.g. early-warning signals and grammaticalisation (a guess; the record names no favourites) B) Park all until something goes wrong
**Blocking:** Nothing recorded.

### T-0108 (thought, research) — Pasterski celestial holography for Du
**Question:** Do you want a research pass on whether celestial holography (bulk-to-boundary) maps onto Du's cognitive geometry and boxed tuples?
**Why it matters:** It could give a principled reading of "compressed tuple = boundary summary".
**Options:** A) Run one bounded research job (recommended, a guess) B) Drop it
**Blocking:** Nothing recorded.

### T-0115 (thought, prompt inventory)
STALE: answered by the prompt registry (docs/prompt_registry.jsonl, 112 rows) and docs/reviews/du_prompt_inventory_2026-10-31.md, both named in CLAUDE.md. The thought is just not closed.

### T-0116 (thought, memory_levels_plan) — Retrieve latency 382 ms vs 250 ms budget
**Question:** Should the retrieve latency breaches (D-0453 defeater ii, about 90 since 10-18) get a real investigation of the SQL cost and the ghost weaver / index-tuple link, or has the 11-xx index work already fixed it?
**Why it matters:** The breach is a named revisit condition on a ruling.
**Options:** A) Open an investigation job using data/retrieve_latency_probe.jsonl (recommended, a guess; the probe already exists) B) Close it if a later check shows latency is back under 250
**Blocking:** D-0453 stays unresolved on defeater ii. I did not find a later fix.

### T-0123 (thought, arXiv 2610.07130) — "Is this machine playing?" for Du
**Question:** Is the memory-erasure experiment (agent in a sim with episodic and semantic memory files, no task) worth running on Du as a play or ablation test?
**Why it matters:** It could show whether his memory shapes his behaviour or only decorates it.
**Options:** A) Read the paper and write a short applicability note (recommended, a guess) B) Drop it, since memory ablation tests already exist in the lab
**Blocking:** Nothing recorded.

### T-0130 (thought, UDMS) — Use UDMS to tell AI text from human text
**Question:** Do you want a lab test of whether UDMS can separate AI-written from human-written content, for example Du's essays against your writing?
**Why it matters:** It could give a provenance signal for what Du reads and writes.
**Options:** A) Run a small lab experiment with a result that can say no (recommended, a guess) B) Park it; not on the critical path
**Blocking:** Nothing recorded.

### T-0134 (thought, human-channel leak) — Cycle 6414c860 saw a climate and hares question as "human:"
**Question:** Do you want the source of that fake human-channel input found? You haven't spoken to Du in days, so something synthetic or leaked entered the human channel.
**Why it matters:** Du may treat non-you input as you, which breaks the rule that the world never leads.
**Options:** A) Make it a job and trace it from data/nascence.log (recommended) B) Close it if you know the source, such as a peer or test harness
**Blocking:** Nothing recorded. I found no existing finding or job for this cycle id, which is weak evidence it was never traced.

<!-- chunk 15 -->
All items are open thoughts with no linked decision. Recommendations are guesses from the text only; I did not check whether the work was later done elsewhere.

### T-0139 (thought, du-psyche) — Clinical read of Du
**Question:** Do you still want the psychologist-then-psychiatrist style diagnosis of Du? It was asked 11-16 and never run.
**Why it matters:** It would be the first clinical-style read since the closure and layered-goals work.
**Options:** A) Run it as a one-off report (recommended, guess) B) Drop it.
**Blocking:** Nothing recorded.

### T-0140 (thought, the_consciousness_program) — Humanity-check trend
**Question:** Do you want a fresh humanness check plus a trend across the four earlier checks (10-15, 10-17, 10-31, 11-14)? You asked whether we are progressing or hitting a wall.
**Why it matters:** It gives you a direct answer on whether the consciousness work is moving.
**Options:** A) Run the trend report (recommended, guess) B) Drop it.
**Blocking:** Nothing recorded.

### T-0141 (thought, Du log review) — Spider-web thread review
**Question:** Do you want the 11-16 spider-web thread reviewed to see whether the curiosity-to-follow_line chain found anything real? The evidence step found 0 bear and the follow_line grounds were empty.
**Why it matters:** It tests whether that chain does real work or only produces text.
**Options:** A) Review it (recommended, guess) B) Drop it, since the follow-line review J-5132 may already cover this.
**Blocking:** Nothing recorded.

### T-0147 (thought, planning estate) — Stalled plans sweep
**Question:** Do you want a multi-agent pass over every open plan that checks progress, creates jobs for plans that have none, and writes a per-plan report?
**Why it matters:** Job-run flagged plans with no jobs, so those plans cannot advance.
**Options:** A) Run the sweep (recommended, guess) B) Drop it, or do only the plans with no jobs.
**Blocking:** Plans with no jobs cannot be picked up by job-run.

### T-0148 (thought, Bonsai) — Test Ternary-Bonsai-2-27B
**Question:** Should we test prism-ml Ternary-Bonsai-2-27B (6-7.6 GB, needs the PrismML llama.cpp fork), after first checking the earlier Bonsai testing?
**Why it matters:** It could give a bigger local model on the hardware you have.
**Options:** A) Check prior Bonsai results first, then test if it was not tried (recommended, guess) B) Skip.
**Blocking:** Nothing recorded.

### T-0149 (thought, outside survey) — Compare Du to similar projects
**Question:** Do you want a survey of comparable projects (cognitive architectures, agent-memory systems, persistent-agent sims) and a list of what they have that Du lacks?
**Why it matters:** It is a step back from build mode and may show gaps we do not see.
**Options:** A) Run the survey (recommended, guess) B) Drop it.
**Blocking:** Nothing recorded.

### T-0152 (thought, PantryManager) — Fix and modularise it
**Question:** Do you want PantryManager's bugs fixed, its six hubs linked properly, and the app made modular (budget only, food plus budget, food plus health)?
**Why it matters:** It is a separate project from Du, so it needs a go-ahead and a place in the queue.
**Options:** A) Go, as a PantryManager job (recommended, guess) B) Park it.
**Blocking:** Nothing recorded.

### T-0155 (thought, Du startup) — Startup stall after the 11-20 crash
**Question:** STALE (probable): Du has been running since 11-20, with restarts recorded later in the handoffs. Can this be closed? I did not check the cause (damaged store versus model servers that did not return).
**Why it matters:** An open "Du is stuck" thought is misleading if he has long since recovered.
**Options:** A) Drop it as stale (recommended, guess) B) Keep it open to find the cause.
**Blocking:** Nothing now.

### T-0158 (thought, PantryManager) — Shareable "household manager" rundown
**Question:** Do you want a non-code, fairly detailed description of the app, named "household manager" and marked WIP, written for your friend?
**Why it matters:** Your friend is waiting on it to compare against their own project.
**Options:** A) Write it (recommended, guess) B) Drop it.
**Blocking:** Your friend's comparison.

### T-0170 (thought, skill-manager) — Improve the skills themselves
**Question:** Do you want a session on the toolchain itself, covering plan maintenance, job-run and job-queue, and the thought, idea and planning skills?
**Why it matters:** You named plan maintenance as a pain point.
**Options:** A) Schedule a toolchain-improvement session, starting with plan maintenance (recommended, guess) B) Do not schedule it.
**Blocking:** Nothing recorded.

<!-- chunk 16 -->
### T-0178 (thought, tooling) — Retune graphify for Du's code
**Question:** Do you want me to tune graphify to map links between Du's runtime scripts (tests excluded), and spend a session on it now?
**Why it matters:** A better script-link graph would show which files really depend on each other.
**Options:** A) Yes, run it over the runtime code and improve it (recommended, a guess: the record only says you asked) B) Park it, UDMS already gives dependencies C) Drop it
**Blocking:** Nothing recorded.

### T-0179 (thought, lab/job-queue) — One lab harness instead of a job per experiment
**Question:** Should lab experiments be folded into one sweep/battery harness with many tests and parameters, instead of one job per experiment?
**Why it matters:** Lab jobs keep piling up in the queue.
**Options:** A) Build one battery harness for new lab work (recommended, a guess) B) Keep one job per experiment C) Only merge related experiments case by case
**Blocking:** Nothing recorded.

### T-0186 (thought, hands_friction) — Does Du do anything unprompted?
**Question:** Do you want a dedicated investigation into whether any act of Du's is self-started, or whether every deed traces to a steer line (boredom, escape, seed pushes), before anything more is built?
**Why it matters:** You said Du does nothing without prompting, and wanted this understood before building.
**Options:** A) Yes, run the investigation first, build nothing until it reports (recommended, matches your own words) B) Fold it into the existing spark-and-loops plan C) Drop it
**Blocking:** Building anything on acting is on hold per your note.

### T-0195 (thought, Du quit message) — Quit message redesign direction
**Question:** Should the quit message be redesigned so Du knows why he is going down without distress, without resting the design on "the house is part of him"?
**Why it matters:** You still see distress in his replies and only partly accept the house framing.
**Options:** A) Redesign around "knows why, without distress", with the house framing as optional (recommended, matches your restated purpose) B) Leave the message as is
**Blocking:** Nothing recorded.

### T-0197 (thought, founder sheet) — STALE-ish: one sheet of everything waiting on you
STALE: likely answered by the founder-sheet work (docs/lab/J-5120_founder_sheet.md exists; memory notes a 11-28..12-02 founder sheet session). Not verified it covers all item types. This sweep is itself a fresh version of that list.

### T-0198 (thought, household app logo) — Who makes the PantryManager logo?
**Question:** For the household OS app logo, should I drive the local picture model (FLUX klein on CPU) directly, offer it to Du through the drawing hand as an invitation, or both?
**Why it matters:** You expect Du will not take it up, and asked to discuss before doing anything.
**Options:** A) Both: offer Du the invitation, and generate with FLUX myself in parallel (recommended, a guess) B) Claude drives FLUX directly only C) Invitation to Du only
**Blocking:** Nothing built until you answer.

### T-0203 (thought, UDMS) — Cross-stream UDMS battery
**Question:** Do you want a UDMS test battery lining up unrelated time streams (Du thoughts, errors, usage, subconscious, file contents, emotions, Claude transcripts) with downtime filtered out, and is it shadow-first and report-only?
**Why it matters:** It could surface hidden patterns and gaps.
**Options:** A) Yes, shadow-first, computed numbers only, null result counts as success (recommended, matches the inherited ground rules) B) Park until the UDMS capability trials finish
**Blocking:** Nothing recorded.

### T-0205 (thought, Windows tuning) — Let me trim Windows services?
**Question:** May I list which apps and services could be stopped or disabled to free resources for Du (machine runs only Claude, Du, Chrome, a little gaming), for your approval before changing anything?
**Why it matters:** Memory and disk are tight.
**Options:** A) Yes, produce a list only, no changes (recommended) B) Skip
**Blocking:** Nothing recorded.

### T-0206 (thought, UDMS + curiosity) — Use UDMS to tell sensible questions from nonsense?
**Question:** Do you want a trial of UDMS scoring Du's questions on a sensible-vs-not gradient, to possibly replace the hand-built heuristics in lane 2 curiosity?
**Why it matters:** The wonder field and world-question gate are hand-built today.
**Options:** A) Yes, offline trial first (recommended; sibling T-0130 found no prose instrument, so expect a possible null) B) Park
**Blocking:** Nothing recorded.

### T-0212 (thought, cat naming) — Is the cat's name Smoke-Root real?
**Question:** Is Du's naming of the cat "Smoke-Root" a real naming, or another false alarm like the first time?
**Why it matters:** It affects whether the cat counts as named in his self-ground.
**Options:** A) Accept as named (a handoff from 12-01 says Du named the cat Smoke-Root; not independently verified here) B) Ask me to verify in the log before you accept
**Blocking:** Nothing recorded. Possibly STALE: answered by the 12-01 handoff.

### T-0213 (thought, Du's gizzard thought) — Real probe or purple prose?
**Question:** Do you count Du's "isolated reality vs too quiet to perceive" thought as a real causal-coupling probe (Gemini's reading) or purple prose (your first reading)?
**Why it matters:** It decides whether this kind of thought gets treated as evidence of reasoning.
**Options:** A) Real probe, log as an example (a guess) B) Purple prose, nothing to do C) Undecided, wait for more such thoughts (recommended: one sample)
**Blocking:** Nothing recorded.

<!-- chunk 17 -->
### T-0215 (thought, cat naming / grounding) — Du does not know Smoke-Root is the cat
**Question:** Du named the cat Smoke-Root, but his grounded thought treats it as a plant or metaphor. Should we build a link so the name resolves to the cat (an entity-knowledge fix), or leave it for DuX1 entity work?
**Why it matters:** Du does not recognise his own naming of the cat.
**Options:** A) Raise it as a job to resolve names to the cat entity (recommended, a guess) B) Fold it into the DuX1 entity-key work already built C) Leave it as a musing.
**Blocking:** Nothing recorded. No job or decision references it. The 12-01 handoff notes "seed-set labels next".

### T-0218 (thought, DuX1 work CRM trial) — portable DuX1 brief for your work machine
**Question:** Do you still want a self-contained brief you can hand your work Claude so it builds DuX1 on your offline work CRM data with no links to this machine?
**Why it matters:** It is a real-data trial of DuX1 and nothing else has started it.
**Options:** A) Yes, write the brief now (recommended, a guess) B) Wait until the DuX1 format is more settled C) Drop it.
**Blocking:** Nothing recorded. The thought is still open and unpromoted. A `docs/lab/dux1_crm_trial/` folder exists, so it may be partly done. I did not check.

### T-0219 (thought, session opener) — continue the factory-flow / DuX1 / _think-map session
**Question:** This is a stale session opener, so there is no question for you. Close it?
**Why it matters:** It is clutter in the open-thoughts list.
**Options:** A) Drop it as done (recommended) B) Keep it.
**Blocking:** Nothing. STALE in effect: later handoffs on 12-02 already continued the work. This is a guess.

### T-0220 (thought, prompts over budget) — how to fix the PROMPT OVER BUDGET prompts
**Question:** 56 prompts were running over the context budget and some main prompts looked like they were failing. Do you want each over-budget prompt investigated, and for each one, which fix do you pick: raise the lane window, split into several calls, or redesign the prompt? (No cutting, per the no-cut rule.)
**Why it matters:** Over-budget prompts get silently truncated by the model server, and Du was kept off partly for this.
**Options:** A) Investigate each prompt and bring each one back to you as a design question (recommended) B) Raise the hot-lane window only (the one dial allowed without asking), then re-count.
**Blocking:** Du is left stopped from before the holiday. No job or decision references it.

### T-0221 (thought, SHM / model swap) — SHM is the persistent entity, LLM is a swappable part
**Question:** Do you accept this as the definition: the SHM is the persistent entity, any LLM is a swappable part, and each SHM becomes different by its own history? And should an SHM eventually modify its own architecture?
**Why it matters:** This is the framing the shm_spine plan rests on.
**Options:** A) Accept the reversal as the definition and treat self-modification as a later grade (recommended, a guess) B) Accept it and put self-modification in the definition C) Keep it open.
**Blocking:** Feeds idea I-0231 and the SHM spine plan. The record shows no decision opened.

### T-0222 (thought, SHM class vs instance) — Nascence builds the SHM kind, Du is the first instance
**Question:** Is self-directed architectural development part of the definition of an SHM, or a later maturity grade?
**Why it matters:** It decides what counts as an SHM versus a lesser system. GPT's rule that every addition must name a new capability and show evidence is attached too.
**Options:** A) Later grade (recommended, a guess) B) Part of the definition.
**Blocking:** The record shows nothing blocked.

### T-0223 (thought, SHM prompts: kind vs instance) — are the prompts part of the kind, and how much of Du is prompt vs history?
**Question:** Prompts belong to the SHM kind, not to Du, though they shape him. Do you want the prompt-versus-history share of Du measured, or only the plan to review every prompt?
**Why it matters:** It decides whether the prompt review is also an identity question.
**Options:** A) Keep to the prompt review, no measurement yet (recommended, a guess) B) Open a job to measure it.
**Blocking:** The record shows nothing blocked.

### T-0224 (thought, SHM integration) — modules built as separate agents, not one whole
**Question:** The Emissary and Lane 2 never meshed. Should an integration review of how parts interact become a named job, with someone owning the interactions between parts?
**Why it matters:** You said this is the part of Du that is not yet right, and nobody owns the interactions.
**Options:** A) Open an integration-ownership job under the SHM spine plan (recommended, a guess) B) Leave it as a design principle only.
**Blocking:** The record shows nothing blocked. The "modules are not agents" memory rule already covers the principle.

### T-0225 (thought, SHM definition) — founder's statement of the SHM concept
**Question:** STALE-ish: this is your own statement and it has already produced findings and the shm_spine idea. Close it as captured?
**Why it matters:** It keeps the open list honest.
**Options:** A) Mark it promoted to the shm_spine idea (recommended) B) Keep it open.
**Blocking:** Findings on parallel runs and meshed streams already cite it, so this is already answered by later work (findings plus idea shm_spine).

### T-0227 (thought, river model) — river model for the SHM
**Question:** Do you want the river model (sea, pumps, factories, reservoirs) adopted as the shape of the SHM spine, replacing V1's one-winner allocator?
**Why it matters:** V1 was judged too centralised and V2 is staged on this model.
**Options:** A) Adopt the river model for V2 (recommended) B) Keep V1 and add flow control C) Hold until the river-model checks are finished.
**Blocking:** Three river-model findings exist and "SHM river plan V2 staged (shm_spine)" is a recent commit. The record does not say whether you ruled on it, so this may be partly STALE.

### T-0228 (thought, river model follow-up) — no endpoint, six problems, evaluation criterion
**Question:** Do you accept the criterion "what continues, changes, is learned, forgotten or reorganised when nobody asks" as how an SHM is judged, instead of answer quality?
**Why it matters:** It decides how Du's success is measured.
**Options:** A) Accept it as the primary criterion (recommended, a guess) B) Use it beside answer quality.
**Blocking:** The record shows nothing blocked.

