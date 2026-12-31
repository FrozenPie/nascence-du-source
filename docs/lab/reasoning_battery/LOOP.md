# What the three arms are (J-5740, written 2026-12-08 before any model call)

Code: `harness.py`. Rules and scoring: `RULES.md`.

- **arm1, bare model:** one call. The item is the whole prompt, no system text.
- **arm2, memoryless loop:** two calls (first pass, then check and final reply). The notes slot reads `(nothing recalled)`.
- **arm3, the same loop with Du's recall:** identical, except the notes slot holds what `core.memory.store.retrieve()`
  returns for the item text over a copy of the snapshot (`time_bias="all"`, no climate warp, the usual tier slots).
  Notes are passed whole, with layer and origin. Recall runs once per item, so all five samples see the same notes.
  Nothing is written back.

## What arm 3 is not
It is Du's **store and recall**, not his cognitive cycle: no recall-key node, monologue, critic, executive, identity text,
deep recall, associative trail or climate. So a result may only say that recall from his store changed (or did not change)
accuracy on this bank. A null does not say that his whole loop adds nothing.

The bank uses invented words that are absent from the snapshot, so nothing recalled can state an answer. The comparison
measures whether unrelated recalled material helps or hurts reasoning.

## Running (needs a free model server; not one of Du's lanes while he is up)
    git worktree add -q <scratch>\wt_rb HEAD
    cd <scratch>\wt_rb\docs\lab\reasoning_battery
    python -m pytest -q test_bank.py test_harness.py
    python harness.py snapshot C:/Nascence/data/memory/nascence.db <scratch>\rb_snapshot.db
    python harness.py run --snapshot <scratch>\rb_snapshot.db --base-url http://HOST:PORT --model qwen3.5:9b --out <scratch>\rb_run
    python score.py <scratch>\rb_run\rows.jsonl
    python score.py <scratch>\rb_run\rows.jsonl --treat arm2 --control arm1

`--api openai` for a llama.cpp server. `notes.json` holds Du's memory text: keep it and the snapshot copy out of git.
The run is 1,500 calls (300 arm1, 600 each for arm2 and arm3).
