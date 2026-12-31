"""J-6468 (D-0534): the idle self-implication scan is retired; the conversation-turn scan stays."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import self_implication as si

for name in ("scan_shadow", "status", "_SYS", "SELF_IMPL_COOLDOWN", "_LOG"):
    assert not hasattr(si, name), f"idle-scan name still present: {name}"
assert callable(si.scan_conversation_shadow) and callable(si.conv_status)
node = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
assert "self_implication" not in node, "idle thought still refers to the scan"
orch = (ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8")
assert "_sic.scan_conversation_shadow(" in orch, "conversation scan call is gone"
print("OK")
