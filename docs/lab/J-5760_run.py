"""J-5760: run scripts/lab_prism_grade.py with the material passed whole, telemetry off, and a 600 s call limit."""
import asyncio, inspect, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from core import judge_panel, telemetry
telemetry.enter_lab_mode()
_orig = judge_panel._ask


async def _slow(*a, **k):
    k["timeout"] = 600
    return await _orig(*a, **k)


judge_panel._ask = _slow
import lab_prism_grade as g
g.MATERIAL_CHARS = 10 ** 9      # founder rule: text fed to a model is never cut
_build = g.build_items
# Only questions that hold material are sent: answerable is not asked of the others, so they are counted, not judged.
g.build_items = lambda *a: [i for i in _build(*a) if i["material"]]
sys.argv = ["lab_prism_grade.py"] + sys.argv[1:]
r = g.main()
if inspect.iscoroutine(r):
    asyncio.run(r)
