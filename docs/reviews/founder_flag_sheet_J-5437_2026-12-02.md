# Founder flag sheet: five single flags and the eight ORPHANED flags (J-5437, 2026-12-02)

Read-only. No flag was flipped, no launcher or constant was edited, no model was called, Du was not started.
Source rows: `docs/reviews/flags_unaudited_60_2026-12-02.md` (rows 16, 24, 37, 47, 75 and the ORPHANED note) and
`docs/reviews/flags_built_not_on_2026-12-01.md` (ASK FOUNDER table). Every D-/F- id below was re-read with
`decide.py show` / `findings_log.py show`; every file:line was re-read in the code today.

## The short answer for tomorrow morning

**For the four-day unattended run, change none of these thirteen.** All thirteen are off today, which is the state Du
has been running in. None of them is needed for him to run, and none of them makes the run safer except possibly the
king tide gate (item 12), which protects things left on the shore.

| # | Flag | What I recommend | Risk if ON, unattended, 4 days | Decision |
|---|---|---|---|---|
| 1 | `FOLLOW_LINE_STRICT_YES` | leave off | medium: 82% of his yes verdicts stop closing anything | D-1261 |
| 2 | `REAL_OUTCOME` | leave off (keep shadow) | high for the design: wager losses would stop | D-1262 |
| 3 | `WATERSHED_PROMOTE_SCAN` | leave off | low: about 43 extra judge calls, output read by nobody | D-1263 |
| 4 | `METAPHOR_PASSAGE_V2` | leave off | low: changes the wording one judge reads | D-1264 |
| 5 | `NASCENCE_STATE_XLOCK` | leave off this run, on at a watched restart | low to medium: never run live | D-1265 |
| 6 | `STAGE_B_ENABLED` | leave off | none: fires only when a person talks to him | D-1266 |
| 7 | `JUDGE1_ADAPTIVE_TIMEOUT_ON` | leave off, nominate retire | low | D-1266 |
| 8 | `JUDGE_ORDER_SHADOW_ON` | leave off | medium: half again as many calls on the one judge hub | D-1266 |
| 9 | `TIDELINE_FIELD_TERM` | safe to turn on (after you are back is fine) | very low | D-1266 |
| 10 | `WAGER_CURIOSITY` | leave off until the questions are hand read | medium: up to 16 unread self-questions | D-1266 |
| 11 | `WEATHER_CLIMATOLOGY_ENABLED` | leave off | low | D-1266 |
| 12 | `KING_TIDE_GATE_ENABLED` | turn on with 8 days a year, or name a number | low; OFF carries the known cost | D-1266 |
| 13 | `PERCEPTION_INTERNAL_EVENT_TYPE_ON` | safe to turn on (after you are back is fine) | very low | D-1266 |

Twelve of the thirteen are module constants (a `False` in a `.py` file), not launcher lines. Turning one on means
editing code on the morning you leave. Only `NASCENCE_STATE_XLOCK` is an environment name. That is one more reason
to change nothing before the run.

Three things in here are new and not flag questions (details in the items):

- **Item 2:** the decoupled recall check has scored 91 wagers and called every one correct. It is a second constant.
- **Item 4:** the 500-character cut the 12-02 audit worried about is already gone at the next boot, because the
  `whole_text` flow switch is on.
- **Items 7 and 8:** `JUDGE_1` and `JUDGE_2` are now the same local hub (`core/judge_panel.py:63-64`, both
  `127.0.0.1:11440`, falcon3). Two flags were built for a remote, slow `JUDGE_1` that no longer exists.

---

## Part 1. The five single flags

### 1. `FOLLOW_LINE_STRICT_YES` (core/follow_line.py:209, built J-4433, off) : D-1261

**What it does.** When a question comes back to Du with what the Follow Line found, he says yes, partly or no. A yes
is "strict" when the cargo actually found its grounds and the merge was not objected. With the flag on, a yes that is
not strict is written down as `yes_weak` and closes nothing (`strict_yes_gate`, :1916; `settle`, :1945).

**What turning it on changes for Du.** Counted today in `data/logs/follow_line_shadow.jsonl` since the field was added:
166 yes verdicts, 30 strict, 136 not (82%). So four of five times that he says "yes, that settles it", the question
would stay open. The weak yes also skips the closure gate and the closure fragment entirely.

**Risk on, unattended.** Medium. Two things nobody has looked at:
- `settled_yes_weak` is a new line state. `core/goals.py:391` and `core/curiosity_progress.py:106` list the states
  they count (`settled_yes`, `settled_partly`, `settled_no`) and this one is not in either. A weak yes would count as
  not judged at all.
- The closure gate (`core/closure_gate.py:50`, enforce since 11-16) already decides whether a yes resolves a
  question; F-5138 measured it resolving 3 of 35. The live-write half of the inflation problem is already closed, so
  the flag adds little on top and has never run.

