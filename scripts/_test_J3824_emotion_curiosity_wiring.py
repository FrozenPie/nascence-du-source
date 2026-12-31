"""J-3824 / D-0730: the orchestrator-side helper for the curiosity shadow arm. Flag off -> no task; flag on -> one
tracked task that writes only the shadow log; live state untouched; failures never raise."""
import asyncio, copy, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (before lab_env)
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import schema as sch, emotion_curiosity as ec  # noqa: E402
from core.schema import CognitiveState, EmotionOutput, AffectState  # noqa: E402

class FakeNode:
    def __init__(self): self.calls = []
    async def run_curiosity_shadow(self, state, **kw):
        self.calls.append(state); return {"ok": 1}

class FakeOrch:
    def __init__(self, node, emo=True):
        self.nodes = {"emotion": node}
        self.state = CognitiveState(spirit_name="t", axiom="t")
        self.state.emotion = EmotionOutput(0.1, 0.0, 0.0, 0.5, 0.0, 0.0, 0.1, 0.4, "curiosity") if emo else None
        self.state.affect = AffectState()
        self.tracked = []
    def _track_task(self, t): self.tracked.append(t); return t

async def main():
    n = FakeNode(); o = FakeOrch(n)
    assert sch.EMOTION_CURIOSITY_SHADOW is False
    assert ec.attempt_emotion_curiosity_shadow(o) is False and not o.tracked      # kill switch
    before = copy.deepcopy((o.state.emotion, o.state.affect))
    sch.EMOTION_CURIOSITY_SHADOW = True
    try:
        assert ec.attempt_emotion_curiosity_shadow(o) is True and len(o.tracked) == 1
        await asyncio.gather(*o.tracked)
        assert len(n.calls) == 1 and n.calls[0] is not o.state                       # a snapshot, not the live state
        assert (o.state.emotion, o.state.affect) == before
        assert ec.attempt_emotion_curiosity_shadow(FakeOrch(n, emo=False)) is False  # no live reading -> skip
        assert ec.attempt_emotion_curiosity_shadow(object()) is False                # never raises
    finally:
        sch.EMOTION_CURIOSITY_SHADOW = False
asyncio.run(main())
print("J-3824 wiring: ok")
