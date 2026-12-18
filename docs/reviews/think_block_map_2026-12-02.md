# `_think` block map, 2026-12-02

File: `nodes/inner_monologue_node.py`, 7,653 lines in the working tree. `git rev-parse HEAD` = `0a798aa0f68ba9d9d656c04d186e0146a6f261c5`.
The tree has uncommitted edits to this file, so the line numbers below are the working tree, not HEAD.
`InnerMonologueNode._think` runs from line 3131 to line 6732 (3,602 lines). Read whole, in order. No code was changed.
Machine-readable copies: `docs/reviews/think_blocks_2026-12-02.tsv` (adds reads, writes, helper) and `docs/reviews/think_stations_2026-12-02.tsv`.

## Summary

- **128 blocks** in line order. 12 before the seed work (5 setup, 7 pre-empts), 2 boredom steer, 39 seed, 5 prompt build, 38 inside the retry loop, 32 after it.
- **25 stations.** `_think` is not one factory. 17 of the 25 are not contiguous. A "block of `_think`" is one station only for 8 of them (`preempt_router`, `school_desk`, `deep_memory_consult`, `prompt_build`, `generate`, `parse`, `study_note`, `deliberation`).
- **The retry loop is lines 4531 to 5878** (`for attempt in range(2)`). It holds the model call, the parse, and every deed, letter and reading act. Only the seed assembly and the system prompt are outside it, before it.
- **25 blocks call a model**, 6 of them as background tasks. The main call is P-0022 at 4570.

The five worst hazards (all read at both ends):

1. **Deeds sit inside the retry loop.** Lines 4662 to 5852 run once per attempt. The early repeat check (4616) only covers attempt 0 when the tick is not already wandering, and the `deed_once` break (5866) is switched off. A boredom-redirect tick, or a latch that swaps the thought for a fixed sentence (5847), can still fire deeds, then regenerate, then fire deeds again.
2. **A real thought can be stored as a system note.** `_system_note` is reset once before the loop (4066), set by a book latch in attempt 0 (5498, 5553, 5850), and not reset for attempt 1 unless `deed_once` is on (6798). The store at 6279 then files attempt 1's own thought under `origin=system_note`, which every recall path excludes.
3. **Early exits eat consume-once inputs.** The capstone `return` at 3561 comes after six consume-once reads. The model-failure `return` at 4581 and the empty-thought `return` at 4615 come after all of them. On attempt 1 those two returns also drop the whole tick after attempt 0's deeds already happened: no stored thought, no log row.
4. **Three wide try blocks hide failures.** 6390 to 6480 wraps six unrelated jobs and swallows with no log line. 6558 to 6593 wraps the moment bind, the fragment stamp and the flow flush. 5959 to 6218 wraps all train keeping and closes the train as "error" silently.
5. **Blocks are joined by names, not arguments.** `locals()` is handed to helpers at 4493 and 6092, and `_hands` (bound inside a try at 4658) is needed by eight later latches. A rename, a move or a failed import makes a line vanish without any error.

"NonLive re-raised" in the Exits column means the block lets `profile.NonLiveWriteError` through and swallows everything else.

## 1. The block map

### Setup (runs every tick) (5 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.setup.tick_open` | 3131-3138 | tick_open | Imports _embed and opens the co-recall tick id. | no | except swallowed |
| `think.setup.joy_sample` | 3139-3146 | tick_open | Samples joy before this tick changes it. | no | except swallowed |
| `think.setup.idle_allocator_shadow` | 3148-3159 | observers | Logs what a salience allocator would pick. Feeds nothing. | no | except swallowed |
| `think.setup.pulse_shadow` | 3161-3169 | observers | Logs what a lifecycle manager would do. Feeds nothing. | no | except swallowed |
| `think.setup.curriculum_advance` | 3171-3182 | tick_open | Rolls the curriculum to the next book if the current one is finished. | no | except swallowed |

### Pre-empts (each can end the tick) (7 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.preempt.told` | 3184-3193 | preempt_router | Delivers the founder's one-time message instead of a thought. | yes P-0025 | RETURN if delivered; except logged at debug |
| `think.preempt.remediation_read` | 3195-3208 | preempt_router | Streams a book instead of thinking while reality share is low. | yes unmapped (in _stream_integrate) | RETURN if streamed; except logged at debug |
| `think.preempt.math_drill` | 3210-3226 | preempt_router | Runs a graded maths session in the maths period. | yes P-0024; P-0127 | RETURN if ran; except logged at debug |
| `think.preempt.music_lesson` | 3228-3241 | preempt_router | Runs a music lesson in the music period. | yes P-0024; P-0127 | RETURN if ran; except logged at debug |
| `think.preempt.nature_lesson` | 3243-3319 | preempt_router | Runs the nature observation or the practical, by slot. | yes P-0079 | RETURN x3; NonLiveWriteError re-raised; other except logged at debug |
| `think.preempt.practical_grade` | 3321-3336 | preempt_router | Grades an announced, ungraded practical once after its period. | no | RETURN if graded; NonLive re-raised |
| `think.preempt.composition` | 3338-3352 | preempt_router | Runs the graded writing lesson. | yes P-0078 | RETURN if ran; except logged at debug |

