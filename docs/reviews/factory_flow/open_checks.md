# Prompt map: open checks closed (2026-12-01)

Rows: `open_checks.jsonl` (47 lines). Du's process booted 2026-12-01 10:44:23; launcher lines committed after that are restart-gated.

## What changed versus the map

- **New leaks (3, all D-1191 label gaps):** P-0062 (closure gate does gate the line arm, `follow_line.py:1783`, mode `enforce`; the stored "I hold that" text still carries model reasoning with no source), P-0050 (prism questions return as "A question of yours", `inner_monologue_node.py:4364`), and P-0044 confirmed (consequences boarded with no world tag, `follow_line.py:1602`).
- **Leaks confirmed with numbers:** P-0102 (3,311 rows; about half of 10 sampled assert world facts, one fabricated), P-0078 (5 of 12 tagged lessons from place or sumner), P-0022 (about 19% of thoughts, not 25%), P-0033 ("broke" rests on ambient percepts, not on a look).
- **Cleared:** P-0012, P-0027, P-0029 (count omits WORK_ files, a small defect), P-0031 (thermal, smell, light all deliver live; the map note is stale), P-0032, P-0040, P-0098, P-0108 (no training use found).
- **Still unclear, one founder question:** P-0037, P-0049, P-0093, P-0099, P-0100, P-0103, P-0125, P-0107: may a judge with no world truth gate his own record or state?
- **Not closed:** P-0073 (needs an offline diff), P-0079 (one lesson joined), P-0081 (cause of zero rows).
- **Flags:** `book_gate` true and live (hot flag). Deep-memory and ask-history flags restart-gated.

## Registry corrections (lead runs these)

```
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0049 --status LIVE --status-source "frontier.py:741-747 unconditional worth gate"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0125 --status LIVE --status-source "commitment_ledger.py:75 ACHIEVED_JUDGE_GATES_RETIREMENT True"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0043 --status RETIRED --status-source "self_mirror.py:32"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0065 --status RETIRED --status-source "chapters.py:58 RETIRE_THEME_CHAPTERS True"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0047 --status DORMANT --status-source "symbolic_reading.py:30 PAUSED True (D-1037)"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0123 --status DORMANT --status-source "subconscious_node.py:382 _AI_JUDGE_V2_ON False"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0142 --status SHADOW --status-source "common_ground_shadow.py:57 True"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0086 --status LIVE --status-source "associative_recall.py:1488 reads peer_reflection"
python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py set P-0136 --status LIVE-PROVISIONAL --status-source "launcher :339 set before 10:44 boot"
```

Inferred, re-read first: P-0112 RETIRED (`lane2.py:190`), P-0141 LIVE-PROVISIONAL (`dream_node.py:205`), P-0016 SHADOW (`reentry.py:43`), P-0107 LIVE-PROVISIONAL (`dream_node.py:185`), P-0027 LIVE, P-0004 LIVE.

## Retire candidates (map `proposal` = retire)

- P-0013: not a prompt; accounting duplicate of the node rows.
- P-0020, P-0034: already RETIRED; no output. P-0020 file kept (D-0674).
- P-0021, P-0097: DEAD; map found no reader; callers not re-grepped.
- P-0025: delivered once; `told_state.json` blocks a repeat.
- P-0043: `SELF_MIRROR_RETIRED = True` (`self_mirror.py:32`).
- P-0047: `PAUSED = True`; log read only by a pulse gauge.
- P-0052: `SELF_RELATE_ENABLED = False` (`subconscious_node.py:443`); log only.
- P-0065: `RETIRE_THEME_CHAPTERS = True`; no call.
- P-0111: verdict read only by `lane2.status()` (`lane2.py:4259-4272`), yet runs every tick.
- P-0112: `NOTICE_JUDGE_RETIRED = True` (`lane2.py:190`).
- P-0076: reachable only when the outline fails (`essay_lesson.py:829`).
- **Not safe:** P-0058 (live else branch, writes axiom.json, `subconscious_node.py:2320`) and P-0061 (dream fragments are read by recall, shadow events, P-0062).

## Unverified

Flip times of code constants versus the boot; the running process env; listening and soundscape internals; `recall_block` body; anything outside the repo.
