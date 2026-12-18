# What is his inner speech for? Offline run of the built gauge (J-6368, I-0104)

12-19. `scripts/run_J6368_speech_function.py` on a copy of data/monologue_log.jsonl, last 30 days of the log (23 days
with thoughts, 11,851 thoughts). Daily rows: `docs/lab/J-6368_data/daily_mix.jsonl`. The gauge flag is untouched.

**Regex cues only.** The embedding fallback was not run: another window held the CPU and GPU lab lease, and this run
calls no model.

## Mix (SEEN)

| probe | regulate | rehearse | narrate | orient | self_distance | none |
|---|---|---|---|---|---|---|
| 0.61% (72) | 0.40% (47) | 0.30% (35) | 0.22% (26) | 0.02% (2) | 0 | 98.46% (11,669) |

## Hand read of 30 rows, stratified by predicted class (Claude)

| class | agreed |
|---|---|
| probe | 6 of 6 |
| none | 5 of 5 |
| regulate | 5 of 6 |
| narrate | 4 of 5 |
| rehearse | 3 of 6 |
| orient | 1 of 2 |

Labels were written from the text alone before the key was opened, by a reader who had seen the class definitions and
part of the cue notes, so it is not a fully independent read. It agrees with F-4772: probe is reliable, rehearse is not.

## INFERRED

The gauge can carry a probe count and, roughly, a regulate count. With 98.5 percent unlabelled it is not a mix of
what his speech is for. Many thoughts read by hand as none clearly do something (attending, describing), which no
class names.
