"""20 examples of what would come back, from live data, READ-ONLY. Writes only the review file.

    python scripts/out_of_nowhere_preview.py [seed]
"""
import collections
import os
import random
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

from core import associative_recall as ar     # noqa: E402
from core import out_of_nowhere as oon        # noqa: E402
from core.memory import store                 # noqa: E402

OUT = ROOT / "docs" / "reviews" / "out_of_nowhere_preview_2026-12-31.md"


def _ro_connect():
    conn = sqlite3.connect(Path(store.DB_PATH).resolve().as_uri() + "?mode=ro", uri=True, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def main():
    store._connect = _ro_connect                  # recall reads the live memory, and cannot write it
    ar._save_persisted = lambda *a, **k: None     # nor the matrix cache
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 20261231)
    pool = oon.load_pool()
    counts, notes, blocks = collections.Counter(), collections.Counter(), []
    for n, row in enumerate(rng.sample(pool, min(20, len(pool))), 1):
        built = oon.assemble(row)
        counts.update(built["fields"].keys())
        if built["memory_note"]:
            notes[built["memory_note"]] += 1
        blocks.append(f"## {n}. {row.get('source')} · {row.get('id')}\n\n~~~~text\n{built['text']}\n~~~~\n")
    fields = ", ".join(f"{k} {counts[k]}/{len(blocks)}" for k in ("when", "where", "doing", "thought", "since", "memories"))
    head = ["# Out of nowhere: 20 examples from live data (read-only)", "",
            "Plan: docs/staged/out_of_nowhere.md, step 2. Nothing here reached a model or Du.", "",
            f"Eligible pool: {len(pool)} faded questions. Fields present: {fields}.",
            f"Memory section left out: {dict(notes) or 'never'}.", ""]
    OUT.write_text("\n".join(head + blocks), encoding="utf-8")
    print(f"pool {len(pool)}; {fields}; memory notes {dict(notes)}; wrote {OUT}")


if __name__ == "__main__":
    main()