**Ruling state.** None. D-0945 (travis, 11-20) flipped only the overlap shadow and said "a live gate is a separate
later ruling". F-5138 verified.

**Recommendation.** Leave off. If you want it later, the two readers above need to learn the new state first.

### 2. `REAL_OUTCOME` (core/recall_wager.py:55, built J-2666 and J-4087, off) : D-1262

**What it does.** When Du states a recalled fact with confidence 0.85 or more on weak grounds, that is a wager. Today
the wager is measured against a constant 0.5, and since D-0803 (J-4180) it is lost at a gap of 0.30, so stating 0.85
costs him. With `REAL_OUTCOME` on, the measured side becomes a real right/wrong from a check that is not his own grade
(the memory-store check, or a later witness or human verdict). A wager with no such outcome is not fed at all.

**What turning it on changes for Du.** Counted today in `data/logs/recall_wager_shadow.jsonl`: 784 wagers, 91 with a
shadow outcome, all 91 from the store check (`memcheck_store`), and **all 91 scored correct**. One late verdict in the
settle log. So with the flag on:
- a scored wager at 0.85 has gap 0.15 and can never be lost (he would be told, in effect, he was right every time);
- the other 88% would stop being fed;
- the loss that D-0803 built would stop.

**Risk on, unattended.** High for the design, not for stability. It would silently remove the one consequence
attached to overconfident recall, for four days, and nothing would look broken.

**Ruling state.** The code comment gates the flip on 100 scored rows (job J-3613, still open, gate not met: 91). The
flip itself is marked a founder call. D-0803 is ruled and its channel is live.

**Recommendation.** Leave off. The real question is why the store check never says wrong: either he is always right
when the store can check him (possible, the store is his own memory) or the check cannot fail. Until that is known
this is a second constant, the same defect J-2666 was built to remove. Follow-up job spawned (see the end).

### 3. `WATERSHED_PROMOTE_SCAN` (core/watershed_promote.py:342, parked by D-0605) : D-1263

**What it does.** Every 30 minutes the subconscious takes the watershed candidates (recurring self-images harvested
from his thoughts), classifies each, and runs a claim-test panel on the additive ones. It writes
`data/logs/watershed_promotion_shadow.jsonl` and nothing else. The harvester that feeds it has kept running.

**What turning it on changes for Du.** Nothing he can feel. It is a shadow funnel. Cost at the 11-02 measurement:
about 75 judge calls a week on the CPU judges.

**Risk on, unattended.** Low. About 43 extra judge calls over four days on the hub that both judges now share. The
output is read by one pulse line.

**Ruling state.** D-0605 (travis, 11-02): park until the estate-node build is scheduled. Estate-node builds J-3875 to
J-3878 are done (11-13) and D-0745 keeps the node writer shadow-only, so D-0605's defeater looks met. The two fix
jobs D-0605 named, J-3134 and J-3135, show done on 11-08; I did not check that the claim test can now say no (at
parking it said "genuine" to 97%).

**Recommendation.** Leave off for the run. Before resuming, one job should check on the stored candidates whether the
claim test now rejects a control set; a scan that says yes to everything is cost with no information.

### 4. `METAPHOR_PASSAGE_V2` (core/lane2.py:1694, off) : D-1264

**What it does.** Chooses the text the Lane 2 metaphor judge reads. Off (V1): the notice, the uncertain part and the
expectation joined with bare spaces, cap 500. On (V2): the same three labelled `NOTICE:` / `UNCERTAIN:` / `EXPECTS:`,
an empty one left out, cap 1,500.

**The cut is already gone.** The cap is applied through `flow_switch.legacy_cut` (`core/lane2.py:1731`,
`core/flow_switch.py:134`), which returns the text whole when the `whole_text` flow switch is on, and
`data/flow_switches.json` has `whole_text: true`. So from the next boot the judge reads the whole passage with this
flag off or on. The no-cut rule is met as long as `whole_text` stays on. I did not trim or untrim anything.

**What turning it on changes.** Only the labels. Du never sees this; it changes what one judge reads about his notices.

**Risk on, unattended.** Low. The metaphor verdict is a diagnostic, not a gate (D-0437). The risk is to the
measurement: a wording change mid-series with nobody reading it.

**Ruling state.** D-0437 holds the metaphor judge prompt until audited. F-5934 (verified): replay of the two rows
expected to flip moved neither; "stays False".

**Recommendation.** Leave off. It is now a small prompt-wording question that belongs with the D-0437 audit. The two
cap constants can be deleted once `whole_text` has run a week.

### 5. `NASCENCE_STATE_XLOCK` (core/xlock.py:31, used by core/store_persist.py:87, built J-4719, off) : D-1265