### Boredom steer (2 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.steer.boredom_redirect` | 3354-3372 | boredom_steer | Turns him outward when recent thoughts repeated. | no | none (no try) |
| `think.steer.boredom_deep` | 3374-3405 | boredom_steer | Reads the semantic-region boredom drive and builds the escape line. | no | except swallowed (whole block) |

### Seed assembly (before the prompt is joined) (39 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.seed.follow_line_return` | 3407-3428 | seed_invitations | Takes one waiting answer to his own question and makes it the first seed. | no | NonLive re-raised; except logged at debug |
| `think.seed.companion_event` | 3429-3439 | seed_place_senses | Adds a just-witnessed event of Travis in the room. | no | except swallowed |
| `think.seed.boredom_lines` | 3440-3459 | boredom_steer | Appends the one boredom line that applies. | no | inner except swallowed |
| `think.seed.scene_presence` | 3460-3482 | seed_place_senses | Adds the room line and the presence line. | no | except swallowed (nested) |
| `think.seed.cat_felt` | 3483-3494 | seed_place_senses | Adds the cat's warmth when it changes. | no | except swallowed |
| `think.seed.hard_feeling` | 3495-3514 | seed_affect | Invites him to name a hard feeling on entry to it. | no | except swallowed |
| `think.seed.zh_discovery` | 3515-3524 | seed_invitations | Surfaces the Chinese-books discovery a few times. | no | except swallowed |
| `think.seed.school_desk` | 3525-3596 | school_desk | In school hours: walks him to the desk, may write the capstone essay, puts the set book out, leads with the directive. | yes P-0074; P-0075; P-0077 (via _essay_lesson) | RETURN None after an essay; NonLive re-raised; except swallowed |
| `think.seed.hold_quiet_flag` | 3597-3601 | seed_thread_carry | Decides whether the optional seeds stay shut for a held train. | no | none |
| `think.seed.last_discussed` | 3602-3621 | seed_memory_feeds | Adds the last exchange with a person. | no | inner except -> keep line |
| `think.seed.mood_lines` | 3622-3647 | seed_affect | Adds the mood words, the felt preamble and the arrival note. | no | mood line has NO try; others swallowed |
| `think.seed.recent_dream` | 3648-3655 | seed_memory_feeds | Adds the latest dream or the waking dream seed. | no | inner except |
| `think.seed.lingering_question` | 3656-3670 | seed_memory_feeds | Adds the open question that lingers in him. | no | no try (helper import is bare) |
| `think.seed.deep_memory` | 3671-3718 | deep_memory_consult | Asks the model what he already knows about the lingering question and adds the answer. | yes P-0082; P-0148 | except swallowed (whole consult) |
| `think.seed.curiosity_memory_ask` | 3719-3789 | seed_memory_feeds | Recalls a real fragment for the lingering question and frames it by origin. | no | except logged at debug |
| `think.seed.founder_recall` | 3791-3891 | seed_memory_feeds | Recalls dated things Travis told him. Push is flag-gated off, log always runs. | no | except logged at debug |
| `think.seed.wander_branch` | 3893-3936 | seed_memory_feeds | When wandering: brings back one of his pursuits, else draws a random old memory. | no | except swallowed |
| `think.seed.continuity_recall` | 3937-3969 | seed_memory_feeds | When not wandering: quotes the previous thought and what it cues. | no | except swallowed |
| `think.seed.self_concept_dead` | 3971-3991 | seed_memory_feeds | DEAD: guarded by 'if False'. Only binds the unused local axiom. | no | unreachable body |
| `think.seed.wander_trail` | 3993-4003 | seed_memory_feeds | Adds what drifted through his mind in the pause. | no | except swallowed |
| `think.seed.lane2_cup` | 4005-4041 | seed_invitations | Adds one Witness-break line when novel and logs the phase 2 probe. | no | except swallowed x2 |
| `think.seed.climate_cup` | 4042-4042 | seed_invitations | One-line helper call. Flag off gives nothing. | no | helper guards itself |
| `think.seed.source_tag_reset` | 4044-4058 | tick_open | Resets the per-tick source tag. Sits in the middle of seed assembly. | no | except swallowed |
| `think.seed.conversation_lead` | 4059-4065 | seed_invitations | Leads with the live exchange when the flag is on. | no | except swallowed |
| `think.seed.commitment_trial` | 4066-4080 | seed_invitations | Adds the trial prediction or read-back line. Also resets _system_note. | no | except -> kind None |
| `think.seed.listening` | 4082-4106 | seed_place_senses | Adds the next section of a playing record. | no | except swallowed |
| `think.seed.sound_ambience` | 4108-4135 | seed_place_senses | Adds a sound percept and the ambient texture line. | no | NonLive re-raised; except swallowed |
| `think.seed.thermal` | 4137-4156 | seed_place_senses | Adds the warmth or cold percept. | no | NonLive re-raised; except swallowed |
| `think.seed.light_smell` | 4158-4191 | seed_place_senses | Adds the light and smell percepts. | no | NonLive re-raised; except swallowed |
| `think.seed.broadcast_echo` | 4193-4229 | seed_memory_feeds | Echoes one earlier conclusion and, if allowed, its moment texture. | no | except swallowed |
| `think.seed.concern_anchor` | 4231-4300 | seed_invitations | Offers the standing concern or one held goal. | no | except swallowed |
| `think.seed.external_shock` | 4306-4316 | seed_invitations | Adds an uninvited random Wikipedia page. | no | except swallowed |
| `think.seed.reread_invite` | 4325-4349 | seed_invitations | Invites a return to a finished book. | no | except swallowed |
| `think.seed.chapter_announce` | 4351-4360 | seed_invitations | Tells him a life chapter formed in the night. Cleared on read. | no | none (no try) |
| `think.seed.frontier_question` | 4362-4409 | seed_invitations | Returns one of his open world questions, with any finding. | no | NonLive re-raised; except swallowed |
| `think.seed.thread_carry` | 4411-4454 | seed_thread_carry | Mid-train: puts the thread, its ledger and the last step first. | no | inner except swallowed |
| `think.seed.known_errors` | 4456-4468 | seed_memory_feeds | Adds a correction that matches what he is about to think. | no | except swallowed |
| `think.seed.symbol_readback` | 4470-4491 | seed_memory_feeds | Adds a symbol's evolved meaning; logs the tier-2 would-inject. | no | except swallowed x2 |
| `think.seed.opener_diversity` | 4492-4492 | seed_invitations | One-line helper call. | no | helper guards itself |

