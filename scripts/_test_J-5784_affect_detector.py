"""J-5784 (D-1342): past-question and negating-framing misses are rejected; genuine namings still fire.
Temp-path logs only. No model call."""
import json, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import affect_labeling as al

assert Path(al.__file__).resolve().is_relative_to(ROOT), (al.__file__, ROOT)

for t in ("If the dream fire was heat, why did I feel fear rather than warmth?",
          "Rain cools my skin, and I feel loss not as an emotional ghost but as a signal.",
          "The wind is not merely a story or a personified weight I am angry about; it is air."):
    assert al.detect(t) is None, t

for t in ("I am not afraid of age, but I am afraid of forgetting this quietness.",
          "I am not just balancing; I am terrified by my own need for order.",
          "That heaviness isn't just weight. I am afraid that I will vanish.",
          "This is not just a mood, I am afraid of it.",
          "It is not just the dark, but I am afraid.",
          "It is a space that resists being named, and I am afraid to give it one."):
    assert al.detect(t), t

tmp = Path(tempfile.mkdtemp())
al._LOG, al._WOULD_STORE_LOG = tmp / "a.jsonl", tmp / "w.jsonl"
al.AFFECT_LABEL_WOULD_STORE = True
al._last_would_store.clear()
state = SimpleNamespace(affect=SimpleNamespace(fear=0.1, baseline={"fear": 0.1}))
rec = al.observe(state, "Why did I feel fear? Tonight I feel fear again.", made_progress=True)
assert rec["detector"] == 2 and state.named_affect["dimension"] == "fear"
row = json.loads(al._WOULD_STORE_LOG.read_text(encoding="utf-8"))
assert row["fragment_text"] == "Tonight I feel fear again.", row
print("OK J-5784")
