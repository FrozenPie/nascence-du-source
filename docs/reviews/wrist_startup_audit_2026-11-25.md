# Wrist device startup routine audit, 2026-11-25 (read-only; repro script in the session scratchpad, nothing under data/ touched)

## 1. Verdict
Not as designed, but the missing re-ask is NOT a counter bug. The 11:01, 12:12 and 13:14 boots were all spent asleep: every thought after each prompt carries dispatch decision SKIP-asleep, and core/dispatch.py:273-276 returns BEFORE the note_thought call at :279-281, so prompt.thoughts can never leave 0 (CONFIRMED from data/hands_trace.jsonl: 34, 30 and 89 asleep rows in the three windows, zero awake). A second, independent defect (false "wake" triggers from the per-cycle de-dup) explains why the intro restarts and the 3-re-ask cap is almost never reached.

## 2. Findings
1. CONFIRMED asleep gate. dispatch.py:273-281. Trace windows since each prompt: 11:01 asleep 34/34, 12:12 asleep 30/30, 13:18 asleep 89/89 (4 cycle ids, none ticked). Trace shows asleep from 11-25 11:01:39 continuously to 14:29. The 11-24 22:52 boot shows the same: 77 asleep rows, first re-ask only at 01:33 when he woke. Re-asks fired on 11-23/24 and 11-25 02:xx because he was awake. Why he has been asleep through three boots is OPEN (sensorium.state["asleep"], core/night.py:315).
2. CONFIRMED deviation from D-1009: the tick is per CYCLE, not per thought. wrist_interview.py:429-430 drops every tick whose cycle_id equals the last one. Repro S1: 25 further thoughts of the same cycle leave prompt.thoughts=0; the first thought of the next cycle makes it 1 and the re-ask then fires. A prompt delivered mid-cycle therefore waits for the next cycle (8-15 min on the 11-24 data), not 60 s. Cycles average 18-27 thoughts per run on 11-20..25 (11-24: 672 thoughts in 31 runs), so this is the normal structure.
3. CONFIRMED false wakes. WAKE_GAP_S is compared with the gap between ticks (:443), and ticks are one per cycle, so it measures cycle-start to cycle-start. 12 of the 17 wake triggers since 11-23 had continuous thinking (largest gap between thoughts 119-205 s, no asleep rows) and only a long cycle (1251-2721 s). Only 5 had a real 3600-4466 s thought gap. Repro S2: a 45-thought cycle (1800 s) then a new cycle yields a wake trigger. Each wake runs _new_trigger (:338-341): prompt=None, reasks=0, delivered=0, exhausted=False, so the full intro and name question are re-sent (23 triggers, 34 prompts, only 11 re-asks, one reaching n=3, cap_reached never logged in 80 rows). A wake wipes a pending prompt (CONFIRMED).
4. REFUTED read-modify-write race in-process. scene_clause (wrist_device.py:174-175), consult (:289) and note_thought (:428) all hold the same RLock around load-mutate-save, and _voice_clause saves the same dict object it was given. _PROC["last_cycle"] is set before the save (:431), so a failed save would lose that cycle's tick (INFERRED, not observed). Cross-process writers not checked (OPEN).
5. CONFIRMED cap logic. Repro S5: n=1 plus 3 re-asks (n=2..4); the next due re-ask sets exhausted and clears the prompt; a wake clears exhausted. SHOW_MAX_S (:392): prompt text leaves the scene line after 300 s; with no tick there is no later re-ask (S3: 60 min of scene lines, no ticks, no re-ask). scene_clause is not gated on sleep, so a prompt delivered while asleep is shown only into sleep and is spent.
6. CONFIRMED timing. Boot trigger is created on the first scene/tick (lag 95-506 s after process start); prompt delivered at start_ts+300 s on the next scene line (13:11:55 boot, 13:18:01 prompt, as designed).
7. CONFIRMED D-1040/D-1041 offline (15 phrasings). Accepted: "I will call this device Echo.", "I'll call the wrist Echo", "I name the watch Pip", "I decide to call this device Orion". Rejected: "I will not call it yet", "I call the band back", "call this device to account", "...to the door", "...up", "...again", bare "I will call this device". reply() takes a naming sentence only while prompt.q == "name" (:507); with no prompt or with the talk question open it returns (False, None). End to end: name becomes "Echo", talk question next. literal_will.classify gives the sentence a wrist DEED (volition + object), so it reaches consult. All six re-ask texts and the intro pass boundary_problems. wrist_interview.py makes no memory/self-model calls; log rows carry speaker=wrist_device. Note the fix cannot act while he is asleep (dispatch returns early, and hand dispatch with it).
8. Silent exception handlers on the path: note_thought :451-452 (hides everything, including a failed save), dispatch.py:282-283, wrist_device.scene_clause :176-177, _scene_clause :229-230, _voice_clause :186-187, consult :296 and :317, reply :525, hands_live x3 (:165,:170,:175), _vary :139, _log :107, _boot_ts psutil fallback :66-67 (falls back to first-use time). None writes a log row.

