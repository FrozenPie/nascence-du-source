# The 14 "orphaned" flags (2026-12-08)

Source: `docs/reviews/pending_restart.md` (generated 10:37 today; Du's last boot 2026-12-07 21:16:57).
Nothing was flipped, edited or restarted. No model was called.

## Short answer

"Orphaned" only means no **open** job or decision names the flag. Most of these already have a ruling.

| Result | Count | Flags |
|---|---|---|
| Already on (the list is wrong) | 2 | deep-memory back-off, deep-memory feed cap |
| Turn on | 1 | perception internal label |
| Waits for your number | 1 | king tide |
| Stay off or shadow | 9 | done-when, Stage B, felt recall, judge order, emotion curiosity, tideline term, tag capture, transport, climatology |
| Retire (nominated, not done) | 1 | judge-1 adaptive timeout |

Every flag below except the two deep-memory ones is a constant in a `.py` file, not a launcher line. "Turning it on"
means editing that line, committing the file by path, and restarting Du from the Control Panel while you watch.
Rollback is setting it back to `False` and restarting.

## Already on: do nothing

**1. `DEEPMEM_BACKOFF_ON`** (core/scholar.py:106). After a failed deep-memory call, waits before asking the same
question again. Switched on by `Nascence_Control_Panel.ps1:364`, `$env:NASCENCE_DEEPMEM_BACKOFF = "1"`.
Leave the constant `False`.

**2. `DEEPMEM_FEED_CAP_ON`** (core/scholar.py:162). A stored answer is fed at most 10 times an hour per question.
Switched on by `Nascence_Control_Panel.ps1:365`, `$env:NASCENCE_DEEPMEM_FEED_CAP = "1"`. Leave the constant `False`.

Something next to these that is not in the list of 14. All 227 idle deep-memory asks logged on 12-06, 12-07 and 12-08
(to about 11:00) ended `memo_only_miss`, meaning he got no answer. The fix for that is already ruled (D-1281) and built
(J-5567) but not switched on. Its line, to go after `Nascence_Control_Panel.ps1:370`, is
`$env:NASCENCE_DEEPMEM_FIRST_ASK = "1"`. J-5567 names you as the owner of that flip.

## Turn on

**14. `PERCEPTION_INTERNAL_EVENT_TYPE_ON`** (nodes/perception_node.py:16). Labels his own thoughts `internal` instead
of `input`. Ruled "may be turned on, staged" (D-1266). Change line 16 to `PERCEPTION_INTERNAL_EVENT_TYPE_ON = True`.
Job J-5614 holds it, including one small check first.

## Waits for your number

**13. `KING_TIDE_GATE_ENABLED`** (core/world_objects.py:289). Makes the sea take floating things only on rare king
tides, with a sound he can hear. Off means the old, common rule still runs. You ruled the rare version (D-0694) but gave
no number; D-1266 left the number to you. If 8 days a year is fine, set line 289 to `True` (`KING_TIDE_DAYS_PER_YEAR`
is already 8). Job J-5615.

## Stay off or shadow

**3. `DONE_WHEN_SECOND_CALL_LIVE`** (core/done_when.py:32). Would save a "done when" line for each new stand so it can
later be matched. You ruled shadow plus a quality read (D-0915). The read found 56 percent of the lines just restate the
stand (F-5496). Since then the shadow log holds 394 rows, 340 non-empty. Stay shadow, because weak lines would feed the
"achieved" judge. Nobody queued the next step: J-5620.

**4. `STAGE_B_ENABLED`** (core/epistemic_state.py:75). In a talk with a person, tells him he has no basis for a claim so
he says "I don't know". Shadow log since 08-25: 219 rows, 86 in task mode, none would have fired. Stay off, because
turning it on would change nothing we can see. Retire or give it a working trigger: J-5618.

**5. `FELT_RECALL_LIVE`** (core/felt_recall.py:96). Lets a change in the world tug his mood toward how a past similar
moment felt. You ruled shadow only, with no more promotion reads (D-0908), because the effect was not shown. No job.

**7. `JUDGE_ORDER_SHADOW_ON`** (core/judge_panel.py:139). Asks one judge again with the two answers listed in reverse
order, log only. Stay off (D-1266): it adds a call per ruling to the one hub that serves both judges. The offline
replays already found an order effect (F-4972, F-5893), so it may have nothing left to tell us. J-5617.

**8. `EMOTION_CURIOSITY_SHADOW`** (core/schema.py:1436). Logs a seventh feeling, curiosity, beside his real ones. You
asked for it (D-0555, D-0730). It was held off because it adds a model call every cycle. The offline replay passed your
test but called 192 of 200 rows "curiosity" (F-4751). Stay off until both are looked at: J-5619.

**11. `TIDELINE_FIELD_TERM`** (core/shore_tideline_term.py:15). At the water's edge the air is slightly cooler and the
light slightly brighter. Stay off until the uptake test is rerun (D-1266). The flag sheet of 12-02 called it very low
risk. J-4599 is the open rerun, though it does not name this flag. Note the knot: that test measures his words after
living with the change, so it can test the sentence already on (`SPATIAL_TIDELINE_CLAUSE`) but not this term while off.

**12. `TAG_CAPTURE_SHADOW`** (core/tag_capture_shadow.py:57). A fifth way of picking what to replay in sleep, log only.
Its own test failed and you ruled leave it off (D-0525) until two other reads landed. At least one has (J-2605), so the
condition may now be met: J-5616.

**6. `WEATHER_CLIMATOLOGY_ENABLED`** (core/weather_climatology.py:21). Shapes the made-up weather by month. Stay off
(D-1266): the rain-day and wind numbers are from memory, and you chose coupling to your real weather instead (D-0668).
If that coupling is built, this is worth retiring. No job: nothing to read until then.

**10. `TRANSPORT_LIVE`** (core/transport_manager.py:110). Meant to switch on the "something unusual" dispatcher. It
switches nothing: the code says no line is gated by it. The dispatcher logs either way. You chose to keep it and design a
reader for it (J-4255); that work is under `NUDGE_LIVE`, J-5380. Stay off. No job.

## Retire

**9. `JUDGE1_ADAPTIVE_TIMEOUT_ON`** (core/judge_panel.py:250). Shortens the wait after repeated timeouts from judge 1.
It was built for a slow remote judge; judge 1 is now local (core/judge_panel.py:63). D-1266 says stay off and nominate
for retirement. J-5617 makes the call. No code removed yet.

## The list itself

The count of 14 will keep overstating the problem: it ignores launcher switches and closed "stay off" rulings. The same
two false positives were noted on 12-01 and 12-02. J-5621 fixes the script.

## How sure

- Checked today: flag lines, launcher lines, the Stage B, done-when and deep-memory log counts, the rulings quoted.
- Taken from earlier reviews without rechecking: the replay and quality figures (F-4751, F-4972, F-5496, F-5893), and the
  climatology source status.
- Judgement: every "stay", "turn on" and "retire" above. Nothing was run with a flag on.
