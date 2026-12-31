"""J-5029 (F-5737): carried-arousal shadow value. Temp paths only; never writes data/, never mutates affect."""
import sys, tempfile, types
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (core before anything else)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import arousal as ar, schema  # noqa: E402
from core import shadow_log  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-5029_"))
ar._CARRIED_LOG = tmp / "carried.jsonl"
ar.level = lambda write_log=True: 0.81
aff = types.SimpleNamespace(arousal=0.50)

assert schema.AFFECT_SOURCE_AROUSAL is True                 # D-1723
r = ar.carried_shadow_tick(False, aff)                      # nothing held: reverts to real
assert r["would_be"] == 0.5 and r["delta"] == 0 and not r["reverted"], r
r = ar.carried_shadow_tick(True, aff)                       # human turn: level()
assert r["would_be"] == 0.81 and r["held_cycles"] == 0, r
for i in range(1, 41):                                      # held for exactly 40 non-human cycles
    aff.arousal = 0.4
    r = ar.carried_shadow_tick(False, aff)
    assert r["would_be"] == 0.81 and r["held_cycles"] == i, (i, r)
r = ar.carried_shadow_tick(False, aff)                      # 41st: ceiling, revert to real
assert r["would_be"] == 0.4 and r["reverted"] and r["held_cycles"] == 0, r
r = ar.carried_shadow_tick(False, aff)
assert r["would_be"] == 0.4 and not r["reverted"], r
assert aff.arousal == 0.4                                   # affect never written
rows = shadow_log.read_rows(ar._CARRIED_LOG)
assert len(rows) == 44, len(rows)
assert ar.carried_shadow_tick(True, None) == {}             # fail-open
assert ar.regime_shadow_tick.__defaults__ == (None,)        # affect optional
print("J-5029 OK")
