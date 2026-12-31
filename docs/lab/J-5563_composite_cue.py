"""J-5563: offline replay of the follow line's real memory cues, what-only against a composite cue with `when` filled.

The caller is core/follow_line.py stop 4 (memory_service.ask("follow", what=q, k=6, k_per_slot=3)). The second
value it already holds for every entry is the question's born time: when = (born - 1 h, born + 1 h). A side arm
fills `how` with asked_by.fragment_id on claim entries. Live data is opened read-only; ask()'s log writers are
stubbed; no language model. Compared on the CURRENT store, so both arms see the same pool.

usage: python J-5563_composite_cue.py <live data dir> <out.json> [n cues]
"""
import collections, glob, json, os, random, sqlite3, sys, time
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ["HF_HUB_OFFLINE"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
DATA = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2])
N = int(sys.argv[3]) if len(sys.argv) > 3 else 500

_real_connect = sqlite3.connect
_LIVE = DATA.as_posix().lower()


def _ro_connect(database, *a, **kw):
    p = str(database).replace("\\", "/")
    if _LIVE in p.lower() and "mode=ro" not in p:
        kw["uri"] = True
        return _real_connect(f"file:{p}?mode=ro", *a, **kw)
    return _real_connect(database, *a, **kw)


sqlite3.connect = _ro_connect

import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
import numpy as np  # noqa: E402
from core import associative_recall as ar, memory_edges, memory_service as ms, follow_line as fl  # noqa: E402
from core import world_ledger_ask  # noqa: E402
from core.ghost_tuples import ghost_hash  # noqa: E402
from core.memory import store  # noqa: E402

store.DB_PATH = DATA / "memory" / "nascence.db"
memory_edges.log_co_recall = lambda *a, **k: None
ms._log_ride = lambda *a, **k: None
ms._stash_pending = lambda *a, **k: None
ms.ASK_RECENCY_SHADOW = False
world_ledger_ask.shadow_from_ask = lambda *a, **k: None
ar._note_rewarm_surfaced = lambda *a, **k: None
assert fl.CONN_K == 3


def stamp():
    out = {}
    for n in ("memory/nascence.db", "embedding_matrix.npz", "memory_service_shadow.jsonl", "co_recall_ledger.jsonl"):
        p = DATA / n
        out[n] = [p.stat().st_size, p.stat().st_mtime_ns] if p.exists() else None
    return out


canary = stamp()

# matrix injected once (no refresh, so no cache write)
z = np.load(DATA / "embedding_matrix.npz", allow_pickle=False)
M0, ids0 = z["M"].astype(np.float32), [str(x) for x in z["ids"]]
with store._connect() as con:
    meta = {r["fragment_id"]: r for r in con.execute(
        "SELECT fragment_id, importance, timestamp, cold, chapter_id, origin, kind FROM memory_fragments "
        "WHERE embedding IS NOT NULL AND origin != 'system_note' AND temp != 'hidden' AND layer != 'dormant'")}
keep = [i for i, f in enumerate(ids0) if f in meta]
M = M0[keep]
del M0, z
ids = [ids0[i] for i in keep]
now = time.time()
ar._cache.update(
    ts=float("inf"), M=M, ids=ids,
    imp=np.asarray([float(meta[f]["importance"] or 0.5) for f in ids], dtype=np.float32),
    age=np.asarray([(now - float(meta[f]["timestamp"] or now)) / 86400.0 for f in ids], dtype=np.float32),
    walled=np.asarray([bool(meta[f]["cold"]) or meta[f]["chapter_id"] is not None for f in ids], dtype=bool),
    origin=[meta[f]["origin"] or "lived" for f in ids],
    self_gist=np.asarray([meta[f]["origin"] == "gist" and meta[f]["kind"] == "self" for f in ids], dtype=bool))
pos = {f: i for i, f in enumerate(ids)}

# the real cues: match the ride rows' cue_hash back to the frontier entries that hold the question text
rides = []
with open(DATA / "memory_service_shadow.jsonl", encoding="utf-8") as f:
    for line in f:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("kind") == "coupling_ride" and r.get("stop") == "follow" and r["value"].get("cue_hash"):
            rides.append(r)
want = {r["value"]["cue_hash"] for r in rides}
entries: dict = {}


def walk(o):
    if isinstance(o, dict):
        q = o.get("q")
        if isinstance(q, str) and "asked_by" in o:
            h = ghost_hash(q)
            if h in want:
                old = entries.get(h)
                if old is None or (not old.get("asked_by") and o.get("asked_by")) or (o.get("finding") and not old.get("finding")):
                    entries[h] = o
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


