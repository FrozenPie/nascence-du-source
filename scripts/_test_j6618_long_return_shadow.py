"""J-6618: the long-return shadow trigger (core/long_return_shadow.py).

PROVES (this tree only; temp sqlite files seeded here, a stub embedder, temp log paths; no live store, no lab_env,
no model call, no embedding call by the module):
  [1] fires      a 0.82 match two hours old with nothing similar in the last 5 stored thoughts writes one row, with the
                 thought id, matched id, age, cosine, the repeat counter and the line built by spc.render_repeat
  [2] short      the same, plus a match inside the last 5 thoughts: no row
  [3] mid        a match only 30 minutes old and more than 5 thoughts back: no row
  [4] none       no match at the bar: no row
  [5] switch     NASCENCE_LONG_RETURN_SHADOW=0 or LONG_RETURN_SHADOW=False: no row
  [6] call site  spc.observe_repeat_record with the repeat counter at 0 writes the long-return row and no repeat row
  [7] fence      a non-live process aimed at the default data path writes nothing and does not raise
  [8] read-only  the memory DB is unchanged, and store._embed is never called
  [9] agree      LAST_N == the node's RUMINATION_WINDOW; the bar used is the node's RUMINATION_SIM
  [10] pure      long_return_hits agrees with a brute-force count on random data
  [11] loop word a matched thought carrying a loop word is not quoted; the row is still written with would_render False
  [12] status    status() counts the rows written

  python scripts/_test_j6618_long_return_shadow.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import tempfile
import time
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402

assert ROOT in Path(core.__file__).resolve().parents, core.__file__

import numpy as np  # noqa: E402
from core import long_return_shadow as lrs, stale_patch_cue as spc  # noqa: E402
from core.memory import store  # noqa: E402

fails: list = []


def ok(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


DIM = 256
SIM = 0.82


def stub_embed(text):
    toks = re.findall(r"[a-z']+", (text or "").lower())
    if not toks:
        return None
    v = np.zeros(DIM, dtype=np.float32)
    for tk in toks:
        v += np.random.default_rng(zlib.crc32(tk.encode())).normal(0, 1, DIM).astype(np.float32)
    return (v / np.linalg.norm(v)).astype(np.float32)


WORDS = ("the harbour light moved slowly across the water while a gull held still above the old stone steps and I kept "
         "turning over what the keeper had said about the tide tables").split()


def variant(changes):
    w = list(WORDS)
    for i in range(changes):
        w[3 + i * 4] = ("zz%d" % i) + w[3 + i * 4][::-1]
    return " ".join(w)


THOUGHT = " ".join(WORDS)
NEAR = variant(1)
FILL = ["the quarterly figures for the inland depot were entered into the ledger before noon number %d" % i for i in range(8)]
tmp = Path(tempfile.mkdtemp(prefix="j6618_"))
NOW = time.mktime((2026, 11, 7, 10, 0, 0, 0, 0, -1))
T0 = NOW - 2.0
embed_calls = []
real_embed = store._embed
store._embed = lambda text: embed_calls.append(text) or stub_embed(text)
lrs._LOG = tmp / "long_return_shadow.jsonl"
spc._LOG = tmp / "stale_patch_cue_shadow.jsonl"
os.environ.pop(lrs.ENV_SWITCH, None)


def make_db(name, rows):
    """rows: (id, text, seconds before T0). The current thought is stored too, at T0 + 0.5."""
    p = tmp / (name + ".db")
    c = sqlite3.connect(str(p))
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, content TEXT, layer TEXT, timestamp REAL, "
              "embedding BLOB, origin TEXT)")
    for fid, txt, back in rows:
        c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?)",
                  (fid, txt, "episodic", T0 - back, stub_embed(txt).tobytes(), "inner_thought"))
    c.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?)",
              ("cur", THOUGHT, "episodic", T0 + 0.5, stub_embed(THOUGHT).tobytes(), "inner_thought"))
    c.commit()
    c.close()
    spc._pool.update(key=None, ids=[], ts=None, mat=None)
    return p


def rows_in(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")] if Path(path).exists() else []


def run(db, **kw):
    return lrs.observe_long_return(THOUGHT, stub_embed(THOUGHT), streak=kw.pop("streak", 0), store_t0=T0, about="tide",
                                   now=NOW, db_path=db, **kw)


fillers = [("f%d" % i, FILL[i], 40.0 * (i + 1)) for i in range(6)]          # the last 6 thoughts, none similar
ok(float(stub_embed(THOUGHT) @ stub_embed(NEAR)) >= SIM, "seed sanity: the near text clears the bar")
ok(float(stub_embed(THOUGHT) @ stub_embed(FILL[0])) < 0.5, "seed sanity: a filler is far")

# [1] fires
db1 = make_db("fires", [("old", NEAR, 7200.0)] + fillers)
r = run(db1, streak=1)
ok(r is not None, "[1] a two-hour-old match with nothing in the last 5 writes a row")
if r:
    ok(r["trigger"] == "long_return" and r["thought_id"] == "cur" and r["matched_id"] == "old", f"[1] ids: {r['thought_id']} {r['matched_id']}")
    ok(abs(r["matched_age_s"] - 7200.0) < 0.01 and r["matched_age"] == "1 to 6 h", f"[1] age {r['matched_age_s']} {r['matched_age']}")
    ok(abs(r["matched_cos"] - float(stub_embed(THOUGHT) @ stub_embed(NEAR))) < 1e-3, "[1] cosine is the stored-embedding cosine")
    ok(r["streak_end"] == 1, "[1] the existing repeat counter is logged")
    want = spc.render_repeat([{"id": "old", "ts": T0 - 7200.0, "norm": NEAR}], NOW)[0]["text"]
    ok(r["would_render"] and r["line"] == want and r["line"] == 'At 07:59 you wrote: "%s"' % NEAR, f"[1] line: {r['line']!r}")
    ok(NEAR in r["line"], "[1] the quote is whole, not cut")
ok(len(rows_in(lrs._LOG)) == 1, "[1] exactly one row in the log")

# [2] short loop also present
db2 = make_db("short", [("old", NEAR, 7200.0)] + fillers[:4] + [("recent", variant(2), 30.0)])
ok(float(stub_embed(THOUGHT) @ stub_embed(variant(2))) >= SIM, "seed sanity: the recent text clears the bar")
ok(run(db2) is None, "[2] a match inside the last 5 thoughts: no row")

# [3] only a 30-minute-old match, 6 thoughts back
db3 = make_db("mid", [("mid", NEAR, 1800.0)] + fillers)
ok(run(db3) is None, "[3] a match under an hour old: no row")

# [4] nothing similar
db4 = make_db("none", fillers)
ok(run(db4) is None, "[4] no match: no row")
ok(len(rows_in(lrs._LOG)) == 1, "[2-4] no further row was written")

# [5] off switches
db5 = make_db("off", [("old", NEAR, 7200.0)] + fillers)
os.environ[lrs.ENV_SWITCH] = "0"
ok(run(db5) is None, "[5] the environment variable turns it off")
os.environ.pop(lrs.ENV_SWITCH, None)
lrs.LONG_RETURN_SHADOW = False
ok(run(db5) is None, "[5] the module constant turns it off")
lrs.LONG_RETURN_SHADOW = True
ok(len(rows_in(lrs._LOG)) == 1, "[5] nothing written while off")

# [6] through the one call line, with the repeat counter at 0
db6 = make_db("site", [("old", NEAR, 86400.0 * 2)] + fillers)
out = spc.observe_repeat_record(THOUGHT, stub_embed(THOUGHT), streak=0, store_t0=T0, about="tide", now=NOW, db_path=db6)
got = rows_in(lrs._LOG)
ok(out is None and not Path(spc._LOG).exists(), "[6] the repeat-record trigger itself wrote nothing at counter 0")
ok(len(got) == 2 and got[-1]["matched_id"] == "old" and got[-1]["matched_age"] == "1 to 3 days" and got[-1]["streak_end"] == 0,
   "[6] observe_repeat_record reached the long-return trigger")
ok(got[-1]["line"].startswith("On 5 Nov at "), f"[6] an older day is dated: {got[-1]['line'][:30]!r}")
src = (ROOT / "core" / "stale_patch_cue.py").read_text(encoding="utf-8")
ok(src.count("long_return_shadow") == 1, "[6] stale_patch_cue calls the module on exactly one line")

# [7] fence
keep = lrs._LOG
lrs._LOG = lrs._DATA / "long_return_shadow.jsonl"
existed = lrs._LOG.exists()
db7 = make_db("fence", [("old", NEAR, 7200.0)] + fillers)
try:
    ok(run(db7) is None, "[7] a non-live process is refused")
except Exception as exc:
    ok(False, f"[7] the hook raised: {exc!r}")
ok(lrs._LOG.exists() == existed, "[7] nothing was created under data/")
lrs._LOG = keep

# [8] read-only, no embedding call
c = sqlite3.connect(str(db1))
ok(c.execute("SELECT COUNT(*) FROM memory_fragments").fetchone()[0] == 8, "[8] the DB row count is unchanged")
c.close()
ok(embed_calls == [], f"[8] store._embed was never called ({len(embed_calls)})")
msrc = (ROOT / "core" / "long_return_shadow.py").read_text(encoding="utf-8")
ok(not re.search(r"\b(INSERT|UPDATE|DELETE)\b", msrc), "[8] the module holds no write SQL")
ok("model_client" not in msrc and "_store_embed" not in msrc and "_embed(" not in msrc, "[8] no model or embedding call in the module")

# [9] the constants agree with the node
nsrc = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
ok(int(re.search(r"^RUMINATION_WINDOW\s*=\s*(\d+)", nsrc, re.M).group(1)) == lrs.LAST_N, "[9] LAST_N == RUMINATION_WINDOW")
ok(float(re.search(r"^RUMINATION_SIM\s*=\s*([\d.]+)", nsrc, re.M).group(1)) == spc.REPEAT_SIM == SIM, "[9] the bar == RUMINATION_SIM")

# [10] pure decision against brute force
rng = np.random.default_rng(7)
bad = 0
for _ in range(300):
    n = int(rng.integers(1, 40))
    ts = np.sort(rng.uniform(0, 20000.0, n))
    sims = rng.uniform(0.6, 1.0, n)
    t0 = float(rng.uniform(5000.0, 21000.0))
    hits, near, n_over = lrs.long_return_hits(ts, sims, t0, SIM)
    earlier = [i for i in range(n) if ts[i] < t0]
    b_near = any(sims[i] >= SIM for i in earlier[-5:])
    b_hits = sorted([i for i in earlier if sims[i] >= SIM and t0 - ts[i] >= 3600.0], key=lambda i: -sims[i])
    bad += (hits != b_hits) or (near != b_near) or (n_over != sum(sims[i] >= SIM for i in earlier))
ok(bad == 0, f"[10] long_return_hits disagrees with brute force on {bad} of 300")

# [11] loop word
LOOPY = NEAR.replace("harbour", "stale")
ok(float(stub_embed(THOUGHT) @ stub_embed(LOOPY)) >= SIM, "seed sanity: the loop-word text clears the bar")
db11 = make_db("loop", [("lw", LOOPY, 7200.0)] + fillers)
r = run(db11)
ok(r is not None and r["would_render"] is False and r["line"] is None and r["matched_id"] == "lw"
   and r["skipped"] and r["skipped"][0]["why"].startswith("loop_word"), "[11] a loop-word match is logged but not quoted")

# [12] status
st = lrs.status()
ok(st["rows"] == 3 and st["would_render"] == 2 and st["ages"]["1 to 6 h"] == 2 and st["ages"]["1 to 3 days"] == 1, f"[12] status: {st}")

store._embed = real_embed
print("ALL OK" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
