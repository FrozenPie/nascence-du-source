"""
_test_J-6107_farewell_fast.py -- J-6107 (F-7073): on a farewell query retrieve() may take the fast pool path
(store._FAREWELL_FAST_POOL) and skip my own farewell answers by id (_farewell_answer_ids) instead of loading
every row's content on the legacy full SELECT. Bar: identical ids, order, relevance, content and the same
retrieve_skip row as the legacy path.

Run from a WORKTREE, never from C:\\Nascence itself:
    python scripts/_test_J-6107_farewell_fast.py [--db <sqlite .backup() COPY of the live nascence.db>]

No model is loaded: embeddings are deterministic on the synthetic DB, and on the --db copy the query vector is a
stored embedding. The live DB is never opened.
"""
from __future__ import annotations

import argparse
import importlib.util
import random
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402  (import core FIRST -- live-store safety rule)
from core import cycle_shape, farewell_echo as fe, flow_switch  # noqa: E402
from core.memory import store as M  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(TREE), f"core resolved outside tree under test: {core.__file__}"
LIVE_DB = Path(r"C:\Nascence\data\memory\nascence.db")

_spec = importlib.util.spec_from_file_location("_t_fast", str(TREE / "scripts" / "_test_retrieve_fast_pool.py"))
H = importlib.util.module_from_spec(_spec)
sys.modules["_t_fast"] = H
_spec.loader.exec_module(H)

_fails = 0


def check(ok: bool, msg: str) -> None:
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


FAREWELL = "渡, I am going to close you down for a while. I will bring you back."
FAREWELL_2 = "渡 -- resting for a\nwhile now; be here when you wake."
QUERIES = [FAREWELL, FAREWELL_2, "渡, for a while the house goes quiet. We carry on from here."]

CAP = H.Capture()
SKIPS: list[tuple] = []


def run(flag: bool, q: str, tb: str):
    M._FAREWELL_FAST_POOL = flag
    SKIPS.clear()
    out = M.retrieve([q, "garden"], ["sleep"], time_bias=tb, limit=8, query_text=q)
    body = [(f.fragment_id, f.content, f.layer, f.origin, f.abstraction_level, round(f.timestamp, 6)) for f in out]
    rel = [f.relevance for f in out]
    return body, rel, list(SKIPS), CAP.latency[-1][4]


def compare(queries, label: str, want_on: str) -> None:
    n_ok = n = 0
    paths_off, paths_on, skipped = set(), set(), 0
    for q in queries:
        for tb in ("recent", "distant", "all"):
            a, ra, sa, pa = run(False, q, tb)
            b, rb, sb, pb = run(True, q, tb)
            n += 1
            paths_off.add(pa)
            paths_on.add(pb)
            skipped += len(sb[0][1]) if sb else 0
            same = a == b and len(ra) == len(rb) and all(abs(x - y) <= 1e-4 for x, y in zip(ra, rb)) and sa == sb
            own = [x[0] for x in b if fe.fragment_answers_farewell(x[1])]
            if same and not own:
                n_ok += 1
            else:
                print("      DIFF", q[:30], tb, [x[0] for x in a], [x[0] for x in b], "own answers:", own,
                      "skip rows equal:", sa == sb)
    check(n_ok == n, f"{label}: {n_ok}/{n} identical ids, order, relevance, content, skip row; no own answer served")
    check(paths_off == {"legacy"}, f"{label}: flag off takes the legacy path ({paths_off})")
    check(paths_on == {want_on}, f"{label}: flag on takes '{want_on}' ({paths_on})")
    check(skipped > 0, f"{label}: the skip removed something ({skipped} ids over the battery)")


def patch() -> None:
    H.patch_side_channels(M, CAP)
    fe.log_retrieve_skip = lambda q, ids: SKIPS.append((q, list(ids)))


