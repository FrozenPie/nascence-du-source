"""J-5032 (F-5751): to_bed/wake persist with _save_now (not the throttled _save); _load warns on a populated state.
Isolated: persistence path redirected to a temp dir, nothing touches data/. Run: python scripts/_test_J-5032_night_save_now.py"""
from __future__ import annotations
import ast, logging, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import sensorium as S  # noqa: E402

# 1. night.py: no bare _s._save() left; to_bed and wake call _s._save_now()
tree = ast.parse((ROOT / "core" / "night.py").read_text(encoding="utf-8"))
calls = {}
for fn in ast.walk(tree):
    if isinstance(fn, ast.FunctionDef) and fn.name in ("to_bed", "wake"):
        calls[fn.name] = [n.func.attr for n in ast.walk(fn) if isinstance(n, ast.Call)
                          and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                          and n.func.value.id == "_s"]
for name in ("to_bed", "wake"):
    assert "_save_now" in calls[name] and "_save" not in calls[name], (name, calls[name])

# 2. behaviour: inside the throttle window _save() drops the write, _save_now() lands it
tmp = Path(tempfile.mkdtemp(prefix="j5032_"))
S._STATE_F = tmp / "room_state.json"
S.profile.guard_path = lambda p: p
S.state = {"asleep": False}
S._last_save = time.time()
S.state["asleep"] = True
S._save()
assert not S._STATE_F.exists(), "throttled _save should not have written"
S._save_now()
import json  # noqa: E402
assert json.loads(S._STATE_F.read_text(encoding="utf-8"))["asleep"] is True

# 3. _load on a populated state logs a WARNING with a stack; on empty state it is silent
recs = []
class H(logging.Handler):
    def emit(self, r): recs.append(r)
lg = logging.getLogger("nascence.sensorium"); h = H(); lg.addHandler(h)
S.state = {"x": 1}; S._load()
assert any("non-empty state" in r.getMessage() and r.levelno == logging.WARNING for r in recs), recs
recs.clear(); S.state = {}; S._load()
assert not any("non-empty state" in r.getMessage() for r in recs)
print("OK J-5032")
