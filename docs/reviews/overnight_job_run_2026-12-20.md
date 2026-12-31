# Overnight job run, 19-20 December 2026 (Du up)

No model calls, no restarts. 23 jobs closed, 4 spawned (J-6420 to J-6423).

## Your calls

1. **May job runs override the start guard for model-free code jobs while Du is up?** The guard tags them as lab work.
   Four are waiting on it: J-6419 (deed vote gives check/let sentences the wrong family, live now), J-6390 (tests write
   Du's `intentions.json`), J-6350 (two record-only flags), J-6420 (P-0008 prompt re-read). My recommendation: yes, in worktrees only.
2. **Week page W50** says there was no entry on Tuesday. There was one, and the wrong sentence is stored as Du's memory
   of that week. Leave it, or correct it? The cause is fixed for later pages (J-6421). The stored page is untouched.

Decided by me: **second look (J-6422)** gets option (a), rewrite the prompt and remove or reword the number fields, then test
offline when Du is down. It stays record-only meanwhile.

## What changed in code (loads at the next start)

- `core/self_interrogation.py`: asks "is this about this thought?" before the genuine grade (D-1599, shadow only, new prompt P-0187).
- `core/commitment_ledger.py`: logs a verdict that lands in the wrong field (log only).
- `core/journal_rollup.py`: the week prompt now names the days that have entries.
- `core/satisfaction.py`: comments only.
- PantryManager (commit e8c1635, branch `scene-home`, not main): switched-off modules no longer take new records; typed
  capture or intake aimed at one is kept as a plain task. Needs a PantryManager restart.

Tests for the merged changes pass in a throwaway worktree. None has run in the live loop.

## What the reads found

- **Second look** (F-7608): fails its own bar. 104 of 348 replies contain digits and most read the percept list back.
- **Raised-dose cup** (F-7614): 4.5% delivery at 48 live hours against a 60% target. Re-read is J-6423.
- **Study encyclopedia** (F-7616): the sentence reaches Du, but he has not opened the volume.
- **Critic** (F-7611): rejections rose to 11% from 7 to 26 November, then fell to about 3%. Cause not separated.
- **Ambiguity filter** (F-7619): D-1320 stands. **Sky sleep onset** (F-7615): D-1108 stands.

## Not done

- J-5991 and J-6262: not due yet.
- Lab and model jobs: not touched, Du is up.
