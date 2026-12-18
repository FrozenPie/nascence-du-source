# Who reads the record-only CPU judges (2026-12-11, J-5920)

Founder's question, about switching them off: "We need to make sure these are not doing something for an active plan.
The data might just not be used yet."

Read-only. Du down, no model calls, nothing switched, no code changed. Compute is for the last run (12-10 22:19 to
12-11 09:18) from `docs/reviews/cpu_lane_load_2026-12-11.md` section 3. Row counts were read from the live logs today.

## 1. Answer

**None of the eight is without a reader, so there is no retire candidate.** Three have collected what their stated read
needs. Three are still short and can be judged at night. One is not a shadow at all and must stay live.
One (consolidation) has met its job's count but not the founder ruling's figure.

| Judge | Recommendation | Port | Compute, last run | Rows / needed | Gate |
|---|---|---|---|---|---|
| Episodic buffer judge (P-0122) | **Pause (gate met)** | :11439, fallback :11440 | about 1,000 s | 221 valid / 100 | met |
| Memory drift grade (P-0064 recall, P-0093 grade) | **Pause (gate met)** | grade :11439, recall :11441 | about 1,000 s (inferred) | 80 gists with 3+ recalls / 10; 117 sleeps / 3 | met |
| Stand/deed link (P-0134) | **Pause (gate met)** | :11440 | 117 s | 1,097 rows; the 40-case pack is already built | data met; live-hours clock 164.9 / 168 |
| Consolidation judge (P-0126) | **Defer to night** | :11440 (tiebreak :11437) | 704 s | 127 judged / about 100; 13 flagged / 20 | job met, ruling not |
| Curiosity pre-fire (P-0118) | **Defer to night** | :11440 | 862 s | 4 scored flow rows / 150 | not met |
| Dream resolution (P-0107) | **Defer to night** | :11440 (tiebreak :11437) | 211 s | no row count; waits on an event | not met |
| Decomposed critic (P-0017) | **Defer to night** | :11439 | about 280 s | 20 / 50, and 1 / 30 | not met |
| Commitment 'achieved' (P-0125) | **Keep live** | :11440 | 2,251 s | 5,007 rows; 143.1 / 168 live hours | it is a live gate |

Pausing the three removes about 117 s from :11440 and about 2,000 s from :11439. Deferring the four moves about
1,800 s off the day on :11440 and about 280 s on :11439.

## 2. What "defer to night" needs (not built)

`core/unread_judges.py` saves a judge's whole input to `data/judge_pending/pending.jsonl`. It has **no night runner**:
`scripts/unread_judge_queue.py` only lists items and takes a hand verdict from Claude or an auditor. Hand judging would
change the judge, which breaks these reads (D-0566 names the judge family; the episodic control is tied to prompt and
model). So deferral that keeps a read intact needs a small runner that:

1. replays each saved item through the same seat and prompt;
2. writes the same row shape into the same log the reader already opens;
3. keeps the original cycle time as `ts` (job gates and weekly splits count by `ts`).

Until that exists, "defer" means switching to save-only and the log stops growing. The saved inputs are not lost.
The same save-only switch is the safest way to do the three pauses too.

## 3. Per judge

### Episodic buffer judge: pause (gate met)
- Reader: J-3557 (open). Control J-3556 passed. `scripts/episodic_buffer_judge_report.py`.
- Gate: 100 valid rows and the control passed. 221 valid of 271; control `passed` on the current prompt fingerprint.
- **J-3557 will still show "unmet"**: its gate counts rows since the current boot, so it resets at every restart.
- Last read: no finding records a read of the live log. The report run today gives: unsupported rate 0.34 of rows and
  0.44 of dissonance entries, scene invented 0.018, coherence 0.85 or higher 0.27 unsupported against 0.57 below. The
  read and its ruling are still owed; I made neither.
- Night: input is a snapshot of streams, scene and dissonance, so it could be deferred if more rows are wanted.

### Memory drift grade: pause (gate met)
- Reader: J-3448 (open), D-0533 (founder), plan `memory_levels_plan` Phase 3. `drift_status()` also shows in du_pulse.
- Gate: 3 sleeps and 10 gists with 3 recalls. Now 117 sleeps and 80 eligible gists.
- D-0533 defeater (60% or more snap back after 3 recalls, over 4 weeks): 45% over 4.8 weeks, not tripped.
  Moves-and-holds is 3 of 80 (4%), unmoved 41.
- Last read: J-3447 / F-4728 (11-14) measured the noise floor only. The gate itself has no recorded read.
- Pause the recall and the grade together. The grade decides whether a gist snaps back, which sets what the next recall
  starts from, so recalls without grades would not be the same measure. For the same reason it defers badly: each grade
  has to land before that gist's next recall.
- If Phase 3 goes on past the read, no promotion threshold is ruled and it would need to be switched back.
- Compute is inferred: 19 drift rows out of 67 grade calls on :11439 in the last run (about 3,400 s in all). The other
  grades are the live gist distil and are not part of this.

### Stand/deed link: pause (gate met)
- Reader: J-4449 (read and 40-case sheet, open), J-4514 (model labels), J-4450 (deferred), plan
  `stand_kinds_and_accumulation` item 8, D-0810.
- Gate: 7 days, written as 168 live hours; 164.9 so far. The clock counts Du's uptime, so it runs out whether or not
  the judge is on.
- Rows: 1,097 on 312 stands (434 linked, 236 not linked, 427 unclear, 241 with an error). The sheet needs 10
  overlap-fired not-linked cases; 17 exist. The blind pack is in `docs/lab/J-4689_data` with no labels yet.
