"""Build data/lane2_surprisal_index.npz from data/lane2_shadow.jsonl (offline; read-only on the log, writes only the cache).

Rows used: kind == 'tick' with prior_verdict in {held, broke} and a judged_expect. Vectors come from the memory store's own
embedder so a tick-time query lands in the same space. Re-run whenever you want the prior to learn newer outcomes.
"""
import json, os, sys, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.memory import store as S  # noqa: E402

LOG = os.path.join(ROOT, "data", "lane2_shadow.jsonl")
OUT = os.path.join(ROOT, "data", "lane2_surprisal_index.npz")


def main():
    rows = []
    with open(LOG, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("kind") == "tick" and d.get("prior_verdict") in ("held", "broke") and d.get("judged_expect"):
                rows.append((d["ts"], str(d["judged_expect"]), 1.0 if d["prior_verdict"] == "held" else 0.0))
    rows.sort()
    vecs = S._embed_batch([r[1] for r in rows])
    keep = [(v, r[2]) for v, r in zip(vecs, rows) if v is not None]
    E = np.array([k[0] for k in keep], dtype=np.float32)
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    y = np.array([k[1] for k in keep], dtype=np.float32)
    tmp = OUT + ".tmp.npz"
    np.savez(tmp, E=E, y=y, built=time.time(), last_ts=rows[-1][0])
    os.replace(tmp, OUT)
    print(f"indexed {len(y)} judged expectations (held rate {y.mean():.3f}) -> {OUT}")


if __name__ == "__main__":
    main()