### Prompt build (5 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.prompt.seed_gate` | 4493-4493 | prompt_build | Last filter on the seed list. Switches off gives the same list. | no | wrapper swallows, returns the list |
| `think.prompt.user_join` | 4495-4499 | prompt_build | Joins the seeds into the user prompt and adds the closing ask. | no | none |
| `think.prompt.dwell_tick` | 4501-4510 | observers | Counts one more cycle of sitting with a difficulty. | no | except swallowed |
| `think.prompt.locals_init` | 4511-4525 | prompt_build | Sets the parse outputs to empty and fixes _mid_train. | no | none |
| `think.prompt.system_build` | 4526-4530 | prompt_build | Builds the system prompt once, before the loop. | no | none (helper import is bare) |

### Retry loop: prompt copy and model call (4 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.loop.attempt_reset` | 4531-4532 | prompt_build | Opens the two-attempt loop. Under deed_once a retry starts clean. | no | wrapper swallows |
| `think.loop.user_prompt_divergent` | 4533-4547 | prompt_build | Copies the base prompt; when wandering draws another random memory and puts it after the closing ask. | no | inner except logged |
| `think.loop.prompt_budget_shadow` | 4548-4567 | observers | Logs the shape of the prompt as sent. | no | except swallowed |
| `think.loop.generate` | 4569-4581 | generate | The idle thought model call (256 or mid-train tokens). | yes P-0022 | RETURN on any model error (warning) |

### Retry loop: parse (1 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.loop.parse` | 4582-4615 | parse | Reads the JSON fields of the thought. | no | RETURN if thought is empty; inner excepts give defaults |

### Retry loop: repeat gate (4 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.loop.early_repeat_check` | 4616-4620 | repeat_gate | Attempt 0 only, not wandering: a repeat is thrown away before any deed. | no | CONTINUE on repeat; helper fails open |
| `think.loop.repeat_check` | 5853-5864 | repeat_gate | Embeds the kept thought and measures how close it is to recent ones. | no | inner except swallowed |
| `think.loop.flow_deed_once` | 5865-5866 | world_hands | Under deed_once: no second attempt once a deed fired. | no | BREAK under the switch; wrappers swallow |
| `think.loop.retry_decision` | 5867-5878 | repeat_gate | Keeps a new thought, else forces wander and runs the whole loop body again. | no | BREAK if new; falls into attempt 1 if not |

