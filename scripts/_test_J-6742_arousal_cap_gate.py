"""J-6742 (D-1723): human-turn cap 0.90; the light-event gate's arousal ignores the level() overwrite."""
import sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core before anything else)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import arousal as ar, schema  # noqa: E402

ar._CARRIED_LOG = Path(tempfile.mkdtemp(prefix="J-6742_")) / "carried.jsonl"
ar.level = lambda write_log=True: 1.0


class Emo:
    def __getattr__(self, name):
        return 0.6 if name == "arousal" else 0.0


off, on = schema.AffectState(), schema.AffectState()
assert on.real_arousal() == on.arousal and "arousal_real" not in on.to_json()
for turn in range(12):
    off.integrate(Emo()); on.integrate(Emo())
    if ar.apply_to(on, human_turn=turn % 4 == 1):
        assert on.arousal == 0.90, on.arousal
    off.tick(30.0); on.tick(30.0)
    assert abs(on.real_arousal() - off.arousal) < 1e-12, (turn, on.real_arousal(), off.arousal)
assert on.arousal > off.arousal
back = schema.AffectState.from_json(on.to_json())
assert abs(back.real_arousal() - on.real_arousal()) < 1e-4
row = ar.carried_shadow_tick(True, on)
assert row["would_be"] == 0.90 and row["carried"] == round(on.arousal, 4) and row["real"] == round(on.real_arousal(), 4), row
assert "self.state.affect.real_arousal()" in (ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8")
print("J-6742 OK")
