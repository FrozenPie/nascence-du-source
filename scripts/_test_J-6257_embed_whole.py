"""J-6257: the store embedder reads whole texts. Short texts keep their old vector; long texts change with their tail."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.memory import store as S

m = S._get_model()
short = "The hermit crab changes its shell when it grows."
assert np.array_equal(S._embed(short), m.encode(short, normalize_embeddings=True, show_progress_bar=False).astype(np.float32))

head = "Rain fell on the harbour all morning and the boats stayed tied up. " * 15
a, b = head + "Then a comet broke apart into meteors.", head + "Then the tax on salt was repealed."
assert np.dot(S._embed(a), S._embed(b)) < 0.9999, "tail still ignored"

for text in (a, "x" * 3000, "漢字" * 600, short):
    parts = S._text_parts(m, text)
    assert all(len(m.tokenizer(p, verbose=False)["input_ids"]) <= m.max_seq_length for p, _ in parts)
    assert "".join(p for p, _ in parts).replace(" ", "") == text.replace(" ", ""), "text lost"
    assert abs(float(np.linalg.norm(S._embed(text))) - 1) < 1e-4

batch = S._embed_batch([short, "", a])
assert batch[1] is None and np.allclose(batch[0], S._embed(short), atol=1e-5) and np.allclose(batch[2], S._embed(a), atol=1e-5)
print("OK")