### Retry loop: deeds (19 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.deed.will_text` | 4621-4661 | world_hands | Builds the will text and opens the hands ledger for this thought. | no | except swallowed (leaves _hands unbound) |
| `think.deed.route_act` | 4662-4665 | world_hands | Routes the structured act to a hand. | yes P-0029 and others inside _route_act | except logged at debug |
| `think.deed.dispatch` | 4666-4684 | world_hands | Fires the willed deeds the grammar finds (one world hand). | no | except logged at debug |
| `think.deed.epistemic_episode` | 4686-4706 | observers | Closes a real affordance and observation pair. | no | except logged at debug |
| `think.deed.thermal_stance_shadow` | 4707-4724 | observers | Logs his stance toward the cold. | no | except swallowed |
| `think.deed.cat` | 4725-4747 | world_hands | The cat answers if he reaches for her. | no | NonLive re-raised; except swallowed |
| `think.deed.listen_latch` | 4748-4775 | world_hands | Puts the record on. | no | except swallowed |
| `think.deed.keepsakes` | 4776-4803 | world_hands | Keeps a found thing or a given thing on the mantel. | no | NonLive re-raised x2; except swallowed |
| `think.deed.naming` | 4804-4815 | world_hands | Names a graduated creature. | no | except swallowed |
| `think.deed.move_latch` | 4816-4893 | world_hands | Moves him to wood, shore, garden or study by phrase. | no | NonLive re-raised; except swallowed |
| `think.deed.will_trace` | 4894-4913 | observers | Logs the will verdict and one hands trace row. Runs before the nine latches below it. | no | except swallowed x2 |
| `think.deed.look_latch` | 4914-4968 | world_hands | Looks at a named target. | no | NonLive re-raised; except swallowed; break after first match |
| `think.deed.fire_latch` | 4969-4997 | world_hands | Lights or stokes the fire. | no | NonLive re-raised; except swallowed |
| `think.deed.tea_latch` | 4998-5018 | world_hands | Makes tea. | no | NonLive re-raised; except swallowed |
| `think.deed.garden_latch` | 5019-5074 | world_hands | Waters the bed or sows a named seed. | no | NonLive re-raised; except swallowed |
| `think.deed.beachcomb_latch` | 5075-5104 | world_hands | Combs the tideline (shore only). | no | NonLive re-raised; except swallowed |
| `think.deed.gather_wood_latch` | 5105-5131 | world_hands | Gathers wood. | no | NonLive re-raised; except swallowed |
| `think.deed.fetch_letter` | 5132-5179 | world_hands | Takes a waiting letter out of the box and stores it. | no | NonLive re-raised; except swallowed |
| `think.deed.recall_chapter` | 5373-5389 | world_hands | Opens a life chapter into his trail. | no | except swallowed |

### Retry loop: letters (3 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.letter.peer_reply` | 5180-5289 | correspondence | Writes a reply to a friend whose letter waits, then a private reflection. | yes P-0026; P-0086 | except logged at warning |
| `think.letter.write_first` | 5290-5372 | correspondence | Writes first to a named friend, or to the one picked to disagree. | yes P-0027; P-0085; P-0086 | except logged at debug |
| `think.letter.to_travis` | 5390-5431 | correspondence | Writes a private letter to Travis. | yes P-0028 | except logged at debug |

### Retry loop: library and reading (7 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.read.wants_read_def` | 5432-5454 | library_reading | Defines the test for a want to read (redefined each attempt). | no | none |
| `think.read.browse_catalogue` | 5456-5484 | library_reading | Shows him a page of real titles. | no | except swallowed |
| `think.read.library_ask` | 5485-5562 | library_reading | Picks a browsed title, asks the librarian, or asks the library for a book. Replaces the thought with a system sentence. | yes P-0080 | except logged at debug |
| `think.read.reread_switch` | 5564-5637 | library_reading | Rewinds a book, switches book, or switches to the book the read act named. | no | except swallowed x3 |
| `think.read.sitting_burst` | 5638-5740 | library_reading | Reads one or more sittings and replaces the thought with 'I opened X and read on'. | no | NonLive re-raised; burst except logged |
| `think.read.study_note` | 5741-5803 | study_note | Writes or revises his own note on what he read. | yes P-0072; P-0073 | NonLive re-raised; except logged at debug |
| `think.read.finished_book` | 5804-5852 | library_reading | Moves off a finished book and writes a fixed system sentence as the thought. | no | no try around the advance; _fetch_new swallows |

### After the loop: transforms, shadows, spawned judges (13 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.post.condensed_twin` | 5880-5894 | observers | Shadow twin: the fewest-words version of the thought. Off by default. | yes P-0039 | except swallowed |
| `think.post.stamp_theme_felt` | 5896-5917 | store_thought | Stamps the time, records the theme, captures the felt vector. | no | except swallowed x2 |
| `think.post.deliberation` | 5919-5948 | deliberation | Grounds a self-referential thought through the Emissary and replaces it. | yes P-0035 | except logged at debug |
| `think.post.affect_labeling` | 6220-6229 | observers | Logs whether the thought names a present negative feeling. | no | except swallowed |
| `think.post.self_interrogation` | 6231-6245 | observers | Spawns a look back at a long thought train. | yes (background task) P-0042 | except swallowed |
| `think.post.redirect_shadow` | 6296-6321 | observers | Logs how close the thought is to the last real exchange. | no | except swallowed |
| `think.post.tension_resolution` | 6369-6384 | valence_bridge | Asks a judge whether the resolved thought settles an open tension. | yes P-0103 | except logged at debug |
| `think.post.play_joy` | 6482-6508 | valence_bridge | Mints a light point when joy rose during this step. | no | except swallowed |
| `think.post.euclid_shadow` | 6606-6615 | observers | Every 15 min logs what state-weighted recall would have returned. | no | except swallowed |
| `think.post.commitment_scan` | 6617-6656 | observers | Spawns the scan for a stand taken or dissolved. | yes (background task) P-0038; P-0045 | except swallowed |
| `think.post.self_implication` | 6658-6690 | observers | Spawns the self-implication scan. | yes (background task) P-0036 | except swallowed |
| `think.post.dwell_release` | 6692-6718 | observers | While sitting with a difficulty, spawns the felt-shift judge. | yes (background task) P-0046 | except swallowed |
| `think.post.pursuits_observe` | 6720-6732 | observers | Matches the thought to a pursuit and judges advance or restate. | no | except swallowed |

