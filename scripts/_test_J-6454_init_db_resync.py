"""
_test_J-6454_init_db_resync.py -- init_db's cold->temp resync touches only rows that need it.

Run from a worktree:  python scripts/_test_J-6454_init_db_resync.py
Temp DB only; the live store is never opened, no model is loaded.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402  (import core FIRST)
from core.memory import store as M  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(TREE), f"core resolved outside tree: {core.__file__}"
_fails = 0


def check(ok: bool, msg: str) -> None:
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


def q(sql: str, args: tuple = ()) -> list:
    with M._connect() as conn:
        return [tuple(r) for r in conn.execute(sql, args).fetchall()]


def main() -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        M.DB_PATH = Path(d) / "t.db"
        M.init_db()
        with M._connect() as conn:
            for fid, cold, temp in (("settled", 1, "cold"), ("stale", 1, "warm"), ("hid", 1, "hidden"),
                                    ("back", 0, "cold"), ("live", 0, "warm")):
                conn.execute("INSERT INTO memory_fragments(fragment_id, timestamp, layer, content, origin, cold, temp) "
                             "VALUES (?, '2026-01-01T00:00:00', 'episodic', ?, 'perception', ?, ?)",
                             (fid, fid, cold, temp))
        top = q("SELECT COALESCE(MAX(seq), 0) FROM memory_pool_changes")[0][0]
        M.init_db()
        changed = sorted(r[0] for r in q("SELECT fragment_id FROM memory_pool_changes WHERE seq > ?", (top,)))
        temps = dict(q("SELECT fragment_id, temp FROM memory_fragments"))
        check(temps["stale"] == "cold", "cold=1 temp='warm' is resynced to cold")
        check(temps["back"] == "warm", "cold=0 temp='cold' is resynced to warm")
        check(temps["hid"] == "hidden", "hidden row is untouched")
        check(changed == ["back", "stale"], f"only the two stale rows are logged as changed (got {changed})")
        top = q("SELECT COALESCE(MAX(seq), 0) FROM memory_pool_changes")[0][0]
        M.init_db()
        again = q("SELECT fragment_id FROM memory_pool_changes WHERE seq > ?", (top,))
        check(not again, f"a further init adds no memory_pool_changes rows (got {len(again)}: {again})")
    print(f"{_fails} failure(s)")
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
