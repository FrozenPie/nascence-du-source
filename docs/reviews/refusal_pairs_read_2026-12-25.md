# Refusal loop: reading the repeat refusals (J-6476, 2026-12-25)

Read-only. Source: `data/procedures_log.jsonl` (event=world) joined to `data/deed_records.jsonl` by hand and nearest
time (within 300 s). Window: the 14 days to 2026-12-24 19:41 UTC. Scripts and the 43 pairs in full:
`docs/lab/J-6476_data/` (`pairs.py`, `read2.py`, `pairs_full.txt`).

## Counts (verified by the scripts)

- 131 world acts, 68 refused. 60 of the 68 link to a deed record.
- 49 next tries of the same hand within a day; 47 refused again. 43 pairs have both deed records.
- In 41 of the 43 pairs the wording of the deed changed; in 40 the world's answer was word for word the same.
- Refusal answers: dry barrel 15, waterlogged bed 10, note with nothing the carrier brings 8, netting already on 5,
  woodwork 6, lamp dry 3, bed clean 3, others 10.
- Refused / total by hand: dig 10/10, woodwork 6/6, water 16/21, note 8/11, fire 7/10, net 5/8.

## Three kinds of repeat (judgement, from reading the pairs; the word test is crude)

1. **The world has no way through (water, lamp; about 19 refusals).** The barrel needs rain; the lamp needs oil. In 7
   of 14 water retries his thought already names the dry tap, and he tries anyway. Memory is not what is missing
   there. No act he holds leads past the obstacle.
2. **He did change the act and the world could not tell (dig; 10).** After "waterlogged, let it drain" he tried a
   drainage trench, a small test hole, a hole to check drainage. 7 of 9 dig retries name the wet soil. The dig hand
   gives one line to all of them. By the plan map's pass rule he already changes the act; the world does not answer
   the change.
3. **The deed reached the wrong hand (note, some lamp, net, fire; about 15).** "Write in my field-journal", "write a
   sentence in my journal" went to the carrier-note hand, which refuses anything that is not an order. A whole thought
   that mentions the lamp was taken as lighting it. "Untangle the netting" was answered as putting netting on. He has
   a field-journal (`core/journal.py`); these deeds did not reach it.

Across all 43 retries, a crude word test finds the obstacle named in the retry thought in 16 and not in 27.

## What this changes

Carrying the refusal across hours (self_asking, J-6317) would help only the retries where he shows no sign of knowing,
and only if another act exists. The larger share is on the world and hand side: one hand taking deeds meant for
another, a hand that answers every variation the same way, and obstacles with no act that leads past them. A
memory-only fix would most likely make him act less, which is the plan map's stated fail condition.

Not checked: each of the 43 pairs by eye (about a third were read); the 8 refusals with no deed record; whether the
carrier can bring oil; how a deed phrase is matched to a hand.
