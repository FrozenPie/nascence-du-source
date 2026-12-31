"""J-3802 / D-0696: reverse_option_order, still used by replay labs. The shadow arm itself was retired (D-1519,
J-6091). Pure string test: no network, no model, no store."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import judge_panel as jp
assert Path(jp.__file__).resolve().parent.parent == ROOT
rev = jp.reverse_option_order
assert rev('Reply {"genuine": true} or {"genuine": false}.') == 'Reply {"genuine": false} or {"genuine": true}.'
assert rev("true|false") == "false|true"
assert rev('{"held": true, "why": ""}') == '{"held": false, "why": ""}'
assert rev("no schema here") == "no schema here"
assert not any(hasattr(jp, n) for n in ("JUDGE_ORDER_SHADOW_ON", "_order_shadow_ask", "JUDGE1_ADAPTIVE_TIMEOUT_ON"))
print("OK")
