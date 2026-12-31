"""J-5573: chunk/pool/gate helpers with a fake embedder and tokenizer (no model, no store)."""
import importlib.util
import re
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("m", Path(__file__).with_name("lab_J-5573_chunk_pool.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def offsets(t):
    return [x.span() for x in re.finditer(r"\S+", t)]


def embed(t):
    w = t.split()[:m.PIECES]                  # stops early, like the real embedder
    v = np.array([sum(x == "a" for x in w), sum(x != "a" for x in w)], dtype=np.float32)
    return v / (np.linalg.norm(v) or 1.0)


long = "a " * 126 + "b " * 126
parts = m.chunks(long, offsets)
assert "".join(c for c, _ in parts) == long and [n for _, n in parts] == [126, 126]
assert np.allclose(embed(long), [1, 0]) and np.allclose(m.pooled(long, embed, offsets), [2 ** -.5] * 2)
assert m.chunks("a b", offsets) == [("a b", 2)]
assert m.slice_is_noop(long, 100, offsets) is False      # 50 words: the slice binds first
assert m.slice_is_noop(long, 400, offsets) is True       # slice is longer than the embedder reads
g = m.restate_gate([{"dream_id": "d", "scenes_detail": [{"narrative": long}, {"narrative": "a " * 252}]}], embed, offsets)
assert g["pairs"] == 1 and g["over_now"] == 1 and g["over_pooled"] == 0 and g["flips"] == [["d", 1]]
print("OK")