- Last read: F-5801 (11-26, 487 rows).
- Later use: `core/stand_view.py` keeps `standing` empty until this judge passes. If it passes and P2 is built, it
  has to be switched back on.
- Night: input is one stand plus one candidate, so it can be saved. The once-per-pair check reads the log, so a deferred
  version needs a pending marker or each scan saves the same pairs again.

### Consolidation judge: defer to night
- Reader: J-5171 (open, founder read), D-0566 (founder: log only until he has read the verdicts, then withhold
  failures), plan `memory_knowledge`. `scripts/consolidation_judge_read.py`.
- Rows: 191; 127 judged, 13 flagged (10.2%, inside the 5 to 60% band), 64 with no verdict because a hub was unavailable.
- Gate: J-5171 says wait for about 100 judged (met). D-0566's "read of 20 flagged wisdoms" is not met (13). The founder
  read can be done now; he may accept 13.
- Last read: F-6009 (11-29).
- Night: input is the wisdom and its source cycles, nothing waits for the answer. A night run should also cut the
  no-verdict share (inferred).
- If withholding is ever switched on, this stops being a shadow and has to answer before the wisdom is served.

### Curiosity pre-fire: defer to night
- Reader: D-1338 (by claude, 12-08), D-0843 (founder: keep shadow), D-0608, plan `curiosity_goals_dreams`.
  `scripts/curiosity_prefire_report.py`.
- Gate: 150 paired rows that read the flow prompt's outside material, then a promotion question for Travis.
- Rows: 970 in all, but the older ones do not count (F-6702: no studied material from 11-29). Since the J-5757 fix: 34
  flow rows, 19 with no outside item (no call by design), **4 scored**.
- Last read: F-6702 (12-08).
- 13 of 20 calls failed in the last run, so at this rate the gate is weeks of live time away. Night judging should raise
  the yield (inferred). Flow material can still exceed the hub's 8,192-token window (F-6722), night or day.
- Night: save the material, the candidates and which one fired. The live pick does not wait for the check.

### Dream resolution: defer to night
- Reader: D-0580 / D-0830 / D-0842 (founder: measurement only, ask again when resting endings are live closes), D-0920
  (founder), D-0356's agreement defeater, and `core/closure.py record_rest_closes`, which marks a rest-close
  shadow row certified when this panel says resolved (2 of 112 so far).
- Rows: 522. Since 11-05: 146 rows, 5 resolved, 114 not, 27 no verdict. D-0830's retire condition (under 1% resolved
  over a month with no reader) is not met on either half.
- The trigger cannot fire yet: `core/dream_rest.RESTING_ENDING` is still `"shadow"`.
- Last read: F-5050 (11-18); F-4922 (11-20) was a lab on the prompt, not on the log.
- The registry says WRITE-ONLY and the code comment says it sets the close label. With `obs_dream` on (it is, in
  `data/flow_switches.json`) the verdict sets nothing and goes only to the log and the observer.
- Night: input is the arc text. **Order matters:** it has to run before `record_rest_closes` in the nightly pass, or
  those rows read as not certified by the panel.
- It is the weakest case of the eight. It has readers, so I do not call it a retire candidate.

### Decomposed critic: defer to night
- Reader: J-3638 (open), J-4020 (open, lab), D-0594 (founder), D-0699 (founder), plan
  `thought_cycle_as_manifest_loop` / `prompt_registry`.
- Gates: J-3638 wants 50 rows with `judge_ok` (20 since 11-14; its gate also resets at each boot). J-4020 wants 30 new
  rejections with a draft over 200 characters (**1**; the queue shows 23 / 30 because it counts all rows).
- It runs on human turns only, so at this rate J-4020 will not be reached soon.
- Last read: F-4929 (11-16): the yi grader gave 0.53 precision. That is between "retire" (under 0.4) and "promote" (0.8).
- **For the founder:** D-0699's revisit condition (yi at 0.4 or more) has fired and I found no later ruling on this log.
  D-1443 and J-5811 are about the Critic more widely; neither names this log.
- Night: input is the draft, the stimulus and the legacy verdict; nothing waits for it.

### Commitment 'achieved': keep live
- Not a shadow despite the name. `ACHIEVED_JUDGE_GATES_RETIREMENT = True`: a stand retires as achieved only on
  "fulfilled" (D-0815, founder).
- Readers: J-4870 (one-week defeater check, 143.1 / 168 live hours), J-4176 and J-5656 (the commitment closure arm,
  which only gets rows after a "fulfilled"; none since 11-16), D-1289 / D-1292.
- Rows: 5,007; fulfilled share 1.0%, so D-0815's "under 20%" defeater already reads as tripped.
- Last read: F-6858 and F-6863 (12-09).
- Deferring it as it stands would hold every stand: verdicts are kept in memory (`_judge_verdicts`), so a night runner
  would also have to hand them back to the gate across restarts. Pausing it stops all achieved retirements.
- The cost can be cut another way (ask less often per stand; F-6523 found a median of about 38 asks per stand). That
  changes behaviour and is the founder's call. D-1292 (insights stop being stands) should also lower it (inferred).

## 4. Not verified
- No model was run. Night runtimes and any change in verdicts from judging later are untested.
- Port and compute figures come from the load report; the drift share is my estimate.
- Only the episodic, drift, curiosity and consolidation readers were run today; other counts are my own tallies of the
  logs. `scripts/achieved_fulfilled_share_read.py` was also run.
- I searched code, jobs, decisions and findings by each judge's names and ids. A reader that names none of them would be
  missed.