for p in sorted(glob.glob(str(DATA / "frontier*.json*"))) + sorted(glob.glob(str(DATA / "follow_line_night" / "*.json"))) \
        + [str(DATA / "follow_line_pending.json")]:
    try:
        walk(json.loads(Path(p).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        continue
pool_h = sorted(h for h, e in entries.items() if e.get("born"))
random.seed(5563)
sample = random.sample(pool_h, min(N, len(pool_h)))


def know(pool):
    return [e["fragment_id"] for e in (pool or []) if e.get("fragment_id")
            and not fl._is_conversation_record(e.get("content") or "")][:fl.CONN_K]


def cos(v, fids):
    return [float(M[pos[f]] @ v) for f in fids if f in pos]


def emb(t):
    v = store._embed(t)
    return v / np.linalg.norm(v)


rows, how_rows, t0 = [], [], time.time()
for i, h in enumerate(sample):
    e = entries[h]
    q, born = e["q"], float(e["born"])
    a = ms.ask("follow", what=q, k=fl.CONN_K * 2, k_per_slot=fl.CONN_K)
    b = ms.ask("follow", what=q, when=(born - 3600.0, born + 3600.0), k=fl.CONN_K * 2, k_per_slot=fl.CONN_K)
    if not a or not b:
        continue
    ka, kb = know(a), know(b)
    qv = emb(q)
    when_hits = [x for x in b if "when" in x["slots_answered"]]
    added = [f for f in kb if f not in ka]
    gone = [f for f in ka if f not in kb]
    row = {"n_what": len(a), "n_composite": len(b), "n_when": len(when_hits),
           "both": sum(len(x["slots_answered"]) >= 2 for x in b),
           "top3_changed": len(added), "added_when": sum(1 for x in b if x["fragment_id"] in added
                                                         and x["slots_answered"] == ["when"]),
           "when_grounded": sum(x["origin"] in ar._GROUNDED_ORIGINS for x in when_hits),
           "when_origins": [x["origin"] for x in when_hits],
           "cos_added": cos(qv, added), "cos_gone": cos(qv, gone),
           "cos_top_what": cos(qv, ka), "cos_top_comp": cos(qv, kb)}
    if e.get("finding"):
        fv = emb(str(e["finding"]))
        row["finding_cos_what"], row["finding_cos_comp"] = cos(fv, ka), cos(fv, kb)
    rows.append(row)
    fid = (e.get("asked_by") or {}).get("fragment_id")
    if fid:
        c = ms.ask("follow", what=q, how=fid, k=fl.CONN_K * 2, k_per_slot=fl.CONN_K)
        how_rows.append({"n_how": sum("how" in x["slots_answered"] for x in c),
                         "top3_changed": len([f for f in know(c) if f not in ka])})
    if (i + 1) % 50 == 0:
        print(i + 1, "/", len(sample), round(time.time() - t0), "s", flush=True)

from scipy.stats import wilcoxon  # noqa: E402


def mean(xs):
    xs = list(xs)
    return round(float(np.mean(xs)), 4) if xs else None


def paired(ka, kb):
    d = [np.mean(r[kb]) - np.mean(r[ka]) for r in rows if r.get(ka) and r.get(kb)]
    if not d:
        return {"n": 0}
    return {"n": len(d), "mean_diff": round(float(np.mean(d)), 4),
            "p_wilcoxon": float(wilcoxon(d).pvalue) if any(d) else 1.0}


n_when = sum(r["n_when"] for r in rows)
result = {
    "job": "J-5563", "ride_rows": len(rides), "distinct_cues": len(want), "cues_recovered": len(entries),
    "sampled": len(sample), "replayed": len(rows), "pool": len(ids),
    "when_window_s": 3600,
    "when_returned_something_share": mean(r["n_when"] > 0 for r in rows),
    "fragments_answering_both_slots": sum(r["both"] for r in rows),
    "top3_changed_share": mean(r["top3_changed"] > 0 for r in rows),
    "top3_replaced_mean": mean(r["top3_changed"] for r in rows),
    "when_hits": n_when,
    "when_hits_grounded_share": round(sum(r["when_grounded"] for r in rows) / n_when, 4) if n_when else None,
    "when_origins": collections.Counter(o for r in rows for o in r["when_origins"]).most_common(10),
    "cos_cue_added_mean": mean(c for r in rows for c in r["cos_added"]),
    "cos_cue_displaced_mean": mean(c for r in rows for c in r["cos_gone"]),
    "paired_cue_cos_added_minus_displaced": paired("cos_gone", "cos_added"),
    "paired_cue_cos_top3_composite_minus_what": paired("cos_top_what", "cos_top_comp"),
    "paired_finding_cos_top3_composite_minus_what": paired("finding_cos_what", "finding_cos_comp"),
    "how_arm": {"cues_with_fragment_id": len(how_rows),
                "how_returned_something": sum(r["n_how"] > 0 for r in how_rows),
                "top3_changed": sum(r["top3_changed"] > 0 for r in how_rows)},
    "canary_unchanged": canary == stamp(), "seconds": round(time.time() - t0)}
OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
print(json.dumps(result, indent=1))
