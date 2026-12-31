# Cat hole: replay read for the founder (2026-12-08, J-5688)

**What this is.** The live shadow log cannot fill while the study door stands open (F-6180). This replays the
recorded cat ticks with the door forced shut and the gap off. It is the shadow read the plan asks for before any
`cat_hole_live` flip. Nothing was flipped. Source: `docs/lab/cat_hole_replay/summary.json`; 2,988 ticks outside
walks, 650 mid-walk ticks.

## Would-have rows by hook (4,993 written)

| hook | calls | rows written |
|---|---|---|
| draught | 2,988 | 1,920 |
| can_get_in | 2,382 | 1,479 |
| crossing, tick gate | 627 | 596 |
| leave_route | 625 | 545 |
| crossing, walk landing (new) | 318 | 318 |
| crossing, ears reaction | 129 | 129 |
| crossing, tom hide | 6 | 6 |

The replay writes at most one row per kind and route per 5 minutes of recorded time. `draught`, `can_get_in` and
`leave_route` are asked on every matching tick here, so read them as upper bounds. The record was made with the
door open and is not re-simulated (a refused crossing does not hold her for the next row), so none of these
forecasts a frequency.

## Held indoors

- 19 recorded exits from indoors to hunting or gone: all 19 now stay in, asking out (J-5663).
- 129 ears reactions that crossed the wall: all become asking at the door.

## Follow and walks (this job)

Three faults, all with the gap off, all fixed:

1. A follow could start a walk out of a shut house.
2. A walk ending indoors, including one re-aimed mid-way by a call or a sound, landed her inside.
3. If the door shut while she was mid-walk, the tick gate wrote her back indoors while the walk carried on.

On the record, 316 walks started from indoors and 318 ended indoors (door open at the time). With the door shut,
all 318 landings now end on the doorstep asking in. The fix takes effect at Du's next restart and has no switch,
like J-5663.

## Still wrong

- Thunder: the storm-hide step puts her at an indoor spot from anywhere, shut door or not, and does not clear a
  walk in progress. Found by reading the code; not in the replay. Filed as its own job.
- Gap on: the small arrival delay of a gap crossing (plan section 3b) is still not built.

## What a flip would change

With `cat_hole_live` on, the shut door no longer keeps her in or out: inbound crossings end quietly at a hidden
indoor spot, outbound ones go where she was heading, and the gap adds draught. The flip is yours.