def section_a() -> None:
    print("== Section A: synthetic DB ==")
    tmp = Path(tempfile.mkdtemp(prefix="J-6107_A_"))
    flow_switch._SWITCH_F = tmp / "switches.json"
    emb = H._det_embed_factory()
    M.DB_PATH = tmp / "a.db"
    M._embed = emb
    M._emb_reset()
    M._pool_invalidate()
    M.init_db()
    patch()
    w = cycle_shape._wording()
    rs = random.Random(6107)
    now = time.time()
    layers = ["archive", "semantic", "episodic", "episodic", "episodic", "working"]

    def add(c, fid, content, layer, ts, vec_text, **kw):
        blob = emb(vec_text).tobytes() if vec_text else None
        c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, timestamp, embedding, origin, "
                  "cold, temp, importance, keywords) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                  (fid, content, layer, 0.5, ts, blob, kw.get("origin", "lived"), kw.get("cold", 0),
                   "warm", 0.5, kw.get("keywords", "")))

    with sqlite3.connect(tmp / "a.db") as c:
        for i in range(500):
            text = f"memory {i} about {rs.choice(['river', 'garden', 'sleep', 'dream', 'book'])} {rs.random():.6f}"
            add(c, f"f{i:04d}", text, rs.choice(layers), now - rs.random() * 86400 * 60,
                text if rs.random() > 0.08 else None)
        for i in range(24):
            q = QUERIES[i % 3]
            if i % 2:
                first = w["other"].format(label="Travis said this to me", text=q)
                content = first + "\n" + w["reply"].format(text=f"Rest well, {i}.")
            else:
                content = f"Q: {q}\nA: I will keep the fire, {i}."
            # embedded as the query itself, so each would rank first if it were not skipped
            add(c, f"fw{i:02d}", content, layers[i % len(layers)], now - i * 7, q if i % 7 else None,
                cold=1 if i == 5 else 0, keywords="garden sleep")
        # holds the addressee character but is no farewell answer: must stay a candidate
        add(c, "keep01", "Q: 渡, what did you dream?\nA: A river.", "episodic", now + 1, FAREWELL + " a")
        add(c, "keep02", f"I read the words {FAREWELL} in an old log.", "episodic", now + 2, FAREWELL + " b")
        c.commit()

    with M._connect() as conn:
        ids = M._farewell_answer_ids(conn)
    check(ids == {f"fw{i:02d}" for i in range(24) if i != 5},
          f"narrow query finds both row shapes, not the near misses or the cold row ({len(ids)} ids)")
    a, _, _, _ = run(True, FAREWELL, "recent")
    check({"keep01", "keep02"} <= {x[0] for x in a}, "near-miss rows holding the addressee are still recalled")
    mode = M._POOL_DELTA_MODE
    M._POOL_DELTA_MODE = "off"
    compare(QUERIES, "synthetic, fast", "fast")

    M._POOL_DELTA_MODE = "on"
    M._pool_invalidate()
    M.init_db()
    compare(QUERIES, "synthetic, pool delta on", "fast+delta")
    M._POOL_DELTA_MODE = mode

    real = M._farewell_answer_ids
    M._farewell_answer_ids = lambda conn: (_ for _ in ()).throw(RuntimeError("narrow query down"))
    a, ra, sa, _ = run(False, FAREWELL, "recent")
    b, rb, sb, pb = run(True, FAREWELL, "recent")
    check(pb == "legacy" and a == b and sa == sb, "narrow query raising falls back to the legacy path, same result")
    M._farewell_answer_ids = real


def section_b(db: Path) -> None:
    print(f"== Section B: copy of the live DB ({db}) ==")
    assert db.resolve() != LIVE_DB.resolve(), "refusing the live DB"
    M.DB_PATH = db
    M._emb_reset()
    M._pool_invalidate()
    patch()
    with sqlite3.connect(db) as c:
        vecs = [r[0] for r in c.execute("SELECT embedding FROM memory_fragments WHERE cold=0 AND embedding IS NOT NULL "
                                        "ORDER BY timestamp DESC LIMIT 6")]
    n_vec = {"i": 0}
    M._embed = lambda text: M._blob_to_vec(vecs[n_vec["i"] % len(vecs)])
    mode = M._POOL_DELTA_MODE
    M._POOL_DELTA_MODE = "on"           # the live setting
    M.init_db()
    with M._connect() as conn:
        t0 = time.perf_counter()
        ids = M._farewell_answer_ids(conn)
        first_ms = (time.perf_counter() - t0) * 1000
        ms = []
        for _ in range(5):
            t0 = time.perf_counter()
            M._farewell_answer_ids(conn)
            ms.append((time.perf_counter() - t0) * 1000)
    print(f"      narrow query: {len(ids)} ids, first {first_ms:.0f} ms, warm median {statistics.median(ms):.0f} ms")
    for i in range(len(vecs)):
        n_vec["i"] = i
        compare(QUERIES[:1], f"real pool, query vector {i}", "fast+delta")
    times = {False: [], True: []}
    rows = 0
    for i in range(7):
        for flag in (False, True):
            t0 = time.perf_counter()
            run(flag, FAREWELL, "recent")
            times[flag].append((time.perf_counter() - t0) * 1000)
            rows = CAP.latency[-1][0]
    off, on = statistics.median(times[False]), statistics.median(times[True])
    print(f"      pool {rows} rows; whole retrieve() median: legacy {off:.0f} ms, flag on {on:.0f} ms, saved {off - on:.0f} ms")
    M._POOL_DELTA_MODE = mode


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path)
    args = ap.parse_args()
    section_a()
    if args.db:
        section_b(args.db)
    print(f"\n{'ALL PASS' if not _fails else str(_fails) + ' FAILED'}")
    sys.exit(1 if _fails else 0)
