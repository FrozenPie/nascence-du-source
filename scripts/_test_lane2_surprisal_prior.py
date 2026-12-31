"""Tests for core/lane2_surprisal_prior.py: pure kNN, fail-open, and that the tick wiring is shadow-only."""
import os, sys, re
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core.lane2_surprisal_prior as sp

rng = np.random.default_rng(0)
a, b = rng.standard_normal(384), rng.standard_normal(384)
a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
E = np.array([a + 0.01 * rng.standard_normal(384) for _ in range(40)] + [b + 0.01 * rng.standard_normal(384) for _ in range(40)], dtype=np.float32)
E /= np.linalg.norm(E, axis=1, keepdims=True)
y = np.array([1.0] * 40 + [0.0] * 40, dtype=np.float32)

r = sp.prior_from_vector(a.astype(np.float32), E, y)
assert r["p_held"] > 0.95 and r["n_past"] == 80, r
assert r["surprisal_if_held"] < 0.1 < r["surprisal_if_broke"], r
r2 = sp.prior_from_vector(b.astype(np.float32), E, y)
assert r2["p_held"] < 0.05, r2
sp._index = False
assert sp.surprisal_prior_for("anything") is None             # no index -> fail-open None
sp._index = None
sp.INDEX_PATH = sp.Path(ROOT) / "data" / "definitely_missing_index.npz"
assert sp.surprisal_prior_for("anything") is None
assert sp.surprisal_prior_for("") is None

src = open(os.path.join(ROOT, "core", "lane2.py"), encoding="utf-8").read()
assert src.count("_surprisal_prior_shadow(") == 2, "expected exactly the def and one tick-row call"
m = re.search(r'"surprisal_prior": *_surprisal_prior_shadow\(expect_next_text\)', src)
assert m, "wiring line missing"
# shadow-only: the flag must never appear in a condition or gate
assert not re.search(r"\bif\b[^\n]*surprisal_prior", src), "surprisal_prior must not gate anything"
print("lane2_surprisal_prior tests OK")
