# Overnight run, 12-26 21:30 to 12-27 09:50

Three waves of jobs and one lab chain. Everything is merged and committed; nothing was pushed. 125 jobs carry a
`job_done` event from the run. Du was not started, so **nothing has been checked live**, and the merged branches' tests
were not re-run after merging. Cut census, function-size ratchet and prompt registry check are green.

## Lab results

| Job | Result |
|---|---|
| J-5740 reasoning battery | 900 of 900. No category differs between bare model, loop, and loop with recall. Two of three categories are at ceiling for the bare model, so this bank could not have shown recall helping (F-7970). |
| J-6296 human line added vs withheld | Share of the next hour's thoughts using a word from the line: human 35%, withheld 4%, same words as his own cycle 5%. Uptake only, one hour, lines written by Claude (F-8016). |
| J-6571 name-the-book wording | The hot model mostly ignores it. Recommend `essay_chapter_books` stays off (F-8002). |
| J-6591 letter notes wording | Neither rewrite meets the bar (F-8011, D-1730). |
| J-6595 capture fidelity | Still fails the bar (F-8015). Nothing wired. |
| J-6435 perceive vs recall | Inconclusive: 3 of 8 planted cases usable, all followed perception (F-8018). |
| J-6450 BM25 re-rank | Query resemblance can explain the gain; no served trial proposed (F-8021). |
| J-6245 harder decision set | Built; hot lane 75/93, falcon3 70/93 (F-8019). The Colibri comparison needs downloads. |
| J-6657 metaphor flags | A narrower list takes precision from 13/49 to 13/15 on the labels it was fitted on (J-6735). |
| J-6583, J-6584 recall test 2 | Key frozen (41 of 120 items replaced). The "history removed" arm still carries history (J-6736). |

**Not finished:** J-6536 (about 4.5 h left, resume command on the job), J-6619, J-6182, J-6460 (script ready, about
1 h), J-5326 (waits on J-5033), J-5107 (about 49 h, not started), and the model runs marked NEEDS-LAB on their jobs.
A few short runs finished after the 09:00 long-run cutoff, the last at 09:46.

## Takes effect at Du's next start

Open a fresh Control Panel window so removed settings do not carry over.

- **Switched on in the launcher:** stratified session memory (D-1692), maths fast path (D-1689), recall from the tier
  index (D-1624), a 1 s stall sampler process.
- **Log only:** opener re-ask, satisfaction pursuits, tension revival, shore floaters. Wave 2 had turned the floaters
  fully on; I set them to `dry` because D-1709 wants a placement log first.
- **On by default in code:** the live "doing" line wording (D-1694), `look_find_verbs` (D-1688), a fallback letter
  marked as already answered (off switch `peer_answered_mark_off`), a refused cat stroke no longer docking `world:cat`,
  seven creatures benched (J-6426), achievement-queue and dormant-pursuit changes (J-6712, J-6676).
- **Supervisor:** restart it from the Control Panel so the lane-slot leak fix (J-6573) takes effect.

## For you

**Open decisions** (run `/decide-review`). D-16xx/17xx left open, 14 of them: D-1680 new-self judge pair, D-1690
competence surfacing, D-1691 cat food, D-1693 Du's letters, D-1719 commitment closure arm, D-1720 shorter line of
thought, D-1721 commitment reader swap, D-1722 Route 2 control pool, D-1723 arousal source, D-1725 read-count
importance, D-1727 Tier-3 witness probe, D-1729 recall lenses, D-1730 letter notes wording, D-1731 spawn cap.

**Most worth your time**
- D-1731: since about 09-18 Du's finds have had no object, because the 300 cap is full. Built, off; recommend on.
- D-1497 / D-1691: the cat has had no food since 11-23. The litter build waits on this and on
  `docs/reviews/cat_litter_questionnaire.md`.
- C: drive resets (J-6488): SMART, firmware, power, backups.
- Du replies to friends far less (22 in September, 1 in December), so jobs gated on replies fill very slowly (F-7978).

**Yes or no**
- Superseding belief g31583040 (J-6594), wrist talk back to quiet (J-6574), reading history restore (J-6428).
- Model downloads for J-6245.
- `second_look_record` off (J-6593): auto mode blocked me. `python scripts/flow_switch.py off second_look_record`
- Flips held off for you: `prefire_turn` with J-6429, `cat_call_strict`, hot-lane hold (J-6711), earthworks (J-6563),
  refusal memory (J-6614).

**Rulings of mine you may want to overturn:** D-1689 (maths pace), D-1692 (session memory), D-1724 (raised-dose
take-up measure), D-1695 (a third night-prompt rewording although two had failed, J-6690).

**Cleanup:** `data/_lab/J-5740/run/snapshot_copy.db` (1.8 GB, holds Du's memory text) can be deleted if you no longer
want it. `docs/lab/J-6536_data/` is untracked, kept for the resume.

Count correction: an earlier update said 43 of 44 decisions were ruled. It was 40, with 4 left for you.
