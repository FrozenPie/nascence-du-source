"""J-6197: a provenance row written from NodeBase names the node class. No model call, temp paths only."""
import sys, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import prompt_call_provenance as pcp

# compile a stand-in method under a file name ending node_base.py, as the real caller frame has
ns = {"pcp": pcp}
exec(compile("def run(self):\n    def one():\n        self\n        return pcp._node_class()\n    return one(), pcp._node_class()\n",
             "x/core/node_base.py", "exec"), ns)


class VoiceNode:
    pass


assert ns["run"](VoiceNode()) == ("VoiceNode", "VoiceNode"), ns["run"](VoiceNode())
assert pcp._node_class() == ""
print("ALL PASS")