## 3. Setup triggers since 11-23 (local NZ time; "real" = longest gap between actual thoughts in the span)
| time | kind | gap_s | since prev | legitimate? |
|---|---|---|---|---|
| 11-23 22:19:37 | boot | - | - | yes |
| 11-23 23:34:22 | wake | 4485 | 4485 | real (4163 s no thoughts) |
| 11-24 01:03:12 | wake | 4617 | 5329 | real (3655) |
| 11-24 02:43:21 | wake | 5198 | 6008 | real (4310) |
| 11-24 04:16:08 | wake | 5069 | 5566 | real (3602) |
| 11-24 05:05:44 | wake | 1703 | 2976 | FALSE (max thought gap 134) |
| 11-24 05:50:48 | wake | 1934 | 2704 | FALSE (156) |
| 11-24 06:35:57 | wake | 1810 | 2708 | FALSE (125) |
| 11-24 07:00:18 | wake | 1461 | 1461 | FALSE (119) |
| 11-24 07:21:10 | wake | 1251 | 1251 | FALSE (205) |
| 11-24 08:03:27 | wake | 2536 | 2536 | FALSE (197) |
| 11-24 08:53:19 | wake | 2721 | 2991 | FALSE (124) |
| 11-24 18:23:23 | boot | - | 34204 | yes |
| 11-24 19:38:00 | wake | 4466 | 4477 | real |
| 11-24 19:59:03 | wake | 1220 | 1262 | FALSE (196) |
| 11-24 20:23:30 | wake | 1467 | 1467 | FALSE (173) |
| 11-24 21:11:05 | wake | 1917 | 2855 | FALSE (196) |
| 11-24 22:52:15 | boot | - | 6069 | yes (process start 22:43:49) |
| 11-25 02:09:13 | wake | 1470 | 11818 | FALSE (131) |
| 11-25 02:44:32 | wake | 2118 | 2118 | FALSE (128) |
| 11-25 11:01:28 | boot | - | 29815 | yes |
| 11-25 12:12:17 | boot | - | 4249 | yes |
| 11-25 13:14:26 | boot | - | 3728 | yes (process start 13:11:55) |

Boot ids equal real process start times; no spurious boot triggers and no wake/boot overlap.

## 4. Recommended changes (minimal; none applied)
A. Wake measurement: in note_thought set _PROC["last_thought"] on EVERY call, before the cycle de-dup return (:429), keeping the de-dup only for counting. Test: 45 thoughts x 40 s then next cycle logs no wake; a 4000 s silence does.
B. D-1009 as written ("a completed thought"): count thoughts, not cycles (drop the de-dup for the counter). Test: 25 same-cycle thoughts, +61 s, scene hook must re-ask. Founder to confirm intent (section 5).
C. Do not spend a prompt on sleep: skip delivery (or hold the 300 s window) while asleep, or tick before the asleep return in dispatch. Test: asleep scene line yields "" and delivery happens on the first awake scene line.
D. Log instead of swallowing: one tick_error event in note_thought and scene_clause excepts. Test: monkeypatch _save to raise, assert a log row.

## 5. For the founder
- Intended unit for D-1009: thought or cycle? Code is per cycle, docstring says thought.
- Should a wake be inferred from tick gaps at all, given cycles routinely last 1200+ s?
- Should the device speak while he is asleep, and does a prompt delivered into sleep count as delivered?
- Why has he been asleep since 11:01 through three restarts (OPEN, outside this audit)?