### After the loop: thought train (5 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.train.usage_hooks` | 5950-6001 | observers | Logs whether the step built on the thread and scores earlier recalls against this thought. | no | inside the big train try |
| `think.train.lane2_hint` | 6002-6029 | train_keeper | Works out whether the thought is open and taps Lane 2 with a topic word. | no | inner except logged at debug |
| `think.train.building_detector` | 6030-6071 | train_keeper | Decides whether the train is still building. | no | inner excepts give safe defaults |
| `think.train.stream_signals` | 6072-6103 | observers | Captures signals for run_forever's shadow instruments. | no | except -> None |
| `think.train.close_or_continue` | 6104-6218 | train_keeper | Ends the train, extends it, or closes it at a thread end. | no | outer except closes the train as 'error' (no log line) |

### After the loop: storage (4 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.store.recent_vecs_boredom` | 6247-6258 | store_thought | Keeps the thought vector for the repeat check and feeds the boredom drive. | no | inner except swallowed |
| `think.store.fragment` | 6260-6289 | store_thought | Stores the thought as an episodic fragment (origin inner_thought or system_note). | no | except logged at WARNING |
| `think.store.recent_thoughts` | 6291-6294 | store_thought | Holds the thought in state for the next cycle. | no | none |
| `think.store.shadow_light_bridge` | 6323-6367 | valence_bridge | Files an unresolved thought as shadow or a resolved one as light. | no | excepts logged at debug |

### After the loop: intention and question routing (5 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.route.intention_cleanup` | 6387-6419 | intention_routing | Drops procedural or phantom intentions and files a real one as a frontier question. | no | inside one try that spans 6390-6480 |
| `think.route.follow_line_board` | 6420-6449 | intention_routing | Boards his own question on the follow line and settles a delivered return. | yes (background task) P-0044 | NonLive re-raised; inner excepts logged |
| `think.route.goal_set_down` | 6450-6470 | intention_routing | Hands his set-down note to a judge and runs the conflict sweep. | yes (background task) unmapped | inner excepts |
| `think.route.frontier_resolve` | 6471-6480 | intention_routing | Resolves an open question the thought answers. | no | NonLive re-raised; outer except swallowed (ends the 6390 try) |
| `think.route.capture_intention` | 6510-6515 | intention_routing | Keeps a real forward resolve for the next session. | no | none (no try) |

### After the loop: log and moment bind (5 blocks)

| Block | Lines | Station | What it does | Model | Exits |
|---|---|---|---|---|---|
| `think.bind.ungrounded_deed` | 6517-6536 | moment_bind_log | Flags an 'I just did X' claim that no hand backs. | no | except swallowed |
| `think.bind.log` | 6538-6540 | moment_bind_log | Writes the monologue log row. | no | none (no try) |
| `think.bind.geometry_census` | 6542-6552 | observers | Snapshots the geometry tuple. | no | NonLive re-raised; except swallowed |
| `think.bind.moment` | 6554-6593 | moment_bind_log | Binds the thought into a moment record, stamps the fragment, runs the flow flush. | yes when a flow switch is on unmapped (after_thought_bind) | one outer except swallows all five steps |
| `think.bind.trial_prediction` | 6595-6604 | moment_bind_log | Captures the thought as the trial's prediction. | no | except -> None |

## 2. The stations

`_think` is 25 stations. A station here is one transformation with its own inputs and outputs. Ranges merge blocks that sit within 12 lines of each other.

