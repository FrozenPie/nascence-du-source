# think_equivalence coverage of InnerMonologueNode._think

Scenarios: quiet, study_directive, study_music, study_nature, curiosity_ask, founder_recall, goal_offer, reread_hint, mid_train, sleepy, redirect_outward, bored_deep, hard_feeling, wandering_conv; modes run: raise, canned.

Top-level blocks: 132. **ran with a gate open: 100**, ran gate-closed only: 32, never ran: 0. Blocks with every line hit: 54; with some line unhit: 78. Executable lines hit: 871/1793 (48%).

Open = at least one line ran and (the block has no nested gate that was reached, or a reached gate had its body run). Closed = a gate's test ran but no gated body ever did. Never = no line of the block ran. A block listed as closed or never is outside what this harness can vouch for.

| # | lines | kind | class | lines hit | gates open/reached/total | first line |
|---|---|---|---|---|---|---|
| 0 | 3103-3103 | ImportFrom | open | 1/1 | 0/0/0 | `from core.memory.store import _embed` |
| 1 | 3104-3104 | Assign | open | 1/1 | 0/0/0 | `wandering = False` |
| 2 | 3105-3109 | Try | open | 3/4 | 0/0/0 | `try:   # J-4370: monologue tick id for co_recall rows (observe-only)` |
| 3 | 3114-3117 | Try | open | 2/3 | 0/0/0 | `try:` |
| 4 | 3122-3130 | Try | open | 3/4 | 0/0/0 | `try:` |
| 5 | 3136-3140 | Try | open | 3/4 | 0/0/0 | `try:` |
| 6 | 3147-3153 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 7 | 3158-3164 | Try | closed | 3/6 | 0/1/2 | `try:` |
| 8 | 3169-3179 | Try | open | 5/7 | 1/2/2 | `try:` |
| 9 | 3185-3197 | Try | closed | 5/9 | 0/1/2 | `try:` |
| 10 | 3202-3212 | Try | open | 7/9 | 1/2/2 | `try:` |
| 11 | 3223-3290 | Try | open | 10/30 | 2/3/7 | `try:` |
| 12 | 3298-3307 | Try | closed | 4/8 | 0/1/1 | `try:` |
| 13 | 3311-3323 | Try | closed | 4/11 | 0/1/2 | `try:` |
| 14 | 3330-3330 | Assign | open | 1/1 | 0/0/0 | `_redirected, _redirect_seed = False, None` |
| 15 | 3334-3334 | Assign | open | 1/1 | 0/0/0 | `_holding = self._train_holding()` |
| 16 | 3335-3343 | If | open | 7/7 | 2/2/2 | `if (getattr(self, "_bored_streak", 0) >= REDIRECT_THRESHOLD and not _h` |
| 17 | 3350-3350 | Assign | open | 1/1 | 0/0/0 | `_bored_felt, _bored_escape = "", ""` |
| 18 | 3351-3376 | Try | closed | 5/11 | 0/1/1 | `try:` |
| 19 | 3381-3381 | Assign | open | 1/1 | 0/0/0 | `self._fl_delivered = None` |
| 20 | 3382-3382 | Assign | open | 1/1 | 0/0/0 | `self._goal_offered = None     # Layered goals Phase 6: the held goal t` |
| 21 | 3383-3391 | Try | closed | 4/7 | 0/1/1 | `try:` |
| 22 | 3397-3397 | Assign | open | 1/1 | 0/0/0 | `seed_parts = []` |
| 23 | 3398-3399 | If | closed | 1/2 | 0/1/1 | `if getattr(self, "_fl_delivered", None):` |
| 24 | 3404-3410 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 25 | 3411-3414 | If | open | 3/4 | 1/2/2 | `if _bored_escape:` |
| 26 | 3415-3425 | If | closed | 1/8 | 0/1/2 | `if _bored_felt and not _bored_escape:` |
| 27 | 3426-3430 | If | closed | 1/2 | 0/1/1 | `if _bored_felt and not _bored_escape:` |
| 28 | 3433-3453 | Try | open | 12/16 | 1/2/2 | `try:` |
| 29 | 3455-3465 | Try | closed | 5/10 | 0/2/3 | `try:` |
| 30 | 3471-3485 | Try | open | 6/7 | 1/1/1 | `try:` |
| 31 | 3489-3495 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 32 | 3499-3499 | Assign | open | 1/1 | 0/0/0 | `_school_now = False` |
| 33 | 3500-3567 | Try | open | 23/33 | 6/8/8 | `try:` |
| 34 | 3572-3572 | Assign | open | 1/1 | 0/0/0 | `_hold_quiet = _holding and not _redirected` |
| 35 | 3582-3582 | Assign | open | 1/1 | 0/0/0 | `_drop_restored_last = False` |
| 36 | 3583-3588 | If | open | 4/5 | 1/1/1 | `if IDLE_SEED_DROP_RESTORED_LAST_THING:` |
| 37 | 3589-3592 | If | closed | 1/3 | 0/1/1 | `if (not _hold_quiet) and state.conversation_history and not _drop_rest` |
| 38 | 3594-3594 | Assign | open | 1/1 | 0/0/0 | `a = state.affect` |
| 39 | 3595-3595 | ImportFrom | open | 1/1 | 0/0/0 | `from core import mood as _mood_w` |
| 40 | 3596-3596 | Expr | open | 1/1 | 0/0/0 | `seed_parts.append(_mood_w.mood_line_words(a))      # J-1954/D-0367: wo` |
| 41 | 3597-3597 | Expr | open | 1/1 | 0/0/0 | `_mood_w.shadow_mood_words_no_vitality(a, source="idle_seed")   # D-077` |
| 42 | 3601-3607 | Try | open | 5/6 | 1/1/1 | `try:` |
| 43 | 3612-3618 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 44 | 3620-3626 | If | closed | 1/6 | 0/1/1 | `if (not _hold_quiet) and getattr(state, "recent_dreams", None):` |
| 45 | 3636-3636 | Assign | open | 1/1 | 0/0/0 | `_curiosity_asked = False` |
| 46 | 3638-3760 | If | open | 56/66 | 12/16/16 | `if (not _hold_quiet) and getattr(state, "background_curiosities", None` |
| 47 | 3771-3862 | If | open | 42/55 | 7/9/9 | `if not _hold_quiet:` |
| 48 | 3864-3864 | Assign | open | 1/1 | 0/0/0 | `self._m1_recall_ids = []   # M1 co-recall ledger (2026-08-15): cleared` |
| 49 | 3866-3940 | If | open | 16/45 | 4/7/11 | `if wandering:` |
| 50 | 3943-3943 | Assign | open | 1/1 | 0/0/0 | `axiom = state.axiom or ""` |
| 51 | 3947-3962 | If | closed | 1/10 | 0/1/2 | `if False and not _redirected and "WHO YOU ARE BECOMING" in axiom:` |
| 52 | 3968-3974 | Try | open | 5/6 | 1/1/1 | `try:` |
| 53 | 3994-4012 | If | open | 9/12 | 1/2/2 | `if not _hold_quiet:` |
| 54 | 4013-4013 | If | open | 1/1 | 1/1/1 | `if _climate_cup and (_cc := _climate_cup.seed_part_climate_cup(self, s` |
| 55 | 4020-4020 | Assign | open | 1/1 | 0/0/0 | `self._trial_seed_kind = None` |
| 56 | 4021-4021 | Assign | open | 1/1 | 0/0/0 | `self._moment_source = ("world" if _redirected else None)   # moment-re` |
| 57 | 4024-4029 | Try | closed | 3/5 | 0/1/1 | `try:` |
| 58 | 4030-4036 | Try | closed | 3/6 | 0/1/1 | `try:   # J-4337 (conversational_redirect P1, flag OFF): lead with the ` |
| 59 | 4037-4037 | Assign | open | 1/1 | 0/0/0 | `self._system_note = False   # J-1955 (D-0368 E): True when `thought` i` |
| 60 | 4038-4051 | Try | closed | 4/12 | 0/1/1 | `try:` |
| 61 | 4056-4077 | Try | open | 9/14 | 2/4/4 | `try:` |
| 62 | 4083-4106 | Try | open | 7/12 | 1/2/2 | `try:` |
| 63 | 4115-4127 | Try | open | 7/9 | 1/1/1 | `try:` |
| 64 | 4136-4148 | Try | open | 7/9 | 1/1/1 | `try:` |
| 65 | 4149-4162 | Try | closed | 4/9 | 0/1/1 | `try:` |
| 66 | 4168-4200 | Try | closed | 4/24 | 0/1/2 | `try:` |
| 67 | 4206-4271 | Try | open | 33/40 | 7/10/10 | `try:` |
| 68 | 4279-4287 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 69 | 4301-4320 | Try | open | 7/11 | 1/2/2 | `try:` |
| 70 | 4325-4331 | If | closed | 1/3 | 0/1/1 | `if getattr(self, "_chapter_announce", ""):` |
| 71 | 4337-4380 | Try | open | 12/18 | 2/4/4 | `try:` |
| 72 | 4385-4425 | If | open | 9/13 | 2/3/3 | `if self._train_len > 0 and self._train_thread:` |
| 73 | 4433-4439 | Try | closed | 4/6 | 0/1/1 | `try:` |
| 74 | 4446-4453 | Try | closed | 4/7 | 0/1/1 | `try:` |
| 75 | 4458-4462 | Try | open | 3/4 | 0/0/0 | `try:` |
| 76 | 4463-4463 | If | open | 1/1 | 1/1/1 | `if _opener_div and (_od := _opener_div.seed_part_opener_diversity()): ` |
| 77 | 4465-4469 | Assign | open | 1/1 | 0/0/0 | `base_user_prompt = (` |
| 78 | 4476-4480 | Try | open | 3/4 | 0/0/0 | `try:` |
| 79 | 4481-4481 | Assign | open | 1/1 | 0/0/0 | `thought = about = ""` |
| 80 | 4482-4482 | Assign | open | 1/1 | 0/0/0 | `unresolved = False` |
| 81 | 4483-4483 | Assign | open | 1/1 | 0/0/0 | `intention = ""` |
| 82 | 4484-4484 | Assign | open | 1/1 | 0/0/0 | `ask_q = ask_slot = ""          # THE FOLLOW LINE (J-2459): his own que` |
| 83 | 4485-4485 | Assign | open | 1/1 | 0/0/0 | `settled_v = ""                 # Phase 1 (J-2460): what he said about ` |
| 84 | 4486-4486 | Assign | open | 1/1 | 0/0/0 | `set_down_v = ""                # Layered goals Phase 6: his note on pu` |
| 85 | 4487-4487 | Assign | open | 1/1 | 0/0/0 | `act_kind = "none"` |
| 86 | 4488-4488 | Assign | open | 1/1 | 0/0/0 | `act_object = ""` |
| 87 | 4489-4489 | Assign | open | 1/1 | 0/0/0 | `new_state = ""` |
| 88 | 4492-4493 | Assign | open | 1/1 | 0/0/0 | `_mid_train = (self._train_len > 0 and self._train_kind == "thought"` |
| 89 | 4494-4494 | Assign | open | 1/1 | 0/0/0 | `vec = None` |
| 90 | 4495-4495 | Assign | open | 1/1 | 0/0/0 | `_bs_tick_start = getattr(self, "_bored_streak", 0)   # J-3336: the str` |
| 91 | 4499-4499 | Assign | open | 1/1 | 0/0/0 | `_sysp = self._build_system_prompt(state, wandering, mid_train=_mid_tra` |
| 92 | 4500-5843 | For | open | 206/724 | 15/57/125 | `for attempt in range(2):` |
| 93 | 5851-5860 | Try | open | 3/4 | 0/0/0 | `try:` |
| 94 | 5862-5862 | Assign | open | 1/1 | 0/0/0 | `now = time.time()` |
| 95 | 5863-5863 | Assign | open | 1/1 | 0/0/0 | `self._last_thought_ts = now` |
| 96 | 5864-5864 | AugAssign | open | 1/1 | 0/0/0 | `self._thoughts_since_sleep += 1` |
| 97 | 5870-5874 | Try | open | 3/4 | 0/0/0 | `try:` |
| 98 | 5879-5883 | Try | open | 3/4 | 0/0/0 | `try:` |
| 99 | 5894-5894 | Assign | open | 1/1 | 0/0/0 | `_deliberated = False` |
| 100 | 5895-5895 | Assign | open | 1/1 | 0/0/0 | `self._step_visited = []   # TRANSIT PULSE (2026-08-23): stations this ` |
| 101 | 5898-5914 | Try | open | 5/11 | 1/2/2 | `try:` |
| 102 | 5924-5924 | Assign | open | 1/1 | 0/0/0 | `_step_train_id = None` |
| 103 | 5925-6184 | Try | open | 80/141 | 10/16/19 | `try:` |
| 104 | 6191-6195 | Try | open | 3/4 | 0/0/0 | `try:` |
| 105 | 6203-6211 | Try | closed | 2/5 | 0/1/1 | `try:` |
| 106 | 6214-6224 | If | open | 6/8 | 1/2/2 | `if vec is not None:` |
| 107 | 6229-6230 | If | open | 2/2 | 1/1/1 | `if getattr(self, "_gi_ctx", None):` |
| 108 | 6231-6231 | Assign | open | 1/1 | 0/0/0 | `_inner_fid = None   # J-3479: the id of the fragment stored here, so i` |
| 109 | 6232-6254 | Try | open | 2/3 | 0/0/0 | `try:` |
| 110 | 6255-6255 | If | open | 1/1 | 1/1/1 | `if _opener_div: _opener_div.after_thought_opener(thought, system_note=` |
| 111 | 6258-6258 | Expr | open | 1/1 | 0/0/0 | `state.recent_inner_thoughts.append({"ts": now, "thought": thought, "ab` |
| 112 | 6259-6260 | If | closed | 1/2 | 0/1/1 | `if len(state.recent_inner_thoughts) > KEEP_RECENT:` |
| 113 | 6267-6287 | Try | open | 8/9 | 1/1/1 | `try:` |
| 114 | 6294-6294 | ImportFrom | open | 1/1 | 0/0/0 | `from core.memory.store import _cosine` |
| 115 | 6295-6299 | Assign | open | 1/1 | 0/0/0 | `novel_for_shadow = (` |
| 116 | 6300-6350 | If | open | 8/20 | 1/3/3 | `if unresolved and novel_for_shadow:` |
| 117 | 6356-6446 | Try | open | 21/47 | 3/8/9 | `try:` |
| 118 | 6451-6474 | Try | closed | 6/14 | 0/1/1 | `try:` |
| 119 | 6480-6481 | If | open | 2/2 | 1/1/1 | `if intention:` |
| 120 | 6492-6492 | Assign | open | 1/1 | 0/0/0 | `_ungrounded_deed = False` |
| 121 | 6493-6502 | Try | closed | 3/7 | 0/1/2 | `try:` |
| 122 | 6504-6505 | Expr | open | 1/1 | 0/0/0 | `self._log(thought, about, unresolved, intention, train_id=_step_train_` |
| 123 | 6506-6506 | Expr | open | 1/1 | 0/0/0 | `logger.info("[monologue] (%s) %s", about[:30], thought[:90])` |
| 124 | 6510-6518 | Try | open | 3/5 | 0/0/0 | `try:` |
| 125 | 6524-6558 | Try | open | 17/22 | 1/1/1 | `try:` |
| 126 | 6562-6569 | Try | closed | 3/7 | 0/1/1 | `try:` |
| 127 | 6573-6580 | Try | open | 6/7 | 1/1/1 | `try:` |
| 128 | 6600-6621 | Try | open | 11/13 | 1/1/1 | `try:` |
| 129 | 6635-6655 | Try | open | 9/11 | 1/1/1 | `try:` |
| 130 | 6670-6683 | Try | closed | 3/10 | 0/1/1 | `try:` |
| 131 | 6691-6697 | Try | open | 3/4 | 0/0/0 | `try:` |
