"""J-4113: role-phrase capture is a no-op with the flag off and writes whole prompts with it on (temp path only)."""
import json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
assert Path(__file__).resolve().parent.parent in Path(core.__file__).resolve().parents
from core import role_phrase_capture as rpc
F = []
def check(l, c):
    print(("  ok   " if c else "  FAIL ") + l)
    if not c: F.append(l)
with tempfile.TemporaryDirectory() as d:
    rpc._LOG = Path(d) / "c.jsonl"
    os.environ.pop("NASCENCE_ROLE_PHRASE_CAPTURE", None)
    check("off: returns False, no file", rpc.capture("t5", "S", "U") is False and not rpc._LOG.exists())
    os.environ["NASCENCE_ROLE_PHRASE_CAPTURE"] = "1"
    long_sys = "x" * 9000
    check("on: written", rpc.capture("t2", long_sys, "U", "retry", n=1) is True)
    row = json.loads(rpc._LOG.read_text(encoding="utf-8").splitlines()[0])
    check("whole system prompt kept", row["system"] == long_sys)
    check("site/id/variant/meta", (row["site"], row["prompt_id"], row["variant"], row["n"]) == ("t2", "P-0053", "retry", 1))
    os.environ.pop("NASCENCE_ROLE_PHRASE_CAPTURE", None)
import importlib
for m in ("nodes.subconscious_node", "nodes.dream_node"):
    try: importlib.import_module(m); check("imports " + m, True)
    except Exception as e: check("imports %s (%s)" % (m, e), False)
print("FAILS:", F); sys.exit(1 if F else 0)