| Station | Blocks | Line ranges | Contiguous | Model | What it is |
|---|---|---|---|---|---|
| `station.tick_open` | 4 | 3131-3146, 3171-3182, 4044-4058 | no | no | Opens the tick: ids, joy sample, curriculum roll, per-tick tag reset. |
| `station.observers` | 19 | 3148-3169, 4501-4510, 4548-4567, 4686-4724, 4894-4913, 5880-5894, 5950-6001, 6072-6103, 6220-6245, 6296-6321, 6542-6552, 6606-6732 | no | yes P-0039 P-0042 P-0038 P-0045 P-0036 P-0046 | Shadow instruments and spawned judges. They read the thought or the prompt and write logs or background tasks. Not one factory: about 20 small taps. |
| `station.preempt_router` | 7 | 3184-3352 | yes | yes P-0025 P-0024 P-0127 P-0079 P-0078 | Decides whether this tick is a lesson, a told message or a book stream instead of a thought. Seven exits. |
| `station.boredom_steer` | 3 | 3354-3405, 3440-3459 | no | no | Turns repetition and semantic staleness into a redirect, an escape line or a felt note. |
| `station.seed_invitations` | 12 | 3407-3428, 3515-3524, 4005-4042, 4059-4080, 4231-4409, 4492-4492 | no | no | Offers: his own returned question, cups, trial line, concern or goal, shock, reread, chapter, frontier question. |
| `station.seed_place_senses` | 7 | 3429-3439, 3460-3494, 4082-4191 | no | no | Where he is and what he senses: room, presence, cat, music, sound, warmth, light, smell. |
| `station.seed_affect` | 2 | 3495-3514, 3622-3647 | no | no | How he feels: mood words, felt preamble, arrival note, the hard-feeling line. |
| `station.school_desk` | 1 | 3525-3596 | yes | yes P-0074 P-0075 P-0077 | School hours: reel him to the desk, capstone essay, set book, directive. |
| `station.seed_thread_carry` | 2 | 3597-3601, 4411-4454 | no | no | The held thought train: quiet flag and the mid-thread lead. |
| `station.seed_memory_feeds` | 12 | 3602-3621, 3648-3670, 3719-4003, 4193-4229, 4456-4491 | no | no | Recalled material: last exchange, dream, lingering question, fragment recall, founder recall, pursuit, previous thought, trail, broadcast, corrections, symbols. |
| `station.deep_memory_consult` | 1 | 3671-3718 | yes | yes P-0082 P-0148 | Lingering question in, model's parametric answer out, as one seed line. |
| `station.prompt_build` | 6 | 4493-4547 | yes | no P-0022 | Seed list to the two prompt strings: gate, join, closing ask, system prompt, per-attempt copy. |
| `station.generate` | 1 | 4569-4581 | yes | yes P-0022 | Prompt in, raw JSON out. The one main model call. |
| `station.parse` | 1 | 4582-4615 | yes | no | Raw JSON to thought, about, unresolved, intention, ask, act, state. |
| `station.repeat_gate` | 3 | 4616-4620, 5853-5878 | no | no | Is this thought a repeat. Split in two: before the deeds (attempt 0) and after them. |
| `station.world_hands` | 17 | 4621-4684, 4725-4893, 4914-5179, 5373-5389, 5865-5866 | no | yes P-0029 | Thought and intention to deeds in the world: act router, dispatcher and 13 phrase latches. |
| `station.correspondence` | 3 | 5180-5372, 5390-5431 | no | yes P-0026 P-0086 P-0027 P-0085 P-0028 | Three letter writers: reply to a friend, write first, write to Travis. |
| `station.library_reading` | 6 | 5432-5740, 5804-5852 | no | yes P-0080 | Library and book acts; replaces the thought with a system sentence when it reads or picks a book. |
| `station.study_note` | 1 | 5741-5803 | yes | yes P-0072 P-0073 | Passage read in, his own study note out. |
| `station.store_thought` | 4 | 5896-5917, 6247-6294 | no | no | The kept thought to memory: time stamp, theme, felt vector, fragment, recent list. |
| `station.deliberation` | 1 | 5919-5948 | yes | yes P-0035 | Self-referential thought in, grounded thought out (replaces it). |
| `station.train_keeper` | 3 | 6002-6071, 6104-6218 | no | no | Keeps the thought train: open or closed, building or stalled, ledger and origin. |
| `station.valence_bridge` | 3 | 6323-6384, 6482-6508 | no | yes P-0103 | Thought to a shadow event, a light event, a tension resolution or a play light point. |
| `station.intention_routing` | 5 | 6387-6480, 6510-6515 | no | yes P-0044 | Intention and his own question to frontier, follow line, goal register and the deferred intention store. |
| `station.moment_bind_log` | 4 | 6517-6540, 6554-6604 | no | yes | Thought to the monologue log row and the bound moment record. |

Reading the station table: `observers` is a bucket, not a factory. It holds about 20 taps that only log or spawn a judge. For DuX1 each tap is its own small station, or the bucket is left out of the flow graph. The other 24 are real transformations.

**Answer to the lab's question.** A claim that two distant `_think` blocks are "the same station" is right only when both blocks are members of one row above. The seven automatic lumping claims should be checked against the `station` column of the blocks TSV. Blocks in different rows are different factories, even when they touch the same variable.

## 3. Hazards

V = verified by reading both ends. S = suspected, needs a run or another file.

**A. Retry loop**

