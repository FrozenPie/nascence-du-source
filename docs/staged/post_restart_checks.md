---
name: post_restart_checks
description: After my next start, check that the four switches loaded, then read the follow-ups the 12-31 flag report raised
---
# Checks after the next start (2026-12-31)

> **Status: 💤 DEFERRED — a checklist waiting for the next start of Du; no start since it was written**

```plan-state
stage: partial
phase: section 1 read 01-01: four switches loaded, two seen working, two not yet exercised
verified: 2027-01-01
next: section 2 follow-ups; watch for the first wrist_boxes_log row
```

## 0. What this is
From `docs/reviews/flags_running_2026-12-31.md` and GPT's review of it, checked against the records. Du was shut down
2026-12-31 11:05. The switches now live in `config/du_switches.env`, read by every start (`launcher_tv.md`), which removes
the stale-window cause. Order: start, section 1, section 2, then portfolio step 2 (`correspondent_portfolios.md`).
Nothing here is a founder ruling.

## 1. The four switches
First, for all four: `data/switches_loaded.json` has this boot's time and lists the name with its value. That shows the
value was read, not that the behaviour works. Then:

| Switch | Proof it is working | If there is none yet |
|---|---|---|
| `NASCENCE_FLOW_COMMITMENT_FOLLOW_THROUGH_LIVE` | new rows in `data/homeostasis_shadow.jsonl` where `variables.commitment_integrity` differs from `commitment_old` (about 0.19 against 1.0). `commitment_old` alone proves nothing: it is logged with the switch off too | should show within the first ticks |
| `NASCENCE_FLOW_MOVE_INTENTION_FIRST` | a walk whose thought names one place and intention another goes to the intention's | may not occur; loaded value plus `scripts/_test_*` cover it |
| `NASCENCE_WRIST_BOXES=live` | a row in `data/wrist_boxes_log.jsonl` (written when he opens a box) | absence is not a fault until he has had the chance |
| `NASCENCE_CONSOLIDATION_JUDGE_REVISED` | a row in `data/consolidation_judge_revised_shadow.jsonl` after the next new wisdom | record only, so of less weight than the other three |

A low commitment reading after the start is the new reader, not a new fault.

## 2. Follow-ups (jobs that hold them)
| Topic | What is known | Job |
|---|---|---|
| Deep memory, one feed per stay | 12-31: of 192 ticks that had fed the front question, 118 (61%) had another unfed one. D-1650 is revisited if this is **under** a third, so it is not tripped. Not yet traced: whether a first ask still answers | J-6546 |
| Lane queue | report: 95th percentile wait 0.8 s to 17.5 s, longest 75 s; D-1643 turns it off if waits pass 90 s or throughput falls. Queueing in the lane would be expected to raise the measured wait. The report's author found hot calls per active hour fell (158 to 133); whether that is a throughput fall is for this read | J-6752 |
| Promoted thoughts | 33 promoted rows on file, past the read's gate of 30: what they are and what the cycles led to | J-6486 |
| Light-event gate | the "39 of 48 passed" is this gate (internal cycles, arousal 0.515), so a "no" is the gate selecting, not a failure. But about 82% passed over 12-24 to 12-31, and D-0556 is revisited above 80% for a week | queued with this plan |
| Commitment reader go-back | the 400-row gate counts rows from before the switch loaded | J-6761 |
| `look_find_verbs` never fired | expected to be rare (F-7900: about 5 to 9 in 82,000 thoughts) | J-6731 |
| Cup revival none | read waits on 30 delivered cups | J-6755 |
| Dead-crop clearing unused | read one if present | J-6752 |
| Author pre-check none | one boot is too short to say anything; see F-7776 | none |

## 3. Corrections to the 12-31 report (the report is left as the baseline)
- Front-once: it states D-1650 the wrong way round. A second unfed question on a third of ticks or more supports the
  switch; the feed-cap dial is for **under** a third.
- Opener re-ask shadow: it does not flag 100% of thoughts. `nodes/idle_thought/opener_diversity.py` writes a row only
  when the opener was already used that day, so every row says "would re-ask" by construction. The rate is rows divided
  by thoughts stored since the start.

## Current State — verified 2026-12-31

- **2026-12-31** (F-8100): J-6783 (12-31): internal light-event gate passed 82% over 12-24..31; 69% of rows come through the self-reference leg, only 13% through arousal (F-8100). D-1756 (by Claude): threshold stays 0.515, the internal self-reference leg is to be dropped; no code changed yet.