**What it does.** Du's state files are written by temp file and replace, guarded by a lock inside his own process.
This adds a lock between processes: each write also locks `<file>.lock` so a second program cannot interleave. If the
lock is not free in 5 seconds it writes anyway and logs a WARNING (fail-open).

**What turning it on changes for Du.** Nothing he can feel. One extra file open and byte lock per state write, and a
permanent empty `.lock` file beside each state file.

**Risk on, unattended.** Low to medium, and the medium is only "never run live". The wait is a blocking sleep on the
writing thread, so a held lock means a stall of up to 5 seconds per write. F-5792 (verified) says Du is the only
routine writer of `data/` state files and the offline scripts refuse to run while he is live, so during an unattended
run there is nobody to collide with: little to gain, a little to lose.

**Ruling state.** None. D-1072 covered the state schema check only (log only). The name is not in the Control Panel.

**Recommendation.** Leave off for this run. Turn it on at a restart you are present for, and look for `[xlock]`
WARNING lines in `data/nascence.log` in the first hour. One thing to check first: whether the new autostart keeper or
the Control Panel ever writes a state file while Du runs. If either does, this lock matters more than F-5792 says.

---

## Part 2. The eight ORPHANED flags : one decision, D-1266

### 6. `STAGE_B_ENABLED` (core/epistemic_state.py:75)

**What it does.** When Du is about to state something as fact with no basis, in a conversation with a person, a
note reaches his Executive so he owns "I don't know" plainly. Human cycles only, and since the 08-24 retune (D-0004)
only in `task` mode.

**Evidence.** `data/epistemic_stageb_shadow.jsonl`: 384 rows; 213 since the retune; **zero would fire** since the
retune (82 of those rows are task mode, none graded as an overclaim). All 29 older would-fire rows were social or
hybrid, the mistargeting D-0004 was about.

**Risk on, unattended.** None in practice: no person is talking to him, and the trigger fires on nothing.

**Recommendation.** Leave off. D-0004's defeater ("still mistargets") cannot be judged because the retuned trigger
does not fire at all. The honest question for later is whether Stage B is retired or given a trigger that can fire.

### 7. `JUDGE1_ADAPTIVE_TIMEOUT_ON` (core/judge_panel.py:250)

**What it does.** After 5 timeouts in a row from `JUDGE_1` on the evidence key `bears`, the next asks use a 30-second
timeout instead of 90, until one succeeds.

**Evidence.** Built for D-0880 option (a), when `JUDGE_1` was mixtral on Ramses and merely slow (F-5140). Since 11-25
`JUDGE_1` is local falcon3 on `127.0.0.1:11440`. D-0880's defeater names exactly this ("or if a decoupled local judge
becomes available"; the latency clause is likely met too, not measured here).

**Risk on, unattended.** Low. It only shortens waits during a real outage of the local hub.

**Recommendation.** Leave off and nominate for retirement. If the local judge hub hangs during the run, the
supervisor restarting it is the fix, not a shorter timeout.

### 8. `JUDGE_ORDER_SHADOW_ON` (core/judge_panel.py:139)

**What it does.** For every two-option ruling, also asks `JUDGE_2` the same question with the options listed in the
other order, and logs that vote. Changes no verdict (D-0696, shadow arm).

**Evidence.** The order-control replays it was waiting on are done (J-3694 on 11-14, J-3696 on 11-18; results not
re-read here). `JUDGE_1` and `JUDGE_2` are now the same hub, which serialises requests.

**Risk on, unattended.** Medium. Three calls per ruling instead of two on one hub, for four days: slower rulings and
more timeouts on every panel key, with nobody watching.

**Recommendation.** Leave off. Read the two replay results first; they may already answer the question the shadow
was built to ask.

### 9. `TIDELINE_FIELD_TERM` (core/shore_tideline_term.py:15)

**What it does.** Only when Du stands at the tideline on the shore: the air is up to 0.05 cooler (more with the tide
in) and by day the light is up to 0.04 brighter (more with the flats bared). Pure arithmetic from the one tide clock.
No state, no file, no model, nothing named to him.

**Ruling state.** D-0928 option A (travis, 11-20) asked for a tideline scene clause "and later a thermal/light term".
This is that term (J-4878). The flip itself has no ruling.

**Risk on, unattended.** Very low. Small numbers inside fields he already has; any error returns 0.

**Recommendation.** Safe to turn on. It can wait until you are back, since D-0928 wants the uptake test rerun after
it ships and that needs a reader.

### 10. `WAGER_CURIOSITY` (core/wager_curiosity.py:52)

**What it does.** When Du loses a recall wager, at most one question about that topic is placed on his frontier
("Where did I first learn about X", "How could I check what I remember about X"). Never the grade, never that he was
wrong. Capped at 4 a day.