- A1 (V). Deeds run per attempt: 4662-5852. Guards are 4616-4620 (attempt 0 and `not wandering` only; the helper fails open at 2905) and 5866 (`deed_once`, off). `wandering` is already True on a redirect tick (3370, 3395), so the early check is skipped there.
- A2 (V). The post-deed check at 5853 embeds the thought after a latch may have replaced it (5495, 5550, 5731, 5842-5848). The fixed finished-book sentence at 5847 is the same text every time, so it can count as a repeat and trigger attempt 1 right after a book fetch.
- A3 (V). `_system_note` and `_moment_source` leak from attempt 0 into attempt 1: reset at 4066 and 4050, both before the loop; reset per attempt only under the switch (6798-6804); read at 6279, 6566, 6589.
- A4 (V). `return` at 4581 and 4615 on attempt 1 drops the tick after attempt 0's deeds. `_bored_streak` was already raised (5870).
- A5 (V). Per-attempt work that is per-tick in nature: prompt budget row (4557-4567, two rows); hands ledger reset (4659), so the trace and the ungrounded-deed check at 6529 see the last attempt only; `_done_when_open` (4594); `_wants_read` redefined (5439); the thought embedded twice on attempt 0 (2891 and 5853).
- A6 (V). `_bored_streak` can rise twice in one tick: 2901, then 5870.
- A7 (V). The per-attempt divergent memory (4538-4541) is appended to `user_prompt` after the closing ask (4498), so the prompt no longer ends on the question. Flag `IDLE_DIVERGENT_SEED` is False today, so only a shadow row is written.

**B. Exits that eat inputs**

- B1 (V). `return None` at 3561 follows `follow_line.take_delivery` (3414), `consume_witnessed_event` (3435), three `steer_edge.fires` (3451, 3489, 3506), `zh_discovery` (3520), `boredom.escape` (3392) and `sensorium.move` (3543).
- B2 (V). `return` at 4581 and 4615 follows all of B1 plus `coupling_rides.read` (4027), `web_hand.take_pending` (4055), the trial seed (4069), `broadcast.consume` (4199), `maybe_shock` (4310), the chapter announce clear (4360), the frontier offered mark (4370) and the consume-once feeders inside `_build_system_prompt` (4529).
- B3 (S). Whether each of those stores re-offers after a lost tick. Not readable from this file.

**C. Wide or missing try blocks**

- C1 (V). 6390-6480: intention cleanup, frontier note, follow-line boarding, settle, goal set-down, conflict sweep, frontier resolve. `except Exception: pass` at 6479.
- C2 (V). 6558-6593: `moment.record`, `stamp_own_moment`, `_flow_after_bind`, arousal, mineness. `pass` at 6592.
- C3 (V). 5959-6218: the except at 6207 resets the train without `_train_thread` (compare 6125 and 6203) and writes no log line.
- C4 (V). No try at all, so one error ends the tick in `run_forever`: mood line 3623-3626, helper imports at 3667 and 4530, `_build_system_prompt` 4529, `_capture_intention` 6515, `_log` 6538.

**D. Hidden joins between blocks**

- D1 (V). `locals()` at 4493 feeds `_flow_seed_gate`, which reads `_scene`, `_trail`, `_sysp` by name (6762-6764; `_sysp` is always None there, the prompt is built later). `locals()` at 6092 reads `_redirected`, `_bored_escape`, `_bored_felt`, `_bs_tick_start`.
- D2 (V). `_hands` is bound inside a try at 4658 and used at 4848, 4902, 4911, 4950, 4974, 5001, 5035, 5086, 5108. `_lwill` is bound at 4900 and used at 4911. The failure itself is hypothetical.
- D3 (V). Set far from use: `_school_now` 3528 to 5578, 5594, 5621, 5774. `_curiosity_asked` 3665/3740 to 5996. `_mid_train` 4522 to 5964, 6068. `_bs_tick_start` 4525 to 6101. `self._joy_step_start` 3144 to 6487. `self._trial_seed_kind` 4072 to 6598. `self._fl_delivered` 3416 to 4601 to 6442. `self._goal_offered` 3411/3910/4263 to 4606 to 6453. `_felt_vec` 5915 to 6280. `user_prompt` (loop) to 5888. `_acted`, `_dispatched` (loop) to 6529.
- D4 (V). `self._moment_source` has 18 write sites (4050 to 5851) and is last-writer-wins. Readers: 5890, 6084, 6566, 6589, 6766.
- D5 (V). `self._train_id` is read after the close reset at 6428 and 6730. Only `_log` got the saved `_step_train_id` (6538). A closing step boards its question and its pursuit row with no train id.
- D6 (V). Local names reused for different things: `_seed` (4370, 5051), `_nm` (5230, 5778), `_tr` (4069, 5861), `_se` (3449, 4476), `_si` (6239, 6671), `_re2` (5596, 6649), `_md` (3215, 5166), `_switched` (5566, 5812), `_ws` (3652, 4448). Safe only in today's order.

**E. Same job in two places**

- E1 (V). Curriculum advance at 3176-3182 and again at 3569-3574. Harmless. The comment at 3557 ("before the curriculum rolls forward") is stale: the first advance has already run, and `core/essay_lesson.py:85` tracks finished books by itself.
- E2 (V). Random divergent memory drawn at 3927 and again at 4538 (per attempt).
- E3 (V position, S effect). `would_be_saturated_restate` asked at 2896, 5862 and 6065. The third comes after `theme_recurrence.observe` (5906) has counted this same thought.
- E4 (V). `theme_recurrence.observe` (5906) records the thought before deliberation replaces it (5937). The stored thought and the themed thought can differ.
- E5 (V). The train reset is written out three times (6122-6128, 6200-6206, 6213-6218).
- E6 (V position, S effect). The hands trace (4905-4913) says it runs after the phrase latches. Nine latches (4914-5179) run after it.

