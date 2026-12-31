"""core/real_ear.py: the segmenter and the log row, on made-up audio, temp store only."""
import json, sys, tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import real_ear as e

rng = np.random.default_rng(1)
def frames(n, amp): return [(rng.standard_normal(e.FRAME) * amp).astype(np.float32) for _ in range(n)]

def run(stream):
    s, out = e.Segmenter(), []
    for f in stream:
        d = s.feed(f)
        if d is not None: out.append(d)
    last = s.flush()
    return out + ([last] if last is not None else [])

quiet = lambda n: frames(n, 0.001)
assert run(quiet(300)) == []                                             # a quiet room gives nothing
assert run(quiet(50) + frames(2, 0.1) + quiet(50)) == []                 # a click is not speech
one = run(quiet(50) + frames(60, 0.1) + quiet(60))
assert len(one) == 1 and len(one[0]) >= (60 + e.PRE_FRAMES) * e.FRAME    # one stretch, with its lead-in
assert len(run(quiet(50) + frames(40, 0.1) + quiet(60) + frames(40, 0.1) + quiet(60))) == 2
long = quiet(50) + frames(1500, 0.1)
parts = run(long)
assert len(parts) >= 2 and max(map(len, parts)) <= e.MAX_FRAMES * e.FRAME
assert np.array_equal(np.concatenate(parts), np.concatenate(long[50 - e.PRE_FRAMES:]))  # no sample lost at splits

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    words = "a long sentence " * 100
    row = e.hear(one[0], 1_800_000_000.0, lambda a: (words, 0.9), root)
    def boom(a): raise RuntimeError("x")
    bad = e.hear(one[0], 1_800_000_000.0, boom, root)
    rows = [json.loads(l) for l in (root / "heard.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[0]["text"] == words and row["sure"] == 0.9                # words kept whole
    assert rows[1]["error"] == "RuntimeError: x" and bad["text"] == ""
    assert [p.name for p in root.iterdir()] == ["heard.jsonl"]            # no audio on disk
print("OK")

# a "Thank you" on a thin voice is noise; other words and a well-voiced one are kept
class Spoken:
    def __init__(self, s): self.s = s
    def seconds(self, audio): return self.s
with tempfile.TemporaryDirectory() as d:
    def said(text, s): return e.hear(one[0], 1_800_000_000.0, lambda a: (text, 0.6), Path(d), speech=Spoken(s))
    thin = said("Thank you.", 0.42)
    assert thin["text"] == "" and thin["dropped"] == "Thank you."
    assert said("Thank you.", 0.7)["text"] == "Thank you."
    assert said("Yeah.", 0.42)["text"] == "Yeah."
    assert said("Thank you, Du.", 0.42)["text"] == "Thank you, Du."
print("OK thin thank-yous")

# voices: prints, matching, and nothing but numbers on disk
import asyncio
from core import heard
from core.real_voice import Voices, features
assert features(np.zeros(16000, dtype=np.float32)).shape == (98, 80)
with tempfile.TemporaryDirectory() as d:
    def embed(a): return [1.0, 0.0] if a.mean() > 0 else [0.0, 1.0]
    v = Voices(Path(d), embed=embed)
    plus, minus = np.full(48000, 0.1, np.float32), np.full(48000, -0.1, np.float32)
    assert v.who(plus) == (None, {})                              # nobody learned yet
    assert v.learn("Travis", [plus, plus[:100]]) == 1 and v.learn("[name]", [minus]) == 1
    assert v.who(plus)[0] == "Travis" and v.who(minus)[0] == "[name]"
    assert v.who(plus[:8000])[0] is None                          # too short to judge
    assert [p.name for p in Path(d).iterdir()] == ["voices.json"]

# what Du does with it, with a fake Du and a fake trail
from core import wandering, sensorium
place = ["study"]
sensorium.where = lambda: place[0]
noticed, turns = [], []
wandering.perceive = lambda text, **k: noticed.append(text)
kept = []
heard.remember = lambda text, who, sure: kept.append((text, who))
class Du:
    async def run_cycle(self, text, input_type, founder_canon):
        turns.append((text, founder_canon)); return "yes"
def got(text, who): return asyncio.run(heard.receive({"text": text, "who": who}, Du()))
assert got("How are you, Du?", "Travis") == "yes" and turns[-1][1] is True
assert got("Du, the kettle is on", "[name]") == "yes" and turns[-1][1] is False and "[name]" in turns[-1][0]
assert got("The bill is due", "Travis") is None and "Travis" in noticed[-1]
assert got("Du is a robot", None) is None and "I don't know" in noticed[-1]   # a stranger or the TV gets no reply
assert len(turns) == 2 and len(noticed) == 2 and kept == [("The bill is due", "Travis"), ("Du is a robot", None)]
# where he is: others come from the screen, Travis from himself
assert got("The kettle is on", "[name]") is None and "from the screen" in noticed[-1]
got("Tea's ready", "Travis"); assert "screen" not in noticed[-1]
place[0] = "garden"; n, k = len(noticed), len(kept)
assert got("Du, come in", "[name]") is None and got("more talk", None) is None
assert noticed[n:] == [heard.MURMUR] and len(kept) == k and len(turns) == 2    # one murmur, no words, none kept
assert got("Du, how are you?", "Travis") == "yes"
place[0] = "shore"; n = len(noticed)
assert got("Du, come in", "[name]") is None and got("hello", None) is None and len(noticed) == n and len(kept) == k
print("OK voices and Du")