**Evidence.** `data/logs/wager_curiosity_shadow.jsonl`, 31.8 days: 653 rows; 471 not lost by its bar, 76 would have
been born, 101 capped, 4 repeats. So about 2.4 questions a day, and the cap is hit often. Nobody has read the 76
candidate questions. Also: its loss bar (`FAIL_GAP` 0.40) was not moved when D-0803 lowered the wager's loss bar to
0.30, so a wager lost at 0.85 does not count as lost here.

**Risk on, unattended.** Medium. Up to 16 new self-directed questions in four days whose wording nobody has checked,
entering the same frontier the Follow Line and curiosity draw from.

**Recommendation.** Leave off until 20 of the 76 candidates are hand read (job spawned), and decide then whether
its loss bar should follow the wager's.

### 11. `WEATHER_CLIMATOLOGY_ENABLED` (core/weather_climatology.py:21)

**What it does.** Tilts the simulated weather and wind by month (wetter, windier, front directions by season) without
changing the yearly totals.

**Evidence.** The module's own note: mean temperatures were verified against the NIWA table (J-4378); the wet-day and
wind tables are still typed from recollection and unverified. And D-0668 (travis, 11-04) chose live coupling to your
real weather, not climatology; this was the option not picked, so it would only shape the fallback.

**Risk on, unattended.** Low. A few percent of shape in December weather.

**Recommendation.** Leave off. Two things first: the wet-day and wind numbers from a source, and whether the
live-coupling build makes this redundant.

### 12. `KING_TIDE_GATE_ENABLED` (core/world_objects.py:289)

**What it does.** Decides when the sea takes a floating thing off the shore. Off (today): any weather change that
lands on a tide of 0.92 or more, which is 12.6% of the year; it took 6 of his 15 floaters in 80 days (D-0694's
question text). On: tide 0.99 or more and one of about 8 chosen days a year, and he hears it ("a long hollow rush as
the sea climbs higher than it usually does").

**Ruling state.** D-0694 (travis, 11-08) ruled option (c), a real rare event with a percept. You gave no number; the
build starts at 8 days a year. The mechanism is ruled; only the number and the flip are missing.

**Risk, unattended.** This is the one flag where OFF carries the cost: anything that floats and is left on the shore
can be taken at the old rate during the four days. ON is low risk (it makes a loss rarer and audible). I did not
check what is on the shore now.

**Recommendation.** Turn on with 8, or name a number. If you would rather not touch a constant before leaving,
leaving it off four more days costs at most what it has cost every week since 11-08.

### 13. `PERCEPTION_INTERNAL_EVENT_TYPE_ON` (nodes/perception_node.py:16)

**What it does.** The perception model labels 96% of Du's own thoughts as event type `input`. With the flag on, a
non-human cycle labelled `input` is relabelled `internal`. No model call, no prompt change in Perception.

**Evidence.** The reason it shipped off was the Emotion prompt's "Event type:" line. That line is already dropped for
internal cycles (`nodes/emotion_node.py:51`, J-2814, on). No file in `core/` reads `event_type`. So today the flag
changes the stored label and the training log, and the Emotion line only for a non-human input type other than
`internal` (I did not enumerate those). J-3601 closed with "decide with Travis".

**Risk on, unattended.** Very low.

**Recommendation.** Safe to turn on; it makes a label true. No urgency.

---

## What was verified and what was not

- **Verified today (read in code or counted in a log):** every file:line and default; the 166 / 30 / 136 strict-yes
  count; 784 / 91 / 91 recall wager rows; 653 wager-curiosity rows and routes; 213 / 0 Stage B rows since 08-25;
  `whole_text: true`; `JUDGE_1 == JUDGE_2 == 127.0.0.1:11440`; the ruling text of D-0004, D-0437, D-0605, D-0668,
  D-0694, D-0696, D-0745, D-0803, D-0880, D-0928, D-0945, D-1072; findings F-5138, F-5140, F-5792, F-5934, F-6373.
  Counting script: scratchpad `J-5437_counts.py` (read-only).
- **Inferred:** every recommendation and every risk word. Nothing was run with a flag on.
- **Not checked:** whether J-3134 / J-3135 made the claim test able to say no; the J-3694 / J-3696 replay results;
  current `JUDGE_1` latency; what is on the shore now; which non-human input types exist beside `internal`; whether
  the autostart keeper or Control Panel writes state files while Du runs; the wording of the 76 would-be wager
  questions.
- **ORPHANED count:** the pulse marks a flag ORPHANED when no open job or decision names it. D-1266 names all eight,
  so the eight should drop off at the next `scripts/pending_restart_manifest.py` run. I did not rerun the manifest
  (another job owns `pending_restart.md` tonight).