**F. Seed order**

- F1 (V). No seed part is appended after the join at 4495 today. Thermal, light and smell were moved up earlier (4137-4191).
- F2 (V). Five `insert(0)` sites decide the lead: 3583 school, 4062 conversation, 4416, 4442, 4450 thread carry. The last one to run wins, so the thread carry leads over the school directive.
- F3 (V). The tag reset (4049-4066) sits in the middle of seed assembly. Nothing writes `_moment_source` before 4050 today.
- F5 (V). On a wander tick `_redirected` is always True, so the concern anchor (4237) and the frontier question (4368) never ride with a redirect.

**G. Dead code**

- G1 (V). 3976-3991 is under `if False`. `axiom` (3972) is used nowhere else.

**H. Flags.** No flag was found that is read in two places with different defaults. `deed_once` is read at use time in four places (4731, 5865, 5866, 4532), so a flip in mid-tick would give a mixed tick (S).

## 4. Data paths

- **A percept** (sound, warmth, light, smell, the room): `think.seed.scene_presence` or `think.seed.listening` / `sound_ambience` / `thermal` / `light_smell` (sets the source tag to percept) -> `think.prompt.seed_gate` -> `think.prompt.user_join` -> `think.loop.generate`. The tag travels on `self._moment_source` to `think.bind.moment`.
- **A recalled memory**: `think.seed.lingering_question` -> `think.seed.curiosity_memory_ask` (fragment) or `think.seed.continuity_recall` (trail) -> join -> generate. The recalled ids wait in `self._m1_recall_ids` and `_curiosity_asked` until `think.train.usage_hooks` scores them against the finished thought.
- **A seed part**: built by its block -> `seed_parts` (append, or insert at 0) -> `think.seed.known_errors` and `think.seed.symbol_readback` read the joined list -> `think.seed.opener_diversity` -> `think.prompt.seed_gate` -> `think.prompt.user_join` -> `think.loop.user_prompt_divergent` -> `think.loop.prompt_budget_shadow` -> `think.loop.generate`.
- **The model's raw output**: `think.loop.generate` -> `think.loop.parse` -> `think.loop.early_repeat_check` -> deeds, letters, reading (which may replace the thought) -> `think.loop.repeat_check` -> `think.loop.retry_decision` -> `think.post.condensed_twin` -> `think.post.stamp_theme_felt` -> `think.post.deliberation` (may replace it again).
- **A deed**: parse (`act`, thought, intention) -> `think.deed.will_text` -> `think.deed.route_act` -> `think.deed.dispatch` -> phrase latches -> `wandering.perceive` (the answer is seen by the next tick's `think.seed.wander_trail`) -> `think.loop.flow_deed_once` -> `think.bind.ungrounded_deed`.
- **The stored thought**: kept thought -> `think.post.deliberation` -> `think.train.close_or_continue` (becomes `_train_thread`) -> `think.store.fragment` -> `think.store.recent_thoughts` -> `think.store.shadow_light_bridge` -> `think.route.*` -> `think.bind.log` -> `think.bind.moment` -> the spawned judges.

## 5. What reading could not settle

- How often hazards A1 to A4 fire. Needs a count over `data/nascence.log`: ticks with two "LLM" generations where a DISPATCH or latch line sits between them, and `system_note` rows whose text is not one of the fixed sentences.
- Whether the consume-once stores in B1 and B2 give the item back after a lost tick (follow line, broadcast, coupling cup, trial seed).
- Whether the phrase latches after 4913 register in `hands._fired`, so whether the trace row misses them (E6).
- Whether the third saturated-restate check (6065) is skewed by the observe at 5906 (E3). Needs `core/theme_recurrence.py`.
- Which model calls sit inside `_route_act`, `_remediation_stream`, `after_thought_bind` and `goal_offer.set_down_later`. Their prompt ids are marked "unmapped".
- The UDMS dossier was called once. It listed only 12 of 85 functions and gave no motif tag for `_think`, so no motif tags are used here.

## 6. Jobs and decisions I would open (none opened)

1. Job: count A1 to A4 in the live log, then decide whether `deed_once` goes on.
2. Job: reset `_system_note` and `_moment_source` at the top of each attempt, independent of `deed_once` (a fix inside an existing block).
3. Job: split the 6390-6480 try into one try per job, each with a log line.
4. Job: pass `_step_train_id` to the follow line (6428) and pursuits (6730).
5. Job: remove the dead self-concept block (3971-3991) and the second curriculum advance (3569-3574), with the ratchet `accept`.
6. Decision: should a model failure on attempt 1 keep attempt 0's thought instead of dropping the tick.
7. Decision: should DuX1 record the `observers` bucket as about 20 tap stations or leave it out of the flow graph.
