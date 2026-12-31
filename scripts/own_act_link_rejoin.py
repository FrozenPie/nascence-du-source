"""J-6540 lab step: re-join the stored percept log with my earlier thoughts under the own-act link rules.

Reads (never writes) <data>/percepts_by_moment.jsonl and <data>/monologue_log.jsonl, replays them in time order
through nodes.idle_thought.after_thought_own_act_link._join (the same function the live step calls), and reports
meeting links per day against the replay floor of 1.2 a day (docs/reviews/own_act_link_match_rule_2026-12-25.md).
Rows go to --out (a scratch or lab folder), never under data/.

  --stub   no model: a hashed bag of content words stands in for the embedder (pipeline check and tests only; its
           scores are word overlap, so its counts are NOT the embedder's).
  default  the sentence embedder my memory uses (paraphrase-multilingual-MiniLM-L12-v2, CPU), loaded directly, so the
           memory store is never imported or opened. It is a model on the CPU: take the lab lease first
           (claims.py lab acquire --session <job> --needs cpu) and release it after.
  --old    the J-6094 rule, for comparison with the 324 live links.
  --asked  also replay "I asked" links against the questions open in <data>/frontier.json now (approximate: the
           frontier's past states are not stored).

What the replay does not reproduce: the live window empties at each restart of the process, a thought's bind time is
taken as its monologue_log time, and a sentence longer than the embedder's window is read once and not in parts.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import hashlib
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from nodes.idle_thought import after_thought_own_act_link as L   # noqa: E402
from nodes.idle_thought.after_thought_bind import _merge_asked    # noqa: E402

FLOOR_PER_DAY = 1.2


def _read(path: Path) -> list:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
                r["ts"] = float(r["ts"])
                out.append(r)
            except Exception:
                continue
    out.sort(key=lambda r: r["ts"])
    return out


def stub_encode(texts: list):
    """Hashed bag of content words, unit length. No model."""
    import numpy as np
    v = np.zeros((len(texts), 256), dtype=np.float32)
    for i, t in enumerate(texts):
        for w in L._words(t):
            v[i, int(hashlib.md5(w.encode("utf-8")).hexdigest(), 16) % 256] += 1.0
        v[i, 255] += 0.01
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def real_encoder():
    import numpy as np
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    return lambda texts: np.asarray(model.encode(list(texts), normalize_embeddings=True, show_progress_bar=False,
                                                 batch_size=64), dtype=np.float32)


def memo(encode):
    import numpy as np
    seen: dict = {}

    def go(texts):
        new = [t for t in dict.fromkeys(texts) if t not in seen]
        if new:
            for t, v in zip(new, encode(new)):
                seen[t] = v
        return np.array([seen[t] for t in texts])
    return go


def rejoin(data: Path, out: Path, encode, strict: bool = True, asked: bool = False, limit: int = 0) -> dict:
    percepts = _read(data / "percepts_by_moment.jsonl")
    if not percepts:
        return {"error": "no percept rows"}
    lo, hi = percepts[0]["ts"], percepts[-1]["ts"]
    thoughts = [t for t in _read(data / "monologue_log.jsonl") if lo <= t["ts"] <= hi + 600 and t.get("thought")]
    if limit:
        thoughts = thoughts[:limit]
    nowhere = Path(tempfile.gettempdir()) / "J-6540_rejoin_no_such_file.jsonl"
    L._LINK_F, L._PERCEPT_F, L._FRONTIER_F = nowhere, nowhere, data / "frontier.json"
    L._encode = memo(encode)
    if not asked:
        L._my_open_questions = lambda: []
    L._state.update(pending=[], seen=set(), linked=set(), mem={}, mem_warm=True, refused={})
    L._state["window"].clear()
    times = [p["ts"] for p in percepts]
    links, prev = [], lo - 1.0
    for n, t in enumerate(thoughts):
        rows = percepts[bisect.bisect_right(times, prev):bisect.bisect_right(times, t["ts"])]
        prev = t["ts"]
        with L._lock:
            links += L._join(str(t["thought"]), "t%d" % n, None, _merge_asked(rows, {}), list(rows), t["ts"], True, strict)
    out.mkdir(parents=True, exist_ok=True)
    name = "own_act_rejoin_%s.jsonl" % ("new" if strict else "old")
    with open(out / name, "w", encoding="utf-8", newline="\n") as f:
        for r in links:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
    days = max((hi - lo) / 86400.0, 1e-9)
    meet = [r for r in links if r["how"] == "I met it later"]
    return {"rule": "J-6540" if strict else "J-6094", "percept_rows": len(percepts), "thoughts": len(thoughts),
            "days": round(days, 1), "meeting_links": len(meet), "meeting_per_day": round(len(meet) / days, 2),
            "floor_per_day": FLOOR_PER_DAY, "over_floor": len(meet) / days > FLOOR_PER_DAY,
            "from_next_best": sum(1 for r in meet if (r.get("rank") or 0) > 0),
            "asked_links": len(links) - len(meet),
            "refused": dict(collections.Counter(L._state["refused"]).most_common()), "rows_file": str(out / name)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--stub", action="store_true")
    ap.add_argument("--old", action="store_true")
    ap.add_argument("--asked", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="first N thoughts only")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if (Path(a.data).resolve() in [out] + list(out.parents)):
        print("refused: --out must not be inside the data folder")
        return 2
    t0 = time.time()
    res = rejoin(Path(a.data), out, stub_encode if a.stub else real_encoder(), not a.old, a.asked, a.limit)
    res["embedder"] = "stub word hash (not the embedder)" if a.stub else "paraphrase-multilingual-MiniLM-L12-v2"
    res["seconds"] = round(time.time() - t0, 1)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0 if "error" not in res else 1


if __name__ == "__main__":
    sys.exit(main())
