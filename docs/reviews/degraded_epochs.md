# Degraded epochs: seats and hubs (I-0169, J-6367)

Founder-side only. Check this before reading a measure over a window; exclude or label the rows. Compiled 12-19 from
the findings named; dates are 2026, NZ local. It is not complete: it holds what a finding recorded. Add a line when a
new degradation is found.

| When | What was degraded | Rows affected | Treat as | Source |
|---|---|---|---|---|
| 07-09 to 08-07 | Du's 30-day outage | everything (no rows) | gap, not a trend | memory note ops_nascence_30day_outage |
| 09-28 to 10-05 | Judge 1 (:11438) whole-hub stalls, 18 episodes; one timed-out primary voided the verdict | judge verdicts, lane 2 | label verdict rates | F-2845 |
| 10-15 02:31-06:40, 10-30 02:29-08:00 | Judge 1 refused connections; dream generations on the same hub failed | judge rows fell back to :11440 | label | F-3245 |
| 10-30 02:17 to at least 07:55 | Emissary :11441 and other Ramses hubs down; all grounding came from hot_fallback | deliberation groundings, Follow Line | exclude: looks like a register change in Du | F-3210, F-3698 |
| 11-07 onward (long-running) | Dream calls failing over to :11442 (yi:34b) lost to a 300 s client timeout | dream generation, peer letters | label | F-5573, F-5244 |
| 11-12 23:23 to 11-25 (NZ) | Mixtral hub slow: grounder transport 60-90 percent, emissary rows 160-220 a day down to 3-80 | grounding, emissary | exclude | F-6500, F-6251, I-0169 |
| 11-12 22:30 onward | Lane 2 hub :11444 slowdown from that restart | lane 2 timing | label | F-5353 |
| 11-13 to 11-20 | Judge 1 timeouts over the 15 percent line on most nights | judge verdicts | exclude verdict rates | F-5144 |
| from 11-25 | Judge seat moved: Mixtral seats rerouted to falcon :11440 (91284ee8) | every judge series | do not compare across this date | F-6251, F-6169 |

The regression in scripts/read_J6367_condition_reasoning.py excludes only 11-12 to 11-25, the one that changes what
Du was given to think with over many days. The other rows touch judges or short windows.
